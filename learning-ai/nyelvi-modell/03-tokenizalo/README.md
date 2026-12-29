# 03. Tokenizáló: hogyan lesz a szövegből szám?

## Cél

A nyelvi modellek nem karaktereket és nem szavakat, hanem tokeneket jósolnak: gyakori karaktersorozatokat, amelyekből minden szöveg felépíthető. Ebben a lépésben saját BPE-tokenizálót tanítunk a magyar szövegre, és összevetjük az OpenAI két tokenizálójával.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Token | A modell szótárának egy eleme: egy bájt, egy szótöredék, egy toldalék vagy egy egész szó |
| BPE (*byte pair encoding*) | A tanítás a bájtokból indul, és mindig a leggyakoribb szomszédos párt vonja össze új tokenné, amíg a szótár el nem éri a kívánt méretet |
| Bájtszintű BPE | Az alapábécé a 256 bájt, így bármilyen szöveg (emoji, kínai írás) kódolható, ismeretlen jel nincs |
| Speciális token | A tanítás előtt lefoglalt jelölő: dokumentumhatár, a csevegés szereplői |
| Token/szó | Hány tokenre bomlik egy szó átlagosan; minél kevesebb, annál több szöveg fér a modell kontextusába |

## Mit csinál a kód, és miért?

A [`tokenizalo.py`](tokenizalo.py):

1. 8192 tokenes bájtszintű BPE-t tanít a Hugging Face `tokenizers` könyvtárával, négy speciális tokennel: `<|endoftext|>` (dokumentumhatár), valamint `<|user|>`, `<|assistant|>` és `<|end|>` a 08. lépés csevegőformátumához. Ezeket most kell lefoglalni, mert a modell súlyai a szótárhoz kötődnek.
2. Kiírja az első összevonásokat és néhány késői tokent.
3. Egy hosszú magyar szót tokenizál a saját tokenizálóval és a GPT-4o `o200k_base` tokenizálójával.
4. A validációs szövegen megszámolja, hány token lesz belőle karakterenként, a saját tokenizálóval, a GPT-2-ével és az `o200k_base`-szel.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/03-tokenizalo
../../.venv/bin/python tokenizalo.py 8192
```

Kb. 10 másodperc. A tokenizáló a `learning-ai/adat/nyelv/tokenizalo.json` fájlba kerül.

## Kimenet

```text
Szótár: 8192 token, tanítás: 6.1 s
Az első 15 összevont token: ['á', 'é', ' a', 'sz', 'el', 'et', 'en', ' m', 'gy', ' k', 'ö', 'ó', 'er', 'ő', 'at']
A 8000. körüli tokenek:    ['NYV', ' idősebb', ' globális', '!"', 'git', 'nének', ' tettek', ' fõ', ' birod', ' utód']

saját BPE:  ['A', ' megsz', 'ent', 'ség', 'telen', 'ít', 'hetetlen', 'séges', 'ked', 'éseit', 'ek', 'ért', ' felelős', ' fejleszt', 'ők', ' elkész', 'ítették', ' a', ' tan', 'ító', 'ad', 'atot', '.']
o200k_base: ['A', ' megs', 'z', 'ents', 'é', 'gt', 'elen', 'í', 'the', 'tet', 'lens', 'éges', 'ked', 'é', 'seite', 'k', 'ért', ' fe', 'lel', 'ős', ' fej', 'leszt', 'ők', ' elk', 'ész', 'ített', 'ék', ' a', ' tan', 'ító', 'adat', 'ot', '.']

Validációs szöveg: 103455 szó, 767499 karakter, 838791 bájt
  karakterenként      767499 token  7.42 token/szó  1.09 bájt/token
  saját BPE (8K)      226074 token  2.19 token/szó  3.71 bájt/token
  gpt2 (50K)          392837 token  3.80 token/szó  2.14 bájt/token
  o200k_base (200K)   271266 token  2.62 token/szó  3.09 bájt/token
```

## Mit tanultunk belőle?

* **Az első összevonások az ékezetes betűk.** Az `á`, `é`, `ö`, `ó`, `ő` UTF-8-ban két bájt, ezért a BPE először ezeket rakja össze, utána a leggyakoribb magyar betűpárokat (`sz`, `gy`) és a névelőt (` a`). A szótár vége felé már egész szavak jönnek (` idősebb`, ` globális`).
* **A korpusz hibái a szótárba is bekerülnek.** A ` fõ` token hullámvonalas `õ`-vel készült: ez a régi, Latin-1 kódolású weboldalak hibája, ahol az `ő` helyett `õ` áll. Elég gyakori volt ahhoz, hogy saját tokent kapjon. Komolyabb adatfeldolgozás ezt az 01. lépésben javítaná.
* **A magyarra tanított kis szótár a legtömörebb.** Szavanként 2,19 token, szemben az `o200k_base` 2,62 és a GPT-2 3,80 tokenjével. A 25-ször kisebb szótár 17%-kal kevesebb tokent ad, mint a nagy, többnyelvű tokenizáló: ugyanaz a kontextusablak így több magyar szöveget fogad be, és ugyanannyi szöveghez kevesebb számítás kell.
* **A saját tokenizáló magyar toldalékokat talált.** A példaszóban `ség`, `hetetlen`, `éseit`, ` felelős`, `ítették` lett a token, az `o200k_base` viszont nyelvileg értelmetlen darabokra vágta (`gt`, `the`, `seite`).
* **A karakter helyett tokennel a sorozat 3,4-szer rövidebb.** A modell kontextusa (05. lépés: 256 token) így kb. 950 bájtnyi szöveget lát, karakterenként csak 256-ot.

## Gyakorló feladatok

1. Tanítsd 2048 és 32 768 tokenes szótárral. Hogyan változik a token/szó arány, és mit jelentene a nagyobb szótár a modell méretére (a beágyazási mátrix szótárméret × 384)?
2. Keress a szótárban más `õ`-s vagy `û`-s tokeneket. Mennyi van?
3. Tokenizálj egy angol mondatot a saját tokenizálóval. Mi történik?

## Tovább

A tokenek megvannak. A [04. lépésben](../04-figyelem/) a nyelvi modellek kulcselemét, a figyelmet építjük meg kézzel.
