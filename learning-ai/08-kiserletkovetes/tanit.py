"""08. lépés: tanítás kísérletkövetéssel (MLflow). Minden futás elmenti a beállításait, a mért értékeit
korszakonként, az adat és a kód verzióját, valamint a modellfájlt, így a futások később összevethetők és visszakereshetők.
Példa: python tanit.py --lr 3e-4 --korszakok 4"""
import argparse
import hashlib
import os
import subprocess
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")   # az MLflow 3 egyébként minden híváskor tippet ír ki

import mlflow  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

GYOKER = Path(__file__).resolve().parent.parent
ADAT = GYOKER / "adat" / "babok"
eszkoz = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
tanito_at = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.6, 1.0)), transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20), transforms.ColorJitter(0.3, 0.3, 0.3), transforms.ToTensor(), NORM])
ertekelo_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(), NORM])


def adat_verzio(mappa: Path) -> str:
    """Az adat ujjlenyomata: a fájlnevek és -méretek kivonata. Ha egy kép változik, más lesz."""
    h = hashlib.sha256()
    for f in sorted(mappa.rglob("*.jpg")):
        h.update(f"{f.relative_to(mappa)}:{f.stat().st_size}".encode())
    return h.hexdigest()[:12]


def git_verzio() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True, cwd=GYOKER).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "ismeretlen"


def pontossag(modell, betolto):
    modell.eval()
    jo = db = 0
    with torch.no_grad():
        for x, y in betolto:
            jo += (modell(x.to(eszkoz)).argmax(1).cpu() == y).sum().item()
            db += len(y)
    return jo / db


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--architektura", default="resnet18.a1_in1k")
    p.add_argument("--lr", type=float, default=3e-4)
    p.add_argument("--korszakok", type=int, default=4)
    p.add_argument("--koteg", type=int, default=32)
    p.add_argument("--mag", type=int, default=0)
    beall = p.parse_args()
    torch.manual_seed(beall.mag)

    tanito = datasets.ImageFolder(ADAT / "train", tanito_at)
    tanito_dl = DataLoader(tanito, batch_size=beall.koteg, shuffle=True, num_workers=4, persistent_workers=True)
    valid_dl = DataLoader(datasets.ImageFolder(ADAT / "validation", ertekelo_at), batch_size=64, num_workers=2)
    teszt_dl = DataLoader(datasets.ImageFolder(ADAT / "test", ertekelo_at), batch_size=64, num_workers=2)

    # A követő adatbázis egy helyi SQLite-fájl; csapatban ehelyett egy közös MLflow-szerver címe áll itt
    mlflow.set_tracking_uri(f"sqlite:///{GYOKER / '08-kiserletkovetes' / 'mlflow.db'}")
    mlflow.set_experiment("babfelismero")
    with mlflow.start_run(run_name=f"lr={beall.lr}"):
        mlflow.log_params(vars(beall))
        mlflow.log_params({"adat_verzio": adat_verzio(ADAT), "kod_verzio": git_verzio(), "eszkoz": eszkoz,
                           "torch": torch.__version__, "timm": timm.__version__})

        modell = timm.create_model(beall.architektura, pretrained=True, num_classes=len(tanito.classes)).to(eszkoz)
        optimalizalo = torch.optim.AdamW(modell.parameters(), lr=beall.lr, weight_decay=1e-4)
        utemezo = torch.optim.lr_scheduler.CosineAnnealingLR(optimalizalo, T_max=beall.korszakok * len(tanito_dl))
        veszteseg_fv = nn.CrossEntropyLoss()
        legjobb, t0 = 0.0, time.time()
        for korszak in range(1, beall.korszakok + 1):
            modell.train()
            osszeg = db = 0
            for x, y in tanito_dl:
                x, y = x.to(eszkoz), y.to(eszkoz)
                veszteseg = veszteseg_fv(modell(x), y)
                optimalizalo.zero_grad()
                veszteseg.backward()
                optimalizalo.step()
                utemezo.step()
                osszeg += veszteseg.item() * len(y)
                db += len(y)
            v = pontossag(modell, valid_dl)
            mlflow.log_metrics({"tanito_veszteseg": osszeg / db, "valid_pontossag": v}, step=korszak)
            if v > legjobb:
                legjobb = v
                torch.save({"allapot": modell.state_dict(), "osztalyok": tanito.classes,
                            "architektura": beall.architektura}, "modell.pt")
        modell.load_state_dict(torch.load("modell.pt")["allapot"])
        teszt = pontossag(modell, teszt_dl)
        mlflow.log_metrics({"legjobb_valid_pontossag": legjobb, "teszt_pontossag": teszt,
                            "tanitasi_ido_mp": time.time() - t0})
        mlflow.log_artifact("modell.pt")       # a modellfájl a futáshoz csatolva, később innen tölthető le
        print(f"lr={beall.lr}: legjobb validációs {legjobb:.3f}, teszt {teszt:.3f}, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
