"""V21 ONNX aktarimi. Urun model klasorune yazmaz."""

import hashlib
from pathlib import Path

import torch
from ultralytics import YOLO

V21 = Path(__file__).resolve().parent
KOK = V21.parents[1]
CIKTI = V21 / "cikti"
V19_ONNX = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"
V20_ONNX = "97137f40772eba10a0dff8def306157e2f6db0f6ef2bfb2404e3110e76d8d275"


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def main():
    import torch.onnx._internal.torchscript_exporter.onnx_proto_utils as arac

    arac._add_onnxscript_fn = lambda proto, custom_opsets: proto
    model = YOLO(str(CIKTI / "v21_best.pt")).model.eval().cpu()
    hedef = CIKTI / "v21_best.onnx"
    torch.onnx.export(
        model,
        torch.zeros(1, 3, 320, 320),
        str(hedef),
        opset_version=13,
        input_names=["images"],
        output_names=["output0"],
        dynamo=False,
    )
    if sha256(KOK / "model" / "v19_best.onnx") != V19_ONNX:
        raise SystemExit("v19 onnx degisti")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx") != V20_ONNX:
        raise SystemExit("v20 onnx degisti")
    print(hedef.stat().st_size, sha256(hedef))


if __name__ == "__main__":
    main()
