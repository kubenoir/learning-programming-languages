"""Előfeldolgozás PyTorch nélkül, a kiszolgáláshoz. Ugyanazt kell adnia, mint az adat.transzformaciok() kiértékelő ága;
ezt a tests/test_elofeldolgozas.py ellenőrzi."""

import numpy as np
from PIL import Image

from babfelismero import ATLAG, SZORAS


def elofeldolgoz(kep: Image.Image, meret: int = 224, atmeretezes: int = 256) -> np.ndarray:
    """Rövidebb oldal átméretezése, középső kivágás, normalizálás; kimenet: 1×3×meret×meret float32."""
    kep = kep.convert("RGB")
    sz, m = kep.size
    arany = atmeretezes / min(sz, m)
    kep = kep.resize((round(sz * arany), round(m * arany)), Image.BILINEAR)
    sz, m = kep.size
    bal, felso = round((sz - meret) / 2), round((m - meret) / 2)
    kep = kep.crop((bal, felso, bal + meret, felso + meret))
    x = np.asarray(kep, dtype=np.float32) / 255
    x = (x - np.array(ATLAG, dtype=np.float32)) / np.array(SZORAS, dtype=np.float32)
    return x.transpose(2, 0, 1)[None]


def softmax(logit: np.ndarray) -> np.ndarray:
    e = np.exp(logit - logit.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)
