from pathlib import Path

from babfelismero.konfig import betolt

KONFIG = Path(__file__).resolve().parent.parent / "konfig" / "alap.toml"


def test_alap_konfig_betoltheto():
    k = betolt(KONFIG)
    assert k.tanitas.korszakok > 0
    assert 0 < k.tanitas.lr < 1
    assert k.adat.meret <= k.adat.atmeretezes


def test_relativ_utak_a_konfighoz_kepest():
    k = betolt(KONFIG)
    assert k.adat.mappa.is_absolute()
    assert k.adat.mappa == (KONFIG.parent.parent.parent / "adat" / "babok").resolve()


def test_lapos_parameterlista():
    lapos = betolt(KONFIG).lapos()
    assert "tanitas.lr" in lapos and "modell.architektura" in lapos
