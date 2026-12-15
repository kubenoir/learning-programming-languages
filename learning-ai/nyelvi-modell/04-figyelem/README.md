# 04. Figyelem: visszanézni a szöveg korábbi részeire

## Cél

A bigram csak az előző jelet látja. A transzformer alapú nyelvi modellek kulcseleme a figyelem (*self-attention*): minden pozíció megnézheti az összes korábbit, és maga dönti el, melyikből mennyit vegyen át. Ebben a lépésben kézzel írjuk meg, ellenőrizzük a PyTorch beépített változatával, és egy kis feladaton megmutatjuk, amit a bigram nem tud megoldani, a figyelem igen.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Kérdés, kulcs, érték (*query, key, value*) | Minden pozíció három vektort készít: mit keres (q), mit kínál (k), mit ad át (v) |
| Pontszám | q·k / √d: mennyire illik egy pozíció kérdése egy másik kulcsához |
| Softmax | A pontszámokból súlyokat készít, amelyek soronként 1-re összegződnek |
| Kauzális maszk | A jövőbeli pozíciók pontszáma −∞, így a modell nem lesheti meg, mit kell jósolnia |
| Pozícióbeágyazás | A figyelem önmagában nem tudja, melyik jel hol áll; ezt egy pozíciónként tanult vektor adja hozzá |

A képlet ([Vaswani és mtsai, 2017](https://arxiv.org/abs/1706.03762)):

```text
figyelem(Q, K, V) = softmax(Q·Kᵀ / √d + maszk) · V
```

## Mit csinál a kód, és miért?

A [`figyelem.py`](figyelem.py):

1. **A `figyelem` függvény** öt sorban kiszámolja a képletet, és összeveti a `torch.nn.functional.scaled_dot_product_attention` eredményével. Kiírja egy 5 hosszú sorozat súlymátrixát is.
2. **Másolási feladat:** 8 véletlen jel (16 féle), egy elválasztó, majd ugyanaz a 8 jel újra. Az első felet senki sem tudja megjósolni (véletlen), a második felét viszont pontosan meg lehet, ha a modell visszanéz. Két modellt tanít 1500 lépésig:
   * **bigram:** csak az aktuális jelet látja (a 02. lépés táblája, tanítható súlyokkal);
   * **egy figyelemréteg:** jel- és pozícióbeágyazás, egy figyelemfej, kimeneti réteg.
3. Kiírja, hová néz a tanított figyelemréteg a második fél minden pozíciójánál.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/04-figyelem
../../.venv/bin/python figyelem.py
```

CPU-n kb. 5 másodperc.

## Kimenet

```text
Kézi és beépített figyelem legnagyobb eltérése: 1.2e-07
A figyelemsúlyok egy 5 hosszú sorozaton (sor: ki néz, oszlop: kire):
  1.00 0.00 0.00 0.00 0.00
  0.66 0.34 0.00 0.00 0.00
  0.25 0.62 0.13 0.00 0.00
  0.31 0.15 0.41 0.14 0.00
  0.02 0.03 0.22 0.31 0.42

Másolási feladat: 8 jel, elválasztó, ugyanaz a 8 jel. A véletlen tippelés pontossága 6.2%.
  bigram (csak az aktuális jel)  veszteség 2.779, a második fél pontossága 6.0%
  egy figyelemréteg              veszteség 0.000, a második fél pontossága 100.0%

A tanított figyelemréteg: melyik pozícióra néz a legjobban (első példa a tesztkötegből)
  sorozat: 11 12  6 12  1 10 15 12 16 11 12  6 12  1 10 15
  a  8. pozíció (jel: 16) a 0. pozícióra néz, súly 1.00; ott a 11 áll, a következő jel: 11
  a  9. pozíció (jel: 11) a 1. pozícióra néz, súly 1.00; ott a 12 áll, a következő jel: 12
  a 10. pozíció (jel: 12) a 2. pozícióra néz, súly 1.00; ott a  6 áll, a következő jel:  6
  a 11. pozíció (jel:  6) a 3. pozícióra néz, súly 1.00; ott a 12 áll, a következő jel: 12
  a 12. pozíció (jel: 12) a 4. pozícióra néz, súly 1.00; ott a  1 áll, a következő jel:  1
  a 13. pozíció (jel:  1) a 5. pozícióra néz, súly 1.00; ott a 10 áll, a következő jel: 10
  a 14. pozíció (jel: 10) a 6. pozícióra néz, súly 1.00; ott a 15 áll, a következő jel: 15
  a 15. pozíció (jel: 15) a 7. pozícióra néz, súly 1.00; ott a 12 áll, a következő jel: 12
```

## Mit tanultunk belőle?

* **A figyelem öt sor.** A kézi változat a beépítettől csak a lebegőpontos kerekítésben tér el (1,2·10⁻⁷). A beépített függvény ugyanezt számolja, csak gyorsabban és kevesebb memóriával (például FlashAttention-nel); a 05. lépés modellje már azt használja.
* **A kauzális maszk látszik a súlymátrixon.** Az átló fölött minden súly 0: az első pozíció csak önmagát látja, az ötödik mind az ötöt. Soronként a súlyok összege 1.
* **A bigram a véletlen szintjén marad (6,0%).** Az aktuális jelből a következő a második félben sem jósolható meg, mert az a sorozat elején dőlt el. Ezen több tanítás sem segít.
* **Egy figyelemréteg tökéletesen megoldja (100%).** A tanított réteg a 8. pozíciótól kezdve mindig pontosan 8 pozícióval visszanéz, 1,00 súllyal, és onnan másolja a jelet. Ezt senki sem programozta bele: a pozícióbeágyazásokból tanulta meg, hogy a kérdés „8-cal korábbi pozíció”, a kulcs „én vagyok az”.
* **A nyelvi modellek is ilyen mintákat tanulnak.** A valódi szövegben a „visszanézés” egy névre, egy korábbi szóra, egy nyitott zárójelre vonatkozik. A nagy modellekben az ilyen másolófejeket (*induction heads*) [Olsson és mtsai (2022)](https://arxiv.org/abs/2209.11895) külön ki is mutatták.

## Gyakorló feladatok

1. Vedd ki a pozícióbeágyazást (`s.poz`). Mi történik a pontossággal, és miért?
2. Növeld a sorozat hosszát 32-re. Elég egy figyelemréteg?
3. Változtasd meg a feladatot: a második fél fordított sorrendben ismétli az elsőt. Hova néz most a figyelem?

## Tovább

A [05. lépésben](../05-elotanitas/) ezt a figyelmet több fejjel és több rétegben egy teljes GPT-be építjük, és megtanítjuk a magyar szövegre.
