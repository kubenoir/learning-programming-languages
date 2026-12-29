"""A mini GPT és a közös segédfüggvények. Az 05–08. lépés innen importál.
A modell GPT-2-szerű dekóder: pre-norm blokkok, kauzális többfejű figyelem (a 04. lépés figyelme, fejekre bontva),
GELU-s MLP, közös be- és kimeneti mátrix."""
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from tokenizers import Tokenizer
from torch import nn

ADAT = Path(__file__).resolve().parents[2] / "adat" / "nyelv"
MODELL_FAJL = ADAT / "elotanitott.pt"
eszkoz = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
tok = Tokenizer.from_file(str(ADAT / "tokenizalo.json"))
EOT = tok.token_to_id("<|endoftext|>")


def tokenizal(fajl: Path) -> np.ndarray:
    """A szövegfájl tokenjei egyetlen uint16 tömbben (a 8192-es szótár elfér 16 biten), dokumentumhatárokkal."""
    dokumentumok = fajl.read_text().split("\n<|endoftext|>\n")
    ids = []
    for e in tok.encode_batch(dokumentumok):
        ids.extend(e.ids + [EOT])
    return np.array(ids, dtype=np.uint16)


class Blokk(nn.Module):
    def __init__(s, c):
        super().__init__()
        s.ln1, s.ln2 = nn.LayerNorm(c["dim"]), nn.LayerNorm(c["dim"])
        s.qkv, s.proj = nn.Linear(c["dim"], 3 * c["dim"]), nn.Linear(c["dim"], c["dim"])
        s.mlp = nn.Sequential(nn.Linear(c["dim"], 4 * c["dim"]), nn.GELU(), nn.Linear(4 * c["dim"], c["dim"]))
        s.fej = c["fej"]

    def forward(s, x):
        B, T, C = x.shape
        q, k, v = s.qkv(s.ln1(x)).split(C, dim=2)
        q, k, v = (t.view(B, T, s.fej, C // s.fej).transpose(1, 2) for t in (q, k, v))   # fejekre bontás
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)    # ugyanaz, mint a 04. lépés figyelem()-je
        x = x + s.proj(a.transpose(1, 2).reshape(B, T, C))              # maradékkapcsolat (residual)
        return x + s.mlp(s.ln2(x))


class GPT(nn.Module):
    def __init__(s, c):
        super().__init__()
        s.c = c
        s.tok, s.poz = nn.Embedding(c["szotar"], c["dim"]), nn.Embedding(c["blokk"], c["dim"])
        s.blokkok = nn.ModuleList(Blokk(c) for _ in range(c["reteg"]))
        s.ln, s.ki = nn.LayerNorm(c["dim"]), nn.Linear(c["dim"], c["szotar"], bias=False)
        s.ki.weight = s.tok.weight                                       # közös be- és kimeneti mátrix
        s.apply(lambda m: nn.init.normal_(m.weight, std=0.02) if isinstance(m, (nn.Linear, nn.Embedding)) else None)

    def forward(s, x):
        h = s.tok(x) + s.poz(torch.arange(x.shape[1], device=x.device))
        for b in s.blokkok:
            h = b(h)
        return s.ki(s.ln(h))


def betolt(fajl: Path = MODELL_FAJL) -> GPT:
    mentes = torch.load(fajl)
    modell = GPT(mentes["cfg"]).to(eszkoz)
    modell.load_state_dict(mentes["modell"])
    return modell.eval()
