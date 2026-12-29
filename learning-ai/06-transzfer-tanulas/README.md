# 06. Transzfer tanulás: előtanított modell finomhangolása

## Cél

Megmutatni az ipari gyakorlat alapmódszerét: nem nulláról tanítunk, hanem egy nagy adatkészleten (ImageNet, 1,2 millió kép, 1000 osztály) **előtanított** hálót igazítunk a saját feladatunkhoz. A modell így is a mienk lesz: a mi adatunkon tanult, a mi osztályainkat ismeri, és mi rendelkezünk a súlyaival.

## Miért működik?

Az ImageNeten tanult háló korai rétegei általános dolgokat ismernek fel (élek, színek, textúrák, foltok), amelyek a babnövény-leveleken is hasznosak. Ezeket nem kell 1034 képből újra megtanulni; elég a feladatra jellemző részt hozzáigazítani.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Előtanított modell | Nagy adatkészleten már betanított háló, letölthető súlyokkal |
| Fej (*head*) | Az utolsó, osztályozó réteg; ezt mindig kicseréljük a saját osztályszámunkra |
| Gerinc (*backbone*) | A háló többi része, a jellemzők kinyerője |
| Befagyasztás | A súlyok tanulásának kikapcsolása (`requires_grad = False`) |
| Finomhangolás (*fine-tuning*) | Az előtanított súlyok továbbtanítása kis tanulási rátával |
| [timm](https://github.com/huggingface/pytorch-image-models) | A Hugging Face képmodell-könyvtára, több száz előtanított architektúrával |

A választott modell a `resnet18.a1_in1k`: a ResNet-18 architektúra (2015) a timm modern tanítási receptjével ImageNeten tanítva. Kicsi (11 millió paraméter), gyors, és CPU-n is jól fut, ezért jó kiindulópont.

## Mit csinál a kód, és miért?

A [`transzfer.py`](transzfer.py) két módban futtatható:

* **`fej` mód:** minden réteg befagyasztva, csak az új, 3 kimenetű fej tanul (1539 paraméter). Gyors és olcsó, de a gerinc „ImageNet-szemmel” néz, nem igazodik a levelekhez.
* **`teljes` mód:** minden réteg tanul, de a saját CNN-nél (05. lépés) háromszor kisebb tanulási rátával (3·10⁻⁴), hogy az előtanult tudás ne vesszen el az első lépésekben.

Minden más ugyanaz, mint az 05. lépésben (adatbővítés, AdamW, koszinuszos ütemezés, legjobb validációs állapot mentése), csak 8 korszakkal. A normalizálás az ImageNet-értékekkel történik, mert az előtanított súlyok ilyen bemenethez szoktak.

Az első futás letölti a súlyokat a Hugging Face Hubról (kb. 47 MB).

## Futtatás

```bash
cd learning-ai/06-transzfer-tanulas
../.venv/bin/python transzfer.py fej
../.venv/bin/python transzfer.py teljes
```

## Kimenet

```text
fej: 11,178,051 paraméter, ebből tanul 1,539
korszak 1: validációs pontosság 0.812, eltelt 31 s
korszak 2: validációs pontosság 0.842, eltelt 47 s
korszak 3: validációs pontosság 0.805, eltelt 62 s
korszak 4: validációs pontosság 0.789, eltelt 78 s
korszak 5: validációs pontosság 0.812, eltelt 93 s
korszak 6: validációs pontosság 0.827, eltelt 109 s
korszak 7: validációs pontosság 0.820, eltelt 124 s
korszak 8: validációs pontosság 0.789, eltelt 140 s
fej: teszt pontosság (a legjobb validációs állapottal): 0.828
teljes: 11,178,051 paraméter, ebből tanul 11,178,051
korszak 1: validációs pontosság 0.842, eltelt 36 s
korszak 2: validációs pontosság 0.872, eltelt 55 s
korszak 3: validációs pontosság 0.887, eltelt 75 s
korszak 4: validációs pontosság 0.970, eltelt 94 s
korszak 5: validációs pontosság 0.940, eltelt 114 s
korszak 6: validációs pontosság 0.962, eltelt 134 s
korszak 7: validációs pontosság 0.962, eltelt 153 s
korszak 8: validációs pontosság 0.962, eltelt 173 s
teljes: teszt pontosság (a legjobb validációs állapottal): 0.961
```

## Összevetés

| Modell | Tanuló paraméter | Korszak | Tanítási idő (Mac, mps) | Teszt pontosság |
| :---- | ----: | ----: | ----: | ----: |
| Saját CNN nulláról (05.) | 1 174 947 | 24 | ~8 perc | 90,6% |
| ResNet-18, csak a fej | 1 539 | 8 | ~2,5 perc | 82,8% |
| ResNet-18, teljes finomhangolás | 11 178 051 | 8 | ~3 perc | **96,1%** |

## Mit tanultunk belőle?

* **A teljes finomhangolás a legjobb:** 96,1%, harmadannyi korszak alatt, mint a saját CNN 90,6%-a. Már az első korszak után 84%-on áll, mert nem a nulláról indul.
* **A csak fejes változat gyengébb a saját CNN-nél is.** Az ImageNet-jellemzők a betegségfoltok finom különbségeihez nem elég célzottak; a gerincnek is igazodnia kell. Ez feladatfüggő: hétköznapi tárgyaknál a fej tanítása is sokszor elég.
* **A gyakorlati szabály:** kezdj egy előtanított modellel és teljes finomhangolással; nulláról csak akkor taníts, ha sok adatod van, vagy az előtanított modell nem fér el a céleszközön.
* **A saját CNN-nek is van helye:** tizedannyi paramétere van. Ha a modellnek kis eszközön kell futnia, a kisebb modell lehet a jobb választás (a 09. lépés méri a sebességet).

## Gyakorló feladatok

1. Próbáld ki a `teljes` módot `lr=1e-2`-vel. Mi történik az előtanult tudással?
2. Cseréld a modellt `efficientnet_b0.ra_in1k`-ra vagy `mobilenetv3_large_100.ra_in1k`-ra (timm-nevek). Hogyan változik a pontosság és a paraméterszám?
3. Taníts csak a tanítóképek 10%-án mindkét módszerrel (saját CNN és teljes finomhangolás). Melyik bírja jobban a kevés adatot?

## Tovább

A pontosság egyetlen szám. A [07. lépésben](../07-kiertekeles/) megnézzük, melyik osztályokat keveri a két modell, és min téved.
