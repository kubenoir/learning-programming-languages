"""A TOML-konfiguráció beolvasása típusos adatosztályokba. A relatív utak a konfigurációs fájlhoz képest értendők."""

import tomllib
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class AdatKonfig:
    mappa: Path
    meret: int = 224
    atmeretezes: int = 256


@dataclass(frozen=True)
class ModellKonfig:
    architektura: str = "resnet18.a1_in1k"
    elotanitott: bool = True


@dataclass(frozen=True)
class TanitasKonfig:
    korszakok: int = 8
    koteg: int = 32
    lr: float = 1e-3
    sulycsokkentes: float = 1e-4
    mag: int = 0
    munkafolyamatok: int = 4


@dataclass(frozen=True)
class KimenetKonfig:
    mappa: Path
    mlflow_uri: str = ""
    kiserlet: str = "babfelismero"


@dataclass(frozen=True)
class Konfig:
    adat: AdatKonfig
    modell: ModellKonfig
    tanitas: TanitasKonfig
    kimenet: KimenetKonfig

    def lapos(self) -> dict:
        """Egyszintű szótár a kísérletkövetőnek (például tanitas.lr)."""
        return {f"{resz}.{k}": str(v) for resz, ertekek in asdict(self).items() for k, v in ertekek.items()}


def betolt(fajl: str | Path) -> Konfig:
    fajl = Path(fajl).resolve()
    nyers = tomllib.loads(fajl.read_text(encoding="utf-8"))
    alap = fajl.parent

    def ut(ertek: str) -> Path:
        return (alap / ertek).resolve()

    return Konfig(
        adat=AdatKonfig(**{**nyers["adat"], "mappa": ut(nyers["adat"]["mappa"])}),
        modell=ModellKonfig(**nyers.get("modell", {})),
        tanitas=TanitasKonfig(**nyers.get("tanitas", {})),
        kimenet=KimenetKonfig(**{**nyers["kimenet"], "mappa": ut(nyers["kimenet"]["mappa"])}),
    )
