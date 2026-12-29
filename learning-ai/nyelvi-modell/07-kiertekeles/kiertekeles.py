"""07. lépés: mennyire jó a modell? Bit/bájt a validációs szövegen. A mérőszám független a tokenizálótól,
ezért a karakteres bigram (02. lépés), a negyedúton mentett és a kész GPT (05. lépés), sőt bármely Hugging Face-modell
összevethető vele. Futtatás: python kiertekeles.py
(opcionálisan HF-modellnevekkel, például: python kiertekeles.py HuggingFaceTB/SmolLM2-135M)"""
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "05-elotanitas"))
from gpt import ADAT, MODELL_FAJL, betolt, eszkoz, tok  # noqa: E402

szoveg = (ADAT / "val.txt").read_text().replace("\n<|endoftext|>\n", "\n\n")[:200_000]
bajtok = len(szoveg.encode())
print(f"Validációs szöveg: {len(szoveg)} karakter, {bajtok} bájt\n")
print(f"{'modell':<34} {'paraméter':>10} {'token':>8} {'bit/token':>10} {'bit/bájt':>9}")


def sor(nev, param, tokenek, osszes_bit):
    print(f"{nev:<34} {param:>10} {tokenek:>8} {osszes_bit / tokenek:>10.3f} {osszes_bit / bajtok:>9.3f}")


# 1. Karakteres bigram (02. lépés): a karakterenkénti bitek összege, a szöveg bájtjaira vetítve
P = np.load(ADAT / "bigram.npy")
karakterek = (ADAT / "bigram_karakterek.txt").read_text()
index = {c: i for i, c in enumerate(karakterek)}
x = np.array([index.get(c, len(karakterek)) for c in szoveg])
sor("karakteres bigram (02. lépés)", f"{P.size / 1e3:.0f} K", len(x) - 1, -np.log2(P[x[:-1], x[1:]]).sum())


# 2. A saját GPT: 256 tokenes ablakokban, átfedés nélkül
@torch.no_grad()
def bitek(ids, logit_fv, ablak):
    nll, db = 0.0, 0
    for i in range(0, len(ids) - 1, ablak):
        x = torch.tensor([ids[i:i + ablak + 1]], device=eszkoz)
        nll += F.cross_entropy(logit_fv(x[:, :-1])[0].float(), x[0, 1:], reduction="sum").item()
        db += x.shape[1] - 1
    return db, nll / math.log(2)


ids = tok.encode(szoveg).ids
for nev, fajl in (("saját GPT, 1000. lépés", ADAT / "elotanitott_negyed.pt"), ("saját GPT, 4000. lépés", MODELL_FAJL)):
    modell = betolt(fajl)
    sor(nev, f"{sum(p.numel() for p in modell.parameters()) / 1e6:.1f} M", *bitek(ids, modell, 256))

# 3. Opcionálisan nyílt modellek a Hugging Face-ről (a parancssorban megadva; letöltést igényel)
if len(sys.argv) > 1:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    for nev in sys.argv[1:]:
        t = AutoTokenizer.from_pretrained(nev)
        m = AutoModelForCausalLM.from_pretrained(nev, dtype=torch.bfloat16).to(eszkoz).eval()
        sor(nev, f"{sum(p.numel() for p in m.parameters()) / 1e6:.1f} M",
            *bitek(t(szoveg)["input_ids"], lambda x: m(x).logits, 1024))
