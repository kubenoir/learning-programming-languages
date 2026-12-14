from fastapi.testclient import TestClient

from babfelismero.api import app

kliens = TestClient(app)


def test_health(mini_modell_mappa):
    valasz = kliens.get("/health")
    assert valasz.status_code == 200
    assert valasz.json()["allapot"] == "ok"


def test_predict(mini_modell_mappa, minta_jpeg):
    valasz = kliens.post("/predict", files={"fajl": ("level.jpg", minta_jpeg, "image/jpeg")})
    assert valasz.status_code == 200
    adat = valasz.json()
    assert set(adat["valoszinusegek"]) == {"angular_leaf_spot", "bean_rust", "healthy"}
    assert abs(sum(adat["valoszinusegek"].values()) - 1) < 1e-3
    assert adat["osztaly"] == max(adat["valoszinusegek"], key=adat["valoszinusegek"].get)


def test_nem_kep(mini_modell_mappa):
    valasz = kliens.post("/predict", files={"fajl": ("a.txt", b"nem kep", "text/plain")})
    assert valasz.status_code == 415


def test_csonka_kep(mini_modell_mappa, minta_jpeg):
    valasz = kliens.post("/predict", files={"fajl": ("csonka.jpg", minta_jpeg[:200], "image/jpeg")})
    assert valasz.status_code == 415


def test_tul_nagy(mini_modell_mappa):
    valasz = kliens.post("/predict", files={"fajl": ("nagy.jpg", b"0" * (11 * 1024 * 1024), "image/jpeg")})
    assert valasz.status_code == 413
