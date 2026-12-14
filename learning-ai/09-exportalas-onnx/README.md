# 09. Exportálás ONNX-be és kvantálás

## Cél

A betanított modellt a tanítókörnyezettől független, hordozható formátumba menteni, ellenőrizni, hogy ugyanazt adja, és kisebbé, gyorsabbá tenni. A kiszolgáláshoz (10. lépés) így már nem kell PyTorch.

## Miért ONNX?

A `.pt` fájl a súlyokat tartalmazza, de a modell *kódja* (a `timm` könyvtár, a PyTorch adott verziója) is kell a futtatásához. Az [ONNX](https://onnx.ai/) (*Open Neural Network Exchange*) nyílt formátum: a számítási gráfot és a súlyokat együtt tárolja. A futtatásához elég az [ONNX Runtime](https://onnxruntime.ai/) (`onnxruntime`), amely sokkal kisebb a PyTorchnál, és szerveren, asztali gépen, mobilon és böngészőben is fut. Más nyelvekből (Java, C#, Go, JavaScript) is betölthető.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Export | A PyTorch-modell számítási gráfjának rögzítése egy mintabemenettel |
| Dinamikus dimenzió | A bemenet egy mérete (itt a kötegméret) futáskor változhat |
| Kvantálás | A 32 bites lebegőpontos számok helyett 8 bites egészek: negyedakkora modell, gyorsabb számítás |
| Statikus kvantálás | A súlyokon kívül a rétegek kimeneteit (aktivációit) is egészként számolja; ehhez kalibrációs képeken méri a tartományukat |
| Kalibráció | Néhány száz jellemző bemenet átfuttatása, hogy a kvantáló lássa a valós értéktartományokat |

## Mit csinál a kód, és miért?

A [`export.py`](export.py) lépései:

1. **Betöltés.** A 06. lépés finomhangolt ResNet-18-a (`bab_teljes.pt`).
2. **Exportálás.**
   * `torch.onnx.export` egy mintaképpel rögzíti a gráfot. A kötegméret dinamikus (1–64), így a kiszolgáló egyszerre több képet is küldhet.
   * Az `external_data=False` azt kéri, hogy a súlyok a `.onnx` fájlba kerüljenek, ne egy külön `.onnx.data` fájlba; így egyetlen fájlt kell telepíteni.
   * A modell mellé egy `bab.json` is készül az osztálynevekkel és az előfeldolgozás paramétereivel. A kiszolgálónak ezek is kellenek, és a modellel együtt kell verziózni őket.
3. **Ellenőrzés.** Ugyanarra a 8 véletlen bemenetre a PyTorch és az ONNX Runtime kimenetét veti össze. Ezt minden exportnál meg kell nézni: egy hibás export „működik”, csak rossz eredményt ad.
4. **INT8-kvantálás.**
   * Az ONNX Runtime statikus kvantálását használja, 100 tanítóképpel kalibrálva.
   * Előtte a `quant_pre_process` alakkövetkeztetést és gráfoptimalizálást végez, ahogy az ONNX Runtime ajánlja.
5. **Összevetés.** Méret, teszt pontosság és egy kép feldolgozási ideje CPU-n, a három változatra.

## Futtatás

```bash
cd learning-ai/09-exportalas-onnx
../.venv/bin/python export.py
```

## Kimenet

```text
bab.onnx: 44.8 MB; legnagyobb eltérés a PyTorchtól 8 képen: 2.8e-07

Modell                    Méret  Teszt pontosság  Idő/kép (CPU)
PyTorch (FP32)           44.8MB            0.961         7.4 ms
ONNX (FP32)              44.8MB            0.961         5.6 ms
ONNX (INT8)              11.3MB            0.938         1.7 ms
```

## Mit tanultunk belőle?

* **Az export pontos:** az eltérés 10⁻⁷ nagyságrendű, ez a lebegőpontos kerekítés szintje.
* **Az ONNX Runtime már lebegőpontosan is gyorsabb** (5,6 ms a PyTorch 7,4 ms-ával szemben), mert gráfoptimalizálást végez, és csak a futtatásra van kihegyezve.
* **Az INT8-változat negyedakkora és több mint négyszer gyorsabb**, de a pontossága 96,1%-ról 93,8%-ra csökkent: 3 képpel több a hiba. Hogy ez elfogadható-e, üzleti döntés: egy telefonon futó alkalmazásnál a sebesség és a méret fontosabb lehet, egy szerveren a pontosság.
* **A kvantálás után mindig újra kell mérni.** A pontosságcsökkenés modellenként és adatonként más; van, ahol semmi, van, ahol sok. Ha túl nagy, segíthet több kalibrációs kép, egyes rétegek lebegőpontosan hagyása, vagy kvantálás közbeni tanítás (*quantization-aware training*).
* **A modell önmagában nem elég:** az osztálynevek és az előfeldolgozás paraméterei nélkül a kiszolgáló nem tudná használni. Ezért mentjük a `bab.json`-t.

## Gyakorló feladatok

1. Exportáld az 05. lépés saját CNN-jét is, és mérd meg a sebességét. Gyorsabb, mint a ResNet-18?
2. Próbáld ki a dinamikus kvantálást (`quantize_dynamic`). Hogyan változik a méret, a pontosság és a sebesség?
3. Nyisd meg a `bab.onnx`-et a [Netron](https://netron.app/) nézegetővel, és keresd meg benne a rétegeket.

## Tovább

A [10. lépésben](../10-kiszolgalas/) a `bab.onnx`-et HTTP-szolgáltatásként tesszük elérhetővé.
