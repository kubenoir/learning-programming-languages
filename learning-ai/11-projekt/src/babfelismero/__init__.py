"""Babnövény-levelek betegségeinek felismerése: tanítás, export és kiszolgálás."""

__version__ = "1.0.0"

# ImageNet-normalizálás: az előtanított modellek ezzel tanultak,
# ezért a tanításnak és a kiszolgálásnak is ezt kell használnia
ATLAG = (0.485, 0.456, 0.406)
SZORAS = (0.229, 0.224, 0.225)
