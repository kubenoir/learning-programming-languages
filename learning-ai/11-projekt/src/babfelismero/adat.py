"""Adat: letöltés mappaszerkezetbe, transzformációk és adatbetöltők a tanításhoz."""

import argparse
import hashlib
import os
from pathlib import Path

from babfelismero import ATLAG, SZORAS

HALMAZOK = ("train", "validation", "test")


def letolt(cel: Path) -> None:
    """A beans adatkészlet (MIT-licenc) mentése: <cel>/<halmaz>/<osztály>/<sorszám>.jpg."""
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    from datasets import load_dataset

    ds = load_dataset("AI-Lab-Makerere/beans")
    osztalyok = ds["train"].features["labels"].names
    for halmaz in HALMAZOK:
        for i, minta in enumerate(ds[halmaz]):
            mappa = cel / halmaz / osztalyok[minta["labels"]]
            mappa.mkdir(parents=True, exist_ok=True)
            minta["image"].convert("RGB").save(mappa / f"{i:04d}.jpg", quality=95)


def verzio(mappa: Path) -> str:
    """Az adat ujjlenyomata (fájlnevek és -méretek kivonata): a modell ehhez az adatverzióhoz köthető."""
    h = hashlib.sha256()
    for f in sorted(mappa.rglob("*.jpg")):
        h.update(f"{f.relative_to(mappa)}:{f.stat().st_size}".encode())
    return h.hexdigest()[:12]


def transzformaciok(meret: int, atmeretezes: int):
    """Tanító (véletlen bővítéssel) és kiértékelő (determinisztikus) transzformáció."""
    from torchvision import transforms

    norm = transforms.Normalize(ATLAG, SZORAS)
    tanito = transforms.Compose(
        [
            transforms.RandomResizedCrop(meret, scale=(0.6, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(20),
            transforms.ColorJitter(0.3, 0.3, 0.3),
            transforms.ToTensor(),
            norm,
        ]
    )
    ertekelo = transforms.Compose(
        [transforms.Resize(atmeretezes), transforms.CenterCrop(meret), transforms.ToTensor(), norm]
    )
    return tanito, ertekelo


def betoltok(mappa: Path, meret: int, atmeretezes: int, koteg: int, munkafolyamatok: int):
    from torch.utils.data import DataLoader
    from torchvision import datasets

    tanito_at, ertekelo_at = transzformaciok(meret, atmeretezes)
    tanito = datasets.ImageFolder(mappa / "train", tanito_at)
    kozos = {"num_workers": munkafolyamatok, "persistent_workers": munkafolyamatok > 0}
    return (
        DataLoader(tanito, batch_size=koteg, shuffle=True, **kozos),
        DataLoader(datasets.ImageFolder(mappa / "validation", ertekelo_at), batch_size=64, **kozos),
        DataLoader(datasets.ImageFolder(mappa / "test", ertekelo_at), batch_size=64, **kozos),
        tanito.classes,
    )


def main() -> None:
    p = argparse.ArgumentParser(description="A beans adatkészlet letöltése mappaszerkezetbe.")
    p.add_argument("cel", type=Path, help="célmappa, például ../adat/babok")
    cel = p.parse_args().cel
    if cel.exists():
        print(f"{cel} már létezik, nem töltöm le újra.")
    else:
        letolt(cel)
    print(f"Adatverzió: {verzio(cel)}")
