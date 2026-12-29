"""03. lépés: saját bájtszintű BPE-tokenizáló a magyar szövegre, és összevetés az OpenAI két tokenizálójával.
A bigram karakterenként dolgozott; a nyelvi modellek gyakori karaktersorozatokból (tokenekből) építkeznek.
Előfeltétel: a 01. lépés adata. Futtatás: python tokenizalo.py 8192   → ../../adat/nyelv/tokenizalo.json"""
import sys
import time
from pathlib import Path

import tiktoken
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

ADAT = Path(__file__).resolve().parents[2] / "adat" / "nyelv"
MERET = int(sys.argv[1]) if len(sys.argv) > 1 else 8192
# Speciális tokenek: dokumentumhatár, és a 08. lépés csevegőformátumának jelölői (ezeket előre le kell foglalni)
SPECIALIS = ["<|endoftext|>", "<|user|>", "<|assistant|>", "<|end|>"]

tok = Tokenizer(models.BPE())
tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)    # bájtszintű: nincs ismeretlen karakter
tok.decoder = decoders.ByteLevel()
tanito = trainers.BpeTrainer(vocab_size=MERET, special_tokens=SPECIALIS,
                             initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False)
t0 = time.time()
tok.train([str(ADAT / "train.txt")], tanito)
tok.save(str(ADAT / "tokenizalo.json"))
print(f"Szótár: {tok.get_vocab_size()} token, tanítás: {time.time() - t0:.1f} s")

# Az első összevonások: a BPE a leggyakoribb szomszédos párokat vonja össze, elsőként
sorrend = sorted(tok.get_vocab().items(), key=lambda kv: kv[1])
print("Az első 15 összevont token:", [tok.decode([i]) for _, i in sorrend[4 + 256:4 + 256 + 15]])
print("A 8000. körüli tokenek:   ", [tok.decode([i]) for _, i in sorrend[8000:8010]])

mondat = "A megszentségteleníthetetlenségeskedéseitekért felelős fejlesztők elkészítették a tanítóadatot."
o200k = tiktoken.get_encoding("o200k_base")
print("\nsaját BPE: ", [tok.decode([i]) for i in tok.encode(mondat).ids])
print("o200k_base:", [o200k.decode([i]) for i in o200k.encode(mondat)])

val = (ADAT / "val.txt").read_text().replace("\n<|endoftext|>\n", "\n\n")
szavak, bajtok = len(val.split()), len(val.encode())
print(f"\nValidációs szöveg: {szavak} szó, {len(val)} karakter, {bajtok} bájt")
for nev, kodolo in [("karakterenként", list),
                    ("saját BPE (8K)", lambda s: tok.encode(s).ids),
                    ("gpt2 (50K)", tiktoken.get_encoding("gpt2").encode),
                    ("o200k_base (200K)", o200k.encode)]:
    n = len(kodolo(val))
    print(f"  {nev:<18} {n:7d} token  {n / szavak:.2f} token/szó  {bajtok / n:.2f} bájt/token")
