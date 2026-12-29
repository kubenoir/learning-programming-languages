"""Modellek: a saját, nulláról tanítható BabCNN és bármely timm-architektúra."""

import torch
from torch import nn


def _blokk(be: int, ki: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv2d(be, ki, 3, padding=1),
        nn.BatchNorm2d(ki),
        nn.ReLU(),
        nn.Conv2d(ki, ki, 3, padding=1),
        nn.BatchNorm2d(ki),
        nn.ReLU(),
        nn.MaxPool2d(2),
    )


class BabCNN(nn.Module):
    """A 05. lépés saját hálója: négy konvolúciós blokk, globális átlagolás, lineáris fej."""

    def __init__(self, osztalyszam: int = 3):
        super().__init__()
        self.jellemzok = nn.Sequential(_blokk(3, 32), _blokk(32, 64), _blokk(64, 128), _blokk(128, 256))
        self.fej = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(256, osztalyszam))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fej(self.jellemzok(x))


def letrehoz(architektura: str, osztalyszam: int, elotanitott: bool = False) -> nn.Module:
    if architektura == "babcnn":
        return BabCNN(osztalyszam)
    import timm

    return timm.create_model(architektura, pretrained=elotanitott, num_classes=osztalyszam)


def ment(modell: nn.Module, fajl, architektura: str, osztalyok: list[str], meta: dict) -> None:
    """A súlyok mellé minden kerüljön a fájlba, ami a visszatöltéshez kell.
    A metaadatokat szöveggé alakítjuk: a biztonságos betöltés (weights_only=True) csak egyszerű típusokat enged,
    és például a torch.__version__ nem str, hanem TorchVersion objektum."""
    meta = {k: v if isinstance(v, int | float | bool | type(None)) else str(v) for k, v in meta.items()}
    torch.save({"allapot": modell.state_dict(), "architektura": architektura, "osztalyok": osztalyok, **meta}, fajl)


def betolt(fajl) -> tuple[nn.Module, dict]:
    mentes = torch.load(fajl, map_location="cpu")
    modell = letrehoz(mentes["architektura"], len(mentes["osztalyok"]))
    modell.load_state_dict(mentes["allapot"])
    return modell.eval(), mentes
