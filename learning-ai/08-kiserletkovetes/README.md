# 08. Kísérletkövetés MLflow-val

## Cél

Rendet tenni a kísérletekben. Eddig minden futás eredménye csak a terminálban jelent meg: néhány próbálkozás után már nem tudni, melyik modell melyik beállítással, melyik adaton és melyik kódváltozattal készült. A kísérletkövető ezt automatikusan rögzíti, így a futások összevethetők, és bármelyik modell visszavezethető a keletkezésére.

## Miért MLflow?

Az [MLflow](https://mlflow.org/) a legelterjedtebb nyílt forrású kísérletkövető és modellkezelő eszköz (Apache-2.0). Helyben, egy SQLite-fájllal is működik, csapatban pedig egy közös MLflow-szerverre kapcsolható át, a kód változtatása nélkül. Hasonló eszközök: Weights & Biases (felhőszolgáltatás), Neptune, ClearML, Trackio.

## Mit rögzítünk egy futásról?

| Mit? | Miért? | A kódban |
| :---- | :---- | :---- |
| Paraméterek | Mivel tanítottunk (architektúra, tanulási ráta, korszakok, kötegméret, véletlen mag) | `mlflow.log_params(vars(beall))` |
| Adatverzió | Melyik adaton; ha egy kép változik, az ujjlenyomat is | `adat_verzio()`: a fájlnevek és -méretek kivonata |
| Kódverzió | Melyik commit kódjával | `git rev-parse --short HEAD` |
| Környezet | Melyik eszközön, milyen könyvtárverziókkal | `eszkoz`, `torch`, `timm` |
| Mérések korszakonként | Hogyan haladt a tanulás | `mlflow.log_metrics(..., step=korszak)` |
| Végső eredmény | Legjobb validációs és teszt pontosság, tanítási idő | `legjobb_valid_pontossag`, `teszt_pontossag` |
| Modellfájl | Maga a modell, a futáshoz csatolva | `mlflow.log_artifact("modell.pt")` |

## Mit csinál a kód, és miért?

* **[`tanit.py`](tanit.py):**
  * A 06. lépés teljes finomhangolása, de a beállítások parancssori argumentumok (`--lr`, `--korszakok`, ...), nem a kódba írt konstansok. Így egy új kísérlethez nem kell a kódot módosítani.
  * A futás egy `mlflow.start_run()` blokkban fut. A követő adatbázis a lépés mappájában lévő `mlflow.db` SQLite-fájl, a modellfájlok az `mlruns/` mappába kerülnek.
* **[`osszevet.py`](osszevet.py):** az `mlflow.search_runs` lekérdezéssel táblázatba gyűjti a futásokat, validációs pontosság szerint rendezve, és megmondja, melyik futás modelljét választanánk.

A kísérlet: ugyanaz a modell három tanulási rátával (10⁻³, 3·10⁻⁴, 10⁻⁴), egyenként 4 korszakig.

## Futtatás

```bash
cd learning-ai/08-kiserletkovetes
for lr in 1e-3 3e-4 1e-4; do ../.venv/bin/python tanit.py --lr $lr --korszakok 4; done
../.venv/bin/python osszevet.py
```

A futások böngészőben is átnézhetők és grafikonon összevethetők:

```bash
../.venv/bin/mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```

majd a `http://127.0.0.1:5000` címen az `babfelismero` kísérlet.

## Kimenet

```text
lr=0.001: legjobb validációs 0.970, teszt 0.977, 130 s
lr=0.0003: legjobb validációs 0.910, teszt 0.875, 138 s
lr=0.0001: legjobb validációs 0.850, teszt 0.797, 125 s
    futás     lr korszak         adat     kód  valid  teszt  idő (s)
 lr=0.001  0.001       4 e3aac9e4bd31 e6c2404   0.97  0.977  129.796
lr=0.0003 0.0003       4 e3aac9e4bd31 e6c2404   0.91  0.875  137.512
lr=0.0001 0.0001       4 e3aac9e4bd31 e6c2404   0.85  0.797  124.812

A validáció alapján választott futás: lr=0.001 (azonosító e92d09a0…)
A modellfájlja: mlruns/1/e92d09a01c3342c593d174d2093e6977/artifacts/modell.pt
```

> Az MLflow 3 minden híváskor egy `mlflow.agent.hint` üzenetet írt ki a naplóba. A szkriptek ezt a `MLFLOW_DISABLE_AGENT_HINT=1` környezeti változóval kapcsolják ki.

## Mit tanultunk belőle?

* **A tanulási ráta a legfontosabb hiperparaméter.** Rövid, 4 korszakos tanításnál a 10⁻³ a legjobb (97,7%), a 10⁻⁴ túl lassan tanul (79,7%). A 06. lépés 3·10⁻⁴-e 8 korszakkal 96,1%-ot adott; rövidebb tanításhoz nagyobb ráta kell. Ez az eredmény a 11. lépés alapbeállítása lett.
* **A választás a validáción történik, a tesztet csak jelentjük.** A táblázatból a teszt alapján is választhatnánk, de akkor a teszt is a modellválasztás része lenne, és már nem lenne független becslés.
* **Minden futás visszavezethető.** Mindhárom futásnál látszik, hogy ugyanazon az adaton (`e3aac9e4bd31`) és ugyanazzal a kóddal (`e6c2404`) készült; ha valaki később megváltoztatja az adatot, a futások azonnal megkülönböztethetők.
* **Egy futás nem bizonyíték.** Más véletlen maggal a számok néhány százalékot mozoghatnak. Komoly döntéshez minden beállítást több maggal kell futtatni (`--mag 1`, `--mag 2`, ...), és az átlagot nézni.

## Gyakorló feladatok

1. Futtasd a legjobb beállítást három különböző maggal. Mekkora a szórás?
2. Adj hozzá egy `--architektura` kísérletet (például `efficientnet_b0.ra_in1k`), és vesd össze az MLflow felületén.
3. Az MLflow Model Registry-vel regisztráld a legjobb modellt `babfelismero` néven, és adj neki „champion” aliast.

## Tovább

A legjobb modell megvan. A [09. lépésben](../09-exportalas-onnx/) hordozható formátumba exportáljuk.
