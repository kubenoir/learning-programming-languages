# 15. Böngészős demó Gradióval

## Cél

Olyan felületet adni a modellnek, amelyet programozói tudás nélkül is ki lehet próbálni: a felhasználó feltölt egy fotót, és látja a felismert betegséget a valószínűségekkel. A demó nem tölt be saját modellt, hanem a 10. lépés HTTP-szolgáltatását hívja. Így a demó, a mobilalkalmazás és minden más kliens ugyanazt a modellt, ugyanazt az előfeldolgozást és ugyanazt a bemenet-ellenőrzést használja.

## Felépítés

```text
böngésző  ──►  Gradio-demó (demo.py, 7860-as port)
                 │  POST /predict  (a feltöltött kép JPEG-ként)
                 ▼
               FastAPI-szolgáltatás (10. lépés, 8000-es port)  ──►  bab.onnx (09. lépés)
```

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| [Gradio](https://www.gradio.app/) | Python-könyvtár, amely néhány sorból webes felületet készít egy függvény köré (Apache-2.0) |
| `gr.Blocks` | A felület elrendezése: sorok, oszlopok, bemeneti és kimeneti elemek |
| `gr.Label` | Osztályozási eredmény kijelzése valószínűségi sávokkal |
| `gr.Error` | A felhasználónak szóló hibaüzenet; a felületen felugró ablakként jelenik meg |
| `gradio_client` | A Gradio minden felülethez API-t is ad; ezzel a csomaggal programból hívható |

## Mit csinál a kód, és miért?

* **[`demo.py`](demo.py):**
  * A `felismer` függvény a feltöltött képet JPEG-ként továbbküldi a `/predict` végpontnak, a válasz osztályneveit magyarra fordítja, és a `gr.Label` elemnek adja.
  * Ha a legjobb valószínűség 70% alatt van (a 07. lépés küszöbe), a válasz mellé azt írja, hogy a képet érdemes szakértőnek is megnéznie.
  * A szolgáltatás hibáit (nem elérhető, túl nagy fájl, nem kép) érthető `gr.Error` üzenetté alakítja.
  * A `GRADIO_ANALYTICS_ENABLED=False` kikapcsolja a Gradio használati statisztikáját, a `server_name="127.0.0.1"` pedig csak a saját gépről engedi elérni a demót. A `share=True` nyilvános linket adna a Gradio szerverein keresztül; azt csak akkor használd, ha tényleg meg akarod osztani.
  * A [`peldak/`](peldak/) mappa három tesztképe (osztályonként egy) egy kattintással kipróbálható. A képek a [beans](https://huggingface.co/datasets/AI-Lab-Makerere/beans) adatkészlet teszthalmazából valók (MIT-licenc).
* **[`kliens.py`](kliens.py):** a demót programból hívja a `gradio_client`-tel. Ugyanígy hívható bármely Gradio-alkalmazás, a Hugging Face Spaces-en futók is.

## Futtatás

A Gradio a közös környezetben van (`requirements.txt`). Két terminál kell; először a szolgáltatás (a 09. lépés `bab.onnx`-ét használja):

```bash
cd learning-ai/10-kiszolgalas
../.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
```

Utána a demó:

```bash
cd learning-ai/15-bongeszos-demo
../.venv/bin/python demo.py
```

A felület a `http://127.0.0.1:7860` címen érhető el. Programból (egy harmadik terminálban):

```bash
../.venv/bin/python kliens.py peldak/egeszseges.jpg peldak/babrozsda.jpg peldak/foltossag.jpg ../adat/babok/test/angular_leaf_spot/0038.jpg
```

## Kimenet

A felület egy babrozsdás példaképpel:

![A Gradio-demó: feltöltött babrozsdás levél, a jóslat 100% babrozsda](kepernyokep.jpg)

A `kliens.py` kimenete (a negyedik kép a 13. lépés egyik tévedése):

```text
egeszseges.jpg   egészséges 0.954, babrozsda 0.037, szögletes levélfoltosság 0.008
                 A modell szerint: **egészséges** (95%).
babrozsda.jpg    babrozsda 0.998, szögletes levélfoltosság 0.001, egészséges 0.000
                 A modell szerint: **babrozsda** (100%).
foltossag.jpg    szögletes levélfoltosság 0.898, babrozsda 0.101, egészséges 0.002
                 A modell szerint: **szögletes levélfoltosság** (90%).
0038.jpg         babrozsda 0.498, szögletes levélfoltosság 0.497, egészséges 0.005
                 Bizonytalan (50%): ezt a képet érdemes szakértőnek is megnéznie.
```

Ha a szolgáltatás nem fut, a demó ezt mondja (a böngészőben felugró hibaüzenetként, a kliensben kivételként):

```text
egeszseges.jpg   hiba: A szolgáltatás nem érhető el (http://127.0.0.1:8000). Fut a 10. lépés uvicornja?
```

## Mit tanultunk belőle?

* **A demó vékony réteg legyen.** Mivel a modell a szolgáltatásban van, a demó 55 sor, és nem kell hozzá sem PyTorch, sem ONNX Runtime. Ha a modell frissül, a demó változatlan marad.
* **A bizonytalanságot meg kell mutatni.** A 0038.jpg-n a modell 49,8% és 49,7% között dönt; egy puszta „babrozsda” felirat hamis biztonságot adna. A küszöb alatti üzenet a felhasználónak is jelzi, mikor ne bízzon a válaszban.
* **Ugyanaz a kép, kicsit más szám.** A 13. lépésben ugyanerre a képre a PyTorch-modell 52%-ot adott, a szolgáltatás 49,8%-ot. A szolgáltatás az ONNX-modellt futtatja NumPy-os és Pillow-s előfeldolgozással, a demó ráadásul JPEG-be újrakódolja a képet. Ezek apró eltérések, de a döntési határon álló képeknél megfordíthatják a jóslatot. Ezért ellenőrzi a 10. lépés tesztje, hogy a kiszolgáló előfeldolgozása ugyanazt adja-e, mint a tanításkori.
* **A hibát a felhasználó nyelvén kell kiírni.** Egy `ConnectError` a felhasználónak semmit sem mond, a „Fut a 10. lépés uvicornja?” igen.

## Gyakorló feladatok

1. Adj a demóhoz egy második kimenetet: a 13. lépés Grad-CAM-térképét. Ehhez a szolgáltatásnak is vissza kell adnia, vagy a demónak saját modellt kell betöltenie. Melyik a jobb tervezési döntés, és miért?
2. Írj egy pytestet a `felismer` függvényre, amely a `httpx.post`-ot `monkeypatch`-csel helyettesíti, így szolgáltatás nélkül is fut.
3. Tedd a demót és a szolgáltatást egy `docker compose` fájlba, két konténerként.

## Tovább

Ezzel a képfelismerő útja véget ért. A [második ív](../nyelvi-modell/) ugyanilyen lépésekben egy kis nyelvi modellt épít a nulláról.
