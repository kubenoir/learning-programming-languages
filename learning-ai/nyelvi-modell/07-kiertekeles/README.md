# 07. Kiértékelés: bit/bájt

## Cél

Számmal mérni, mennyit tud a modell, és összevetni a 02. lépés bigramjával. A tanítás közbeni veszteség (nat/token) erre nem alkalmas, mert a tokenizálótól függ: a bigram karakterekkel, a GPT tokenekkel dolgozik. A bit/bájt (*bits per byte*) a szöveg bájtjaira vetíti a negatív log-valószínűséget, így bármely két nyelvi modell összevethető vele, bármilyen tokenizálóval.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Bit/token | Átlagosan hány bit kell egy token leírásához, ha a modellel tömörítünk (a veszteség kettes alapon) |
| Bit/bájt | Ugyanez a teljes szövegre összeadva, és a szöveg UTF-8 bájtjainak számával elosztva |
| Perplexitás | 2^(bit/token): hány egyformán valószínű jelölt között bizonytalan a modell tokenenként |
| Validációs szöveg | A 01. lépés validációs részének első 200 000 karaktere; egyik modell sem tanult rajta |

## Mit csinál a kód, és miért?

A [`kiertekeles.py`](kiertekeles.py) a validációs szövegen méri:

1. **A karakteres bigramot** (02. lépés): a karakterenkénti bitek összegét osztja a bájtok számával.
2. **A GPT-t az 1000. lépésnél** (a 05. lépés korai mentési pontja) **és a végén**: a szöveget 256 tokenes, át nem fedő ablakokban kapja.
3. Opcionálisan bármely Hugging Face-modellt (a parancssorban megadva), 1024 tokenes ablakokban. Ehhez a `transformers` csomag és a modell letöltése kell; a futás alább nélküle készült.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/07-kiertekeles
../../.venv/bin/python kiertekeles.py
```

Kb. 5 másodperc. Nyílt modellekkel összevetve (több száz MB letöltés): `kiertekeles.py HuggingFaceTB/SmolLM2-135M`.

## Kimenet

```text
Validációs szöveg: 200000 karakter, 218410 bájt

modell                              paraméter    token  bit/token  bit/bájt
karakteres bigram (02. lépés)            17 K   199999      4.006     3.668
saját GPT, 1000. lépés                 13.9 M    59580      7.792     2.126
saját GPT, 4000. lépés                 13.9 M    59580      6.412     1.749
```

A bigram sorában a „token” karakter, a „bit/token” bit/karakter.

## Mit tanultunk belőle?

* **A GPT feleannyi bitből írja le a szöveget, mint a bigram:** 1,75 bit/bájt a 3,67 helyett. Ha a modellt tömörítésre használnánk, a 218 ezer bájtos szöveg kb. 48 KB-ra menne össze, a bigrammal 100 KB-ra.
* **A tokenenkénti szám félrevezetne.** A GPT tokenenként 6,41 bitet használ, a bigram karakterenként 4,01-et; ebből úgy tűnne, hogy a bigram a jobb. Csakhogy egy token átlagosan 3,7 bájt, egy karakter 1,09. Ezért kell a bit/bájt.
* **A tanítás vége is sokat hoz.** Az 1000. lépés (a tanítás negyede) után 2,13, a végén 1,75 bit/bájt. A koszinuszos ütemezés végén a kis tanulási ráta finomhangolja a súlyokat, ez a 05. lépés veszteséggörbéjén is látszik.
* **A perplexitás tokenenként 2^6,41 ≈ 85**, ugyanaz, mint az 05. lépésben a validációs veszteségből számolt e^4,46 ≈ 86 (a két mérés más szövegrészen és más ablakolással készült).
* **A szám a validációs szövegre érvényes.** A validációs szöveg ugyanabból a FineWeb2-mintából jön, mint a tanítóadat. Egy egészen más szövegen (szépirodalom, jogszabály, kód) a modell sokkal rosszabb lenne. A docs.bereslaszlo.hu [haladó útja](https://docs.bereslaszlo.hu/mi/sajat-modell/kiertekeles-es-kozzetetel/) ugyanezt a mérést SmolLM2-vel és Qwen3-mal is elvégzi.

## Gyakorló feladatok

1. Futtasd a mérést 128 tokenes ablakokkal. Romlik a saját GPT eredménye, és miért?
2. Mérd meg a bigramot és a GPT-t egy magyar Wikipédia-cikken. Mennyivel rosszabb, mint a FineWeb2-szövegen?
3. Futtasd a `HuggingFaceTB/SmolLM2-135M` modellel is. Mit mutat a tokenszáma a tokenizálójáról?

## Tovább

A modell jósol, de nem válaszol. A [08. lépésben](../08-utotanitas/) megtanítjuk a csevegőformátumra.
