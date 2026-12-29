"""06. lépés: szöveggenerálás. A modell minden lépésben egy valószínűség-eloszlást ad a következő tokenre;
a mintavételezési stratégia dönti el, melyik tokent választjuk belőle. Mohó választás, hőmérséklet, top-k, top-p.
Előfeltétel: a 05. lépés modellje. Futtatás: python generalas.py"""
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "05-elotanitas"))
from gpt import betolt, eszkoz, tok  # noqa: E402

modell = betolt()
BLOKK = modell.c["blokk"]


@torch.no_grad()
def general(kezdet: str, n=60, homerseklet=1.0, top_k=None, top_p=None, mag=0):
    torch.manual_seed(mag)
    x = torch.tensor([tok.encode(kezdet).ids], device=eszkoz)
    for _ in range(n):
        logit = modell(x[:, -BLOKK:])[0, -1].float()
        if homerseklet == 0:                                    # mohó: mindig a legvalószínűbb token
            kov = logit.argmax()
        else:
            logit = logit / homerseklet                         # <1: élesebb eloszlás, >1: laposabb
            if top_k:                                           # csak a k legvalószínűbb tokenből húzunk
                logit[logit < torch.topk(logit, top_k).values[-1]] = -float("inf")
            if top_p:                                           # a legkisebb halmaz, amely együtt p valószínűségű
                rendezett, idx = logit.sort(descending=True)
                kumulalt = rendezett.softmax(-1).cumsum(-1)
                kidob = kumulalt - rendezett.softmax(-1) > top_p
                logit[idx[kidob]] = -float("inf")
            kov = torch.multinomial(logit.softmax(-1), 1)[0]
        x = torch.cat([x, kov.view(1, 1)], 1)
    return x[0].tolist()


def ismetles(ids):
    """A token-hármasok hány százaléka ismétlődés: a degenerált, önismétlő szöveg jele."""
    harmasok = [tuple(ids[i:i + 3]) for i in range(len(ids) - 2)]
    return 1 - len(set(harmasok)) / len(harmasok)


@torch.no_grad()
def atlagos_logp(ids, kezdet_hossz):
    """A generált tokenek átlagos log-valószínűsége a modell szerint (hőmérséklet nélkül): mennyire „szokványos”."""
    x = torch.tensor([ids], device=eszkoz)
    logp = modell(x[:, :-1])[0].float().log_softmax(-1)
    return logp[torch.arange(kezdet_hossz - 1, len(ids) - 1), x[0, kezdet_hossz:]].mean().item()


STRATEGIAK = [("mohó", dict(homerseklet=0)),
              ("hőmérséklet 0,7", dict(homerseklet=0.7)),
              ("hőmérséklet 1,0", dict(homerseklet=1.0)),
              ("hőmérséklet 1,5", dict(homerseklet=1.5)),
              ("top-k 50, hőm. 0,8", dict(homerseklet=0.8, top_k=50)),
              ("top-p 0,9, hőm. 0,8", dict(homerseklet=0.8, top_p=0.9))]
KEZDETEK = ["Budapest", "A mesterséges intelligencia", "Tegnap délután", "A kormány", "Az idei nyár"]

print("Egy példa stratégiánként (kezdet: „Budapest”):")
for nev, beall in STRATEGIAK:
    print(f"  {nev:<21} {tok.decode(general('Budapest', n=30, **beall))!r}")

print(f"\nÁtlag {len(KEZDETEK)} kezdeten × 4 magon, 60 generált tokenen:")
print(f"  {'stratégia':<21} {'ismétlődő hármasok':>18} {'átlagos log p':>14}")
for nev, beall in STRATEGIAK:
    ism, lp = [], []
    for kezdet in KEZDETEK:
        for mag in range(4 if beall["homerseklet"] else 1):     # a mohó választás determinisztikus
            ids = general(kezdet, mag=mag, **beall)
            k = len(tok.encode(kezdet).ids)
            ism.append(ismetles(ids[k:]))
            lp.append(atlagos_logp(ids, k))
    print(f"  {nev:<21} {sum(ism) / len(ism):>17.0%} {sum(lp) / len(lp):>14.2f}")
