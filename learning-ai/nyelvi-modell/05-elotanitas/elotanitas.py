"""05. lépés: a mini GPT előtanítása a nulláról: a következő token jóslása a magyar szövegen.
Előfeltétel: a 01. és a 03. lépés kimenete. Futtatás: python elotanitas.py 4000   (Apple M-processzoron kb. 8 perc)"""
import math
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

from gpt import ADAT, GPT, MODELL_FAJL, eszkoz, tok, tokenizal

torch.manual_seed(1337)
np.random.seed(1337)
LEPESEK = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
CFG = dict(reteg=6, fej=6, dim=384, blokk=256, szotar=tok.get_vocab_size())
KOTEG, LR = 32, 1e-3
BEMELEGITES = min(100, LEPESEK // 10)

tanito, valid = tokenizal(ADAT / "train.txt"), tokenizal(ADAT / "val.txt")
print(f"eszköz: {eszkoz}; tanító: {len(tanito) / 1e6:.1f} M token, validációs: {len(valid) / 1e6:.2f} M token")


def koteg(adat):
    """Véletlen helyről kivágott 256 tokenes részek; a cél ugyanaz a rész egy tokennel eltolva."""
    i = np.random.randint(0, len(adat) - CFG["blokk"] - 1, KOTEG)
    x = torch.from_numpy(np.stack([adat[j:j + CFG["blokk"]] for j in i]).astype(np.int64))
    y = torch.from_numpy(np.stack([adat[j + 1:j + 1 + CFG["blokk"]] for j in i]).astype(np.int64))
    return x.to(eszkoz), y.to(eszkoz)


def lr_ertek(lepes):
    """Lineáris bemelegítés, utána koszinuszos csökkentés nulláig."""
    if lepes < BEMELEGITES:
        return LR * lepes / BEMELEGITES
    return LR * 0.5 * (1 + math.cos(math.pi * (lepes - BEMELEGITES) / (LEPESEK - BEMELEGITES)))


@torch.no_grad()
def kiertekel(modell, adat, n=20):
    modell.eval()
    v = sum(F.cross_entropy(modell(x).flatten(0, 1), y.flatten()).item() for x, y in (koteg(adat) for _ in range(n)))
    modell.train()
    return v / n


modell = GPT(CFG).to(eszkoz)
N = sum(p.numel() for p in modell.parameters())
print(f"paraméterek: {N / 1e6:.1f} M; tanítás: {LEPESEK} lépés × {KOTEG * CFG['blokk']} token")
print(f"a véletlen tippelés vesztesége: ln {CFG['szotar']} = {math.log(CFG['szotar']):.3f}")
opt = torch.optim.AdamW(modell.parameters(), lr=LR, betas=(0.9, 0.95), weight_decay=0.1)
t0 = time.time()
for lepes in range(LEPESEK):
    if lepes % 500 == 0:
        print(f"lépés {lepes:5d}  tanító {kiertekel(modell, tanito):.3f}  validációs {kiertekel(modell, valid):.3f}  "
              f"idő {time.time() - t0:4.0f} s", flush=True)
    if lepes == LEPESEK // 4:          # egy korai mentési pont a 06–07. lépés összevetéséhez
        torch.save({"cfg": CFG, "modell": modell.state_dict()}, ADAT / "elotanitott_negyed.pt")
    for g in opt.param_groups:
        g["lr"] = lr_ertek(lepes)
    x, y = koteg(tanito)
    with torch.autocast(device_type=eszkoz, dtype=torch.bfloat16):      # vegyes pontosság: gyorsabb, kevesebb memória
        veszteseg = F.cross_entropy(modell(x).flatten(0, 1), y.flatten())
    opt.zero_grad(set_to_none=True)
    veszteseg.backward()
    torch.nn.utils.clip_grad_norm_(modell.parameters(), 1.0)             # gradiensvágás: a kiugró lépések ellen
    opt.step()
ido = time.time() - t0
print(f"lépés {LEPESEK:5d}  tanító {kiertekel(modell, tanito):.3f}  validációs {kiertekel(modell, valid):.3f}  "
      f"idő {ido:4.0f} s")
tokenek = LEPESEK * KOTEG * CFG["blokk"]
print(f"{tokenek / 1e6:.1f} M token {ido:.0f} s alatt: {tokenek / ido:,.0f} token/s, "
      f"kb. {6 * N * tokenek / ido / 1e12:.2f} TFLOPS (6·N·D közelítés)")
torch.save({"cfg": CFG, "modell": modell.state_dict()}, MODELL_FAJL)
print(f"mentve: {MODELL_FAJL.name}")
