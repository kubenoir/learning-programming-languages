"""Közös tesztkellékek. Az API-tesztekhez egy apró, kézzel összerakott ONNX-modellt készítünk,
így a tesztekhez nem kell betanított modell, sem adat, sem PyTorch (a CI-ben is gyorsan futnak)."""

import io
import json

import numpy as np
import onnx
import pytest
from onnx import TensorProto, helper, numpy_helper
from PIL import Image


@pytest.fixture
def mini_modell_mappa(tmp_path, monkeypatch):
    # kep [N,3,224,224] → globális átlag → lapítás → lineáris réteg → logit [N,3]
    suly = numpy_helper.from_array(np.eye(3, dtype=np.float32), "W")
    eltolas = numpy_helper.from_array(np.zeros(3, dtype=np.float32), "b")
    graf = helper.make_graph(
        [
            helper.make_node("GlobalAveragePool", ["kep"], ["atlag"]),
            helper.make_node("Flatten", ["atlag"], ["lapos"]),
            helper.make_node("Gemm", ["lapos", "W", "b"], ["logit"]),
        ],
        "mini",
        [helper.make_tensor_value_info("kep", TensorProto.FLOAT, ["N", 3, 224, 224])],
        [helper.make_tensor_value_info("logit", TensorProto.FLOAT, ["N", 3])],
        [suly, eltolas],
    )
    m = helper.make_model(graf, opset_imports=[helper.make_opsetid("", 17)])
    m.ir_version = 10
    onnx.save(m, tmp_path / "modell.onnx")
    (tmp_path / "modell.json").write_text(
        json.dumps(
            {
                "osztalyok": ["angular_leaf_spot", "bean_rust", "healthy"],
                "architektura": "mini",
                "meret": 224,
                "atmeretezes": 256,
                "adat_verzio": "teszt",
                "kod_verzio": "teszt",
            }
        )
    )
    monkeypatch.setenv("MODELL_MAPPA", str(tmp_path))
    from babfelismero import api

    api.modell.cache_clear()
    yield tmp_path
    api.modell.cache_clear()


@pytest.fixture
def minta_kep() -> Image.Image:
    """Szintetikus, nem négyzetes kép színátmenettel, hogy az átméretezés és a kivágás is számítson."""
    x = np.linspace(0, 255, 500, dtype=np.uint8)
    y = np.linspace(0, 255, 375, dtype=np.uint8)
    rgb = np.stack([np.tile(x, (375, 1)), np.tile(y[:, None], (1, 500)), np.full((375, 500), 90, np.uint8)], axis=2)
    return Image.fromarray(rgb)


@pytest.fixture
def minta_jpeg(minta_kep) -> bytes:
    puffer = io.BytesIO()
    minta_kep.save(puffer, format="JPEG")
    return puffer.getvalue()
