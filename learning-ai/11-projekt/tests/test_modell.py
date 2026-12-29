import pytest

torch = pytest.importorskip("torch")

from babfelismero import modell  # noqa: E402


@pytest.mark.parametrize("architektura", ["babcnn", "resnet18.a1_in1k"])
def test_kimenet_alakja(architektura):
    m = modell.letrehoz(architektura, osztalyszam=3, elotanitott=False).eval()
    with torch.no_grad():
        assert m(torch.randn(2, 3, 224, 224)).shape == (2, 3)


def test_mentes_es_betoltes(tmp_path):
    m = modell.letrehoz("babcnn", 3).eval()
    modell.ment(m, tmp_path / "m.pt", "babcnn", ["a", "b", "c"], {"adat_verzio": "x"})
    uj, mentes = modell.betolt(tmp_path / "m.pt")
    x = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        assert torch.equal(m(x), uj(x))
    assert mentes["osztalyok"] == ["a", "b", "c"]


def test_metaadat_nem_akadalyozza_a_biztonsagos_betoltest(tmp_path):
    """Regressziós teszt: a torch.__version__ objektumként mentve elrontotta a weights_only betöltést."""
    m = modell.letrehoz("babcnn", 3)
    modell.ment(m, tmp_path / "m.pt", "babcnn", ["a", "b", "c"], {"torch": torch.__version__, "korszak": 3})
    _, mentes = modell.betolt(tmp_path / "m.pt")
    assert mentes["torch"] == str(torch.__version__)
    assert mentes["korszak"] == 3
