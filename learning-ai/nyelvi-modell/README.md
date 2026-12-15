# Második ív: kis nyelvi modell (GPT) a nulláról

Az első ív egy képfelismerőt épített. Ez az ív ugyanabban a lépésenkénti formában egy magyarul író, kis GPT-típusú nyelvi modellt épít: a nyers webes szövegtől a csevegőformátumot követő modellig. Minden lépés egy laptopon fut, a leghosszabb (az előtanítás) Apple M-processzoron kb. 8 perc.

A cél nem egy használható asszisztens: egy 14 millió paraméteres modell nem tud tényeket és nem gondolkodik. A cél az, hogy minden darab, amelyből a nagy nyelvi modellek felépülnek, egyszer a saját kezed alatt fusson le, és lásd, mit tud és mit nem.

## A lépések

| Lépés | Mit tanulsz? | Eredmény |
| :---- | :---- | :---- |
| [01. Tanítóadat](01-adat/) | Nyílt webes korpusz (FineWeb2), streaming, minőségi és duplikátumszűrés, validációs halmaz | 94,8 M karakter magyar szöveg |
| [02. Bigram](02-bigram/) | Mi a nyelvi modell; valószínűség, bit/karakter, simítás, generálás | Számlálótábla: 4,04 bit/karakter |
| [03. Tokenizáló](03-tokenizalo/) | BPE, bájtszintű tokenizálás, speciális tokenek, token/szó | Saját 8K-s tokenizáló, tömörebb a GPT-4o-énál |
| [04. Figyelem](04-figyelem/) | Kérdés, kulcs, érték; kauzális maszk; pozícióbeágyazás | Egy figyelemréteg 100%-ra megoldja, amit a bigram nem |
| [05. Előtanítás](05-elotanitas/) | GPT-architektúra, következőtoken-jóslás, tanulásiráta-ütemezés, vegyes pontosság | 13,9 M paraméteres magyar GPT |
| [06. Szöveggenerálás](06-generalas/) | Mohó választás, hőmérséklet, top-k, top-p; ismétlődés | Melyik stratégia mit ad |
| [07. Kiértékelés](07-kiertekeles/) | Bit/bájt, tokenizálótól független összevetés | Bigram vs. GPT, negyed- és teljes tanítás |
| [08. Utótanítás](08-utotanitas/) | SFT, csevegőformátum, veszteség csak a válaszon; az adat változatossága | A modell válaszol és megáll |

Az 01–04. lépés az alapokat rakja le, kis és gyors példákon. Az 05. lépés tanítja a modellt, a 06–07. megnézi, mit tud, a 08. asszisztensformátumra tanítja.

## Előfeltételek és telepítés

Ugyanaz a környezet, mint az első íven (lásd a [fő README-t](../README.md)): a `learning-ai/.venv` minden csomagot tartalmaz, a `tokenizers` és a `tiktoken` is a [`requirements.txt`](../requirements.txt)-ben van. Az első ív lépései nem előfeltételek, de a PyTorch alapjait (első ív, 03. lépés) érdemes ismerni.

A lépések sorban futtatandók; a kimenetek a `learning-ai/adat/nyelv/` mappába kerülnek (tanítószöveg, tokenizáló, modellek), ezt a `.gitignore` kizárja. Az előtanított modell (`elotanitott.pt`) pickle-alapú `torch.save`-fájl: csak a saját magad által készítettet töltsd be.

## Hová tovább?

A [docs.bereslaszlo.hu](https://docs.bereslaszlo.hu/mi/sajat-modell/attekintes/) „Saját modell készítése” fejezetének haladó útja ugyanezt a modellt viszi tovább: hardver- és költségbecslés, DPO és modellegyesítés az utótanításban, összevetés nyílt modellekkel (SmolLM2, Qwen3), közzététel. Nagyobb léptékhez: [nanoGPT](https://github.com/karpathy/nanoGPT) és [nanochat](https://github.com/karpathy/nanochat) (Andrej Karpathy), [Hugging Face smol course](https://github.com/huggingface/smol-course).
