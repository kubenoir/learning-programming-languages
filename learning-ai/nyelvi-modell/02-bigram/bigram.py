"""02. lépés: a legegyszerűbb nyelvi modell. Karakterpárokat számolunk: milyen gyakran jön egy karakter után a másik?
Ebből valószínűség, a valószínűségből veszteség (bit/karakter) és szöveggenerálás lesz. Neurális háló még nincs benne.
Előfeltétel: a 01. lépés adata. Futtatás: python bigram.py"""
from pathlib import Path

import numpy as np

ADAT = Path(__file__).resolve().parents[2] / "adat" / "nyelv"
# A dokumentumhatár itt egyetlen \0 karakter; a tanításhoz a szöveg első 20 millió karaktere elég
tanito = (ADAT / "train.txt").read_text().replace("\n<|endoftext|>\n", "\0")[:20_000_000]
valid = (ADAT / "val.txt").read_text().replace("\n<|endoftext|>\n", "\0")

# 1. Szótár: a tanítószöveg karakterei; a ritkákat (100-nál kevesebbszer) egy közös „ismeretlen” jel váltja
ertekek, darab = np.unique(np.frombuffer(tanito.encode("utf-32-le"), dtype=np.uint32), return_counts=True)
karakterek = ["\0"] + sorted({chr(c) for c, d in zip(ertekek, darab) if d >= 100} - {"\0"})
ISMERETLEN = len(karakterek)
index = {c: i for i, c in enumerate(karakterek)}
V = len(karakterek) + 1
print(f"Szótár: {len(karakterek)} karakter + 1 ismeretlen jel "
      f"(a tanítószövegben {len(ertekek)} különböző karakter volt)")


def kodol(s):
    return np.array([index.get(c, ISMERETLEN) for c in s], dtype=np.int64)


x_tanito, x_valid = kodol(tanito), kodol(valid)

# 2. „Tanítás”: a karakterpárok megszámolása egy V×V-es táblába
szamlalo = np.zeros((V, V), dtype=np.float64)
np.add.at(szamlalo, (x_tanito[:-1], x_tanito[1:]), 1)


def bit_per_karakter(P, x):
    """Átlagos negatív log-valószínűség kettes alapon: hány bit kell egy karakter leírásához a modell szerint."""
    return -np.log2(P[x[:-1], x[1:]]).mean()


print(f"\nEgyenletes tippelés ({V} jel):    {np.log2(V):.3f} bit/karakter")
gyakorisag = np.bincount(x_tanito, minlength=V) / len(x_tanito)
print(f"Csak a karaktergyakoriság:          {-np.log2(gyakorisag[x_valid]).mean():.3f} bit/karakter (validációs)")
for alfa in (0.0, 0.01, 1.0, 100.0):
    # Simítás: minden párhoz alfa darab képzeletbeli előfordulást adunk, így a nem látott pár sem lesz 0 valószínűségű
    P = (szamlalo + alfa) / (szamlalo + alfa).sum(1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        t, v = bit_per_karakter(P, x_tanito[:2_000_000]), bit_per_karakter(P, x_valid)
    print(f"Bigram, simítás α = {alfa:<6}          tanító {t:.3f}, validációs {v:.3f} bit/karakter")

P = (szamlalo + 0.01) / (szamlalo + 0.01).sum(1, keepdims=True)
np.save(ADAT / "bigram.npy", P)
(ADAT / "bigram_karakterek.txt").write_text("".join(karakterek))

# 3. Mit tanult? A leggyakoribb folytatások néhány karakter után
print("\nA legvalószínűbb következő karakterek:")
for c in ("q", "c", "g", "ő", " "):
    legjobb = np.argsort(P[index[c]])[::-1][:5]
    print(f"  {c!r} után: " + ", ".join(f"{karakterek[i] if i < ISMERETLEN else '?'!r} {P[index[c], i]:.2f}"
                                       for i in legjobb))

# 4. Generálás: mindig a táblából húzzuk a következő karaktert az előző alapján
rng = np.random.default_rng(0)
print("\nGenerált szöveg:")
for _ in range(3):
    i, kimenet = index[" "], []
    for _ in range(120):
        i = rng.choice(V, p=P[i])
        if i == 0:
            break
        kimenet.append(karakterek[i] if i < ISMERETLEN else "?")
    print("  " + repr("".join(kimenet)))
