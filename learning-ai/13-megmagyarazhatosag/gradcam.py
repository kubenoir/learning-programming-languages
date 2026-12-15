"""13. lépés: mire néz a babmodell? Grad-CAM a finomhangolt ResNet-18-on (06. lépés), külön csomag nélkül.
Három kérdés: (1) hova néz a modell néhány képen, a tévedéseken is; (2) tényleg azok a területek számítanak-e,
amelyeket a térkép mutat (kitakarásos próba, szürke és elmosott kitakarással);
(3) a térkép a modellről szól-e, vagy csak a képről (véletlen súlyok).
Előfeltétel: a 06. lépés bab_teljes.pt modellje. Futtatás: python gradcam.py"""
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

GYOKER = Path(__file__).resolve().parent.parent
mentes = torch.load(GYOKER / "06-transzfer-tanulas" / "bab_teljes.pt")
osztalyok = mentes["osztalyok"]
NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
# Normalizálás nélkül töltjük be, hogy a képet is ki tudjuk rajzolni; a normalizálás a modell előtt jön
betolto_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor()])
teszt = datasets.ImageFolder(GYOKER / "adat" / "babok" / "test", betolto_at)


def modell_betolt(veletlen: bool = False):
    m = timm.create_model("resnet18.a1_in1k", pretrained=False, num_classes=len(osztalyok))
    if not veletlen:
        m.load_state_dict(mentes["allapot"])
    m.eval()
    tarolo = {}
    # Az utolsó konvolúciós blokk kimenetét és az oda visszaáramló gradienst jegyezzük fel
    m.layer4.register_forward_hook(lambda mod, be, ki: tarolo.update(aktivacio=ki))
    m.layer4.register_full_backward_hook(lambda mod, gbe, gki: tarolo.update(gradiens=gki[0]))
    return m, tarolo


def gradcam(m, tarolo, x, osztaly=None):
    """A Grad-CAM-térkép (224×224, 0–1) és a jósolt osztály valószínűsége."""
    logit = m(NORM(x)[None])
    osztaly = int(logit.argmax()) if osztaly is None else osztaly
    m.zero_grad()
    logit[0, osztaly].backward()
    sulyok = tarolo["gradiens"].mean(dim=(2, 3), keepdim=True)            # csatornánkénti fontosság
    terkep = F.relu((sulyok * tarolo["aktivacio"]).sum(dim=1))            # 7×7-es térkép
    terkep = F.interpolate(terkep[None], size=(224, 224), mode="bilinear")[0, 0].detach()
    return terkep / (terkep.max() + 1e-8), osztaly, float(logit.detach().softmax(1)[0, osztaly])


@torch.no_grad()
def valoszinuseg(m, x, osztaly):
    return float(m(NORM(x)[None]).softmax(1)[0, osztaly])


modell, tarolo = modell_betolt()
torch.manual_seed(0)
eredmenyek = []
for i in range(len(teszt)):
    x, y = teszt[i]
    terkep, jos, p = gradcam(modell, tarolo, x)
    eredmenyek.append((i, x, y, jos, p, terkep))
tevedesek = [e for e in eredmenyek if e[2] != e[3]]
print(f"{len(teszt)} tesztkép, {len(tevedesek)} tévedés")

SZURKE = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)      # az ImageNet-átlag: normalizálva nulla

# --- 1. Ábra: osztályonként két helyes kép és az összes tévedés ---
mutat = []
for c in range(len(osztalyok)):
    mutat += [e for e in eredmenyek if e[2] == c and e[3] == c][:2]
mutat += tevedesek
abra, tengelyek = plt.subplots(2, (len(mutat) + 1) // 2, figsize=(2.6 * ((len(mutat) + 1) // 2), 6))
for tengely in tengelyek.flat:
    tengely.axis("off")
for tengely, (i, x, y, jos, p, terkep) in zip(tengelyek.flat, mutat):
    tengely.imshow(x.permute(1, 2, 0))
    tengely.imshow(terkep, cmap="jet", alpha=0.4)
    szin = "black" if y == jos else "red"
    tengely.set_title(f"valódi: {osztalyok[y]}\njósolt: {osztalyok[jos]} ({p:.0%})", fontsize=8, color=szin)
abra.tight_layout()
abra.savefig("gradcam.jpg", dpi=90)

# --- 2. Kitakarásos próba: ha a térkép szerinti legfontosabb 20%-ot elmossuk, mennyit esik a valószínűség? ---
# Elmosást használunk, nem szürke foltot: a szürke folt a modell számára idegen mintázat, önmagában is zavar
elmos = transforms.GaussianBlur(31, sigma=10)
rng = np.random.default_rng(0)
nevek = ("legfontosabb 20% (Grad-CAM)", "véletlen 20% (8×8-as foltok)", "legkevésbé fontos 20% (Grad-CAM)")
for kitakaras in ("szürke", "elmosott"):
    esesek = {n: [] for n in nevek}
    for i, x, y, jos, p, terkep in eredmenyek:
        foltok = torch.from_numpy(rng.random((28, 28)) < 0.2).repeat_interleave(8, 0).repeat_interleave(8, 1)
        maszkok = (terkep >= terkep.flatten().quantile(0.8), foltok, terkep <= terkep.flatten().quantile(0.2))
        csere = SZURKE.expand_as(x) if kitakaras == "szürke" else elmos(x)
        for nev, maszk in zip(nevek, maszkok):
            esesek[nev].append(p - valoszinuseg(modell, torch.where(maszk, csere, x), jos))
    print(f"\nKitakarás {kitakaras} területtel: a jósolt osztály valószínűségének átlagos esése")
    for nev, e in esesek.items():
        print(f"  {nev:<34} {np.mean(e):.3f}")

# --- 3. Ellenőrzés véletlen súlyokkal: ha a térkép ugyanaz, akkor a képről szól, nem a modellről ---
torch.manual_seed(0)                                         # a véletlen súlyok is legyenek megismételhetők
veletlen, v_tarolo = modell_betolt(veletlen=True)
korrelaciok = []
for i, x, y, jos, p, terkep in eredmenyek[:40]:
    v_terkep, _, _ = gradcam(veletlen, v_tarolo, x, osztaly=jos)
    korrelaciok.append(np.corrcoef(terkep.flatten(), v_terkep.flatten())[0, 1])
print(f"\nVéletlen súlyú modell térképe és a tanított modell térképe: átlagos korreláció "
      f"{np.nanmean(korrelaciok):.2f} (40 képen)")

# --- 4. Hova esik a figyelem a tévedéseknél? ---
print("\nTévedések:")
for i, x, y, jos, p, terkep in tevedesek:
    kozep = terkep[56:168, 56:168].sum() / terkep.sum()
    print(f"  {Path(teszt.samples[i][0]).name:<28} valódi: {osztalyok[y]:<18} jósolt: {osztalyok[jos]:<18} "
          f"{p:.0%}; a térkép {kozep:.0%}-a a kép középső negyedén (a terület 25%-a)")
