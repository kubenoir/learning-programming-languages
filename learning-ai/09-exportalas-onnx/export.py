"""09. lépés: a finomhangolt modell exportálása ONNX formátumba, ellenőrzése és INT8-kvantálása.
Az ONNX-modell futtatásához már nem kell PyTorch: elég az onnxruntime, ami kisebb, gyorsabb, és sok platformon fut.
Előfeltétel: 06-transzfer-tanulas/bab_teljes.pt."""
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import timm
import torch
from onnxruntime.quantization import CalibrationDataReader, quantize_static
from onnxruntime.quantization.shape_inference import quant_pre_process
from torchvision import datasets, transforms

GYOKER = Path(__file__).resolve().parent.parent
ADAT = GYOKER / "adat" / "babok"
NORM = transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
ertekelo_at = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(), NORM])

# 1. A PyTorch-modell betöltése
mentes = torch.load(GYOKER / "06-transzfer-tanulas" / "bab_teljes.pt")
modell = timm.create_model(mentes["architektura"], pretrained=False, num_classes=len(mentes["osztalyok"]))
modell.load_state_dict(mentes["allapot"])
modell.eval()

# 2. Exportálás. A kötegméret dinamikus, így egy és több kép is mehet egyszerre.
minta = torch.randn(1, 3, 224, 224)
torch.onnx.export(modell, (minta,), "bab.onnx", input_names=["kep"], output_names=["logit"],
                  dynamic_shapes={"x": {0: torch.export.Dim("koteg", min=1, max=64)}},
                  external_data=False)     # a súlyok a .onnx fájlba kerülnek, ne külön .onnx.data fájlba
# A címkéket és az előfeldolgozás paramétereit a modell mellé tesszük: a kiszolgálónak ezek is kellenek
Path("bab.json").write_text(json.dumps({"osztalyok": mentes["osztalyok"], "meret": 224, "atmeretezes": 256,
                                        "atlag": [0.485, 0.456, 0.406], "szoras": [0.229, 0.224, 0.225]},
                                       indent=1, ensure_ascii=False))

# 3. Ellenőrzés: ugyanazt adja-e az ONNX-modell, mint a PyTorch?
munkamenet = ort.InferenceSession("bab.onnx", providers=["CPUExecutionProvider"])
x = torch.randn(8, 3, 224, 224)
with torch.no_grad():
    vart = modell(x).numpy()
kapott = munkamenet.run(None, {"kep": x.numpy()})[0]
print(f"bab.onnx: {Path('bab.onnx').stat().st_size / 1e6:.1f} MB; legnagyobb eltérés a PyTorchtól 8 képen: {np.abs(vart - kapott).max():.1e}")


# 4. Statikus INT8-kvantálás: a súlyok és az aktivációk 8 bites egészek lesznek.
#    Az aktivációk tartományát 100 tanítóképen méri meg (kalibráció).
class Kalibracio(CalibrationDataReader):
    def __init__(self):
        ds = datasets.ImageFolder(ADAT / "train", ertekelo_at)
        idx = np.random.default_rng(0).choice(len(ds), 100, replace=False)
        self.kepek = iter([{"kep": ds[int(i)][0][None].numpy()} for i in idx])

    def get_next(self):
        return next(self.kepek, None)


quant_pre_process("bab.onnx", "bab_elo.onnx")
quantize_static("bab_elo.onnx", "bab_int8.onnx", Kalibracio())
Path("bab_elo.onnx").unlink()

# 5. Összevetés a teszthalmazon: méret, pontosság, sebesség
teszt = datasets.ImageFolder(ADAT / "test", ertekelo_at)
X = np.stack([teszt[i][0].numpy() for i in range(len(teszt))])
y = np.array(teszt.targets)
with torch.no_grad():
    t0 = time.perf_counter()
    for _ in range(50):
        modell(torch.from_numpy(X[:1]))
    pytorch_ido = (time.perf_counter() - t0) / 50 * 1000
    pytorch_pont = (modell(torch.from_numpy(X)).argmax(1).numpy() == y).mean()
print(f"\n{'Modell':<22}{'Méret':>9}{'Teszt pontosság':>17}{'Idő/kép (CPU)':>15}")
print(f"{'PyTorch (FP32)':<22}{Path(GYOKER / '06-transzfer-tanulas' / 'bab_teljes.pt').stat().st_size / 1e6:>7.1f}MB"
      f"{pytorch_pont:>17.3f}{pytorch_ido:>12.1f} ms")
for nev, fajl in (("ONNX (FP32)", "bab.onnx"), ("ONNX (INT8)", "bab_int8.onnx")):
    s = ort.InferenceSession(fajl, providers=["CPUExecutionProvider"])
    jos = np.concatenate([s.run(None, {"kep": X[i:i + 32]})[0] for i in range(0, len(X), 32)]).argmax(1)
    s.run(None, {"kep": X[:1]})
    t0 = time.perf_counter()
    for _ in range(50):
        s.run(None, {"kep": X[:1]})
    print(f"{nev:<22}{Path(fajl).stat().st_size / 1e6:>7.1f}MB{(jos == y).mean():>17.3f}"
          f"{(time.perf_counter() - t0) / 50 * 1000:>12.1f} ms")
