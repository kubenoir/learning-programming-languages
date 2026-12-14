"""HTTP-szolgáltatás (FastAPI + ONNX Runtime). Indítás: uvicorn babfelismero.api:app
A modell mappája a MODELL_MAPPA környezeti változóból jön (benne modell.onnx és modell.json)."""

import io
import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from babfelismero import __version__
from babfelismero.elofeldolgozas import elofeldolgoz, softmax

MAX_MERET = 10 * 1024 * 1024
app = FastAPI(title="Babnövény-levél betegségfelismerő", version=__version__)


@lru_cache(maxsize=1)
def modell():
    """Lusta betöltés: az első kéréskor (vagy a /health hívásakor) töltődik be, utána a memóriában marad."""
    mappa = Path(os.environ.get("MODELL_MAPPA", "kimenet"))
    meta = json.loads((mappa / "modell.json").read_text(encoding="utf-8"))
    munkamenet = ort.InferenceSession(str(mappa / "modell.onnx"), providers=["CPUExecutionProvider"])
    return munkamenet, meta


@app.get("/health")
def health():
    _, meta = modell()
    return {
        "allapot": "ok",
        "architektura": meta["architektura"],
        "adat_verzio": meta.get("adat_verzio"),
        "kod_verzio": meta.get("kod_verzio"),
    }


@app.post("/predict")
async def predict(fajl: UploadFile):
    adat = await fajl.read()
    if len(adat) > MAX_MERET:
        raise HTTPException(413, "A kép legfeljebb 10 MB lehet.")
    try:
        kep = Image.open(io.BytesIO(adat))
        kep.load()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(415, "A feltöltött fájl nem kép.") from None
    munkamenet, meta = modell()
    p = softmax(munkamenet.run(None, {"kep": elofeldolgoz(kep, meta["meret"], meta["atmeretezes"])})[0][0])
    return {
        "osztaly": meta["osztalyok"][int(np.argmax(p))],
        "valoszinusegek": {o: round(float(v), 4) for o, v in zip(meta["osztalyok"], p, strict=True)},
    }
