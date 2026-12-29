"""A szolgáltatás tesztjei (pytest). A FastAPI TestClient a szervert el sem indítja, közvetlenül hívja az alkalmazást."""
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from torchvision import transforms

import app as szolgaltatas

kliens = TestClient(szolgaltatas.app)
ADAT = Path(__file__).resolve().parent.parent / "adat" / "babok" / "test"


def test_health():
    valasz = kliens.get("/health")
    assert valasz.status_code == 200
    assert valasz.json()["allapot"] == "ok"


def test_elofeldolgozas_egyezik_a_tanitasival():
    """A legfontosabb teszt: a kiszolgáló NumPy-előfeldolgozása ugyanazt adja, mint a tanításkori torchvision-lánc."""
    kep = Image.open(next(ADAT.glob("healthy/*.jpg")))
    torchvision_lanc = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
                                           transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))])
    vart = torchvision_lanc(kep.convert("RGB")).numpy()[None]
    assert np.abs(szolgaltatas.elofeldolgoz(kep) - vart).max() < 0.05


@pytest.mark.parametrize("osztaly", ["angular_leaf_spot", "bean_rust", "healthy"])
def test_predict_valodi_kepre(osztaly):
    fajl = sorted((ADAT / osztaly).glob("*.jpg"))[0]
    valasz = kliens.post("/predict", files={"fajl": (fajl.name, fajl.read_bytes(), "image/jpeg")})
    assert valasz.status_code == 200
    adat = valasz.json()
    assert adat["osztaly"] in adat["valoszinusegek"]
    assert abs(sum(adat["valoszinusegek"].values()) - 1) < 1e-3


def test_nem_kep_elutasitva():
    valasz = kliens.post("/predict", files={"fajl": ("szoveg.txt", b"ez nem kep", "text/plain")})
    assert valasz.status_code == 415


def test_tul_nagy_fajl_elutasitva():
    valasz = kliens.post("/predict", files={"fajl": ("nagy.jpg", b"0" * (11 * 1024 * 1024), "image/jpeg")})
    assert valasz.status_code == 413
