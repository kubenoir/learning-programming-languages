# 07. Kiértékelés: hol téved a modell?

## Cél

A pontosság egyetlen számba sűríti a modell teljesítményét, és sok mindent elrejt. Ebben a lépésben osztályonként mérjük a két modellt, megnézzük, melyik osztályokat keverik össze, és képenként átnézzük a tévedéseket. Egy modellt csak így lehet felelősen használatba venni, és csak így derül ki, hol érdemes javítani.

## Fogalmak

| Mérőszám | Kérdés, amire válaszol | Példa a babra |
| :---- | :---- | :---- |
| Pontosság (*accuracy*) | Az összes kép hányad részét találta el? | 123/128 |
| Precizitás (*precision*) | Ha a modell azt mondja, „babrozsda”, az hányszor igaz? | Hamis riasztások aránya |
| Felidézés (*recall*) | A valódi babrozsdás levelek hányad részét találta meg? | Kimaradt betegségek aránya |
| F1 | A precizitás és a felidézés harmonikus közepe | Egy szám osztályonként |
| Tévesztési mátrix | Sor: valódi osztály, oszlop: jósolt osztály; az átlón kívül a hibák | Melyik osztályt mivel keveri |
| Magabiztosság | A modell kimeneti valószínűsége a jósolt osztályra (softmax) | 74% |

Hogy a precizitás vagy a felidézés fontosabb, az a felhasználástól függ. Ha egy kimaradt betegség (hamis „egészséges”) drágább, mint egy felesleges permetezés, akkor a betegségek felidézése a fontos.

## Mit csinál a kód, és miért?

A [`kiertekeles.py`](kiertekeles.py):

1. Betölti mindkét modellt: a saját CNN-t (az osztályát az 05. lépés `cnn.py`-jából importálja), és a finomhangolt ResNet-18-at.
2. A teszthalmaz minden képére kiszámolja az osztályvalószínűségeket (softmax).
3. A scikit-learn `classification_report` függvényével osztályonkénti precizitást, felidézést és F1-et ír ki, és kirajzolja a tévesztési mátrixokat ([`tevesztesi_matrix.png`](tevesztesi_matrix.png)).
4. A finomhangolt modell tévedéseit magabiztosság szerint sorba rendezi, kiírja és kirajzolja ([`tevedesek.jpg`](tevedesek.jpg)), és megnézi, hogy ezekből a képekből hányat talált el a saját CNN.
5. Megnézi, mi történne, ha a modell egy magabiztossági küszöb alatt nem döntene, hanem emberi ellenőrzést kérne.

## Futtatás

```bash
cd learning-ai/07-kiertekeles
../.venv/bin/python kiertekeles.py
```

## Kimenet

```text
=== Saját CNN: teszt pontosság 0.906
                   precision    recall  f1-score   support

angular_leaf_spot      0.909     0.930     0.920        43
        bean_rust      0.897     0.814     0.854        43
          healthy      0.911     0.976     0.943        42

         accuracy                          0.906       128
        macro avg      0.906     0.907     0.905       128
     weighted avg      0.906     0.906     0.905       128

=== Finomhangolt ResNet-18: teszt pontosság 0.961
                   precision    recall  f1-score   support

angular_leaf_spot      0.975     0.907     0.940        43
        bean_rust      0.915     1.000     0.956        43
          healthy      1.000     0.976     0.988        42

         accuracy                          0.961       128
        macro avg      0.963     0.961     0.961       128
     weighted avg      0.963     0.961     0.961       128

A finomhangolt modell 5 képen téved. A legmagabiztosabb tévedések:
  babok/test/angular_leaf_spot/0030.jpg: valódi angular_leaf_spot, jósolt bean_rust (74%)
  babok/test/angular_leaf_spot/0037.jpg: valódi angular_leaf_spot, jósolt bean_rust (60%)
  babok/test/angular_leaf_spot/0039.jpg: valódi angular_leaf_spot, jósolt bean_rust (59%)
  babok/test/angular_leaf_spot/0038.jpg: valódi angular_leaf_spot, jósolt bean_rust (52%)
  babok/test/healthy/0115.jpg: valódi healthy, jósolt angular_leaf_spot (52%)
Ezek közül a saját CNN 3 képet eltalált.
A helyes jóslatok magabiztosságának mediánja: 95%
Küszöb 60%: ellenőrzésre megy 9 kép, a többin a pontosság 0.992
Küszöb 80%: ellenőrzésre megy 26 kép, a többin a pontosság 1.000
```

![A két modell tévesztési mátrixa](tevesztesi_matrix.png)

![A finomhangolt modell öt tévedése](tevedesek.jpg)

## Mit tanultunk belőle?

* **A két modell másképp hibázik.**
  * A saját CNN leginkább a babrozsdát nem ismeri fel (felidézés 81%): 4 babrozsdás levelet szögletes foltosnak, 4-et egészségesnek mond.
  * A ResNet-18 minden babrozsdát megtalál, de 4 szögletes foltos levelet babrozsdának hisz.
* **A finomhangolt modell gyakorlatilag nem keveri a beteg és az egészséges leveleket.** Egyetlen egészséges levelet mondott betegnek, beteget egészségesnek egyet sem. A betegségek egymás közti összekeverése kisebb kár, mint egy kimaradt betegség.
* **A tévedések bizonytalanok.** Az öt hibás jóslat magabiztossága 52–74%, a helyes jóslatoké mediánban 95%. Erre lehet építeni: ha a rendszer 80% alatti magabiztosságnál nem dönt, hanem emberi ellenőrzést vagy új fotót kér, akkor ebben a teszthalmazban 26 képet (20%) küld ellenőrzésre, a többi 102 képen pedig nem téved. A küszöböt a validációs halmazon kell beállítani, nem a teszten.
* **A tévedések képei tanulságosak.** A félreismert leveleken csak apró, sárgás pöttyök látszanak, kifejlett foltok nem; ilyen korai tüneteknél a két betegség nehezen különíthető el. Hogy nagyobb felbontás vagy több ilyen tanítókép segítene-e, azt mérni kell.
* **A két modell együtt erősebb lehet:** a ResNet öt tévedéséből hármat a saját CNN eltalált. Ez az összevonás (*ensemble*) alapötlete.

## Gyakorló feladatok

1. Állítsd be a magabiztossági küszöböt a *validációs* halmazon úgy, hogy ott ne maradjon tévedés, majd nézd meg, mit ad ez a küszöb a teszthalmazon.
2. Átlagold a két modell valószínűségeit, és mérd meg az így kapott „összevont” modell pontosságát.

## Tovább

A modell működik. A következő lépések abból, ami egy jegyzetfüzetben működik, karbantartható, újratanítható és kiszolgálható szoftvert csinálnak: a [08. lépés](../08-kiserletkovetes/) a kísérletek követésével kezd.
