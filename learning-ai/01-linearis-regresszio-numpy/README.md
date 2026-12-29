# 01. Lineáris regresszió nulláról (NumPy)

## Cél

Megérteni, mit jelent az, hogy egy modell **tanul**: van egy függvény paraméterekkel, egy szám, ami megmondja, mennyire rossz (a **veszteség**), és egy eljárás, ami a paramétereket lépésenként úgy változtatja, hogy a veszteség csökkenjen (a **gradiens-süllyedés**). Minden későbbi lépés, a végső képfelismerő modell is, pontosan erre épül, csak több paraméterrel.

## Miért ezzel kezdünk?

A lineáris regresszió a legegyszerűbb tanuló modell: két paramétere van (`w` és `b`), és ismerjük a pontos megoldását is. Így ellenőrizni tudjuk, hogy a gradiens-süllyedés tényleg a helyes eredményre jut-e. Szándékosan csak NumPy-t használunk, hogy semmi ne legyen „varázslat”: minden derivált kézzel van kiírva.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Modell | Paraméteres függvény a bemenetből a jóslatba | `w * x + b` |
| Paraméter | A modell tanult számai | `w`, `b` |
| Veszteség (*loss*) | Egyetlen szám: mennyire tér el a jóslat a valóságtól | `mse()`: átlagos négyzetes hiba |
| Gradiens | A veszteség deriváltja a paraméterek szerint: merre nő a hiba | `grad_w`, `grad_b` |
| Tanulási ráta | Mekkorát lépünk a gradienssel szemben | `tanulasi_rata = 0.1` |
| Tanító- és teszthalmaz | Az egyiken tanulunk, a másikon mérjük, mennyire általánosít a modell | `tan`, `teszt` |
| Skálázás | A bemenet átalakítása 0 átlagúra és 1 szórásúra | `x = (terulet - atlag) / szoras` |
| Alapvonal (*baseline*) | A lehető legegyszerűbb „modell”, amihez viszonyítunk | mindig a tanító átlagát mondja |

## Mit csinál a kód, és miért?

A [`regresszio.py`](regresszio.py) számozott blokkjai:

1. **Adat.** 200 kitalált lakást generál: az ár 0,9 millió Ft/m² + 10 millió Ft, plusz véletlen zaj. Azért kitalált, mert így tudjuk, mi a „helyes válasz”, és meg tudjuk nézni, mennyire közelíti meg a modell.
2. **Felosztás.** 160 lakás a tanításra, 40 a tesztre. A tesztet a tanítás nem látja; ezen derül ki, hogy a modell új adatra is működik-e.
3. **Skálázás.** Az alapterület 25 és 120 közötti szám; ha így hagynánk, a gradiens nagyon nagy lenne, és a tanulás elszállna (ezt a 8. blokk be is mutatja). A skálázáshoz csak a tanítóhalmaz átlagát és szórását használjuk, mert a teszthalmazról tanítás közben „nem tudhatunk”.
4. **Gradiens-süllyedés.** Minden lépésben: jóslat → hiba → derivált → paraméterfrissítés. Az MSE deriváltja `w` szerint `2 · átlag(hiba · x)`, `b` szerint `2 · átlag(hiba)`.
5. **Visszaalakítás.** A skálázott térben tanult `w`, `b` értékeket visszaszámolja „millió Ft / m²” mértékegységre, hogy értelmezhető legyen.
6. **Ellenőrzés.** A `np.linalg.lstsq` a legkisebb négyzetek módszerével közvetlenül kiszámolja a legjobb egyenest. Ha a gradiens-süllyedés jól működik, ugyanazt kell kapnunk.
7. **Kiértékelés.** Teszt MSE, és összevetés egy buta alapvonallal. Egy modell csak akkor ér valamit, ha jobb az alapvonalnál.
8. **Hibás eset.** Ugyanez skálázás nélkül: 5 lépés után a paraméter 10¹⁵ nagyságrendű lesz.

## Futtatás

```bash
cd learning-ai
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd 01-linearis-regresszio-numpy
../.venv/bin/python regresszio.py
```

## Kimenet

```text
lépés   0: tanító MSE   4098.91   w=  4.99  b= 15.16
lépés   1: tanító MSE   2632.26   w=  8.98  b= 27.28
lépés   5: tanító MSE    462.33   w= 18.41  b= 55.92
lépés  10: tanító MSE     71.86   w= 22.81  b= 69.27
lépés  25: tanító MSE     24.95   w= 24.88  b= 75.55
lépés  50: tanító MSE     24.89   w= 24.95  b= 75.78
lépés 100: tanító MSE     24.89   w= 24.95  b= 75.78

Tanult összefüggés:    ár = 0.931 · m² + 8.26
Legkisebb négyzetek:   ár = 0.931 · m² + 8.26
Valódi (a zaj nélkül): ár = 0.900 · m² + 10.00

Teszt MSE: 25.69 (RMSE 5.07 millió Ft)
Alapvonal (mindig a tanító átlagát mondja): teszt MSE 665.57
Egy 70 m²-es lakás becsült ára: 73.4 millió Ft

Skálázás nélkül, 5 lépés után: w=2.522e+15 (elszállt)
```

## Mit tanultunk belőle?

* **A tanulás egy ciklus:** jóslat, veszteség, gradiens, frissítés. Kb. 25 lépés után a veszteség már nem csökken, a modell „megtanulta”, amit lehet.
* **A gradiens-süllyedés a pontos megoldást találta meg** (0,931 és 8,26 mindkét módszerrel). Nagy modelleknél zárt képlet nincs, ott csak a gradiens-süllyedés marad.
* **A modell nem a „valódi” 0,9-et és 10-et tanulta meg**, hanem azt, ami a zajos 160 mintából kiolvasható. Több adattal közelebb kerülne.
* **A tanító MSE (24,89) és a teszt MSE (25,69) közel van egymáshoz**: a modell nem tanulta be a tanítóadatot, jól általánosít. Ez az ideális eset.
* **Az RMSE ~5 millió Ft**, ez pont a beépített zaj szórása: ennél jobbat ebből az adatból egyetlen modell sem tudna.
* **A skálázás nem kozmetika**: nélküle ugyanaz az algoritmus használhatatlan.

## Gyakorló feladatok

1. Állítsd a tanulási rátát 0,01-re, majd 1,0-ra, majd 1,1-re. Mi történik? Hol a határ?
2. Növeld az adat méretét 200-ról 20 000-re. Közelebb kerül a tanult egyenes a valódihoz?
3. Adj hozzá egy második bemenetet (például a szobák számát), és írd át a kódot vektoros alakra (`X @ w + b`).

## Tovább

A lineáris modell csak egyenest tud. A [02. lépésben](../02-neuralis-halo-numpy/) egy neurális hálót építünk nulláról, amely görbe döntési határt is meg tud tanulni.
