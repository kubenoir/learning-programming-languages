# 10. Kiszolgálás: HTTP-szolgáltatás, tesztek, konténer

## Cél

A modellt más programok számára elérhetővé tenni: egy HTTP-szolgáltatás képet fogad, és visszaadja a felismert osztályt a valószínűségekkel. Mellé tesztek kerülnek, amelyek a legfontosabb hibalehetőséget is ellenőrzik, és egy konténerkép, amellyel bárhol futtatható.

## Felépítés

```text
kliens (curl, mobilalkalmazás, másik szolgáltatás)
  │  POST /predict  (multipart képfeltöltés)
  ▼
FastAPI-alkalmazás (app.py)
  ├─ ellenőrzés: méret ≤ 10 MB, valóban kép-e
  ├─ előfeldolgozás NumPy-jal és Pillow-val (ugyanaz, mint tanításkor)
  ├─ ONNX Runtime: bab.onnx  (09. lépés)
  └─ softmax → {"osztaly": ..., "valoszinusegek": {...}}
```

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| [FastAPI](https://fastapi.tiangolo.com/) | Python webes keretrendszer; a típusjelölésekből ellenőrzést és OpenAPI-dokumentációt készít |
| Uvicorn | A FastAPI-alkalmazást futtató ASGI-szerver |
| `/health` végpont | Élőség-ellenőrzés: a konténer-futtató és a terheléselosztó ezt kérdezi |
| Tanítás–kiszolgálás eltérés (*training–serving skew*) | Ha a kiszolgáló másképp készíti elő a bemenetet, mint a tanítás, a modell csendben rosszabbul működik |
| Konténerkép | Az alkalmazás és minden függősége egy csomagban, amely bárhol ugyanúgy fut |

## Mit csinál a kód, és miért?

**[`app.py`](app.py):**

* **Betöltés induláskor.** A modellt és a `bab.json`-t egyszer, induláskor tölti be, nem kérésenként. A modell helye környezeti változóval (`MODELL_MAPPA`, `MODELL_FAJL`) állítható, így ugyanaz a kód a fejlesztői gépen és a konténerben is fut, és az INT8-modellre is átkapcsolható.
* **Előfeldolgozás PyTorch nélkül.** Az `elofeldolgoz()` kézzel csinálja meg ugyanazt, mint a tanításkori `Resize(256) → CenterCrop(224) → ToTensor → Normalize` lánc. Így a szolgáltatásnak nem kell a több száz MB-os PyTorch, csak NumPy, Pillow és onnxruntime.
* **Bemenet-ellenőrzés.** A 10 MB-nál nagyobb feltöltést 413-mal, a nem képet 415-tel utasítja el, érthető hibaüzenettel. Egy nyilvános végpontnak minden bemenetet gyanúsnak kell tekintenie.
* **Válasz.** A legvalószínűbb osztály és mindhárom osztály valószínűsége. A valószínűségek alapján a kliens dönthet úgy, hogy bizonytalan esetben új fotót kér (lásd a 07. lépés küszöbét).

**[`test_app.py`](test_app.py)** (pytest, a FastAPI `TestClient`-jével, szerverindítás nélkül):

* `test_elofeldolgozas_egyezik_a_tanitasival`: a legfontosabb teszt. Összeveti a kézzel írt NumPy-előfeldolgozást a tanításkori torchvision-lánccal. Ha valaki egyszer megváltoztatja az egyiket, a másikat nem, ez a teszt elbukik, mielőtt a hiba élesbe kerülne. A tűréshatár 0,05, mert a Pillow és a torchvision átméretezése nem bitre azonos.
* A többi teszt: `/health`, jóslat mindhárom osztály egy-egy valódi képére, a nem kép és a túl nagy fájl elutasítása.

**[`Dockerfile`](Dockerfile)** és [`requirements.txt`](requirements.txt):

* Csak a kiszolgáláshoz szükséges csomagokat telepíti, PyTorch nélkül.
* Nem rootként fut (`USER szolgaltatas`), és van benne `HEALTHCHECK`.
* A konténer a modellfájlt a 09. lépés mappájából másolja be.

## Futtatás

```bash
cd learning-ai/10-kiszolgalas
../.venv/bin/python -m pytest -q test_app.py
../.venv/bin/uvicorn app:app --port 8000
```

Egy másik terminálban:

```bash
curl -s http://127.0.0.1:8000/health
curl -s -F "fajl=@../adat/babok/test/bean_rust/0050.jpg" http://127.0.0.1:8000/predict
```

A böngészőben a `http://127.0.0.1:8000/docs` címen a FastAPI automatikus, kipróbálható API-dokumentációja érhető el.

Konténerben (a `learning-ai` mappából, a 09. lépés után):

```bash
docker build -f 10-kiszolgalas/Dockerfile -t babfelismero:1.0 .
docker run --rm -p 8000:8000 babfelismero:1.0
```

## Kimenet

A tesztek:

```text
.......                                                                  [100%]
7 passed in 4.53s
```

A szolgáltatás hívása (a szerver a 8765-ös porton futott):

```text
$ curl -s http://127.0.0.1:8765/health
{"allapot":"ok","modell":"bab.onnx"}
$ curl -s -F "fajl=@../adat/babok/test/bean_rust/0050.jpg" http://127.0.0.1:8765/predict
{"osztaly":"bean_rust","valoszinusegek":{"angular_leaf_spot":0.1915,"bean_rust":0.8071,"healthy":0.0014}}
$ curl -s -F "fajl=@app.py" http://127.0.0.1:8765/predict
{"detail":"A feltöltött fájl nem kép."}
```

> **Megjegyzés:** a konténerkép építését a feladatsor írásakor nem futtattuk le, mert a gépen nem futott Docker-démon. A `Dockerfile` a fenti, kipróbált alkalmazást és függőségeket csomagolja.

## Mit tanultunk belőle?

* **A modell egy szoftverkomponens lett:** HTTP-n hívható, a bemenetét ellenőrzi, a hibákat érthetően jelzi, és tesztek védik.
* **A legveszélyesebb hiba csendes:** ha a kiszolgáló előfeldolgozása eltér a tanításétól, a szolgáltatás hibátlanul fut, csak rosszabbul ismer fel. Ezt csak egy célzott teszt fogja meg.
* **A kiszolgáláshoz nem kell a tanítókörnyezet.** A PyTorch nélküli konténer kisebb, gyorsabban indul, és kevesebb függőség kevesebb sebezhetőséget jelent.
* **A példa babrozsdás levelet 81%-os magabiztossággal ismerte fel**, 19%-kal szögletes levélfoltosságot is valószínűnek tart: a 07. lépés szerint ez a két betegség keveredik a leggyakrabban.

## Gyakorló feladatok

1. Indítsd a szolgáltatást az INT8-modellel: `MODELL_FAJL=bab_int8.onnx ../.venv/bin/uvicorn app:app`. Mérd meg a válaszidőt mindkét modellel.
2. Írj egy `/predict-batch` végpontot, amely több képet fogad, és egyetlen modellhívással dolgozza fel őket (a modell kötegmérete dinamikus).
3. Írj tesztet arra, hogy egy PNG- és egy fekete-fehér kép is helyesen feldolgozódik.

## Tovább

Az eddigi lépések külön szkriptek voltak, sok ismétlődő kóddal. A [11. lépés](../11-projekt/) ezt egyetlen, ipari szerkezetű Python-projektté szervezi.
