# 12. Hiperparaméter-keresés Optunával, MLflow-ba naplózva

## Cél

A 08. lépésben kézzel próbáltunk ki három tanulási rátát. A hiperparaméterek (tanulási ráta, súlycsökkentés, kötegméret, címkesimítás) együtt hatnak, és kézzel nem lehet végigpróbálni a kombinációikat. Ebben a lépésben egy keresőalgoritmus választja ki, mit próbáljon legközelebb, a reménytelen próbákat korán leállítja, és minden próba a 08. lépés MLflow-kísérletébe kerül. A végén azt is megnézzük, megérte-e.

## Miért Optuna?

Az [Optuna](https://optuna.org/) a legelterjedtebb nyílt forrású Python-könyvtár hiperparaméter-keresésre (MIT-licenc). A keresési teret Python-kódban, a célfüggvényen belül kell leírni, és a próbák közben jelenthetik a részeredményüket, így a gyengék korán leállíthatók. Hasonló eszközök: Ray Tune (elosztott keresés), Hyperopt, a scikit-learn `RandomizedSearchCV`-je, a felhőszolgáltatók saját keresői.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Próba (*trial*) | Egy tanítás egy beállítással | `cel(proba)` |
| Tanulmány (*study*) | A keresés: próbák sorozata egy célra | `optuna.create_study(direction="maximize")` |
| Keresési tér | Mely értékek közül választhat | `suggest_float(..., log=True)`, `suggest_categorical` |
| TPE-mintavevő | Az eddigi jó és rossz próbák eloszlásából becsli, hol érdemes keresni (Bergstra és mtsai, 2011) | `TPESampler(seed=0)` |
| Korai leállítás (*pruning*) | Ha egy próba egy korszak után a korábbiak mediánja alatt van, leállítjuk | `MedianPruner`, `proba.report`, `proba.should_prune` |
| Beágyazott futás (*nested run*) | Az MLflow-ban a keresés egy szülőfutás, a próbák a gyerekei | `mlflow.start_run(nested=True)` |

## Mit csinál a kód, és miért?

* **[`kereses.py`](kereses.py):**
  * A 08. lépés `tanit.py`-jából importálja az adatbetöltést, az adatbővítést, a pontosságmérést, valamint az adat- és kódverziót, így a két lépés ugyanazt méri.
  * Keresési tér: tanulási ráta 10⁻⁴ és 3·10⁻³ között (logaritmikus skálán), súlycsökkentés 10⁻⁵ és 10⁻¹ között (logaritmikus), kötegméret 16, 32 vagy 64, címkesimítás 0 és 0,2 között. Minden próba 3 korszak.
  * Korai leállítás: az első 4 próba mindig végigfut (ezekből lesz a medián), utána minden próba minden korszak után összeveti magát a korábbi próbák ugyanazon korszakbeli mediánjával.
  * A választás a validáción történik; a legjobb beállítást a végén újratanítja, és csak ekkor méri a teszthalmazon. Összevetésül a 08. lépés legjobb kézi beállítását (lr = 10⁻³) is betanítja 3 korszakig.
* **[`osszevet.py`](osszevet.py):** az MLflow-ból kérdezi le a legutóbbi keresést: a próbák állapotát és eredményét.

## Futtatás

```bash
cd learning-ai/12-hiperparameter-kereses
../.venv/bin/python kereses.py --probak 12
../.venv/bin/python osszevet.py
```

Apple M-processzoron kb. 20 perc. Az MLflow-felületen (lásd a 08. lépést) az `optuna-kereses` futás alatt jelennek meg a próbák.

## Kimenet

```text
próba       lr  w. decay köteg l. smooth   valid  állapot
    0  6.5e-04   7.3e-03    16     0.129   0.977  complete
    1  4.4e-04   3.7e-02    16     0.106   0.977  complete
    2  6.9e-04   5.0e-02    32     0.167   0.970  complete
    3  1.4e-03   3.0e-02    16     0.156   0.962  complete
    4  1.5e-04   3.6e-03    32     0.083   0.759  pruned
    5  2.5e-04   1.3e-02    32     0.124   0.835  pruned
    6  8.0e-04   2.9e-03    16     0.087   0.970  pruned
    7  1.1e-03   1.7e-05    32     0.026   0.857  pruned
    8  2.9e-04   2.8e-04    64     0.020   0.782  pruned
    9  2.0e-04   4.4e-05    16     0.049   0.865  pruned
   10  2.8e-03   2.2e-03    16     0.064   0.932  pruned
   11  5.5e-04   2.4e-02    64     0.089   0.857  pruned

12 próba, ebből 8 korán leállítva; 985 s
Legjobb beállítás (validáció 0.977): {'lr': 0.0006466422717414558, 'weight_decay': 0.007257005721594277, 'koteg': 16, 'label_smoothing': 0.12917882261333122}
Optuna legjobbja:        validáció 0.977, teszt 0.953
A 08. lépés beállítása:  validáció 0.962, teszt 0.961  (lr=1e-3, 3 korszak)
```

A leállított próbáknál a „valid” oszlop az utolsó mért korszak értéke. Az `osszevet.py` kimenete:

```text
Szülőfutás: 3320ae8e…, állapot FINISHED, teszt 0.953
status
FINISHED    5
KILLED      8
               futás  állapot      lr  utolsó valid  legjobb valid
             próba 0 FINISHED 6.5e-04         0.962          0.977
             próba 1 FINISHED 4.4e-04         0.940          0.977
             próba 2 FINISHED 6.9e-04         0.962          0.970
             próba 3 FINISHED 1.4e-03         0.962          0.962
             próba 4   KILLED 1.5e-04         0.759            NaN
             próba 5   KILLED 2.5e-04         0.835            NaN
             próba 6   KILLED 8.0e-04         0.970            NaN
             próba 7   KILLED 1.1e-03         0.857            NaN
             próba 8   KILLED 2.9e-04         0.782            NaN
             próba 9   KILLED 2.0e-04         0.865            NaN
            próba 10   KILLED 2.8e-03         0.932            NaN
            próba 11   KILLED 5.5e-04         0.857            NaN
legjobb, újratanítva FINISHED 6.5e-04         0.962          0.977
```

## Egy valódi hiba: a leállított próbák „FAILED” állapotúak lettek

Az első változatban a próba így futott:

```python
with mlflow.start_run(run_name=f"próba {proba.number}", nested=True):
    ...
    legjobb, _ = tanit(**beall, proba=proba)   # ezen belül: raise optuna.TrialPruned()
```

A korai leállítás az Optunában kivétellel történik (`TrialPruned`). A kivétel kiszáll a `with` blokkból, és az MLflow minden kivétellel záruló futást `FAILED` állapotúnak jelöl. A felületen így a leállított próbák hibásnak látszottak, és egy valódi hiba (például elfogyó memória) megkülönböztethetetlen lett volna tőlük. A javított változat a futást kézzel zárja: a leállított próba `KILLED`, a valódi hiba `FAILED`, a többi `FINISHED` (lásd fent).

## Mit tanultunk belőle?

* **A korai leállítás a számítás 40%-át megspórolja.** A 12 próbából 8-at leállított, hatot már az első korszak után. Ezek főleg kis tanulási rátájú (1,5–2,9·10⁻⁴) vagy 64-es kötegű volt: kevesebb vagy kisebb frissítés, amely 3 korszak alatt nem ér célba. A 8 leállított próba összesen 10 korszakot futott a 24 helyett, így a keresés 22 korszak lett a 36 helyett.
* **A leállítás jó próbát is kidobhat.** A 6. próba a második korszakban 97,0%-on állt, de a korábbi próbák mediánja ott 97,4% volt, ezért leállította. A medián-szabály a „biztosan rosszat” jól szűri, a „majdnem a legjobbat” nem.
* **A validáción nyert, a teszten vesztett.** Az Optuna legjobbja a validáción 97,7%-ot ért el a kézi beállítás 96,2%-ával szemben, a teszten viszont 95,3%-ot a 96,1%-kal szemben. A validációs halmaz 133 kép: a 97,7% és a 96,2% között két kép a különbség, a teszten egy. Tizenkét próbából a legjobbat választani azt is jelenti, hogy azt választjuk, amelyiknek a legjobban kedvezett a véletlen. Ez a túlillesztés a validációs halmazra.
* **Mit tennénk másképp?** Kis adatnál a keresés helyett vagy mellett több mag és keresztvalidáció kell. A kézi 10⁻³ már jó beállítás volt, és a keresés nem talált nála jobbat. A keresés nagyobb adaton és sok, egymással kölcsönható paraméternél éri meg.
* **Az `n_warmup_steps=1` itt semmit sem késleltet.** Az Optuna dokumentációja szerint a legkorábbi leállítás a `step == n_warmup_steps` lépésnél van; mivel a korszakokat 1-től számozzuk, már az első korszak után lehet leállítani. Ha legalább két korszakot végig akarunk futtatni, `n_warmup_steps=2` kell.

## Gyakorló feladatok

1. Futtasd a keresést 3 különböző maggal (`TPESampler(seed=...)`). Ugyanazt a beállítást találja?
2. Állítsd `n_warmup_steps=2`-re. Hány próbát állít le, és jobb lesz-e a legjobb validációs eredmény?
3. Cseréld a célfüggvényt 5-szörös keresztvalidációra a tanító- és a validációs halmaz együttesén. Mennyivel lassabb, és jobban egyezik-e a teszttel?

## Tovább

A [13. lépésben](../13-megmagyarazhatosag/) megnézzük, a kép mely része alapján dönt a modell.
