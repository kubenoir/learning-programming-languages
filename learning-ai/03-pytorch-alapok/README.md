# 03. PyTorch-alapok

## Cél

Átültetni a 02. lépés hálóját PyTorch-ra, és megismerni azt a néhány építőelemet, amelyből minden későbbi tanítás áll: **tenzor**, **automatikus deriválás**, `nn.Module`, **veszteségfüggvény**, **optimalizáló**, `DataLoader`, mentés és betöltés.

## Miért PyTorch?

A [PyTorch](https://pytorch.org/) 2026-ban a kutatás és az ipar elsődleges mélytanulási keretrendszere; a Hugging Face modellek, a timm képmodellek és a legtöbb nyílt nyelvi modell erre épül. Két dolgot ad, ami a NumPy-ból hiányzik:

* **automatikus deriválás**: a visszaterjesztést nem kell kézzel megírni, így bármilyen bonyolult modell tanítható;
* **GPU-támogatás**: ugyanaz a kód NVIDIA (`cuda`) vagy Apple (`mps`) GPU-n is fut.

## Fogalmak

| Fogalom | Jelentése | A kódban |
| :---- | :---- | :---- |
| Tenzor | Többdimenziós tömb, mint a NumPy-tömb, de GPU-n is élhet és deriválni tud | `torch.tensor(...)` |
| `requires_grad` | A tenzor műveleteit a PyTorch megjegyzi, hogy deriválni tudjon | 2. blokk |
| `backward()` | Visszaterjesztés: kitölti a `.grad` mezőket | `veszteseg.backward()` |
| `nn.Module` | A modellek alaposztálya; a rétegeit és paramétereit nyilvántartja | `class Halo(nn.Module)` |
| Logit | A modell nyers kimenete, a szigmoid előtt | `forward()` visszatérési értéke |
| Optimalizáló | A gradiens alapján frissíti a paramétereket; az Adam a leggyakoribb választás | `torch.optim.Adam` |
| Mini-batch | Az adat kis kötegekben, nem egyszerre: gyorsabb, kevesebb memória, és a zaj segít | `batch_size=32` |
| `train()` / `eval()` | Tanító és kiértékelő mód; számít a Dropout és BatchNorm rétegeknél (05. lépés) | `modell.train()` |
| `state_dict` | A modell súlyai szótárként: ezt mentjük | `torch.save(modell.state_dict(), ...)` |

## Mit csinál a kód, és miért?

A [`pytorch_alapok.py`](pytorch_alapok.py) blokkjai:

1. **Tenzor.** Létrehozás, alak, típus, mátrixszorzás (`@`). Ugyanaz, mint NumPy-ban.
2. **Automatikus deriválás.** Egy egyszerű függvény deriváltját a PyTorch is kiszámolja, és összevetjük a kézzel számolttal. A 02. lépés `vissza()` függvénye pontosan ezt csinálta, csak kézzel.
3. **A háló `nn.Module`-ként.** A `nn.Sequential` egymás után fűzi a rétegeket. A `forward()` csak az előreterjesztést írja le; a visszaterjesztést a PyTorch maga állítja elő. A kimenet a nyers logit, a szigmoidot a veszteségfüggvény tartalmazza (`BCEWithLogitsLoss`), mert így numerikusan stabilabb.
4. **Eszköz.** A `.to(eszkoz)` viszi a modellt és az adatot a választott hardverre. Ennél a 65 paraméteres hálónál a CPU a leggyorsabb: a GPU-ra másolás többe kerülne, mint maga a számítás.
5. **DataLoader.** 32-es kötegekben, korszakonként újrakeverve adja az adatot. A keverés azért kell, hogy a modell ne az adat sorrendjét tanulja meg.
6. **Tanítóciklus.** A négy sor, ami minden PyTorch-tanításban ugyanaz: előreterjesztés és veszteség, `zero_grad()`, `backward()`, `step()`. A `zero_grad()` azért kell, mert a PyTorch alapból összeadja a gradienseket. Kiértékeléskor a `torch.no_grad()` kikapcsolja a deriválást.
7. **Mentés és betöltés.** Csak a súlyokat (`state_dict`) mentjük, nem az egész Python-objektumot. Így a modell kódja és a súlyok külön verziózhatók, és a betöltés biztonságosabb.

## Futtatás

```bash
cd learning-ai/03-pytorch-alapok
../.venv/bin/python pytorch_alapok.py
```

## Kimenet

```text
Tenzor: [[1.0, 2.0], [3.0, 4.0]] alak: (2, 2) típus: torch.float32
Mátrixszorzás a @ a: [[7.0, 10.0], [15.0, 22.0]]
Automatikus derivált: 36.0, kézzel: 36
Paraméterek száma: 65
korszak   1: utolsó köteg vesztesége 0.483, teszt pontosság 0.795
korszak  10: utolsó köteg vesztesége 0.480, teszt pontosság 0.900
korszak  50: utolsó köteg vesztesége 0.302, teszt pontosság 0.935
korszak 100: utolsó köteg vesztesége 0.094, teszt pontosság 0.945
Tanítás: 0.2 s
Visszatöltött modell ugyanazt jósolja: True
```

## Mit tanultunk belőle?

* **A PyTorch deriváltja egyezik a kézzel számolttal**, és ugyanaz a 16 neuronos háló ugyanazt a 94,5%-os teszt pontosságot éri el, mint a 02. lépés NumPy-változata.
* **A kód rövidebb lett**, és a modell szerkezete bármikor megváltoztatható a visszaterjesztés átírása nélkül.
* **Az utolsó köteg vesztesége ingadozik** (0,483 → 0,480 → 0,302 → 0,094): egyetlen köteg zajos mérés. Ezért a tanítás haladását mindig egy külön halmazon mért pontossággal kövessük, ne egy köteg veszteségével.
* **A visszatöltött modell ugyanazt jósolja**: a mentés teljes.

## Gyakorló feladatok

1. Cseréld az Adam optimalizálót `torch.optim.SGD(lr=0.5)`-re. Hány korszak kell ugyanahhoz a pontossághoz?
2. Írd át a tanítóciklust úgy, hogy minden korszak végén a teljes tanítóhalmaz átlagos veszteségét írja ki.
3. Próbáld ki `eszkoz = "mps"` (Mac) vagy `"cuda"` (NVIDIA) beállítással, és mérd az időt.

## Tovább

A [04. lépésben](../04-adatok/) valódi adatra váltunk: babnövény-levelek fényképeire, három osztállyal.
