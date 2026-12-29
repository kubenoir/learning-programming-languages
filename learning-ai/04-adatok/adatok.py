"""04. lépés: valódi képadat letöltése, rendezése és megismerése.

A beans adatkészlet (Makerere AI Lab, MIT-licenc): ugandai babnövény-levelek fotói három osztályban:
szögletes levélfoltosság (angular_leaf_spot), babrozsda (bean_rust), egészséges (healthy).
A képeket mappaszerkezetbe mentjük (adat/babok/<halmaz>/<osztály>/<sorszám>.jpg), ezt minden további lépés használja."""
import os

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")     # ne küldjön használati statisztikát

from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from datasets import load_dataset  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

CEL = Path(__file__).resolve().parent.parent / "adat" / "babok"

# 1. Letöltés és mentés mappaszerkezetbe (csak egyszer; ha már megvan, kihagyja)
if not CEL.exists():
    ds = load_dataset("AI-Lab-Makerere/beans")
    osztalyok = ds["train"].features["labels"].names
    for halmaz in ("train", "validation", "test"):
        for i, minta in enumerate(ds[halmaz]):
            mappa = CEL / halmaz / osztalyok[minta["labels"]]
            mappa.mkdir(parents=True, exist_ok=True)
            minta["image"].convert("RGB").save(mappa / f"{i:04d}.jpg", quality=95)
    print("Mentve ide: adat/babok")

# 2. Ismerkedés: hány kép van halmazonként és osztályonként? Mekkorák?
for halmaz in ("train", "validation", "test"):
    ds = datasets.ImageFolder(CEL / halmaz)
    db = Counter(ds.classes[c] for c in ds.targets)
    print(f"{halmaz:>10}: {len(ds):4d} kép  {dict(db)}")
tanito = datasets.ImageFolder(CEL / "train")
meretek = Counter(tanito[i][0].size for i in range(0, len(tanito), 50))
print(f"Képméretek (minden 50. kép): {dict(meretek)}")

# 3. A normalizáláshoz használt átlag és szórás csatornánként, a tanítóhalmazon mérve
pixelek = np.stack([np.asarray(tanito[i][0].resize((64, 64)), dtype=np.float32) / 255
                    for i in range(0, len(tanito), 5)])
print(f"Csatornaátlag (R, G, B): {pixelek.mean(axis=(0, 1, 2)).round(3)}, szórás: {pixelek.std(axis=(0, 1, 2)).round(3)}")
print("ImageNet-átlag (az előtanított modellek ezzel tanultak): [0.485 0.456 0.406]")

# 4. Mintaképek osztályonként
abra, t = plt.subplots(3, 4, figsize=(10, 7.5))
for sor, osztaly in enumerate(tanito.classes):
    indexek = [i for i, c in enumerate(tanito.targets) if c == sor][:4]
    for oszlop, i in enumerate(indexek):
        t[sor, oszlop].imshow(tanito[i][0].resize((200, 200)))
        t[sor, oszlop].axis("off")
    t[sor, 0].set_title(osztaly, loc="left", fontsize=11)
abra.tight_layout()
abra.savefig("mintak.jpg", dpi=70, pil_kwargs={"quality": 80})

# 5. Adatbővítés (augmentáció): ugyanaz a kép minden korszakban kicsit másképp jelenik meg
bovites = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.6, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3),
])
abra, t = plt.subplots(1, 5, figsize=(12.5, 2.8))
t[0].imshow(tanito[0][0].resize((224, 224))); t[0].set_title("eredeti")
for k in range(1, 5):
    t[k].imshow(bovites(tanito[0][0])); t[k].set_title(f"bővített {k}")
for x in t:
    x.axis("off")
abra.tight_layout()
abra.savefig("bovites.jpg", dpi=70, pil_kwargs={"quality": 80})
print("Ábrák mentve: mintak.jpg, bovites.jpg")
