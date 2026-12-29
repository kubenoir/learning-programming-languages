"""10. lépés: a modell kiszolgálása HTTP-szolgáltatásként (FastAPI + ONNX Runtime).
A szolgáltatás nem használ PyTorch-ot: az előfeldolgozást NumPy-jal és Pillow-val végzi, a modellt az onnxruntime futtatja.
Indítás: uvicorn app:app --port 8000   (előfeltétel: a 09. lépés bab.onnx és bab.json fájlja)"""
import io
import json
import os
from pathlib import Path

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

MODELL_MAPPA = Path(os.environ.get("MODELL_MAPPA", Path(__file__).resolve().parent.parent / "09-exportalas-onnx"))
MODELL_FAJL = os.environ.get("MODELL_FAJL", "bab.onnx")
MAX_MERET = 10 * 1024 * 1024        # 10 MB: a túl nagy feltöltést elutasítjuk

beallitas = json.loads((MODELL_MAPPA / "bab.json").read_text())
munkamenet = ort.InferenceSession(str(MODELL_MAPPA / MODELL_FAJL), providers=["CPUExecutionProvider"])
app = FastAPI(title="Babnövény-levél betegségfelismerő", version="1.0.0")


def elofeldolgoz(kep: Image.Image) -> np.ndarray:
    """Ugyanaz, mint a tanításkori ertekelo_at: rövidebb oldal 256-ra, középső 224×224, normalizálás."""
    kep = kep.convert("RGB")
    sz, m = kep.size
    arany = beallitas["atmeretezes"] / min(sz, m)
    kep = kep.resize((round(sz * arany), round(m * arany)), Image.BILINEAR)
    sz, m = kep.size
    meret = beallitas["meret"]
    bal, felso = round((sz - meret) / 2), round((m - meret) / 2)
    kep = kep.crop((bal, felso, bal + meret, felso + meret))
    x = np.asarray(kep, dtype=np.float32) / 255
    x = (x - np.array(beallitas["atlag"], dtype=np.float32)) / np.array(beallitas["szoras"], dtype=np.float32)
    return x.transpose(2, 0, 1)[None]          # HWC → NCHW, egy elemű köteg


@app.get("/health")
def health():
    """Élőség-ellenőrzés: a konténer-futtató és a terheléselosztó ezt kérdezi."""
    return {"allapot": "ok", "modell": MODELL_FAJL}


@app.post("/predict")
async def predict(fajl: UploadFile):
    adat = await fajl.read()
    if len(adat) > MAX_MERET:
        raise HTTPException(413, "A kép legfeljebb 10 MB lehet.")
    try:
        kep = Image.open(io.BytesIO(adat))
    except UnidentifiedImageError:
        raise HTTPException(415, "A feltöltött fájl nem kép.")
    logit = munkamenet.run(None, {"kep": elofeldolgoz(kep)})[0][0]
    p = np.exp(logit - logit.max())
    p /= p.sum()
    osztalyok = beallitas["osztalyok"]
    return {"osztaly": osztalyok[int(p.argmax())],
            "valoszinusegek": {o: round(float(v), 4) for o, v in zip(osztalyok, p)}}
