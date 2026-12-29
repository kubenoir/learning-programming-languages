# 06. Szöveggenerálás: hogyan választunk a következő tokenek közül?

## Cél

A modell minden lépésben egy valószínűség-eloszlást ad a következő tokenre. Hogy ebből melyik tokent választjuk, azt a mintavételezési stratégia dönti el, és ez a generált szöveget a modellnél is jobban meghatározhatja. Ebben a lépésben a négy legelterjedtebb stratégiát vetjük össze ugyanazon a modellen.

## Fogalmak

| Stratégia | Mit csinál? | A kódban |
| :---- | :---- | :---- |
| Mohó (*greedy*) | Mindig a legvalószínűbb tokent választja | `argmax` |
| Hőmérséklet (*temperature*) | A logitokat elosztja T-vel: T < 1 élesebb, T > 1 laposabb eloszlás, utána húz | `logit / homerseklet` |
| Top-k | Csak a k legvalószínűbb tokenből húz | `torch.topk` |
| Top-p (*nucleus*, [Holtzman és mtsai, 2020](https://arxiv.org/abs/1904.09751)) | A legkisebb tokenhalmazból húz, amelynek együttes valószínűsége eléri p-t | `cumsum` a rendezett valószínűségeken |

Két mérőszámot nézünk:

* **Ismétlődő hármasok:** a generált token-hármasok hány százaléka fordult már elő korábban ugyanabban a szövegben. A degenerált, önismétlő szöveg jele.
* **Átlagos log p:** a generált tokenek log-valószínűsége a modell szerint, hőmérséklet nélkül. Minél közelebb van a nullához, annál „szokványosabb” a szöveg a modell számára; a nagyon negatív érték valószínűtlen, zavaros szöveget jelent.

## Mit csinál a kód, és miért?

A [`generalas.py`](generalas.py) betölti a 05. lépés modelljét, és:

1. A „Budapest” kezdetre mind a hat beállítással generál 30 tokent.
2. Öt kezdetre, négy véletlen maggal (a mohó választásnál eggyel, mert az determinisztikus) 60 tokent generál, és átlagolja a két mérőszámot.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/06-generalas
../../.venv/bin/python generalas.py
```

Kb. 15 másodperc.

## Kimenet

```text
Egy példa stratégiánként (kezdet: „Budapest”):
  mohó                  'Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest, Budapest'
  hőmérséklet 0,7       'Budapest, kb. 8.282.\nA TÁRSASÁGI TANÉPONTONTEK, AGOLYÓ'
  hőmérséklet 1,0       'Budapest) mindig jól nicámia. Egyak Thahš amúgy isten körül. Később a Matachildon menti üzenet'
  hőmérséklet 1,5       'Budapest gyors mindig piciticámomra. Kérdés Thah�ever amúgy isten körül vizesen 300 készített orvos megrendezte. Majd menti reg'
  top-k 50, hőm. 0,8    'Budapest, Nádes út, Kaysy T. (Budapest, 2009. december 15.)\n2 Mobile AGT-t'
  top-p 0,9, hőm. 0,8   'Budapest, fideszes, az OTF, az MSF, az OTP és a VRSZL szolgáltatásai és a G'

Átlag 5 kezdeten × 4 magon, 60 generált tokenen:
  stratégia             ismétlődő hármasok  átlagos log p
  mohó                                87%          -1.67
  hőmérséklet 0,7                      3%          -3.29
  hőmérséklet 1,0                      0%          -5.06
  hőmérséklet 1,5                      0%          -7.92
  top-k 50, hőm. 0,8                   5%          -3.09
  top-p 0,9, hőm. 0,8                  1%          -3.40
```

## Mit tanultunk belőle?

* **A mohó választás körbe-körbe jár.** A „Budapest, ” után a modell szerint a legvalószínűbb folytatás újra „Budapest”, és ha egyszer leírta, a figyelem a következő lépésben is ezt találja. A token-hármasok 87%-a ismétlés. A szöveg a modell szerint a legvalószínűbb (log p = −1,67), mégis használhatatlan: a legvalószínűbb lépések sorozata nem a legjobb szöveg.
* **A magas hőmérséklet szétesik.** T = 1,5-nél a szöveg tele van nem létező szavakkal („piciticámomra”), és megjelenik egy `�` jel is. A bájtszintű tokenizáló egy ékezetes betű két bájtját külön tokenként is kiadhatja; ha a modell az első bájt után nem a hozzá illő második bájtot húzza, érvénytelen UTF-8 keletkezik. A nagy modelleknél is előfordul, csak ritkábban.
* **A középút a használható.** A 0,7–0,8-es hőmérséklet top-k vagy top-p vágással alig ismétel (1–5%), és a szöveg a modell szerint is valószínű (log p ≈ −3,1 és −3,4 között).
* **A modell tud magyarul, de nem tud semmit.** A legjobb mintákban helyes a ragozás és a mondatszerkezet („a … szolgáltatásai”), de a tartalom értelmetlen: kitalált rövidítések, nem létező utcanév. Ennyi adattal és ekkora modellel ez a várt eredmény.

## Gyakorló feladatok

1. Írj ismétlési büntetést (*repetition penalty*): a már szerepelt tokenek logitját oszd el 1,3-mal. Mennyit segít a mohó választáson?
2. Generálj 0,7-es hőmérséklettel ugyanarról a kezdetről a 07. lépés korai mentési pontjával (`elotanitott_negyed.pt`). Mi hiányzik még belőle?
3. Mérd meg, hány `�` jel keletkezik 1,0-s és 1,5-ös hőmérsékletnél 100 generálásból.

## Tovább

A minták szubjektívek. A [07. lépésben](../07-kiertekeles/) számmal mérjük, mennyire jól jósolja a modell az ismeretlen szöveget.
