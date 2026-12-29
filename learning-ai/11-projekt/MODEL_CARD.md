# Modellkártya: babfelismero 1.0.0

A modellkártya (*model card*) a modell rövid, emberek számára írt leírása: mire való, mire nem, hogyan készült, mennyire jó és hol gyenge. Mitchell és munkatársai javasolták 2019-ben, ma a Hugging Face Hub és a legtöbb vállalati modellkatalógus is ezt a formát használja.

## Áttekintés

| | |
| :---- | :---- |
| Feladat | Képosztályozás: babnövény-levél fotójáról a levél állapota |
| Osztályok | `angular_leaf_spot` (szögletes levélfoltosság), `bean_rust` (babrozsda), `healthy` (egészséges) |
| Architektúra | ResNet-18 (`resnet18.a1_in1k`, timm), ImageNeten előtanítva, teljesen finomhangolva |
| Paraméterek | 11,2 millió |
| Bemenet | RGB-kép; a rövidebb oldal 256 pixelre méretezve, középső 224×224 kivágás, ImageNet-normalizálás |
| Kimenet | Valószínűség mindhárom osztályra |
| Formátum | `modell.onnx` (ONNX, 44,8 MB) és `modell.json` (osztályok, előfeldolgozás, verziók) |
| Licenc | A kód MIT; az adat MIT ([beans](https://huggingface.co/datasets/AI-Lab-Makerere/beans)) |

## Rendeltetés

**Mire való:** tanulási és bemutató célra; egy gazdálkodó vagy szaktanácsadó első, gyors jelzése arról, hogy egy babnövény-levélen látható-e a két betegség valamelyike.

**Mire nem való:**

* Végleges növényvédelmi döntésre (permetezés, kivágás) szakértői ellenőrzés nélkül.
* Más növényfajokra, más betegségekre: a modell csak ezt a három osztályt ismeri, és bármilyen képre e háromból választ.
* Más körülmények között készült képekre (például laboratóriumi, mikroszkópos vagy drónfelvételekre), amíg ezeken nem mérték.

## Tanítóadat

A beans adatkészlet (Makerere AI Lab): ugandai földeken, telefonnal készült, 500×500 pixeles fotók.

| Halmaz | Képek | Felhasználás |
| :---- | ----: | :---- |
| train | 1034 | Tanítás, véletlen adatbővítéssel (kivágás, tükrözés, forgatás, színek) |
| validation | 133 | A legjobb korszak kiválasztása |
| test | 128 | Egyszeri, végső mérés |

Az osztályok kiegyensúlyozottak (halmazonként kb. egyharmad-egyharmad). Adatverzió (ujjlenyomat): `e3aac9e4bd31`.

## Tanítás

[`konfig/alap.toml`](konfig/alap.toml): 8 korszak, AdamW, tanulási ráta 10⁻³ koszinuszos csökkenéssel, súlycsökkentés 10⁻⁴, kötegméret 32, véletlen mag 0. A tanulási rátát a [08. lépés](../08-kiserletkovetes/) kísérletei alapján választottuk. Tanítási idő egy Apple M-processzoros Macen (`mps`): kb. 1 perc.

## Eredmények (teszthalmaz, 128 kép)

Pontosság: **96,1%**. A legjobb validációs pontosság 99,2% volt; a különbség oka, hogy a 133 képes validációs halmazon választottuk ki a legjobb korszakot.

| Osztály | Precizitás | Felidézés | F1 |
| :---- | ----: | ----: | ----: |
| angular_leaf_spot | 1,000 | 0,930 | 0,964 |
| bean_rust | 0,896 | 1,000 | 0,945 |
| healthy | 1,000 | 0,952 | 0,976 |

Tévesztési mátrix (sor: valódi, oszlop: jósolt):

| | angular_leaf_spot | bean_rust | healthy |
| :---- | ----: | ----: | ----: |
| angular_leaf_spot | 40 | 3 | 0 |
| bean_rust | 0 | 43 | 0 |
| healthy | 0 | 2 | 40 |

## Korlátok és kockázatok

* **Kis tesztmintán mérve:** 128 kép, osztályonként ~43. Egy kép eltérése ~0,8 százalékpont; a mért értékek bizonytalansága ennek többszöröse.
* **Egy földrajzi forrás:** minden kép Ugandából, hasonló körülmények között készült. Más fajtán, talajon, fényviszonyok mellett a teljesítmény ismeretlen.
* **A tévedések iránya:** a hibák jellemzően „babrozsda” felé mennek (5 tévedésből 5). Két egészséges levelet babrozsdásnak mondott; beteg levelet egészségesnek egyet sem.
* **Mindig választ ad:** a modell nem tudja azt mondani, hogy „ez nem babnövény-levél”. Ismeretlen képre is a három osztály egyikét adja, akár magas valószínűséggel.
* **A valószínűségek nincsenek kalibrálva:** a 90%-os kimenet nem jelenti, hogy a modell az ilyen eseteknek pontosan 90%-ában helyes. Döntési küszöbhöz külön validációs mérés kell (lásd a [07. lépést](../07-kiertekeles/)).

## Karbantartás

A modell újratanítható: `make adat tanit ertekel export`. Minden modellfájl tartalmazza az adat- és kódverziót, a szolgáltatás a `/health` végponton jelenti őket.
