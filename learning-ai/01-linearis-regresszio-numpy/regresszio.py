"""01. lépés: lineáris regresszió nulláról, csak NumPy-jal.

A modell: ár = w · alapterület + b. A w és b paramétert gradiens-süllyedéssel tanuljuk meg,
majd összevetjük a zárt képlettel (legkisebb négyzetek) kapott pontos megoldással."""
import numpy as np

rng = np.random.default_rng(42)          # rögzített véletlen mag: minden futás ugyanazt adja

# 1. Adat: 200 kitalált lakás. A "valódi" összefüggés: ár = 0,9 · m² + 10 millió Ft, plusz zaj.
terulet = rng.uniform(25, 120, size=200)                     # m²
ar = 0.9 * terulet + 10 + rng.normal(0, 5, size=200)         # millió Ft

# 2. Felosztás tanító- és teszthalmazra (80/20). A teszthalmazt csak a végén nézzük meg.
idx = rng.permutation(200)
tan, teszt = idx[:160], idx[160:]

# 3. Skálázás: a bemenetet 0 körüli, 1 szórású értékre hozzuk. A tanítóhalmaz átlagát és szórását
#    használjuk, a teszthalmazét nem (különben a teszt információja „beszivárogna”).
atlag, szoras = terulet[tan].mean(), terulet[tan].std()
x = (terulet - atlag) / szoras


def mse(y_jos, y):
    """Átlagos négyzetes hiba: ezt csökkenti a tanulás."""
    return np.mean((y_jos - y) ** 2)


# 4. Gradiens-süllyedés: a paramétereket mindig a hiba csökkenésének irányába mozdítjuk el.
w, b = 0.0, 0.0
tanulasi_rata = 0.1
for lepes in range(101):
    y_jos = w * x[tan] + b
    hiba = y_jos - ar[tan]
    grad_w = 2 * np.mean(hiba * x[tan])      # a veszteség deriváltja w szerint
    grad_b = 2 * np.mean(hiba)               # a veszteség deriváltja b szerint
    w -= tanulasi_rata * grad_w
    b -= tanulasi_rata * grad_b
    if lepes in (0, 1, 5, 10, 25, 50, 100):
        print(f"lépés {lepes:>3}: tanító MSE {mse(w * x[tan] + b, ar[tan]):9.2f}   w={w:6.2f}  b={b:6.2f}")

# 5. Vissza az eredeti mértékegységre: ár = w/szórás · m² + (b − w·átlag/szórás)
meredekseg, tengelymetszet = w / szoras, b - w * atlag / szoras
print(f"\nTanult összefüggés:    ár = {meredekseg:.3f} · m² + {tengelymetszet:.2f}")

# 6. Összevetés a zárt képlettel (NumPy legkisebb négyzetek)
A = np.column_stack([terulet[tan], np.ones(len(tan))])
pontos = np.linalg.lstsq(A, ar[tan], rcond=None)[0]
print(f"Legkisebb négyzetek:   ár = {pontos[0]:.3f} · m² + {pontos[1]:.2f}")
print("Valódi (a zaj nélkül): ár = 0.900 · m² + 10.00")

# 7. Kiértékelés a teszthalmazon
teszt_mse = mse(w * x[teszt] + b, ar[teszt])
alap_mse = mse(np.full(len(teszt), ar[tan].mean()), ar[teszt])
print(f"\nTeszt MSE: {teszt_mse:.2f} (RMSE {np.sqrt(teszt_mse):.2f} millió Ft)")
print(f"Alapvonal (mindig a tanító átlagát mondja): teszt MSE {alap_mse:.2f}")
print(f"Egy 70 m²-es lakás becsült ára: {meredekseg * 70 + tengelymetszet:.1f} millió Ft")

# 8. Mi történik skálázás nélkül? Ugyanez a tanulási ráta a nyers m² értékekkel szétrobban.
w, b = 0.0, 0.0
for lepes in range(5):
    hiba = w * terulet[tan] + b - ar[tan]
    w -= 0.1 * 2 * np.mean(hiba * terulet[tan])
    b -= 0.1 * 2 * np.mean(hiba)
print(f"\nSkálázás nélkül, 5 lépés után: w={w:.3e} (elszállt)")
