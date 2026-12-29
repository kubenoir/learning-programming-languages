# learning-ai: saját mesterségesintelligencia-modell nulláról

Lépésenként felépülő feladatsor: a gradiens-süllyedés kézzel írt NumPy-kódjától eljutunk egy saját, betanított, tesztelt, HTTP-n kiszolgált és konténerbe csomagolt képfelismerő modellig. A végén a modell egy ipari szerkezetű Python-projekt, amely konfigurációs fájlból tanít, követi a kísérleteket, exportál, és CI-ben ellenőrzött.

**A feladat:** babnövény-levelek fotóiról felismerni, hogy a levél egészséges, szögletes levélfoltosságos vagy babrozsdás. Valódi, gyakorlati probléma, nyílt adattal ([beans](https://huggingface.co/datasets/AI-Lab-Makerere/beans), MIT-licenc), és egy laptopon is végigcsinálható.

## A lépések

| Lépés | Mit tanulsz? | Eredmény |
| :---- | :---- | :---- |
| [01. Lineáris regresszió NumPy-jal](01-linearis-regresszio-numpy/) | Modell, veszteség, gradiens, tanulási ráta, tanító- és teszthalmaz, skálázás | A gradiens-süllyedés megtalálja a pontos megoldást |
| [02. Neurális háló nulláról](02-neuralis-halo-numpy/) | Rétegek, aktiváció, visszaterjesztés kézzel, gradiensellenőrzés | Görbe döntési határ, 94,5% |
| [03. PyTorch-alapok](03-pytorch-alapok/) | Tenzor, automatikus deriválás, `nn.Module`, optimalizáló, `DataLoader`, mentés | Ugyanaz a háló PyTorch-ban |
| [04. Valódi képadat](04-adatok/) | Adatkészlet letöltése, rendezése, felfedezése; normalizálás; adatbővítés | 1295 kép, 3 osztály |
| [05. Saját CNN nulláról](05-sajat-cnn/) | Konvolúció, pooling, BatchNorm, Dropout, tanulásiráta-ütemezés, a legjobb modell kiválasztása | Saját modell: 90,6% |
| [06. Transzfer tanulás](06-transzfer-tanulas/) | Előtanított modell, befagyasztás, finomhangolás | Finomhangolt ResNet-18: 96,1% |
| [07. Kiértékelés](07-kiertekeles/) | Precizitás, felidézés, tévesztési mátrix, hibaelemzés, magabiztossági küszöb | Hol és miért téved a modell |
| [08. Kísérletkövetés](08-kiserletkovetes/) | MLflow: paraméterek, mérések, adat- és kódverzió, modellfájlok | Visszakereshető, összevethető futások |
| [09. Exportálás ONNX-be](09-exportalas-onnx/) | Hordozható modellformátum, ellenőrzés, INT8-kvantálás | Negyedakkora, négyszer gyorsabb modell |
| [10. Kiszolgálás](10-kiszolgalas/) | FastAPI, bemenet-ellenőrzés, tanítás–kiszolgálás eltérés, tesztek, Dockerfile | Működő HTTP-szolgáltatás |
| [11. Ipari szerkezetű projekt](11-projekt/) | Csomagszerkezet, konfiguráció, CLI, tesztek modell nélkül, CI, modellkártya | A végleges, karbantartható projekt |
| [12. Hiperparaméter-keresés](12-hiperparameter-kereses/) | Optuna: keresési tér, TPE-mintavétel, korai leállítás; minden próba MLflow-ba naplózva | A legjobb beállítás a validáció alapján |
| [13. Megmagyarázhatóság](13-megmagyarazhatosag/) | Grad-CAM, kitakarásos próba, épségpróba véletlen súlyokkal | A modell a levélre néz, nem a háttérre |
| [14. Driftfigyelés](14-driftfigyeles/) | Adateltolódás, KS-próba, tartomány-osztályozó, magabiztosság címke nélkül | Melyik jel veszi észre a más fényviszonyokat |
| [15. Böngészős demó](15-bongeszos-demo/) | Gradio-felület a 10. lépés szolgáltatására; hibakezelés; programozott hívás | Bárki kipróbálhatja a modellt |

Az 01–03. lépés az elméletet építi fel apró példákon. A 04–07. lépés a saját modellt tanítja és értékeli. A 08–10. lépés abból, ami működik, használható szoftvert csinál. A 11. lépés mindezt egyetlen, az iparban szokásos szerkezetű projektbe szervezi. A 12–15. lépés a kész modell körüli munka: jobb beállítások keresése, a döntések megértése, az éles adat figyelése és egy kipróbálható felület.

## Előfeltételek

* Python 3.14 (a feladatsort ezzel futtattuk), alapszintű Python-tudás.
* Egy laptop. GPU nem kötelező: Apple M-processzoron (`mps`) vagy NVIDIA GPU-n (`cuda`) gyorsabb, csak CPU-n a 05–06. lépés tanítása lényegesen lassabb.
* Kb. 5 GB szabad hely (PyTorch, adat, modellek).

## Telepítés

```bash
cd learning-ai
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

A lépések ugyanazt a környezetet használják, és ebből a mappából relatív úton érik el egymás kimenetét (például a 07. lépés az 05. és a 06. lépés modelljét). Ezért sorban kell őket futtatni. A 11. lépésnek saját környezete van (lásd ott). A 12–14. lépés a 06. és a 08. lépés kódját és modelljét, a 15. lépés a 10. lépés szolgáltatását használja.

A verziók rögzítettek ([`requirements.txt`](requirements.txt)). Minden README-ben a valódi futás kimenete szerepel, egy Apple M-processzoros Macen, Python 3.14.10-zel és PyTorch 2.15.0-val. Más gépen a számok kicsit eltérhetnek (a GPU-s számítás nem teljesen determinisztikus), a tendenciák nem.

## Mit nem verziózunk?

Az adat (`adat/`), a betanított modellek (`*.pt`, `*.onnx`), a kísérletkövető adatbázis és a futási naplók a [`.gitignore`](.gitignore)-ban vannak. Ezek nagyok, és a szkriptek újra előállítják őket. Az ábrák (`.png`, `.jpg`) a repóban vannak, mert a README-k mutatják őket.

## Második ív: nyelvi modell

A [`nyelvi-modell/`](nyelvi-modell/) mappa ugyanebben a formában, nyolc lépésben egy kis, magyarul író GPT-t épít a nulláról: tanítóadat, bigram, tokenizáló, figyelem, előtanítás, szöveggenerálás, kiértékelés, utótanítás.

## Hová tovább?

* Több adat és nagyobb felbontás; más architektúrák (EfficientNet, ConvNeXt, ViT) a timm-ből.
* Adatverziózás (DVC) és modellregiszter (MLflow Model Registry).
* A 14. lépés driftfigyelése élesben, a szolgáltatás naplóiból, Evidentlyvel vagy NannyML-lel.
* Futtatás telefonon (ONNX Runtime Mobile, ExecuTorch, Core ML).
