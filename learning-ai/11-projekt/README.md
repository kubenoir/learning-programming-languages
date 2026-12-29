# 11. Ipari szerkezetű projekt: babfelismero

## Cél

Az 01–10. lépés külön szkriptjeiből egyetlen, karbantartható Python-projektet építeni úgy, ahogy egy csapat egy éles gépi tanulási rendszert szervezne:

* telepíthető csomag;
* konfigurációs fájlból vezérelt tanítás;
* parancssori eszközök;
* modell és adat nélkül is futó tesztek;
* kódstílus-ellenőrzés és CI;
* konténerkép;
* modellkártya.

## Miért kell átszervezni?

Az eddigi lépésekben ugyanaz a kód (transzformációk, modell, pontosságmérés) négy-öt helyen ismétlődött. Ha egyszer megváltozik az előfeldolgozás, mindenhol át kell írni, és ha egy helyen kimarad, a modell csendben rosszul működik (lásd a 10. lépés tanítás–kiszolgálás eltérését). Egy projektben minden fogalomnak egy helye van, és tesztek védik.

## Szerkezet

```text
11-projekt/
├── pyproject.toml            csomagleírás, rögzített függőségek, parancsok, pytest- és ruff-beállítás
├── Makefile                  a gyakori parancsok (make tanit, make teszt, ...)
├── Dockerfile                kétlépcsős, PyTorch nélküli kiszolgáló konténerkép
├── MODEL_CARD.md             modellkártya: rendeltetés, adat, eredmények, korlátok
├── konfig/
│   └── alap.toml             a tanítás beállításai
├── src/babfelismero/
│   ├── __init__.py           verzió és a normalizálás konstansai (egy helyen!)
│   ├── konfig.py             TOML → típusos adatosztályok
│   ├── adat.py               letöltés, adatverzió, transzformációk, adatbetöltők
│   ├── modell.py             BabCNN és timm-modellek, mentés és betöltés metaadatokkal
│   ├── tanitas.py            tanítóciklus, MLflow-követés, legjobb állapot mentése
│   ├── ertekeles.py          osztályonkénti mérés, tévesztési mátrix (a modellkártyához)
│   ├── export.py             ONNX-export ellenőrzéssel és metaadatokkal
│   ├── elofeldolgozas.py     PyTorch nélküli előfeldolgozás a kiszolgáláshoz
│   └── api.py                FastAPI-szolgáltatás
└── tests/
    ├── conftest.py           apró, kézzel összerakott ONNX-modell és szintetikus kép
    ├── test_konfig.py
    ├── test_elofeldolgozas.py   kiszolgálás = tanítás előfeldolgozása
    ├── test_modell.py           kimeneti alak, mentés–betöltés, metaadat-regresszió
    └── test_api.py              végpontok, hibás bemenetek
```

A CI-folyamat a repó gyökerében van: [`.github/workflows/learning-ai.yml`](../../.github/workflows/learning-ai.yml).

## Az ipari gyakorlatok, és hol vannak a projektben

| Gyakorlat | Miért? | Hol? |
| :---- | :---- | :---- |
| `src/` elrendezés, `pyproject.toml` | A csomag telepítve fut, nem a munkamappából; a tesztek a telepített csomagot tesztelik | `src/babfelismero/`, `pyproject.toml` |
| Rögzített függőségek, opcionális csoportok | Megismételhető környezet; a kiszolgálóhoz nem kell a PyTorch | `dependencies`, `[tanitas]`, `[dev]` |
| Konfiguráció kódon kívül | Új kísérlethez nem kell kódot módosítani; a konfiguráció verziózható és naplózható | `konfig/alap.toml`, `konfig.py` |
| Parancssori belépési pontok | Egységes, dokumentált indítás | `babfelismero-adat`, `-tanit`, `-ertekel`, `-export` |
| Adat- és kódverzió a modellben | Minden modell visszavezethető | `adat.verzio()`, `tanitas.git_verzio()`, `/health` |
| Kísérletkövetés | Összevethető futások | MLflow a `tanitas.py`-ban |
| Exportkori ellenőrzés | A hibás export ne jusson tovább | `export.py`: eltérés > 10⁻³ esetén hiba |
| Tesztek modell és adat nélkül | A CI gyors, és nem függ GPU-tól vagy letöltéstől | `conftest.py`: mini ONNX-modell, szintetikus kép |
| Kódstílus, statikus ellenőrzés | Egységes kód, gyakori hibák korai kiszűrése | `ruff check`, `ruff format` |
| CI | Minden változtatás után automatikus ellenőrzés | GitHub Actions |
| Kétlépcsős, nem root konténer | Kis kép, kevesebb támadási felület | `Dockerfile` |
| Modellkártya | A felhasználók tudják, mire való és hol gyenge a modell | `MODEL_CARD.md` |

