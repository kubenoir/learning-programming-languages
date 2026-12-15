# 01. Tanítóadat: magyar szöveg a FineWeb2-ből

## Cél

Egy nyelvi modell abból tanul, amit olvas. Ebben a lépésben egy nyílt, szűrt webes korpusz magyar részéből készítünk tanító- és validációs szöveget: a minta letöltése, minőségi szűrés, duplikátumszűrés, bontás.

## Miért FineWeb2?

A [FineWeb2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) a Hugging Face Common Crawlból készült, több mint ezer nyelvre szétválogatott, szűrt és duplikátummentesített korpusza (ODC-By 1.0 licenc). Mi a magyar részének (`hun_Latn`) első 20 000 dokumentumát használjuk. A `datasets` könyvtár folyamként (streaming) olvassa, így nem kell az egészet letölteni.

## Fogalmak

| Fogalom | Jelentése |
| :---- | :---- |
| Korpusz | A tanításhoz használt szöveggyűjtemény |
| Minőségi szűrő | Egyszerű szabály, amely a használhatatlan dokumentumokat kiszűri (túl rövid, más nyelvű, gépi szemét) |
| Duplikátumszűrés | Az ismétlődő dokumentumok eltávolítása; a modell különben bemagolja őket |
| Dokumentumhatár | Jelölő (`<|endoftext|>`) a dokumentumok között, hogy a modell megtanulja, hol ér véget egy szöveg |
| Validációs halmaz | Szöveg, amelyen nem tanítunk, csak mérünk: mennyire jósolja a modell az ismeretlen szöveget? |

## Mit csinál a kód, és miért?

Az [`adat.py`](adat.py):

1. Folyamként megnyitja a FineWeb2 magyar részét, és kiírja egy dokumentum mezőit.
2. Két minőségi szűrőt alkalmaz: legalább 500 karakter, és az ékezetes betűk aránya legalább 3% (ennél kevesebb gyakran gépi, ékezet nélküli vagy kevert nyelvű szöveg).
3. A pontos duplikátumokat a kisbetűs, szóközökben egységesített szöveg SHA-256-kivonata alapján szűri.
4. Minden 100. dokumentumot a validációs halmazba tesz, és a két részt a `learning-ai/adat/nyelv/` mappába írja.

## Futtatás

```bash
cd learning-ai/nyelvi-modell/01-adat
../../.venv/bin/python adat.py 20000
```

Kb. 20 másodperc, a hálózattól függően.

## Kimenet

```text
Egy dokumentum mezői:
  text                   Országos Gunst András Portásverseny döntőjébe jutott szállodánk Concie…
  id                     <urn:uuid:4a96d2b4-b005-4337-bbf9-517d2b6fcb40>
  dump                   CC-MAIN-2013-20
  url                    http://continentalhotelbudapest.com/hu/fooldal/az-igazgato-blogja/2012…
  date                   2013-05-18T12:52:17Z
  file_path              s3://commoncrawl/crawl-data/CC-MAIN-2013-20/segments/1368696382396/war…
  language               hun
  language_score         1.0000098943710327
  language_script        Latn
  minhash_cluster_size   23
  top_langs              {}

{"beolvasott": 20000, "rövid": 1422, "kevés_ékezet": 77, "duplikátum": 0, "megtartott": 18501}
tanító: 18315 dokumentum, 94.8 M karakter; validációs: 186 dokumentum, 0.77 M karakter
```

A kimenet végén a Python egy `resource_tracker` figyelmeztetést is kiír egy fel nem szabadított szemaforról; ez a kényszerített kilépés (lásd lent) mellékhatása, ártalmatlan.

## Mit tanultunk belőle?

* **Minden dokumentumnak van eredete.** A forrás URL-je, a Common Crawl-pillanatkép és a dátum ott van mellette. Ha valaki kéri a szövege eltávolítását, vagy egy forrásról kiderül, hogy nem használható, így visszakereshető.
* **A FineWeb2 már duplikátummentes.** A saját szűrőnk egyet sem talált; a `minhash_cluster_size: 23` azt jelzi, hogy az első dokumentumnak 23 közel azonos példánya volt, és ebből egy maradt. Saját adatnál (például céges dokumentumoknál) ez a lépés nem hagyható ki.
* **A szűrők a 20 000 dokumentum 7,5%-át dobták el**, főleg a túl rövideket. A megmaradt 94,8 millió karakter a következő lépések tanítóadata.
* **A streaming olvasó nem engedi kilépni a folyamatot.** Az első változat minden adatot kiírt, de nem állt le; ezért a szkript `os._exit(0)`-val lép ki. Ha egy adatfeldolgozó lépés „lefagyni” látszik, érdemes megnézni, elkészült-e már a kimenete.

## Gyakorló feladatok

1. Nézd meg a kiszűrt „kevés ékezet” dokumentumok közül néhányat. Jogos volt a kiszűrésük?
2. Adj hozzá egy szűrőt, amely a sok URL-t vagy számot tartalmazó dokumentumokat dobja el. Hány dokumentumot érint?
3. A FineWeb2 egy dokumentumhoz `language_score`-t is ad. Hány dokumentum van 0,9 alatt, és milyenek?

## Tovább

A [02. lépésben](../02-bigram/) a legegyszerűbb nyelvi modellt építjük erre a szövegre: karakterpárok számolásával.
