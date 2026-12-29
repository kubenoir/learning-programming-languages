import numpy as np
import pytest

from babfelismero.elofeldolgozas import elofeldolgoz, softmax


def test_kimenet_alakja_es_tipusa(minta_kep):
    x = elofeldolgoz(minta_kep)
    assert x.shape == (1, 3, 224, 224)
    assert x.dtype == np.float32


def test_egyezik_a_tanitasi_transzformacioval(minta_kep):
    """A kiszolgálás és a tanítás előfeldolgozása nem térhet el (training–serving skew)."""
    pytest.importorskip("torchvision")
    from babfelismero.adat import transzformaciok

    _, ertekelo = transzformaciok(224, 256)
    vart = ertekelo(minta_kep).numpy()[None]
    assert np.abs(elofeldolgoz(minta_kep) - vart).max() < 0.05


def test_softmax_osszege_egy():
    p = softmax(np.array([[2.0, 1.0, -1.0], [1000.0, 0.0, 0.0]]))
    assert np.allclose(p.sum(axis=1), 1)
    assert np.isfinite(p).all()
