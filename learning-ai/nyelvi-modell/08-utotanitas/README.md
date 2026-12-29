# 08. Utótanítás: a modell megtanul válaszolni

## Cél

Az előtanított modell folytatja a szöveget, de nem válaszol kérdésekre, és nem tudja, mikor kell abbahagynia. Az utótanítás első lépése, a felügyelt finomhangolás (SFT) ezt tanítja meg: prompt–válasz párokon, csevegőformátumban. Ebben a lépésben azt is megnézzük, mennyit számít a tanítóadat változatossága.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| SFT (*supervised fine-tuning*) | Az előtanított modell további tanítása prompt–válasz párokon |
| Csevegősablon (*chat template*) | A szereplőket és a válasz végét jelölő speciális tokenek; tanításkor és használatkor pontosan egyeznie kell |
| Veszteségmaszk | A veszteség csak a válasz tokenjein számít, a prompton nem (címke: −100) |
| Általánosítás | A modell olyan témára is jól válaszol, amely a tanítóadatban nem szerepelt |

A laborban használt sablon (a tokenjeit a 03. lépés már lefoglalta):

```text
<|user|>Írj egy rövid mondatot erről: alma<|assistant|>A kért téma: alma. Ennyi a válaszom.<|end|>
```

## Mit csinál a kód, és miért?

Az [`sft.py`](sft.py) feladata: a „Írj egy rövid mondatot erről: X” kérésre a modell egy háromféle sablonból álló, X-et tartalmazó mondattal válaszoljon, és `<|end|>` tokennel álljon meg. 20 téma (például autó, vonat, újság, eső) a teszthez van félretéve, a tanításban nem szerepel.

Két tanítóadatot vet össze, mindkettőt 150 lépésig, 16-os kötegekkel:

1. **72 kézzel írt téma** (gyümölcsök, járművek, városok, sportok), témánként mindhárom sablonnal: 216 példa.
2. **1500 gyakori szó** a tanítószövegből (legalább 5 betűs kisbetűs szavak, a teszttémák nélkül): 4500 példa.

Mindkét modellre mérjük a 20 teszttémán: véget ér-e a válasz a záró tokennel (formátum), és szerepel-e benne a kért szó (téma).

## Futtatás

```bash
cd learning-ai/nyelvi-modell/08-utotanitas
../../.venv/bin/python sft.py
```

Kb. 15 másodperc.

## Kimenet

```text
SFT előtt:  formátum 0/20, téma 0/20;  „autó” → ' -, a BMDD-kártyával, a BMDD-kártyával, a BMDD-kártyával'

72 kézzel írt téma: 216 tanítópélda, 150 lépés, végső veszteség 0.002
  teszttémák (a tanításban nem szerepeltek): formátum 20/20, téma 3/20
    'autó'         → 'Röviden írok erről: rádió.'
    'vonat'        → 'A kért téma: kosár. Ennyi a válaszom.'
    'újság'        → 'Ez a rövid mondat a következő témáról szól: újság.'
    'eső'          → 'Ez a rövid mondat a következő témáról szól: rádió.'

1500 gyakori szó: 4500 tanítópélda, 150 lépés, végső veszteség 0.181
  teszttémák (a tanításban nem szerepeltek): formátum 20/20, téma 12/20
    'autó'         → 'Röviden írok erről: forgalom.'
    'vonat'        → 'Röviden írok erről: tulajdonat.'
    'újság'        → 'Röviden írok erről: újság.'
    'eső'          → 'Röviden írok erről: levegő.'
```

## Mit tanultunk belőle?

* **A formátumot az SFT gyorsan megtanítja.** Előtte a modell egyetlen választ sem zárt le, és értelmetlenül ismételt; utána mindkét változatnál mind a 20 válasz a megtanult sablon szerint, a záró tokennel ért véget.
* **A kevés, egyhangú adatot a modell bemagolja.** A 72 témás változat vesztesége 0,002-re esett: 150 lépés alatt minden példát kb. 11-szer látott. A teszttémáknál egy tanítóadatbeli témát írt be („rádió”, a „kosárlabda” eleje). A téma átvételét csak 3 esetben tanulta meg.
* **Ugyanannyi lépés változatos adattal négyszer jobb.** Az 1500 témás változat 12/20 teszttémát vett át. A veszteség itt magasabb (0,181), mert a modell egy-egy példát átlagosan csak fél alkalommal látott (2400 minta a 4500-ból): nem tudta bemagolni, ezért a szabályt kellett megtanulnia.
* **A tévedések is beszédesek.** Az autóra „forgalom”, az esőre „levegő” a válasz: a modell nem a szót másolta, hanem egy jelentésben rokon, gyakori szót írt. Az előtanításból hozott tudás (melyik szó melyikkel jár együtt) itt látszik először. A „tulajdonat” kitalált szó: a modell a toldalékokat is kombinálja.
* **Egy futás, egy mag.** A 3/20 és a 12/20 egyetlen véletlen maggal készült; más maggal pár témányit mozoghat. A különbség nagysága miatt az irány biztos.
* **Ugyanez a nagy modelleknél:** az SFT a viselkedést és a formátumot gyorsan megtanítja, a képességet viszont nem; a változatos adat fontosabb, mint a sok lépés. A preferenciatanulás (DPO) és a modellegyesítés ugyanezen a modellen a docs.bereslaszlo.hu [Utótanítás](https://docs.bereslaszlo.hu/mi/sajat-modell/utotanitas/) oldalán van.

## Gyakorló feladatok

1. Futtasd 3 különböző maggal mindkét változatot. Mekkora a szórás?
2. Keverd a két adatot: 72 kézi téma + 300 gyakori szó. Hol áll az eredmény a kettő között?
3. Írj egy egyszerű csevegőciklust (`input()` → prompt → generálás `<|end|>`-ig) a mentett `sft_1500.pt` modellel. Mit válaszol olyan kérésre, amely nem a megtanult formájú?

## Tovább

Az ív itt véget ér: a nyers szövegtől eljutottunk egy kis modellig, amely a megadott formában válaszol. A következő lépések a [fő README](../README.md) „Hová tovább?” részében vannak.
