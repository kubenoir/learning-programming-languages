"""01. lépés: magyar tanítóadat a FineWeb2-ből. Folyamként (streaming) olvassuk, letöltés nélkül, és az első
N dokumentumból tanító- és validációs szöveget készítünk: minőségi szűrők, pontos duplikátumszűrés, bontás.
Futtatás: python adat.py 20000   → ../../adat/nyelv/train.txt és val.txt"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

from datasets import load_dataset  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
CEL = Path(__file__).resolve().parents[2] / "adat" / "nyelv"
CEL.mkdir(parents=True, exist_ok=True)
ds = load_dataset("HuggingFaceFW/fineweb-2", name="hun_Latn", split="train", streaming=True)

elso = next(iter(ds))
print("Egy dokumentum mezői:")
for k, v in elso.items():
    print(f"  {k:<22} {v[:70] + '…' if isinstance(v, str) and len(v) > 70 else v}")

stat = {"beolvasott": 0, "rövid": 0, "kevés_ékezet": 0, "duplikátum": 0, "megtartott": 0}
latott, dokumentumok = set(), []
for d in ds:
    stat["beolvasott"] += 1
    szoveg = d["text"].strip()
    # 1. Minőségi szűrők: minimális hossz és a magyar ékezetes betűk aránya
    if len(szoveg) < 500:
        stat["rövid"] += 1
    elif len(re.findall(r"[áéíóöőúüű]", szoveg.lower())) / len(szoveg) < 0.03:
        stat["kevés_ékezet"] += 1
    else:
        # 2. Pontos duplikátumok: a kisbetűs, szóközökben egységesített szöveg kivonata alapján
        h = hashlib.sha256(" ".join(szoveg.lower().split()).encode()).hexdigest()
        if h in latott:
            stat["duplikátum"] += 1
        else:
            latott.add(h)
            dokumentumok.append(szoveg)
            stat["megtartott"] += 1
    if stat["beolvasott"] >= N:
        break

# 3. Bontás: minden 100. dokumentum a validációs halmazba kerül
tanito = [t for i, t in enumerate(dokumentumok) if i % 100]
valid = [t for i, t in enumerate(dokumentumok) if not i % 100]
for nev, resz in (("train.txt", tanito), ("val.txt", valid)):
    (CEL / nev).write_text("\n<|endoftext|>\n".join(resz))      # dokumentumhatár
print("\n" + json.dumps(stat, ensure_ascii=False))
print(f"tanító: {len(tanito)} dokumentum, {sum(map(len, tanito)) / 1e6:.1f} M karakter; "
      f"validációs: {len(valid)} dokumentum, {sum(map(len, valid)) / 1e6:.2f} M karakter", flush=True)
# A streaming olvasó háttérszálai nem engedik kilépni a folyamatot, ezért kifejezetten kilépünk
os._exit(0)