## Futtatás

```bash
cd learning-ai/11-projekt
make telepit          # saját .venv, a csomag szerkeszthető telepítése tanító- és fejlesztői függőségekkel
make adat             # ha a 04. lépés még nem töltötte le (../adat/babok)
make ellenoriz teszt  # ruff és pytest
make tanit            # tanítás a konfig/alap.toml alapján → kimenet/modell.pt
make ertekel          # → kimenet/ertekeles.json
make export           # → kimenet/modell.onnx, kimenet/modell.json
make kiszolgal        # http://127.0.0.1:8000
make kontener         # konténerkép (Docker kell hozzá)
```

## Kimenet

**Ellenőrzés és tesztek** (`make ellenoriz teszt`):

```text
All checks passed!
16 files already formatted
...............                                                          [100%]
15 passed in 4.20s
```

Csak a kiszolgáló- és fejlesztői függőségekkel (`pip install -e ".[dev]"`, PyTorch nélkül) a PyTorch-ot igénylő tesztek kimaradnak, a többi lefut:

```text
SKIPPED [1] tests/test_modell.py:3: could not import 'torch': No module named 'torch'
SKIPPED [1] tests/test_elofeldolgozas.py:15: could not import 'torchvision': No module named 'torchvision'
10 passed, 2 skipped, 1 warning in 2.19s
```

**Tanítás** (`make tanit`):

```text
resnet18.a1_in1k: 11,178,051 paraméter, eszköz: mps, adatverzió: e3aac9e4bd31
korszak 1: tanító veszteség 0.635, validációs pontosság 0.767, eltelt 16 s
korszak 2: tanító veszteség 0.254, validációs pontosság 0.872, eltelt 22 s
korszak 3: tanító veszteség 0.169, validációs pontosság 0.932, eltelt 27 s
korszak 4: tanító veszteség 0.167, validációs pontosság 0.977, eltelt 32 s
korszak 5: tanító veszteség 0.105, validációs pontosság 0.962, eltelt 37 s
korszak 6: tanító veszteség 0.082, validációs pontosság 0.992, eltelt 43 s
korszak 7: tanító veszteség 0.091, validációs pontosság 0.992, eltelt 48 s
korszak 8: tanító veszteség 0.073, validációs pontosság 0.992, eltelt 53 s
Legjobb validációs pontosság 0.992, teszt pontosság 0.961
```

**Kiértékelés** (`make ertekel`):

```text
                   precision    recall  f1-score   support

angular_leaf_spot      1.000     0.930     0.964        43
        bean_rust      0.896     1.000     0.945        43
          healthy      1.000     0.952     0.976        42

         accuracy                          0.961       128
        macro avg      0.965     0.961     0.962       128
     weighted avg      0.965     0.961     0.961       128

Tévesztési mátrix (sor: valódi, oszlop: jósolt):
  angular_leaf_spot  [40, 3, 0]
  bean_rust          [0, 43, 0]
  healthy            [0, 2, 40]
```

**Export** (`make export`):

```text
kimenet/modell.onnx: 44.8 MB, eltérés a PyTorchtól 3.9e-07
```

**Kiszolgálás** (a szerver a 8766-os porton futott):

```text
$ curl -s http://127.0.0.1:8766/health
{"allapot":"ok","architektura":"resnet18.a1_in1k","adat_verzio":"e3aac9e4bd31","kod_verzio":"e6c2404"}
$ curl -s -F "fajl=@../adat/babok/test/angular_leaf_spot/0001.jpg" http://127.0.0.1:8766/predict
{"osztaly":"angular_leaf_spot","valoszinusegek":{"angular_leaf_spot":0.9995,"bean_rust":0.0005,"healthy":0.0}}
$ curl -s -F "fajl=@../adat/babok/test/healthy/0100.jpg" http://127.0.0.1:8766/predict
{"osztaly":"healthy","valoszinusegek":{"angular_leaf_spot":0.0001,"bean_rust":0.0001,"healthy":0.9998}}
```

