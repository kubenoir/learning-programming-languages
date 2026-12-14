"""06. lépés: transzfer tanulás. Egy ImageNeten előtanított ResNet-18-at hangolunk finomra a babnövény-képekre,
két módon: (a) csak az új utolsó réteget tanítjuk, (b) az egész hálót tanítjuk kis tanulási rátával.
Előfeltétel: a 04. lépés letöltötte az adatot (adat/babok)."""
import os

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import timm  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from torchvision import datasets, transforms  # noqa: E402

ADAT = Path(__file__).resolve().parent.parent / "adat" / "babok"
KORSZAKOK = 8
eszkoz = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"

NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))   # az előtanítás normalizálása
tanito_at = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.6, 1.0)), transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20), transforms.ColorJitter(0.3, 0.3, 0.3), transforms.ToTensor(), NORM])
ertekelo_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(), NORM])


def pontossag(modell, betolto):
    modell.eval()
    jo = db = 0
    with torch.no_grad():
        for x, y in betolto:
            jo += (modell(x.to(eszkoz)).argmax(1).cpu() == y).sum().item()
            db += len(y)
    return jo / db


def main(mod):
    torch.manual_seed(0)
    tanito = datasets.ImageFolder(ADAT / "train", tanito_at)
    tanito_dl = DataLoader(tanito, batch_size=32, shuffle=True, num_workers=4, persistent_workers=True)
    valid_dl = DataLoader(datasets.ImageFolder(ADAT / "validation", ertekelo_at), batch_size=64, num_workers=2)
    teszt_dl = DataLoader(datasets.ImageFolder(ADAT / "test", ertekelo_at), batch_size=64, num_workers=2)

    # 1. Az előtanított modell letöltése; a num_classes=3 az 1000 osztályos ImageNet-fejet egy új, 3 kimenetűre cseréli
    modell = timm.create_model("resnet18.a1_in1k", pretrained=True, num_classes=len(tanito.classes))
    if mod == "fej":
        # 2a. Minden réteg befagyasztva, csak az új fej (fc) tanul: a modell „jellemzőkinyerőként” működik
        for nev, p in modell.named_parameters():
            p.requires_grad = nev.startswith("fc.")
        lr = 1e-3
    else:
        # 2b. Teljes finomhangolás: minden réteg tanul, de tízszer kisebb rátával, hogy az előtanult tudás ne vesszen el
        lr = 3e-4
    modell = modell.to(eszkoz)
    tanulo = [p for p in modell.parameters() if p.requires_grad]
    print(f"{mod}: {sum(p.numel() for p in modell.parameters()):,} paraméter, ebből tanul {sum(p.numel() for p in tanulo):,}")

    optimalizalo = torch.optim.AdamW(tanulo, lr=lr, weight_decay=1e-4)
    utemezo = torch.optim.lr_scheduler.CosineAnnealingLR(optimalizalo, T_max=KORSZAKOK * len(tanito_dl))
    veszteseg_fv = nn.CrossEntropyLoss()
    legjobb, t0 = 0.0, time.time()
    for korszak in range(1, KORSZAKOK + 1):
        modell.train()
        for x, y in tanito_dl:
            x, y = x.to(eszkoz), y.to(eszkoz)
            veszteseg = veszteseg_fv(modell(x), y)
            optimalizalo.zero_grad()
            veszteseg.backward()
            optimalizalo.step()
            utemezo.step()
        v = pontossag(modell, valid_dl)
        if v > legjobb:
            legjobb = v
            torch.save({"allapot": modell.state_dict(), "osztalyok": tanito.classes,
                        "architektura": "resnet18.a1_in1k"}, f"bab_{mod}.pt")
        print(f"korszak {korszak}: validációs pontosság {v:.3f}, eltelt {time.time() - t0:.0f} s")

    modell.load_state_dict(torch.load(f"bab_{mod}.pt")["allapot"])
    print(f"{mod}: teszt pontosság (a legjobb validációs állapottal): {pontossag(modell, teszt_dl):.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "teljes")
