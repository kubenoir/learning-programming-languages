# 04. Valódi képadat: letöltés, rendezés, megismerés

## Cél

Előkészíteni azt az adatkészletet, amelyre a saját modellünket tanítjuk, és megismerni, mielőtt bármit tanítanánk rajta. A gépi tanulási projektekben az adattal töltött idő általában több, mint a modellel töltött, és a legtöbb hiba is itt keletkezik.

## A feladat és az adat

A **beans** adatkészlet ([AI-Lab-Makerere/beans](https://huggingface.co/datasets/AI-Lab-Makerere/beans), Makerere AI Lab, MIT-licenc) ugandai babnövény-levelek terepen, telefonnal készült fotóit tartalmazza, három osztályban:

| Osztály | Jelentése |
| :---- | :---- |
| `angular_leaf_spot` | Szögletes levélfoltosság (baktériumos betegség) |
| `bean_rust` | Babrozsda (gombás betegség) |
| `healthy` | Egészséges levél |

Azért ezt választottuk, mert valódi, gyakorlati feladat (egy gazda telefonnal fotózza a levelet, és a modell megmondja, beteg-e), elég kicsi ahhoz, hogy laptopon is tanítható legyen, és a licence szabad felhasználást enged.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Tanító-, validációs és teszthalmaz | Tanításra; beállítások és a legjobb korszak kiválasztására; egyszer, a végén a valódi teljesítmény mérésére |
| Osztályeloszlás | Hány kép jut egy osztályra. Ha nagyon egyenetlen, a pontosság félrevezető lehet |
| `ImageFolder` | A torchvision adatkészlet-osztálya: a mappanév az osztály |
| Normalizálás | A pixelértékekből kivonjuk a csatornánkénti átlagot és elosztjuk a szórással, hogy a háló könnyebben tanuljon (mint az 01. lépés skálázása) |
| Adatbővítés (augmentáció) | Tanításkor minden képet véletlenszerűen kicsit átalakítunk (kivágás, tükrözés, forgatás, színek), így a modell több változatot lát, és kevésbé tanulja be a képeket |

## Mit csinál a kód, és miért?

A [`adatok.py`](adatok.py) blokkjai:

1. **Letöltés és mentés mappaszerkezetbe.**
   * A Hugging Face `datasets` könyvtárral tölti le az adatot, majd JPEG-fájlokként menti: `adat/babok/<halmaz>/<osztály>/<sorszám>.jpg`.
   * Azért mappákba, mert ez a legelterjedtebb, eszközfüggetlen formátum: bármilyen képnézegetővel átnézhető, és a torchvision `ImageFolder` közvetlenül olvassa.
   * Az `adat/` mappa a `.gitignore`-ban van: az adatot nem commitoljuk, mert nagy, és a szkript bármikor újra előállítja.
2. **Darabszámok és méretek.** Megnézzük, kiegyensúlyozott-e az adat, és milyen méretűek a képek.
3. **Csatornaátlag.** Kiszámolja a tanítóképek átlagos színét, és összeveti az ImageNet-átlaggal, amellyel az előtanított modellek (06. lépés) tanultak.
4. **Mintaképek.** Osztályonként négy kép: [`mintak.jpg`](mintak.jpg). Mindig nézd meg a képeidet, mielőtt modellt tanítasz.
5. **Adatbővítés.** Ugyanaz a kép négy véletlen változatban: [`bovites.jpg`](bovites.jpg). Ezt a transzformációt használja az 05. lépés tanítása.

## Futtatás

```bash
cd learning-ai/04-adatok
../.venv/bin/python adatok.py
```

Az első futás letölti az adatot (kb. 30 másodperc), utána csak az elemzés fut.

## Kimenet

```text
Mentve ide: adat/babok
     train: 1034 kép  {'angular_leaf_spot': 345, 'bean_rust': 348, 'healthy': 341}
validation:  133 kép  {'angular_leaf_spot': 44, 'bean_rust': 45, 'healthy': 44}
      test:  128 kép  {'angular_leaf_spot': 43, 'bean_rust': 43, 'healthy': 42}
Képméretek (minden 50. kép): {(500, 500): 21}
Csatornaátlag (R, G, B): [0.486 0.522 0.31 ], szórás: [0.2   0.211 0.188]
ImageNet-átlag (az előtanított modellek ezzel tanultak): [0.485 0.456 0.406]
Ábrák mentve: mintak.jpg, bovites.jpg
```

A letöltéskor a Hugging Face figyelmeztet (`You are sending unauthenticated requests to the HF Hub`): bejelentkezés nélkül alacsonyabb a letöltési korlát. Ehhez az adathoz nem kell fiók.

![Osztályonként négy mintakép](mintak.jpg)

![Egy kép és négy véletlenszerűen bővített változata](bovites.jpg)

## Mit tanultunk belőle?

* **Az adat kiegyensúlyozott:** mindhárom osztályban nagyjából ugyanannyi kép van. Így a pontosság (*accuracy*) jó mérőszám; egyenetlen adatnál ez nem lenne igaz.
* **Kicsi az adat:** 1034 tanítókép. Ennyiből egy nagy modell nulláról nehezen tanul; ezt az 05. és 06. lépés összevetése mutatja meg.
* **Minden kép 500×500 pixeles**, a modellek 224×224-es bemenetet kapnak majd. A kicsinyítés sebességet ad, de a nagyon apró foltok elveszhetnek.
* **A képek zöldebbek és kevésbé kékek az ImageNet átlagánál** (sok levél, kevés ég). A 05. lépésben mégis az ImageNet-értékekkel normalizálunk, hogy a 06. lépés előtanított modellje ugyanazt a bemenetet kapja; a háló a kis eltérést megtanulja.
* **A képeken kéz, föld, más levelek is vannak:** a modellnek meg kell tanulnia, mi számít. Ez jó, mert a valós használat is ilyen képeket hoz.

## Gyakorló feladatok

1. Nézz át egy osztálymappát a képnézegetőddel. Találsz olyan képet, amelyiknek szerinted rossz a címkéje?
2. Változtasd az adatbővítés erősségét (`scale`, `RandomRotation`), és nézd meg a `bovites.jpg`-t. Mikor lesz már felismerhetetlen a levél?

## Tovább

Az [05. lépésben](../05-sajat-cnn/) saját konvolúciós hálót tervezünk, és nulláról tanítjuk ezen az adaton.
