# 02. A legegyszerűbb nyelvi modell: karakterpárok számolása

## Cél

Megérteni, mi a nyelvi modell, neurális háló nélkül. A nyelvi modell egy valószínűség-eloszlás a következő jelre az eddigiek alapján. A legegyszerűbb változat csak az előző karaktert nézi: megszámolja, melyik karakter után milyen gyakran jön a másik (bigram). Ebből a táblából valószínűség, mérőszám és generált szöveg lesz.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Nyelvi modell | P(következő jel \| eddigiek) | `P[előző, következő]` |
| Bigram | Csak az előző jel számít | V×V-es tábla |
| Negatív log-valószínűség | A veszteség: mennyire lepi meg a modellt a valódi következő jel | `-np.log2(P[x[:-1], x[1:]])` |
| Bit/karakter | Ugyanez kettes alapú logaritmussal: hány bit kell egy karakter leírásához, ha a modellel tömörítünk | A fő mérőszám |
| Simítás (*smoothing*) | Minden párhoz képzeletbeli előfordulást adunk, hogy a nem látott pár se legyen 0 valószínűségű | `alfa` |

## Mit csinál a kód, és miért?

A [`bigram.py`](bigram.py) a tanítószöveg első 20 millió karakterén:

1. Szótárat épít a legalább 100-szor előforduló karakterekből; a ritkákat egy közös „ismeretlen” jel váltja. A dokumentumhatár egy `\0` karakter.
2. Megszámolja a karakterpárokat egy 131×131-es táblába. Ez a teljes „tanítás”.
3. Összeveti a bit/karakter értéket három alappal: egyenletes tippelés, csak a karaktergyakoriság, és a bigram különböző simításokkal.
4. Kiírja néhány karakter legvalószínűbb folytatásait, és szöveget generál: mindig a táblából húzza a következő karaktert.
5. Elmenti a táblát a 07. lépés összevetéséhez.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/02-bigram
../../.venv/bin/python bigram.py
```

Kb. 2 másodperc.

## Kimenet

```text
Szótár: 130 karakter + 1 ismeretlen jel (a tanítószövegben 672 különböző karakter volt)

Egyenletes tippelés (131 jel):    7.033 bit/karakter
Csak a karaktergyakoriság:          4.991 bit/karakter (validációs)
Bigram, simítás α = 0.0             tanító 3.979, validációs inf bit/karakter
Bigram, simítás α = 0.01            tanító 3.979, validációs 4.042 bit/karakter
Bigram, simítás α = 1.0             tanító 3.979, validációs 4.039 bit/karakter
Bigram, simítás α = 100.0           tanító 4.025, validációs 4.082 bit/karakter

A legvalószínűbb következő karakterek:
  'q' után: 'u' 0.86, ' ' 0.02, '2' 0.01, 'a' 0.01, '|' 0.01
  'c' után: 's' 0.41, 'i' 0.16, 'e' 0.07, 'h' 0.06, 'o' 0.05
  'g' után: 'y' 0.33, ' ' 0.11, 'e' 0.08, 'a' 0.07, 'o' 0.05
  'ő' után: ' ' 0.26, 'l' 0.12, 's' 0.12, 'k' 0.07, 't' 0.06
  ' ' után: 'a' 0.14, 'm' 0.07, 'k' 0.07, 'e' 0.06, 's' 0.05

Generált szöveg:
  'mb 19964098\nj, atidi Rinkazőnltegyeketódolmeláln tukéghakt, febekn én mépítenővessszertó oww tővazíteiséllhábin n rmégy '
  'elösa..\n- kestakviállmáglédámá. Greró t eljúrekéssezegzárúttál. n fóki jogös súlegy kiácsz, Dm fépéség Ezss merily k srő'
  'azánunlégyagőspjégyoses, fogm\nSz nyünezülutettarogk hell, mátl nissződajáni ok tjlégya meló i atvi. -irrofendőt kogfota-'
```

## Mit tanultunk belőle?

* **Már egy számlálótábla is tanul.** Az egyenletes tippelés 7,03 bitje helyett a karaktergyakoriság 4,99, a bigram 4,04 bitet ad karakterenként: az előző karakter ismerete karakterenként egy bitet spórol.
* **A tábla a magyar helyesírást tanulja.** A `c` után 41% eséllyel `s` jön, a `g` után 33% eséllyel `y`: ezek a kettős betűk (cs, gy). A `q` után 86% eséllyel `u`, ahogy az idegen szavakban.
* **Simítás nélkül a modell végtelenül meglepődik.** Az α = 0 mellett a validációs szövegben van legalább egy karakterpár, amely a tanítóban nem fordult elő, a valószínűsége 0, a log-valószínűsége −∞. Egy kevés simítás (α = 0,01 vagy 1) ezt megoldja, a túl sok (α = 100) már ront, mert a ritka párokat túlbecsüli.
* **A generált szöveg magyarul hangzik, de nincsenek benne szavak.** A modell egyetlen karakternyi múltat lát; a „gy”, „sz”, „ség” jellegű részletek megvannak, az egész nincs. A következő lépések ezt a korlátot bontják le: tokenek (03), messzebbre látó figyelem (04), mély háló (05).
* **A tanító és a validációs érték közel van (3,98 és 4,04).** Ennyi adathoz a 17 ezer számos tábla kevés, nem tud túltanulni. Egy nagy modellnél ez a különbség lesz a túltanulás jele.

## Gyakorló feladatok

1. Készíts trigramot (az előző két karakter alapján). Hány bitre javul, és mekkora lesz a tábla?
2. Generálj α = 100-zal és α = 0,01-gyel. Látszik a különbség?
3. Számold ki ugyanezt angol szövegre (például a FineWeb `eng_Latn` részére). Melyik nyelv „tömörebb” karakterenként?

## Tovább

A karakter túl kicsi egység. A [03. lépésben](../03-tokenizalo/) tokenizálót tanítunk, amely gyakori karaktersorozatokat von össze.
