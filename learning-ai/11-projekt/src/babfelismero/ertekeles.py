"""Részletes kiértékelés a teszthalmazon, a modellkártyához. Parancs: babfelismero-ertekel konfig/alap.toml"""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader
from torchvision import datasets

from babfelismero import adat, modell
from babfelismero.konfig import betolt


def ertekel(konfig_fajl: Path) -> dict:
    k = betolt(konfig_fajl)
    m, mentes = modell.betolt(k.kimenet.mappa / "modell.pt")
    _, ertekelo_at = adat.transzformaciok(k.adat.meret, k.adat.atmeretezes)
    teszt = datasets.ImageFolder(k.adat.mappa / "test", ertekelo_at)
    with torch.no_grad():
        p = torch.cat([torch.softmax(m(x), 1) for x, _ in DataLoader(teszt, batch_size=64)]).numpy()
    y, jos = np.array(teszt.targets), p.argmax(1)
    jelentes = classification_report(y, jos, target_names=teszt.classes, digits=3, output_dict=True)
    eredmeny = {
        "pontossag": jelentes["accuracy"],
        "osztalyonkent": {
            o: {x: round(jelentes[o][x], 3) for x in ("precision", "recall", "f1-score")} for o in teszt.classes
        },
        "tevesztesi_matrix": confusion_matrix(y, jos).tolist(),
        "osztalyok": teszt.classes,
        "kepek": len(y),
        "adat_verzio": mentes.get("adat_verzio"),
    }
    (k.kimenet.mappa / "ertekeles.json").write_text(json.dumps(eredmeny, indent=1, ensure_ascii=False))
    print(classification_report(y, jos, target_names=teszt.classes, digits=3))
    print("Tévesztési mátrix (sor: valódi, oszlop: jósolt):")
    for o, sor in zip(teszt.classes, eredmeny["tevesztesi_matrix"], strict=True):
        print(f"  {o:<18} {sor}")
    return eredmeny


def main() -> None:
    p = argparse.ArgumentParser(description="A betanított modell kiértékelése a teszthalmazon.")
    p.add_argument("konfig", type=Path)
    ertekel(p.parse_args().konfig)


if __name__ == "__main__":
    main()
