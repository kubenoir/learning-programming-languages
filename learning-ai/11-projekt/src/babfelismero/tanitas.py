"""Tanítás konfigurációs fájl alapján, kísérletkövetéssel. Parancs: babfelismero-tanit konfig/alap.toml"""

import argparse
import json
import os
import subprocess
import time
from contextlib import nullcontext
from pathlib import Path

import torch
from torch import nn

from babfelismero import adat, modell
from babfelismero.konfig import Konfig, betolt


def eszkoz() -> str:
    return "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def pontossag(m: nn.Module, betolto, dev: str) -> float:
    m.eval()
    jo = db = 0
    with torch.no_grad():
        for x, y in betolto:
            jo += (m(x.to(dev)).argmax(1).cpu() == y).sum().item()
            db += len(y)
    return jo / db


def git_verzio() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "ismeretlen"


def tanit(k: Konfig) -> dict:
    torch.manual_seed(k.tanitas.mag)
    dev = eszkoz()
    tanito_dl, valid_dl, teszt_dl, osztalyok = adat.betoltok(
        k.adat.mappa, k.adat.meret, k.adat.atmeretezes, k.tanitas.koteg, k.tanitas.munkafolyamatok
    )
    meta = {"adat_verzio": adat.verzio(k.adat.mappa), "kod_verzio": git_verzio(), "torch": torch.__version__}
    k.kimenet.mappa.mkdir(parents=True, exist_ok=True)
    modellfajl = k.kimenet.mappa / "modell.pt"

    kovet = bool(k.kimenet.mlflow_uri)  # üres URI esetén nincs kísérletkövetés
    kovetes = nullcontext()
    if kovet:
        os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
        import mlflow

        mlflow.set_tracking_uri(k.kimenet.mlflow_uri)
        mlflow.set_experiment(k.kimenet.kiserlet)
        kovetes = mlflow.start_run()
    with kovetes:
        if kovet:
            mlflow.log_params({**k.lapos(), **meta, "eszkoz": dev})

        m = modell.letrehoz(k.modell.architektura, len(osztalyok), k.modell.elotanitott).to(dev)
        print(
            f"{k.modell.architektura}: {sum(p.numel() for p in m.parameters()):,} paraméter, eszköz: {dev}, "
            f"adatverzió: {meta['adat_verzio']}"
        )
        opt = torch.optim.AdamW(m.parameters(), lr=k.tanitas.lr, weight_decay=k.tanitas.sulycsokkentes)
        utemezo = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=k.tanitas.korszakok * len(tanito_dl))
        veszteseg_fv = nn.CrossEntropyLoss()
        legjobb, t0 = 0.0, time.time()
        for korszak in range(1, k.tanitas.korszakok + 1):
            m.train()
            osszeg = db = 0
            for x, y in tanito_dl:
                x, y = x.to(dev), y.to(dev)
                veszteseg = veszteseg_fv(m(x), y)
                opt.zero_grad()
                veszteseg.backward()
                opt.step()
                utemezo.step()
                osszeg += veszteseg.item() * len(y)
                db += len(y)
            v = pontossag(m, valid_dl, dev)
            if kovet:
                mlflow.log_metrics({"tanito_veszteseg": osszeg / db, "valid_pontossag": v}, step=korszak)
            if v > legjobb:
                legjobb = v
                modell.ment(m, modellfajl, k.modell.architektura, osztalyok, meta)
            print(
                f"korszak {korszak}: tanító veszteség {osszeg / db:.3f}, validációs pontosság {v:.3f}, "
                f"eltelt {time.time() - t0:.0f} s"
            )

        m, _ = modell.betolt(modellfajl)
        eredmeny = {
            "legjobb_valid_pontossag": legjobb,
            "teszt_pontossag": pontossag(m.to(dev), teszt_dl, dev),
            "tanitasi_ido_mp": round(time.time() - t0, 1),
            **meta,
        }
        (k.kimenet.mappa / "eredmeny.json").write_text(json.dumps(eredmeny, indent=1))
        if kovet:
            vegso = ("legjobb_valid_pontossag", "teszt_pontossag", "tanitasi_ido_mp")
            mlflow.log_metrics({x: eredmeny[x] for x in vegso})
            mlflow.log_artifact(str(modellfajl))
        print(f"Legjobb validációs pontosság {legjobb:.3f}, teszt pontosság {eredmeny['teszt_pontossag']:.3f}")
        return eredmeny


def main() -> None:
    p = argparse.ArgumentParser(description="Modell tanítása konfigurációs fájl alapján.")
    p.add_argument("konfig", type=Path)
    tanit(betolt(p.parse_args().konfig))


if __name__ == "__main__":
    main()
