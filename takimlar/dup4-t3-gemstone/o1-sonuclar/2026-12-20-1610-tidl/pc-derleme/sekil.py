"""V19 ONNX dosyasina sekil bilgisi ekler. Kaynak model degismez; ayri kopya yazilir."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from onnx import numpy_helper

sys.path.insert(0, "/is/o1-aktarim/src")
import cv2 as cv  # noqa: E402
from vision.runtime import prep  # noqa: E402

KAYNAK = Path("/is/o1-aktarim/model/v19_best.onnx")
HEDEF = Path("/is/model_tidl/v19_best_sekilli.onnx")
KAL = Path("/is/o1-aktarim/kalibrasyon")


def sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def agirlik_ozeti(model):
    h = hashlib.sha256()
    for t in sorted(model.graph.initializer, key=lambda x: x.name):
        h.update(t.name.encode())
        h.update(numpy_helper.to_array(t).tobytes())
    return h.hexdigest()


def dugum_ozeti(model):
    h = hashlib.sha256()
    for n in model.graph.node:
        h.update(n.SerializeToString())
    return h.hexdigest()


kaynak = onnx.load(str(KAYNAK))
sekilli = onnx.shape_inference.infer_shapes(kaynak, check_type=True, strict_mode=True)
onnx.checker.check_model(sekilli)
HEDEF.parent.mkdir(parents=True, exist_ok=True)
onnx.save(sekilli, str(HEDEF))

oturum_a = ort.InferenceSession(str(KAYNAK), providers=["CPUExecutionProvider"])
oturum_b = ort.InferenceSession(str(HEDEF), providers=["CPUExecutionProvider"])
fark = 0.0
sayi = 0
for yol in sorted(KAL.iterdir()):
    if yol.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        continue
    veri, _ = prep(cv.imread(str(yol)))
    a = oturum_a.run(None, {"images": veri})[0]
    b = oturum_b.run(None, {"images": veri})[0]
    fark = max(fark, float(np.abs(a - b).max()))
    sayi += 1

rapor = {
    "kaynak": str(KAYNAK),
    "kaynak_sha256": sha(KAYNAK),
    "hedef": str(HEDEF),
    "hedef_sha256": sha(HEDEF),
    "kaynak_value_info": len(kaynak.graph.value_info),
    "hedef_value_info": len(sekilli.graph.value_info),
    "dugum_sayisi": [len(kaynak.graph.node), len(sekilli.graph.node)],
    "dugumler_ayni": dugum_ozeti(kaynak) == dugum_ozeti(sekilli),
    "agirliklar_ayni": agirlik_ozeti(kaynak) == agirlik_ozeti(sekilli),
    "opset": [o.version for o in kaynak.opset_import],
    "cpu_karsilastirma_goruntu": sayi,
    "cpu_cikti_max_abs_fark": fark,
    "not": "Sadece sekil bilgisi eklendi. Urun modeli V19 degismedi.",
}
Path("/is/cikti/sekil_raporu.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(rapor, ensure_ascii=False, indent=2))
