# 05. Saját konvolúciós neurális háló (CNN) nulláról

## Cél

Megtervezni és nulláról, véletlen súlyokból betanítani egy **saját képfelismerő hálót** a babnövény-képeken. Ez az első „teljesen saját” modellünk: minden rétegét mi határozzuk meg, és minden súlya ebből az 1034 képből tanult.

## Miért konvolúciós háló?

A 02–03. lépés hálója minden bemenetet minden neuronnal összeköt. Egy 224×224-es színes képnél ez 150 528 bemenet; egy ilyen réteg óriási lenne, és nem használná ki, hogy a kép **térbeli**: a szomszédos pixelek összetartoznak, és egy folt ugyanaz a folt, akárhol van a képen.

A **konvolúciós réteg** egy kis (3×3-as) szűrőt csúsztat végig a képen. Ugyanazok a súlyok mindenhol: ezért kevés paraméter kell, és a mintát bárhol megtalálja. Az első rétegek éleket és színfoltokat, a mélyebbek összetettebb mintákat (foltok alakja, levélerek) ismernek fel.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Konvolúció | Kis szűrő csúsztatása a képen; minden szűrő egy „jellemzőtérképet” ad | `nn.Conv2d(be, ki, 3, padding=1)` |
| Csatorna | A jellemzőtérképek száma; a bemenetnél 3 (R, G, B) | 3 → 32 → 64 → 128 → 256 |
| Max pooling | A térkép felezése: 2×2-es területből a legnagyobb érték marad | `nn.MaxPool2d(2)` |
| Batch normalization | A réteg kimenetét kötegenként normalizálja; stabilabb, gyorsabb tanulás | `nn.BatchNorm2d` |
| Globális átlagolás | Minden csatornából egyetlen szám: a térkép átlaga | `nn.AdaptiveAvgPool2d(1)` |
| Dropout | Tanításkor véletlenszerűen kinulláz neuronokat, hogy a háló ne támaszkodjon egyetlenre | `nn.Dropout(0.3)` |
| Keresztentrópia | Többosztályos osztályozás vesztesége | `nn.CrossEntropyLoss` |
| AdamW, súlycsökkentés | Adam optimalizáló, a súlyokat enyhén nulla felé húzza (regularizáció) | `weight_decay=1e-4` |
| Koszinuszos ütemezés | A tanulási ráta a tanítás során fokozatosan csökken | `CosineAnnealingLR` |

## A háló felépítése

```text
bemenet 3×224×224
 → blokk(3→32)    → 32×112×112     blokk = [Conv 3×3 → BatchNorm → ReLU] ×2 → MaxPool
 → blokk(32→64)   → 64×56×56
 → blokk(64→128)  → 128×28×28
 → blokk(128→256) → 256×14×14
 → globális átlag → 256 → Dropout → Linear → 3 osztály
összesen 1 174 947 paraméter
```

Ez a VGG-stílusú „kétszer konvolúció, utána felezés” minta a legegyszerűbb jól működő CNN-felépítés. Minden felezésnél duplázzuk a csatornákat, így a számítás rétegenként hasonló marad.

## Mit csinál a kód, és miért?

A [`cnn.py`](cnn.py) részei:

1. **Előfeldolgozás.**
   * Tanításkor véletlen bővítés (04. lépés), kiértékeléskor mindig ugyanaz: átméretezés 256-ra, középső 224×224-es kivágás, normalizálás.
   * A kiértékelés nem lehet véletlen, különben ugyanaz a modell futásonként mást mérne.
2. **A modell** (`blokk`, `BabCNN`): lásd fent.
3. **Tanítás.**
   * 24 korszak, AdamW, koszinuszosan csökkenő tanulási ráta. Minden korszak végén a validációs halmazon mér.
   * A `num_workers=4` négy folyamattal tölti be a képeket, hogy a GPU ne várjon a lemezre. Ezért kell az `if __name__ == "__main__":` sor: macOS-en enélkül a folyamatok újraindítanák a szkriptet.
