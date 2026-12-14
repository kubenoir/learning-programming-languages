"""07. lépés: a két modell (saját CNN és finomhangolt ResNet-18) részletes kiértékelése a teszthalmazon:
osztályonkénti precizitás és felidézés, tévesztési mátrix, a hibás jóslatok képei.
Előfeltétel: 05-sajat-cnn/bab_cnn.pt és 06-transzfer-tanulas/bab_teljes.pt."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

GYOKER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GYOKER / "05-sajat-cnn"))
from cnn import BabCNN  # noqa: E402  (a saját modell osztálya az 05. lépésből)

NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
ertekelo_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(), NORM])
teszt = datasets.ImageFolder(GYOKER / "adat" / "babok" / "test", ertekelo_at)
osztalyok = teszt.classes


def betolt(nev):
    if nev == "Saját CNN":
        mentes = torch.load(GYOKER / "05-sajat-cnn" / "bab_cnn.pt")
        modell = BabCNN(len(osztalyok))
    else:
        mentes = torch.load(GYOKER / "06-transzfer-tanulas" / "bab_teljes.pt")
        modell = timm.create_model(mentes["architektura"], pretrained=False, num_classes=len(osztalyok))
    modell.load_state_dict(mentes["allapot"])
    return modell.eval()


def josol(modell):
    valoszinusegek = []
    with torch.no_grad():
        for x, _ in DataLoader(teszt, batch_size=64):
            valoszinusegek.append(torch.softmax(modell(x), dim=1))
    return torch.cat(valoszinusegek).numpy()


y = np.array(teszt.targets)
abra, tengelyek = plt.subplots(1, 2, figsize=(11, 4.4))
eredmenyek = {}
for t, nev in zip(tengelyek, ("Saját CNN", "Finomhangolt ResNet-18")):
    p = josol(betolt(nev))
    jos = p.argmax(1)
    eredmenyek[nev] = (p, jos)
    print(f"=== {nev}: teszt pontosság {(jos == y).mean():.3f}")
    print(classification_report(y, jos, target_names=osztalyok, digits=3))
    ConfusionMatrixDisplay(confusion_matrix(y, jos), display_labels=osztalyok).plot(ax=t, colorbar=False)
    t.set_title(nev)
    t.set_xlabel("Jósolt osztály")
    t.set_ylabel("Valódi osztály")
    t.tick_params(axis="x", labelrotation=20)
abra.tight_layout()
abra.savefig("tevesztesi_matrix.png", dpi=80)

# A finomhangolt modell hibái: a legmagabiztosabb tévedések
p, jos = eredmenyek["Finomhangolt ResNet-18"]
hibak = np.where(jos != y)[0]
hibak = hibak[np.argsort(-p[hibak].max(1))]
print(f"A finomhangolt modell {len(hibak)} képen téved. A legmagabiztosabb tévedések:")
for i in hibak:
    print(f"  {Path(teszt.samples[i][0]).relative_to(GYOKER / 'adat')}: valódi {osztalyok[y[i]]}, "
          f"jósolt {osztalyok[jos[i]]} ({p[i].max():.0%})")
egyik = sum(1 for i in hibak if eredmenyek["Saját CNN"][1][i] == y[i])
print(f"Ezek közül a saját CNN {egyik} képet eltalált.")

nyers = datasets.ImageFolder(GYOKER / "adat" / "babok" / "test")
abra, t = plt.subplots(1, len(hibak), figsize=(2.6 * len(hibak), 3.2))
for x, i in zip(np.atleast_1d(t), hibak):
    x.imshow(nyers[i][0].resize((240, 240)))
    x.set_title(f"valódi: {osztalyok[y[i]]}\njósolt: {osztalyok[jos[i]]} ({p[i].max():.0%})", fontsize=8)
    x.axis("off")
abra.tight_layout()
abra.savefig("tevedesek.jpg", dpi=70, pil_kwargs={"quality": 80})

# Magabiztossági küszöb: ha a modell nem elég biztos, ne döntsön, hanem kérjen emberi ellenőrzést
magabiztossag = p.max(1)
print(f"A helyes jóslatok magabiztosságának mediánja: {np.median(magabiztossag[jos == y]):.0%}")
for kuszob in (0.6, 0.8):
    dont = magabiztossag >= kuszob
    print(f"Küszöb {kuszob:.0%}: ellenőrzésre megy {(~dont).sum()} kép, a többin a pontosság {(jos[dont] == y[dont]).mean():.3f}")
