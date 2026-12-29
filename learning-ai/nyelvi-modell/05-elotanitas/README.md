# 05. Előtanítás: a mini GPT megtanul magyarul

## Cél

Az eddigi darabokból (tokenizáló, figyelem) egy teljes GPT-típusú modellt építeni, és a nulláról megtanítani a magyar szövegre. A feladat végig ugyanaz, mint a 02. lépés bigramjánál: a következő token jóslása. A különbség az, hogy most egy 13,9 millió paraméteres háló 256 token előzményt lát.

## A modell

| Rész | Mit csinál? | Méret |
| :---- | :---- | :---- |
| Tokenbeágyazás | Minden tokenhez egy tanult vektor | 8192 × 384 |
| Pozícióbeágyazás | Minden pozícióhoz egy tanult vektor (a 04. lépés `poz`-a) | 256 × 384 |
| 6 transzformerblokk | Rétegnormalizálás → 6 fejű kauzális figyelem → maradékkapcsolat; rétegnormalizálás → MLP (384 → 1536 → 384, GELU) → maradékkapcsolat | blokkonként 1,8 M paraméter |
| Kimeneti réteg | A 384 dimenziós vektorból valószínűség mind a 8192 tokenre; a súlya azonos a tokenbeágyazáséval | (közös) |

Ez a GPT-2 felépítése kicsiben ([Radford és mtsai, 2019](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)). A modell a [`gpt.py`](gpt.py)-ben van, a 06–08. lépés is innen importál.

## A tanítás receptje

| Beállítás | Érték | Miért? |
| :---- | :---- | :---- |
| Adat | 27,4 M token (a 01. lépés szövege a 03. lépés tokenizálójával) | |
| Köteg | 32 × 256 token = 8192 token lépésenként | Ennyi fér el kényelmesen egy laptop memóriájában |
| Lépések | 4000, összesen 32,8 M token: kicsit több mint egy korszak | |
| Optimalizáló | AdamW, β = (0,9; 0,95), súlycsökkentés 0,1 | A GPT-k szokásos beállítása |
| Tanulási ráta | 10⁻³, 100 lépés lineáris bemelegítés, utána koszinuszos csökkentés | A bemelegítés az elején a kiugró lépéseket kerüli el |
| Gradiensvágás | 1,0 | Egy-egy szokatlan köteg ne rontsa el a tanítást |
| Vegyes pontosság | bf16 autocast | Gyorsabb, kevesebb memória |

A szkript az 1000. lépésnél egy korai mentési pontot is ír (a 07. lépés ezzel veti össze a kész modellt).

## Futtatás

```bash
cd learning-ai/nyelvi-modell/05-elotanitas
../../.venv/bin/python elotanitas.py 4000
```

Apple M-processzoron kb. 8 perc, CPU-n ennek többszöröse. Rövid próbához: `elotanitas.py 400`.

## Kimenet

```text
eszköz: mps; tanító: 27.4 M token, validációs: 0.23 M token
paraméterek: 13.9 M; tanítás: 4000 lépés × 8192 token
a véletlen tippelés vesztesége: ln 8192 = 9.011
lépés     0  tanító 9.115  validációs 9.116  idő    2 s
lépés   500  tanító 5.952  validációs 5.971  idő   58 s
lépés  1000  tanító 5.408  validációs 5.393  idő  113 s
lépés  1500  tanító 5.034  validációs 5.048  idő  169 s
lépés  2000  tanító 4.787  validációs 4.885  idő  226 s
lépés  2500  tanító 4.613  validációs 4.680  idő  284 s
lépés  3000  tanító 4.474  validációs 4.555  idő  342 s
lépés  3500  tanító 4.423  validációs 4.496  idő  400 s
lépés  4000  tanító 4.396  validációs 4.457  idő  455 s
32.8 M token 455 s alatt: 72,081 token/s, kb. 6.01 TFLOPS (6·N·D közelítés)
mentve: elotanitott.pt
```

## Mit tanultunk belőle?

* **A modell valóban a nulláról indul.** A kezdő veszteség 9,12, közel a véletlen tippelés ln 8192 = 9,01 értékéhez: a véletlen súlyú modell minden tokent nagyjából egyformán valószínűnek tart.
* **A veszteség 4,46-ig csökken.** Ez tokenenként kb. e^4,46 ≈ 86 egyformán valószínű jelölt közötti bizonytalanságnak felel meg, a kezdeti 8192 helyett. A 07. lépés ezt bájtokra vetítve hasonlítja a bigramhoz.
* **A tanító és a validációs veszteség végig együtt mozog** (4,40 és 4,46). A modell nem tanult túl: a 27 millió token egyszer olvasva kevés ahhoz, hogy bemagolja. Kevés volt az adat és a tanítás, nem a modell túl nagy. A Chinchilla-arány (paraméterenként kb. 20 token) szerint egy 14 milliós modellhez kb. 280 millió token lenne számításhatékony, ez ennek nyolcada.
* **A sebesség 72 ezer token/s**, ami a 6·N·D közelítéssel (paraméter × token × 6 lebegőpontos művelet) kb. 6 TFLOPS. Egy H100 GPU bf16-ban ennek sokszorosát tudja; a nagy modelleket ezért tanítják sok ezer GPU-n, hónapokig.
* **Egy futás, egy szám.** MPS-en a futások nem bitre azonosak: ugyanezzel a kóddal egy korábbi futás 4,50-et adott a végén. A tendenciák ugyanazok.

## Gyakorló feladatok

1. Tanítsd 3 rétegű és 12 rétegű modellel (a `CFG`-ben). Hogyan változik a végső veszteség és az idő?
2. Hagyd el a bemelegítést (`BEMELEGITES = 0`) és a gradiensvágást. Stabil marad a tanítás 3·10⁻³-as tanulási rátával?
3. Mérd meg, mennyi idő alatt fut le CPU-n 100 lépés. Mennyi lenne a teljes tanítás?

## Tovább

A modell kész. A [06. lépésben](../06-generalas/) szöveget generálunk vele, többféle mintavételezési stratégiával.
