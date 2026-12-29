# 13. Megmagyarázhatóság: mire néz a babmodell?

## Cél

Megnézni, a kép mely része alapján dönt a finomhangolt ResNet-18 (06. lépés). Egy 96%-os pontosságú modell is dönthet rossz okból: a háttér, a kéz vagy a fényviszonyok alapján, és ez csak akkor derül ki, amikor a környezet megváltozik. A Grad-CAM hőtérképe ezt teszi láthatóvá. A lépés ezenfelül ellenőrzi is a térképet: tényleg azok a területek számítanak-e, amelyeket mutat.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| [Grad-CAM](https://arxiv.org/abs/1610.02391) | Hőtérkép az utolsó konvolúciós réteg aktivációiból, a jósolt osztály gradiensével súlyozva (Selvaraju és mtsai, 2016) |
| Hook | PyTorch-függvény, amely egy réteg kimenetét vagy gradiensét a futás közben feljegyzi |
| Kitakarásos próba (*occlusion*, *deletion test*) | Ha a térkép szerinti fontos részt eltüntetjük, esik-e a modell magabiztossága? |
| Épségpróba (*sanity check*) | Ha a modell súlyait véletlenre cseréljük, és a térkép nem változik, akkor a térkép a képről szól, nem a modellről ([Adebayo és mtsai, 2018](https://arxiv.org/abs/1810.03292)) |

## Mit csinál a kód, és miért?

A [`gradcam.py`](gradcam.py) külön csomag nélkül, két hookkal számolja a Grad-CAM-et: az egyik a `layer4` blokk kimenetét (7×7-es, 512 csatornás aktiváció), a másik az oda visszaáramló gradienst jegyzi fel. A csatornánkénti átlagos gradiens a súly, a súlyozott aktivációk összege ReLU után a térkép, amelyet 224×224-re nagyítunk.

1. **Ábra:** osztályonként két helyesen felismert kép és mind az öt tévedés, a hőtérképpel ([`gradcam.jpg`](gradcam.jpg)).
2. **Kitakarásos próba:** a térkép szerinti legfontosabb 20%-ot, egy véletlen 20%-ot és a legkevésbé fontos 20%-ot cseréljük le, és mérjük, mennyit esik a jósolt osztály valószínűsége. Kétféle cserével: szürke területtel és a kép elmosott változatával.
3. **Épségpróba:** ugyanaz a Grad-CAM egy véletlen súlyú ResNet-18-on, és a két térkép korrelációja.
4. **A tévedések:** a térkép mekkora része esik a kép középső negyedére (ahol a levél jellemzően van).

## Futtatás

```bash
cd learning-ai/13-megmagyarazhatosag
../.venv/bin/python gradcam.py
```

CPU-n kb. 12 másodperc.

## Kimenet

```text
128 tesztkép, 5 tévedés

Kitakarás szürke területtel: a jósolt osztály valószínűségének átlagos esése
  legfontosabb 20% (Grad-CAM)        0.469
  véletlen 20% (8×8-as foltok)       0.454
  legkevésbé fontos 20% (Grad-CAM)   -0.014

Kitakarás elmosott területtel: a jósolt osztály valószínűségének átlagos esése
  legfontosabb 20% (Grad-CAM)        0.315
  véletlen 20% (8×8-as foltok)       0.193
  legkevésbé fontos 20% (Grad-CAM)   -0.025

Véletlen súlyú modell térképe és a tanított modell térképe: átlagos korreláció -0.20 (40 képen)

Tévedések:
  0030.jpg                     valódi: angular_leaf_spot  jósolt: bean_rust          74%; a térkép 59%-a a kép középső negyedén (a terület 25%-a)
  0037.jpg                     valódi: angular_leaf_spot  jósolt: bean_rust          60%; a térkép 63%-a a kép középső negyedén (a terület 25%-a)
  0038.jpg                     valódi: angular_leaf_spot  jósolt: bean_rust          52%; a térkép 76%-a a kép középső negyedén (a terület 25%-a)
  0039.jpg                     valódi: angular_leaf_spot  jósolt: bean_rust          59%; a térkép 39%-a a kép középső negyedén (a terület 25%-a)
  0115.jpg                     valódi: healthy            jósolt: angular_leaf_spot  52%; a térkép 49%-a a kép középső negyedén (a terület 25%-a)
```

![Grad-CAM: felül osztályonként két helyes kép, alul az öt tévedés; a meleg színek jelölik, ahova a modell néz](gradcam.jpg)

## Mit tanultunk belőle?

* **A modell a levélre néz, nem a háttérre.** A helyes képeken a térkép a levél foltos, rozsdás vagy ép felületén van, a talajon és a kézen alig. Ez a legfontosabb, amit egy ilyen ellenőrzés kideríthet: nincs jele annak, hogy a modell rövidítést (*shortcut*) tanult volna.
* **A tévedéseknél is a levélre néz.** Négy tévedés szögletes levélfoltosság, amelyet a modell babrozsdának nézett, 52–74%-os magabiztossággal. A térkép a levélen van, a modell tehát nem a hátteret nézte, hanem a két betegség hasonló foltjait keverte össze. Itt a megoldás több és élesebb példa a két betegségből, nem a háttér eltüntetése.
* **A kitakarás módja számít.** Szürke kitakarással a térkép szerinti legfontosabb 20% eltüntetése alig okoz nagyobb esést (0,469), mint egy véletlen 20% (0,454): a szürke folt a modell számára idegen mintázat, ezért bárhol zavar. Elmosással a különbség világos (0,315 a 0,193-mal szemben), a legkevésbé fontos rész eltüntetése pedig mindkét esetben semmit sem ront. A megmagyarázhatósági mérésnek is lehet mérési hibája.
* **A térkép a modellről szól.** A véletlen súlyú modell térképe nem hasonlít a tanítottéra (korreláció −0,20). Ha hasonlítana, a térkép csak a kép éleit és kontrasztját mutatná, nem a modell döntését.
* **A Grad-CAM durva.** A térkép 7×7-es felbontású, egy-egy folt helyét nem mutatja, csak a nagyjából fontos területet. Finomabb képhez más módszer kell (például Integrated Gradients, a Captum könyvtárban).

## Gyakorló feladatok

1. Számold ki a Grad-CAM-et a `layer3` blokkra is (14×14). Mennyivel részletesebb, és mennyivel zajosabb?
2. A 0115.jpg egészséges levelét a modell foltosnak látta. Számold ki a térképet mindhárom osztályra (`gradcam(..., osztaly=c)`): hol látja a foltosságot?
3. Fotózz egy babnövénylevelet (vagy bármilyen levelet) a saját kezedben, és nézd meg, hova néz a modell.

## Tovább

A modell jó okból dönt, de csak olyan képeken, amilyeneken tanult. A [14. lépésben](../14-driftfigyeles/) megnézzük, mi történik, ha más fényviszonyok közt készült képek érkeznek.
