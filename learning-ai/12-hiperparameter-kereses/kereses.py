"""12. lépés: hiperparaméter-keresés Optunával, minden próba MLflow-ba naplózva.
A gyenge próbákat az Optuna korán leállítja (pruning), a legjobb beállítást a validáción választjuk,
a tesztet csak a végén mérjük.
Példa: python kereses.py --probak 12"""
import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import mlflow  # noqa: E402
import optuna  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from torchvision import datasets  # noqa: E402

GYOKER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GYOKER / "08-kiserletkovetes"))
from tanit import ADAT, adat_verzio, ertekelo_at, eszkoz, git_verzio, pontossag, tanito_at  # noqa: E402

KORSZAKOK = 3
tanito = datasets.ImageFolder(ADAT / "train", tanito_at)
valid_dl = DataLoader(datasets.ImageFolder(ADAT / "validation", ertekelo_at), batch_size=64, num_workers=2)
teszt_dl = DataLoader(datasets.ImageFolder(ADAT / "test", ertekelo_at), batch_size=64, num_workers=2)


def tanit(lr: float, weight_decay: float, koteg: int, label_smoothing: float, proba=None):
    """Egy tanítás a megadott beállításokkal. A validációs pontosságot korszakonként jelenti az Optunának."""
    torch.manual_seed(0)
    tanito_dl = DataLoader(tanito, batch_size=koteg, shuffle=True, num_workers=4, persistent_workers=True)
    modell = timm.create_model("resnet18.a1_in1k", pretrained=True, num_classes=len(tanito.classes)).to(eszkoz)
    opt = torch.optim.AdamW(modell.parameters(), lr=lr, weight_decay=weight_decay)
    utemezo = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=KORSZAKOK * len(tanito_dl))
    veszteseg_fv = nn.CrossEntropyLoss(label_smoothing=label_smoothing)
    legjobb, legjobb_allapot = 0.0, None
    for korszak in range(1, KORSZAKOK + 1):
        modell.train()
        for x, y in tanito_dl:
            veszteseg = veszteseg_fv(modell(x.to(eszkoz)), y.to(eszkoz))
            opt.zero_grad()
            veszteseg.backward()
            opt.step()
            utemezo.step()
        v = pontossag(modell, valid_dl)
        mlflow.log_metric("valid_pontossag", v, step=korszak)
        if v > legjobb:
            legjobb, legjobb_allapot = v, {k: t.detach().cpu().clone() for k, t in modell.state_dict().items()}
        if proba is not None:
            proba.report(v, korszak)
            if proba.should_prune():           # a medián alatt teljesít: nem érdemes tovább tanítani
                raise optuna.TrialPruned()
    modell.load_state_dict(legjobb_allapot)
    return legjobb, modell


def cel(proba: optuna.Trial) -> float:
    beall = {
        "lr": proba.suggest_float("lr", 1e-4, 3e-3, log=True),
        "weight_decay": proba.suggest_float("weight_decay", 1e-5, 1e-1, log=True),
        "koteg": proba.suggest_categorical("koteg", [16, 32, 64]),
        "label_smoothing": proba.suggest_float("label_smoothing", 0.0, 0.2),
    }
    # Nem „with” blokk: a leállított próba kivétele különben FAILED állapotot adna a futásnak
    mlflow.start_run(run_name=f"próba {proba.number}", nested=True)
    mlflow.log_params(beall)
    try:
        legjobb, _ = tanit(**beall, proba=proba)
    except optuna.TrialPruned:
        mlflow.set_tag("allapot", "korán leállítva")
        mlflow.end_run(status="KILLED")
        raise
    except Exception:
        mlflow.end_run(status="FAILED")
        raise
    mlflow.log_metric("legjobb_valid_pontossag", legjobb)
    mlflow.end_run()
    return legjobb


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--probak", type=int, default=12)
    beall = p.parse_args()
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    mlflow.set_tracking_uri(f"sqlite:///{GYOKER / '08-kiserletkovetes' / 'mlflow.db'}")
    mlflow.set_experiment("babfelismero")
    t0 = time.time()
    with mlflow.start_run(run_name="optuna-kereses"):
        mlflow.log_params({"probak": beall.probak, "korszakok": KORSZAKOK, "adat_verzio": adat_verzio(ADAT),
                           "kod_verzio": git_verzio(), "mintavevo": "TPE", "leallito": "median"})
        tanulmany = optuna.create_study(
            direction="maximize", sampler=optuna.samplers.TPESampler(seed=0),
            pruner=optuna.pruners.MedianPruner(n_startup_trials=4, n_warmup_steps=1))
        tanulmany.optimize(cel, n_trials=beall.probak)

        print(f"{'próba':>5} {'lr':>8} {'w. decay':>9} {'köteg':>5} {'l. smooth':>9}  {'valid':>6}  állapot")
        for t in tanulmany.trials:
            v = f"{t.value:.3f}" if t.value is not None else f"{max(t.intermediate_values.values()):.3f}"
            print(f"{t.number:>5} {t.params['lr']:>8.1e} {t.params['weight_decay']:>9.1e} {t.params['koteg']:>5} "
                  f"{t.params['label_smoothing']:>9.3f}  {v:>6}  {t.state.name.lower()}")
        leallitott = sum(t.state == optuna.trial.TrialState.PRUNED for t in tanulmany.trials)
        print(f"\n{beall.probak} próba, ebből {leallitott} korán leállítva; {time.time() - t0:.0f} s")

        # A legjobb beállítás újratanítva, és most először a teszthalmazon mérve
        legjobb = tanulmany.best_params
        print(f"Legjobb beállítás (validáció {tanulmany.best_value:.3f}): {legjobb}")
        mlflow.log_params({f"legjobb_{k}": v for k, v in legjobb.items()})
        with mlflow.start_run(run_name="legjobb, újratanítva", nested=True):
            mlflow.log_params(legjobb)
            v, modell = tanit(**legjobb)
            t = pontossag(modell, teszt_dl)
            mlflow.log_metrics({"legjobb_valid_pontossag": v, "teszt_pontossag": t})
        alap_v, alap_modell = tanit(lr=1e-3, weight_decay=1e-4, koteg=32, label_smoothing=0.0)
        alap_t = pontossag(alap_modell, teszt_dl)
        print(f"Optuna legjobbja:        validáció {v:.3f}, teszt {t:.3f}")
        print(f"A 08. lépés beállítása:  validáció {alap_v:.3f}, teszt {alap_t:.3f}  (lr=1e-3, 3 korszak)")
        mlflow.log_metrics({"teszt_pontossag": t, "alap_teszt_pontossag": alap_t})


if __name__ == "__main__":
    main()