4. **Legjobb állapot mentése.** Ha a validációs pontosság javul, a súlyokat elmenti (`bab_cnn.pt`). Így a végén nem az utolsó, hanem a legjobb korszak modellje marad meg.
5. **Teszt, egyszer.** A teszthalmazt csak a legvégén, egyszer nézzük meg, a kiválasztott modellel. Ha a teszt alapján választanánk, az is „tanítóadattá” válna.

A tanítás naplóját (`tanitasi_naplo.json`) és a tanulási görbét ([`tanulasi_gorbe.png`](tanulasi_gorbe.png)) is elmenti.

## Futtatás

```bash
cd learning-ai/05-sajat-cnn
../.venv/bin/python cnn.py
```

Egy M-sorozatú Macen (`mps`) kb. 8 perc; NVIDIA GPU-n gyorsabb, csak CPU-n lényegesen lassabb.

## Kimenet

```text
BabCNN: 1,174,947 paraméter, eszköz: mps
korszak  1: tanító veszteség 0.925, tanító pontosság 0.592, validációs pontosság 0.684, eltelt 35 s
korszak  3: tanító veszteség 0.783, tanító pontosság 0.662, validációs pontosság 0.624, eltelt 75 s
korszak  6: tanító veszteség 0.668, tanító pontosság 0.724, validációs pontosság 0.729, eltelt 134 s
korszak  9: tanító veszteség 0.505, tanító pontosság 0.794, validációs pontosság 0.827, eltelt 193 s
korszak 12: tanító veszteség 0.422, tanító pontosság 0.840, validációs pontosság 0.895, eltelt 251 s
korszak 15: tanító veszteség 0.350, tanító pontosság 0.887, validációs pontosság 0.887, eltelt 310 s
korszak 18: tanító veszteség 0.305, tanító pontosság 0.891, validációs pontosság 0.932, eltelt 369 s
korszak 21: tanító veszteség 0.265, tanító pontosság 0.906, validációs pontosság 0.940, eltelt 428 s
korszak 24: tanító veszteség 0.267, tanító pontosság 0.901, validációs pontosság 0.955, eltelt 487 s
Legjobb validációs pontosság: 0.955; teszt pontosság ezzel a modellel: 0.906
```

![Tanító veszteség és pontosság korszakonként](tanulasi_gorbe.png)

## Mit tanultunk belőle?

* **A saját, nulláról tanított modell 90,6%-os teszt pontosságot ért el** 1,17 millió paraméterrel, 1034 képből. A véletlen találgatás 33% lenne.
* **A validációs pontosság magasabb a tanítónál.** Ez furcsának tűnik, de a tanító pontosságot bővített képeken és bekapcsolt Dropout mellett mérjük, a validációsat tiszta képeken. Túltanulásra az utalna, ha a tanító pontosság jóval a validációs fölé menne; itt ennek nincs jele.
* **A validációs (95,5%) és a teszt (90,6%) eredmény eltér.** A 24 korszak közül a legjobb validációsat választottuk, 133 képen: ez a választás a validációs eredményt felfelé torzítja. Ezért kell a külön teszthalmaz, és ezért a teszt a valódi becslés.
* **A tanulás lassan indul:** az első korszakokban ingadozik, csak a 9. korszak körül gyorsul. Kevesebb korszakkal (például 8-cal) ez a háló 80% körül maradna.
* **Kevés adatból nulláról tanulni nehéz.** A [06. lépés](../06-transzfer-tanulas/) megmutatja, mennyit ad, ha nem véletlen súlyokból indulunk.

## Gyakorló feladatok

1. Kapcsold ki az adatbővítést (a `tanito_at` legyen ugyanaz, mint az `ertekelo_at`). Mi történik a tanító és a validációs pontossággal? Ez a túltanulás.
2. Hagyd ki a `BatchNorm2d` rétegeket. Hogyan változik a tanulás sebessége?
3. Tegyél egy ötödik blokkot (256→512). Hány paraméter lesz, és javul-e a pontosság?

## Tovább

A [06. lépésben](../06-transzfer-tanulas/) egy előtanított hálót hangolunk finomra ugyanerre a feladatra.
