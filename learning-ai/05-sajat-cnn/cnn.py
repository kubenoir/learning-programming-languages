"""05. lépés: saját konvolúciós neurális háló (CNN) tervezése és tanítása nulláról a babnövény-képeken.
Előfeltétel: a 04. lépés letöltötte az adatot (adat/babok)."""
import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

ADAT = Path(__file__).resolve().parent.parent / "adat" / "babok"
KORSZAKOK = 24
eszkoz = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
torch.manual_seed(0)

# 1. Előfeldolgozás. Tanításkor véletlen bővítés, kiértékeléskor mindig ugyanaz az átalakítás.
NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
tanito_at = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.6, 1.0)), transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20), transforms.ColorJitter(0.3, 0.3, 0.3), transforms.ToTensor(), NORM])
ertekelo_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(), NORM])


# 2. A modell: négy konvolúciós blokk, mindegyik után a kép fele akkora, a csatornák száma kétszeres
def blokk(be, ki):
    return nn.Sequential(
        nn.Conv2d(be, ki, 3, padding=1), nn.BatchNorm2d(ki), nn.ReLU(),
        nn.Conv2d(ki, ki, 3, padding=1), nn.BatchNorm2d(ki), nn.ReLU(),
        nn.MaxPool2d(2))


class BabCNN(nn.Module):
    def __init__(self, osztalyszam=3):
        super().__init__()
        self.jellemzok = nn.Sequential(blokk(3, 32), blokk(32, 64), blokk(64, 128), blokk(128, 256))
        self.fej = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(256, osztalyszam))

    def forward(self, x):
        return self.fej(self.jellemzok(x))


def pontossag(modell, betolto):
    modell.eval()
    jo = db = 0
    with torch.no_grad():
        for x, y in betolto:
            jo += (modell(x.to(eszkoz)).argmax(1).cpu() == y).sum().item()
            db += len(y)
    return jo / db


def main():
    tanito = datasets.ImageFolder(ADAT / "train", tanito_at)
    tanito_dl = DataLoader(tanito, batch_size=32, shuffle=True, num_workers=4, persistent_workers=True)
    valid_dl = DataLoader(datasets.ImageFolder(ADAT / "validation", ertekelo_at), batch_size=64, num_workers=2)
    teszt_dl = DataLoader(datasets.ImageFolder(ADAT / "test", ertekelo_at), batch_size=64, num_workers=2)

    modell = BabCNN(len(tanito.classes)).to(eszkoz)
    print(f"BabCNN: {sum(p.numel() for p in modell.parameters()):,} paraméter, eszköz: {eszkoz}")
    veszteseg_fv = nn.CrossEntropyLoss()
    optimalizalo = torch.optim.AdamW(modell.parameters(), lr=1e-3, weight_decay=1e-4)
    # 3. Tanulásiráta-ütemezés: koszinusz szerint csökken nulláig a tanítás végére
    utemezo = torch.optim.lr_scheduler.CosineAnnealingLR(optimalizalo, T_max=KORSZAKOK * len(tanito_dl))

    naplo, legjobb, t0 = [], 0.0, time.time()
    for korszak in range(1, KORSZAKOK + 1):
        modell.train()
        osszeg = jo = db = 0
        for x, y in tanito_dl:
            x, y = x.to(eszkoz), y.to(eszkoz)
            kimenet = modell(x)
            veszteseg = veszteseg_fv(kimenet, y)
            optimalizalo.zero_grad()
            veszteseg.backward()
            optimalizalo.step()
            utemezo.step()
            osszeg += veszteseg.item() * len(y)
            jo += (kimenet.argmax(1) == y).sum().item()
            db += len(y)
        v = pontossag(modell, valid_dl)
        naplo.append({"korszak": korszak, "tanito_veszteseg": osszeg / db, "tanito_pontossag": jo / db, "valid_pontossag": v})
        # 4. Korai megállás helyett: mindig a legjobb validációs állapotot mentjük
        if v > legjobb:
            legjobb = v
            torch.save({"allapot": modell.state_dict(), "osztalyok": tanito.classes}, "bab_cnn.pt")
        if korszak % 3 == 0 or korszak == 1:
            print(f"korszak {korszak:>2}: tanító veszteség {osszeg / db:.3f}, tanító pontosság {jo / db:.3f}, "
                  f"validációs pontosság {v:.3f}, eltelt {time.time() - t0:.0f} s")

    # 5. A teszthalmazt csak egyszer, a végén, a kiválasztott (legjobb validációs) modellel mérjük
    modell.load_state_dict(torch.load("bab_cnn.pt")["allapot"])
    print(f"Legjobb validációs pontosság: {legjobb:.3f}; teszt pontosság ezzel a modellel: {pontossag(modell, teszt_dl):.3f}")
    Path("tanitasi_naplo.json").write_text(json.dumps(naplo, indent=1))

    abra, (t1, t2) = plt.subplots(1, 2, figsize=(10, 3.6))
    k = [n["korszak"] for n in naplo]
    t1.plot(k, [n["tanito_veszteseg"] for n in naplo]); t1.set_title("Tanító veszteség"); t1.set_xlabel("korszak")
    t2.plot(k, [n["tanito_pontossag"] for n in naplo], label="tanító")
    t2.plot(k, [n["valid_pontossag"] for n in naplo], label="validációs")
    t2.set_title("Pontosság"); t2.set_xlabel("korszak"); t2.legend()
    abra.tight_layout()
    abra.savefig("tanulasi_gorbe.png", dpi=80)


if __name__ == "__main__":      # macOS-en a DataLoader több folyamata miatt kötelező
    main()
