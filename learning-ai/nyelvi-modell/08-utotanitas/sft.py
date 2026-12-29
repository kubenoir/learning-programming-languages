"""08. lépés: utótanítás (SFT). Az előtanított modell csak folytatja a szöveget; itt megtanulja a csevegőformátumot:
<|user|>kérés<|assistant|>válasz<|end|>. A feladat: „Írj egy rövid mondatot erről: X”, és a válaszban szerepeljen X.
Két tanítóadatot vetünk össze: 72 kézzel írt téma, illetve 1500 téma a tanítószöveg gyakori szavaiból.
Előfeltétel: a 05. lépés modellje. Futtatás: python sft.py"""
import collections
import random
import re
import sys
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "05-elotanitas"))
from gpt import ADAT, betolt, eszkoz, tok  # noqa: E402

USER, ASSIST, END = (tok.token_to_id(t) for t in ("<|user|>", "<|assistant|>", "<|end|>"))
LEPESEK = 150

kezi_temak = ("alma körte szilva kutya macska ló tehén vonat autó busz villamos kerékpár ház kert erdő folyó tó hegy "
              "város falu iskola egyetem kórház könyvtár múzeum színház mozi zene könyv újság rádió televízió telefon "
              "számítógép internet program adatbázis hálózat szerver felhő tavasz nyár ősz tél eső hó szél napsütés "
              "kenyér sajt tej kávé tea leves pörkölt gulyás palacsinta foci kosárlabda úszás futás tenisz sakk "
              "festmény szobor vers regény mese történelem földrajz matematika fizika kémia biológia orvos tanár "
              "mérnök szakács pék asztalos kertész pilóta Budapest Debrecen Szeged Pécs Győr Balaton Duna Tisza "
              "Mátra Bükk").split()
random.seed(0)
random.shuffle(kezi_temak)
teszt, kezi_tanito = kezi_temak[:20], kezi_temak[20:]

# A másik tanítóadat témái: a tanítószöveg 1500 leggyakoribb, legalább 5 betűs kisbetűs szava (a teszttémák nélkül)
szamlalo = collections.Counter(re.findall(r"\b[a-záéíóöőúüű]{5,}\b", (ADAT / "train.txt").read_text()[:20_000_000]))
gyakori_temak = [s for s, _ in szamlalo.most_common(1700) if s not in teszt][:1500]

SABLONOK = ["Ez a rövid mondat a következő témáról szól: {t}.", "A kért téma: {t}. Ennyi a válaszom.",
            "Röviden írok erről: {t}."]


def prompt(t):
    return [USER] + tok.encode(f"Írj egy rövid mondatot erről: {t}").ids + [ASSIST]


def pelda(t, i):
    p, valasz = prompt(t), tok.encode(SABLONOK[i % 3].format(t=t)).ids + [END]
    return p + valasz, [-100] * len(p) + valasz        # a veszteség csak a válasz tokenjein számít (-100: kihagyva)


@torch.no_grad()
def proba(modell, temak):
    """Formátum: a válasz a záró tokennel ér véget. Téma: és a kért szó benne van."""
    modell.eval()
    formatum = tema = 0
    valaszok = {}
    for t in temak:
        x = torch.tensor([prompt(t)], device=eszkoz)
        kov = None
        for _ in range(30):
            kov = modell(x)[0, -1].argmax().item()
            if kov == END:
                break
            x = torch.cat([x, torch.tensor([[kov]], device=eszkoz)], 1)
        valaszok[t] = tok.decode(x[0, len(prompt(t)):].tolist())
        formatum += kov == END
        tema += kov == END and t in valaszok[t]
    modell.train()
    return formatum, tema, valaszok


def sft(temak):
    modell = betolt().train()
    adat = [pelda(t, i) for i, t in enumerate(temak * 3)]
    opt = torch.optim.AdamW(modell.parameters(), lr=3e-4, weight_decay=0.0)
    torch.manual_seed(0)
    random.seed(0)
    for lepes in range(LEPESEK):
        koteg = random.sample(adat, 16)
        hossz = max(len(x) for x, _ in koteg)
        x = torch.tensor([a + [END] * (hossz - len(a)) for a, _ in koteg], device=eszkoz)
        y = torch.tensor([b + [-100] * (hossz - len(b)) for _, b in koteg], device=eszkoz)
        veszteseg = F.cross_entropy(modell(x[:, :-1]).flatten(0, 1), y[:, 1:].flatten(), ignore_index=-100)
        opt.zero_grad()
        veszteseg.backward()
        opt.step()
    return modell, veszteseg.item(), len(adat)


f, t, v = proba(betolt(), teszt)
print(f"SFT előtt:  formátum {f}/20, téma {t}/20;  „{teszt[0]}” → {v[teszt[0]][:70]!r}")
for nev, temak in (("72 kézzel írt téma", kezi_tanito), ("1500 gyakori szó", gyakori_temak)):
    modell, veszteseg, db = sft(temak)
    f, t, v = proba(modell, teszt)
    print(f"\n{nev}: {db} tanítópélda, {LEPESEK} lépés, végső veszteség {veszteseg:.3f}")
    print(f"  teszttémák (a tanításban nem szerepeltek): formátum {f}/20, téma {t}/20")
    for tema in teszt[:4]:
        print(f"    {tema!r:<14} → {v[tema]!r}")
    torch.save({"cfg": modell.c, "modell": modell.state_dict()}, ADAT / f"sft_{len(temak)}.pt")
