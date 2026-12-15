"""04. lépés: a figyelem (self-attention) kézzel, és egy feladat, amelyet a bigram nem tud megoldani, a figyelem igen.
(1) A kézzel írt kauzális figyelem ugyanazt adja-e, mint a PyTorch beépített függvénye?
(2) Másolási feladat: 8 véletlen jel, elválasztó, majd ugyanaz a 8 jel újra. A második felét csak az tudja megjósolni,
    aki visszanéz a sorozat elejére. Futtatás: python figyelem.py   (CPU-n néhány másodperc)"""
import math

import torch
import torch.nn.functional as F
from torch import nn

torch.manual_seed(0)


def figyelem(q, k, v):
    """Kauzális skálázott pontszorzatos figyelem: minden pozíció csak önmagára és a korábbiakra nézhet."""
    T = q.shape[-2]
    pontszam = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])          # mennyire illik a kérdés a kulcshoz
    maszk = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)    # a jövő tiltva
    pontszam = pontszam.masked_fill(maszk, float("-inf"))
    sulyok = pontszam.softmax(-1)                                         # soronként 1-re összegződik
    return sulyok @ v, sulyok


# --- 1. Ellenőrzés a beépített függvénnyel ---
q, k, v = torch.randn(3, 2, 5, 16).unbind(0)
sajat, sulyok = figyelem(q, k, v)
beepitett = F.scaled_dot_product_attention(q, k, v, is_causal=True)
print(f"Kézi és beépített figyelem legnagyobb eltérése: {(sajat - beepitett).abs().max():.1e}")
print("A figyelemsúlyok egy 5 hosszú sorozaton (sor: ki néz, oszlop: kire):")
for sor in sulyok[0]:
    print("  " + " ".join(f"{w:.2f}" for w in sor))

# --- 2. Másolási feladat ---
L, SZOTAR, ELVALASZTO = 8, 16, 16          # 16 jel + 1 elválasztó


def koteg(n=128):
    eleje = torch.randint(0, SZOTAR, (n, L))
    return torch.cat([eleje, torch.full((n, 1), ELVALASZTO), eleje], 1)   # hossz: 2L+1 = 17


class Bigram(nn.Module):
    """Csak az aktuális jelet látja: a 02. lépés bigramja, tanítható súlyokkal."""
    def __init__(s, d=64):
        super().__init__()
        s.be, s.ki = nn.Embedding(SZOTAR + 1, d), nn.Linear(d, SZOTAR + 1)

    def forward(s, x):
        return s.ki(s.be(x)), None


class EgyFigyelemReteg(nn.Module):
    """Jelbeágyazás + pozícióbeágyazás, egy figyelemréteg (egy fej), kimeneti réteg."""
    def __init__(s, d=64):
        super().__init__()
        s.be, s.poz = nn.Embedding(SZOTAR + 1, d), nn.Embedding(2 * L + 1, d)
        s.q, s.k, s.v = nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d)
        s.ki = nn.Linear(2 * d, SZOTAR + 1)

    def forward(s, x):
        h = s.be(x) + s.poz(torch.arange(x.shape[1]))
        a, sulyok = figyelem(s.q(h), s.k(h), s.v(h))
        return s.ki(torch.cat([h, a], -1)), sulyok     # a saját jel és amit a figyelem hozott


def tanit_es_mer(modell, lepesek=1500):
    opt = torch.optim.AdamW(modell.parameters(), lr=3e-3)
    for _ in range(lepesek):
        x = koteg()
        logit, _ = modell(x[:, :-1])
        # Csak a második felét értékeljük: az első fele véletlen, azt senki sem tudja megjósolni
        veszteseg = F.cross_entropy(logit[:, L:].flatten(0, 1), x[:, L + 1:].flatten())
        opt.zero_grad()
        veszteseg.backward()
        opt.step()
    with torch.no_grad():
        x = koteg(1000)
        logit, sulyok = modell(x[:, :-1])
        pontossag = (logit[:, L:].argmax(-1) == x[:, L + 1:]).float().mean().item()
    return veszteseg.item(), pontossag, x, sulyok


print(f"\nMásolási feladat: {L} jel, elválasztó, ugyanaz a {L} jel. A véletlen tippelés pontossága {1 / SZOTAR:.1%}.")
for nev, modell in (("bigram (csak az aktuális jel)", Bigram()), ("egy figyelemréteg", EgyFigyelemReteg())):
    torch.manual_seed(0)
    veszteseg, pontossag, x, sulyok = tanit_es_mer(modell)
    print(f"  {nev:<30} veszteség {veszteseg:.3f}, a második fél pontossága {pontossag:.1%}")

# Hova néz a figyelem? A második fél minden pozíciójánál a legnagyobb súlyú korábbi pozíció
print("\nA tanított figyelemréteg: melyik pozícióra néz a legjobban (első példa a tesztkötegből)")
print("  sorozat: " + " ".join(f"{t:>2}" for t in x[0, :-1].tolist()))
for p in range(L, 2 * L):
    cel = sulyok[0, p].argmax().item()
    print(f"  a {p:>2}. pozíció (jel: {x[0, p].item():>2}) a {cel}. pozícióra néz, súly {sulyok[0, p, cel]:.2f}; "
          f"ott a {x[0, cel].item():>2} áll, a következő jel: {x[0, p + 1].item():>2}")
