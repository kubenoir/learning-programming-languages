# 14. Driftfigyelés: mi történik, ha más fényviszonyok közt készült képek jönnek?

## Cél

Élesben a modell olyan képeket kap, amilyeneket a tanításkor nem látott: este, napfényben, műfénynél, bemozdulva. A pontosságot ilyenkor nem tudjuk mérni, mert a képekhez nincs címke (csak később, ha egyáltalán). Ebben a lépésben azt nézzük meg, mely címke nélkül is mérhető jelek mutatják, hogy a beérkező adat megváltozott, és melyik változás árt valóban a modellnek.

## Fogalmak

| Fogalom | Jelentése | Példa a babra |
| :---- | :---- | :---- |
| Adateltolódás (*data drift*, *covariate shift*) | A bemenetek eloszlása megváltozik | Esti fotók, más telefonkamera |
| Fogalomeltolódás (*concept drift*) | A bemenet és a címke kapcsolata változik meg | Új betegségváltozat, amely máshogy néz ki |
| Referencia | Az az adat, amelyhez a beérkezőt hasonlítjuk | Itt a validációs képek |
| KS-próba (Kolmogorov–Szmirnov) | Két mintáról azt méri, ugyanabból az eloszlásból jöhettek-e; kis p-érték: eltérnek | A képek átlagos fényessége |
| Tartomány-osztályozó (*domain classifier*) | Egy egyszerű osztályozó próbálja megkülönböztetni a referencia- és az éles adatot; ha sikerül (ROC-AUC ≫ 0,5), az adat megváltozott | A modell 512 dimenziós belső vektorain |
| Magabiztosság | A jósolt osztály valószínűsége | Ha hirtelen sok a bizonytalan jóslat, valami változott |

## Mit csinál a kód, és miért?

A [`drift.py`](drift.py) referenciának a validációs képeket veszi, „éles” adatnak a tesztképeket, változatlanul és ötféleképpen torzítva: kicsit sötétebben, esti fényben, túlexponálva, sárgás műfényben és életlenül. Minden változatra négy címke nélküli jelet és (összevetésként) a pontosságot méri:

1. **Átlagos fényesség és KS-próba:** a legolcsóbb, a modelltől független jel.
2. **Vektor-AUC:** a modell utolsó réteg előtti, 512 dimenziós vektorain egy logisztikus regresszió próbálja megkülönböztetni a referenciát és az éles adatot (5-szörös keresztvalidációval). Ez minden olyan változást észrevesz, amely a modell belső képét is megváltoztatja.
3. **A jóslatok megoszlása:** a három osztály aránya.
4. **Magabiztosság:** az átlag, és a 70%-nál bizonytalanabb jóslatok aránya (a 07. lépés küszöbe).

## Futtatás

```bash
cd learning-ai/14-driftfigyeles
../.venv/bin/python drift.py
```

CPU-n kb. 25 másodperc. A KS-próbához a `scipy` kell, amely a scikit-learn függősége, így külön nem kell telepíteni.

## Kimenet

```text
Referencia (validáció, 133 kép): pontosság 0.970, átlagos magabiztosság 0.903, átlagos fényesség 0.449

éles adat                fényesség     KS p vektor-AUC  jóslatok (ALS/BR/H) magabizt.  < 70% pontosság
változatlan                  0.456    0.693       0.43          31%/37%/32%     0.890    10%     0.961
kicsit sötétebb (×0,8)       0.365    0.000       0.62          33%/36%/31%     0.879    11%     0.945
esti fény (×0,45)            0.205    0.000       0.99          25%/43%/32%     0.803    27%     0.867
túlexponált (×1,8)           0.736    0.000       0.95          41%/25%/34%     0.800    27%     0.867
sárgás műfény                0.449    0.844       0.88          33%/38%/29%     0.848    17%     0.922
életlen (elmosás)            0.456    0.693       1.00          27%/32%/41%     0.412    99%     0.461
```

