"""14. lépés: driftfigyelés. Mi történik, ha élesben más fényviszonyok közt készült képek jönnek?
Referencia: a validációs képek (ezeken állítottuk be a modellt). „Éles” adat: a tesztképek, változatlanul és torzítva.
Címke nélkül mérhető jelek: fényesség (KS-próba), a modell belső vektorainak eltolódása (tartomány-osztályozó),
a jóslatok megoszlása és a magabiztosság. Címkével (élesben csak később): a pontosság.
Előfeltétel: a 06. lépés bab_teljes.pt modellje. Futtatás: python drift.py"""
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import numpy as np  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
import torchvision.transforms.functional as TF  # noqa: E402
from scipy.stats import ks_2samp  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.model_selection import cross_val_score  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

GYOKER = Path(__file__).resolve().parent.parent
mentes = torch.load(GYOKER / "06-transzfer-tanulas" / "bab_teljes.pt")
osztalyok = mentes["osztalyok"]
modell = timm.create_model("resnet18.a1_in1k", pretrained=False, num_classes=len(osztalyok))
modell.load_state_dict(mentes["allapot"])
modell.eval()
NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
betolt = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor()])
referencia = datasets.ImageFolder(GYOKER / "adat" / "babok" / "validation", betolt)
eles = datasets.ImageFolder(GYOKER / "adat" / "babok" / "test", betolt)

# Az „éles” képek változatai: a terepen előforduló fényviszonyok és felvételi hibák
SARGA = torch.tensor([1.15, 1.0, 0.7]).view(3, 1, 1)
VALTOZATOK = {
    "változatlan": lambda x: x,
    "kicsit sötétebb (×0,8)": lambda x: TF.adjust_brightness(x, 0.8),
    "esti fény (×0,45)": lambda x: TF.adjust_brightness(x, 0.45),
    "túlexponált (×1,8)": lambda x: TF.adjust_brightness(x, 1.8),
    "sárgás műfény": lambda x: (x * SARGA).clamp(0, 1),
    "életlen (elmosás)": lambda x: TF.gaussian_blur(x, 21, 6.0),
}


@torch.no_grad()
def feldolgoz(adat, valtozat=lambda x: x):
    """Képenként: átlagos fényesség, a modell 512 dimenziós belső vektora, a jóslat és a magabiztosság."""
    fenyesseg, vektorok, josolt, biztos, valodi = [], [], [], [], []
    for i in range(0, len(adat), 32):
        koteg = [adat[j] for j in range(i, min(i + 32, len(adat)))]
        x = torch.stack([valtozat(k[0]) for k in koteg])
        jellemzo = modell.forward_head(modell.forward_features(NORM(x)), pre_logits=True)
        p = modell.get_classifier()(jellemzo).softmax(1)
        fenyesseg += x.mean((1, 2, 3)).tolist()
        vektorok.append(jellemzo)
        josolt += p.argmax(1).tolist()
        biztos += p.max(1).values.tolist()
        valodi += [k[1] for k in koteg]
    return (np.array(fenyesseg), torch.cat(vektorok).numpy(), np.array(josolt), np.array(biztos), np.array(valodi))


def tartomany_auc(a, b):
    """Meg tudja-e különböztetni egy egyszerű osztályozó a két halmaz vektorait? 0,5 = nem, 1,0 = tökéletesen."""
    X, y = np.vstack([a, b]), np.r_[np.zeros(len(a)), np.ones(len(b))]
    return cross_val_score(LogisticRegression(max_iter=2000), X, y, cv=5, scoring="roc_auc").mean()


ref = feldolgoz(referencia)
print(f"Referencia (validáció, {len(referencia)} kép): pontosság {np.mean(ref[2] == ref[4]):.3f}, "
      f"átlagos magabiztosság {ref[3].mean():.3f}, átlagos fényesség {ref[0].mean():.3f}\n")
print(f"{'éles adat':<24}{'fényesség':>10}{'KS p':>9}{'vektor-AUC':>11}{'jóslatok (ALS/BR/H)':>21}"
      f"{'magabizt.':>10}{'< 70%':>7}{'pontosság':>10}")
for nev, valtozat in VALTOZATOK.items():
    f, v, j, b, y = feldolgoz(eles, valtozat)
    megoszlas = "/".join(f"{np.mean(j == c):.0%}" for c in range(len(osztalyok)))
    print(f"{nev:<24}{f.mean():>10.3f}{ks_2samp(ref[0], f).pvalue:>9.3f}{tartomany_auc(ref[1], v):>11.2f}"
          f"{megoszlas:>21}{b.mean():>10.3f}{np.mean(b < 0.7):>7.0%}{np.mean(j == y):>10.3f}")