A `/health` válaszából látszik, melyik adaton és melyik commit kódjával készült a kiszolgált modell.

## Egy valódi hiba, amit a projektesítés hozott elő

Az első tanítás a 8. korszak után elszállt:

```text
_pickle.UnpicklingError: Weights only load failed. ...
WeightsUnpickler error: Unsupported global: GLOBAL torch.torch_version.TorchVersion was not an allowed global by default.
```

**Mi történt?**

* A modellfájlba a metaadatok közé a PyTorch verziója is bekerült (`"torch": torch.__version__`).
* Ez nem egyszerű szöveg, hanem `TorchVersion` objektum.
* A PyTorch 2.6 óta a `torch.load` alapból biztonságos módban (`weights_only=True`) tölt be, és ismeretlen Python-objektumot nem enged betölteni. Egy pickle-fájlba rejtett objektum betöltéskor kódot futtathatna.

**A javítás:**

* A `modell.ment()` minden metaadatot egyszerű típusra (szövegre vagy számra) alakít.
* Egy regressziós teszt (`test_metaadat_nem_akadalyozza_a_biztonsagos_betoltest`) gondoskodik róla, hogy ez ne forduljon elő újra.

A tanulság kettős:

* **ne kapcsold ki a biztonsági ellenőrzést** (`weights_only=False`), hanem tedd a mentést biztonságosan betölthetővé;
* **minden javított hibához írj tesztet.**

A konfigurációban is volt egy hiba: a relatív utak a konfigurációs fájl mappájához képest értendők, így az első változat `../adat` útja a projekt mappáján belül kereste az adatot. A `test_relativ_utak_a_konfighoz_kepest` teszt most rögzíti a helyes viselkedést.

## Mit tanultunk belőle?

* **A projekt ugyanazt a modellt adja, mint a szkriptek** (96,1%-os teszt pontosság), de most egy parancs (`make tanit`) állítja elő, konfigurációból, verziózva és követve.
* **A tesztek nem igényelnek modellt, adatot vagy GPU-t.** Egy kézzel összerakott, néhány bájtos ONNX-modellel és szintetikus képpel az API teljes útvonala tesztelhető. A CI így másodpercek alatt lefut.
* **A tanítás és a kiszolgálás közös konstansokból dolgozik** (`ATLAG`, `SZORAS` egyetlen helyen), és egy teszt ellenőrzi, hogy a két előfeldolgozás egyezik.
* **A validációs és a teszt eredmény eltérése (99,2% és 96,1%) itt is megjelenik**, ezért a modellkártya a teszt eredményt közli, és leírja az okát.
* **A modellkártya a modell része:** a rendeltetés és a korlátok leírása ugyanolyan fontos, mint a pontosság.

## Mi nem futott le?

* **Konténerkép:** a `make kontener` (Docker-építés) nem futott, mert a gépen nem futott Docker-démon.
* **GitHub Actions:** a CI-folyamat a repó feltöltése (push) után indul el; helyben ugyanazokat a parancsokat (`ruff check`, `ruff format --check`, `pytest`) futtattuk.

## Gyakorló feladatok

1. Készíts egy `konfig/babcnn.toml`-t a saját CNN-hez (`architektura = "babcnn"`, `elotanitott = false`, 24 korszak), és tanítsd be. Vesd össze az MLflow-ban.
2. Írj tesztet, amely ellenőrzi, hogy az `export.py` hibát dob, ha az ONNX-modell eltér a PyTorch-modelltől.
3. Add hozzá a 09. lépés INT8-kvantálását egy `babfelismero-kvantal` paranccsal, és a szolgáltatásban egy környezeti változóval lehessen választani.
4. Vezess be adatverziózást DVC-vel, és a `make tanit` előtt ellenőrizd, hogy az adat ujjlenyomata megegyezik-e a várt értékkel.

## Tovább

A projekt kész. A [12. lépésben](../12-hiperparameter-kereses/) a 08. lépés kísérletkövetésére építve automatikusan keresünk jobb beállításokat.