## Mit tanultunk belőle?

* **A változatlan tesztkép nem drift.** A KS-próba p-értéke 0,69, a vektor-AUC 0,43 (a véletlen 0,5 körül): a teszt- és a validációs képek ugyanabból az eloszlásból jönnek. Ez a riasztási küszöbök beállításának alapja: a „nincs változás” is mérhető.
* **Egy jel nem elég.** A sárgás műfény az átlagos fényességet nem változtatja (KS p = 0,84), a fényesség-figyelő tehát nem veszi észre; a vektor-AUC (0,88) igen. Az életlenséget sem látja a fényesség (p = 0,69), a vektor-AUC tökéletesen (1,00). Fordítva: a kicsit sötétebb képeknél a KS-próba azonnal riaszt (p < 0,001), pedig a pontosság alig változik (96,1% → 94,5%).
* **Nem minden drift árt, és nem egyformán.** A ×0,8-as sötétítés szinte ártalmatlan, mert a tanításkori `ColorJitter(0.3, …)` ilyen változást már mutatott a modellnek. A ×0,45-ös esti fény és a túlexponálás 87%-ra rontja a pontosságot, az életlenség 46%-ra: erre a tanítás semmit sem készítette fel.
* **A magabiztosság a legjobb címke nélküli jel arra, hogy a drift árt-e.** Az életlen képeknél a jóslatok 99%-a 70% alatti, a sötét és a túlexponált képeknél 27%, a változatlanoknál 10%. A magabiztosság nem mindig ilyen megbízható: a túlzottan magabiztos modell rossz jóslatnál is nagy valószínűséget ad, ezért mellé kell a bemenetek figyelése is.
* **A jóslatok megoszlása elárulja az irányt.** Esti fényben a modell több képet lát babrozsdának (37% → 43%), túlexponálva szögletes foltosságnak (31% → 41%), életlenül egészségesnek (32% → 41%; az elmosás eltünteti a foltokat). Ha élesben egy osztály aránya hirtelen megnő, azt érdemes elsőként megnézni.

## Mit tennénk élesben?

1. A szolgáltatás (10. lépés) minden kérésnél naplózza a fényességet, a jóslatot és a magabiztosságot; a belső vektort mintavételezve.
2. Naponta vagy óránként összevetjük a referenciával: KS-próba a fényességre, vektor-AUC, osztályarányok, a bizonytalan jóslatok aránya.
3. Riasztás, ha a vektor-AUC tartósan 0,7 fölé megy, vagy a bizonytalan jóslatok aránya a kétszeresére nő. A küszöböt a „változatlan” sorból és a saját forgalmunkból kell beállítani.
4. A riasztott képekből mintát címkéztetünk, és ha a pontosság valóban esett, újratanítunk: az új körülményeket a tanítóadatba vagy az adatbővítésbe (például erősebb `ColorJitter`, `GaussianBlur`) tesszük.

Kész eszközök ugyanerre: [Evidently](https://github.com/evidentlyai/evidently), [NannyML](https://github.com/NannyML/nannyml) (ez címke nélkül a pontosságot is becsli), [alibi-detect](https://github.com/SeldonIO/alibi-detect).

## Gyakorló feladatok

1. Tanítsd újra a 08. lépés modelljét `transforms.GaussianBlur`-ral és erősebb `ColorJitter`-rel az adatbővítésben. Mennyit javul az életlen és az esti képeken, és mennyit romlik a változatlanokon?
2. Mérd meg, hány „éles” kép kell ahhoz, hogy a vektor-AUC megbízhatóan jelezzen: ismételd a mérést 10, 30 és 60 képpel.
3. Írj egy függvényt, amely a táblázat alapján eldönti, kell-e riasztani, és teszteld a hat változaton.

## Tovább

A [15. lépésben](../15-bongeszos-demo/) böngészős felületet adunk a szolgáltatásnak, hogy bárki kipróbálhassa.
