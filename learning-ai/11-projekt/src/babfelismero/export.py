"""Export ONNX-be ellenőrzéssel, a kiszolgáláshoz szükséges metaadatokkal.
Parancs: babfelismero-export kimenet/modell.pt kimenet/"""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from babfelismero import ATLAG, SZORAS, __version__, modell


def exportal(modellfajl: Path, cel: Path, meret: int = 224, atmeretezes: int = 256) -> Path:
    import onnxruntime as ort

    m, mentes = modell.betolt(modellfajl)
    cel.mkdir(parents=True, exist_ok=True)
    onnx_fajl = cel / "modell.onnx"
    torch.onnx.export(
        m,
        (torch.randn(1, 3, meret, meret),),
        onnx_fajl,
        input_names=["kep"],
        output_names=["logit"],
        dynamic_shapes={"x": {0: torch.export.Dim("koteg", min=1, max=64)}},
        external_data=False,
    )

    # Ellenőrzés: az ONNX-modellnek ugyanazt kell adnia, mint a PyTorch-modellnek
    x = torch.randn(4, 3, meret, meret)
    with torch.no_grad():
        vart = m(x).numpy()
    kapott = ort.InferenceSession(str(onnx_fajl), providers=["CPUExecutionProvider"]).run(None, {"kep": x.numpy()})[0]
    elteres = float(np.abs(vart - kapott).max())
    if elteres > 1e-3:
        raise RuntimeError(f"Az ONNX-modell eltér a PyTorch-modelltől: {elteres:.2e}")

    meta = {
        "osztalyok": mentes["osztalyok"],
        "architektura": mentes["architektura"],
        "meret": meret,
        "atmeretezes": atmeretezes,
        "atlag": list(ATLAG),
        "szoras": list(SZORAS),
        "adat_verzio": mentes.get("adat_verzio"),
        "kod_verzio": mentes.get("kod_verzio"),
        "csomag_verzio": __version__,
    }
    (cel / "modell.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{onnx_fajl}: {onnx_fajl.stat().st_size / 1e6:.1f} MB, eltérés a PyTorchtól {elteres:.1e}")
    return onnx_fajl


def main() -> None:
    p = argparse.ArgumentParser(description="PyTorch-modell exportálása ONNX-be.")
    p.add_argument("modellfajl", type=Path)
    p.add_argument("cel", type=Path)
    a = p.parse_args()
    exportal(a.modellfajl, a.cel)


if __name__ == "__main__":
    main()
