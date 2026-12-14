# 02. Neurális háló nulláról (NumPy)

## Cél

Megépíteni egy kis neurális hálót úgy, hogy minden része látható legyen: rétegek, aktivációs függvény, veszteség, és a **visszaterjesztés** (*backpropagation*), amely a gradienseket kiszámolja. A 03. lépéstől a PyTorch ezt automatikusan elvégzi, de csak akkor tudod jól használni, ha egyszer kézzel is megcsináltad.

## Miért ez a feladat?

Az 01. lépés lineáris modellje csak egyenest tud húzni. A „két félhold” adatkészletben a két osztály egymásba fonódik, ezért egyenessel nem választható szét tökéletesen. Ha a modell egy rejtett réteget kap nemlineáris aktivációval, görbe határt is meg tud tanulni. Ez a neurális hálók lényege: egyszerű rétegek egymás után, köztük nemlinearitással.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Réteg | Mátrixszorzás és eltolás: `X @ W + b` | `W1, b1`, `W2, b2` |
| Aktivációs függvény | Nemlineáris függvény a rétegek között; nélküle a több réteg is csak egy egyenes lenne | `np.tanh` |
| Szigmoid | 0 és 1 közé szorítja a kimenetet, így valószínűségként értelmezhető | `szigmoid()` |
| Bináris keresztentrópia | Osztályozási veszteség: nagy, ha a modell magabiztosan téved | `bce()` |
| Előreterjesztés | A bemenetből a kimenet kiszámítása | `elore()` |
| Visszaterjesztés | A láncszabály alkalmazása hátulról előre: minden paraméter gradiense | `vissza()` |
| Gradiensellenőrzés | A kézzel számolt derivált összevetése a numerikus közelítéssel | 1. blokk |
| Korszak (*epoch*) | Egy teljes menet a tanítóadaton | `korszakok=3000` |

## Mit csinál a kód, és miért?

A [`halo.py`](halo.py) részei:

* **Adat.** 600 pont két félholdban, zajjal (`noise=0.25`); 400 tanításra, 200 tesztre.
* **A `Halo` osztály.**
  * A kezdősúlyok kis véletlen számok. Ha mind 0 lenne, minden rejtett neuron pontosan ugyanazt számolná és ugyanúgy változna, a háló nem tudna különböző jellemzőket tanulni.
  * Az `elore()` elmenti a köztes értékeket (`self.h`, `self.p`), mert a `vissza()` ezekből számol.
  * A `vissza()` a láncszabályt alkalmazza. A szigmoid és a keresztentrópia együttes deriváltja egyszerűen `p − y`; ezért használják ezt a kettőt mindig együtt. A tanh deriváltja `1 − tanh²`.
* **1. Gradiensellenőrzés.** Minden paramétert egy kicsit (10⁻⁵-nel) feljebb és lejjebb tol, megnézi, mennyit változik a veszteség, és ezt összeveti a `vissza()` eredményével. Ha a kettő egyezik, a visszaterjesztés helyes. Egy hibás derivált mellett a háló ugyanis „tanul”, csak rosszul, és ezt a pontosságból nehéz észrevenni.
* **2. Tanítás és összevetés.**
  * Először egy logisztikus regresszió (rejtett réteg nélküli háló) fut: ez az alapvonal.
  * Utána három háló tanul 2, 4 és 16 rejtett neuronnal, ugyanazzal a beállítással.
* **3. Ábra.** A döntési határ kirajzolása a teszt pontjaira: [`dontesi_hatar.png`](dontesi_hatar.png).

## Futtatás

```bash
cd learning-ai/02-neuralis-halo-numpy
../.venv/bin/python halo.py
```

## Kimenet

```text
Gradiensellenőrzés: legnagyobb relatív eltérés 1.9e-09 (1e-6 alatt jó)
Logisztikus regresszió (egyenes határ): teszt pontosság 0.900
Neurális háló,  2 rejtett neuron: tanító pontosság 0.885, teszt pontosság 0.890, veszteség 0.276
Neurális háló,  4 rejtett neuron: tanító pontosság 0.945, teszt pontosság 0.940, veszteség 0.136
Neurális háló, 16 rejtett neuron: tanító pontosság 0.945, teszt pontosság 0.945, veszteség 0.128
Ábra mentve: dontesi_hatar.png
```

![Döntési határ: bal oldalt egyenes, jobb oldalt a félholdakat követő görbe](dontesi_hatar.png)

## Mit tanultunk belőle?

* **A kézzel írt visszaterjesztés helyes:** az eltérés 10⁻⁹ nagyságrendű.
* **A rejtett réteg görbe határt ad.** Az ábrán jól látszik: a logisztikus regresszió egyenest húz, a háló a félholdak alakját követi. A teszt pontosság 90%-ról 94,5%-ra nő.
* **A javulás nem 100%-ig megy**, mert a zaj miatt a két félhold egyes pontjai átlógnak egymásba; ezeket semmilyen határ nem választja szét. Minden adatnak van egy elérhető legjobb pontossága.
* **A kapacitásnak van egy elég szintje.** 2 neuron kevés (rosszabb a logisztikus regressziónál is), 4 már majdnem annyit tud, mint 16. A nagyobb modell nem mindig jobb, csak drágább.
* **A tanító és teszt pontosság közel van egymáshoz:** a háló nem tanulta be a tanítóadatot. A túltanulást az 05. lépésben látjuk majd.

## Gyakorló feladatok

1. Cseréld a `tanh`-t ReLU-ra (`np.maximum(0, z)`, deriváltja `z > 0`). Futtasd le a gradiensellenőrzést is.
2. Rontsd el szándékosan a `vissza()`-t (például hagyd ki az `(1 - self.h ** 2)` szorzót). Mit mutat a gradiensellenőrzés? És a pontosság?
3. Állítsd a zajt 0,25 helyett 0,05-re. Mennyi lesz a pontosság?

## Tovább

Ez a háló 2 bemenetet kezel. Egy kép több tízezer bemenet, a kézi deriválás ott már nem járható út. A [03. lépésben](../03-pytorch-alapok/) a PyTorch automatikus deriválását használjuk, és ellenőrizzük, hogy ugyanazt adja, mint a kézzel írt változat.
