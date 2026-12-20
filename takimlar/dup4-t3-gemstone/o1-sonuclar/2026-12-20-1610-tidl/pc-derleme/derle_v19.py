"""V19 TIDL derlemesi. Secenekler vision.runtime.session('compile') ile aynidir.

Takim kodu degismez. Saglayici listesi kontrol yerine rapora yazilir.
"""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "/is/o1-aktarim/src")
import cv2 as cv  # noqa: E402
import onnxruntime as ort  # noqa: E402
from vision.runtime import detect  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--model", type=Path, required=True)
p.add_argument("--kalibrasyon", type=Path, default=Path("/is/o1-aktarim/kalibrasyon"))
p.add_argument("--artifacts", type=Path, required=True)
p.add_argument("--bits", default="8")
p.add_argument("--ek", default="{}", help="ek TIDL secenekleri, JSON")
a = p.parse_args()

goruntuler = sorted(y for y in a.kalibrasyon.iterdir() if y.suffix.lower() in (".jpg", ".jpeg", ".png"))
a.artifacts.mkdir(parents=True, exist_ok=False)
secenek = {
    "artifacts_folder": str(a.artifacts.resolve()),
    "tidl_tools_path": os.environ["TIDL_TOOLS_PATH"],
    "tensor_bits": a.bits,
    "advanced_options:calibration_frames": str(len(goruntuler)),
    "advanced_options:calibration_iterations": "3",
}
secenek.update(json.loads(a.ek))
so = ort.SessionOptions()
so.intra_op_num_threads = 2
t0 = time.time()
s = ort.InferenceSession(str(a.model), sess_options=so,
                         providers=[("TIDLCompilationProvider", secenek), "CPUExecutionProvider"])
saglayici = list(s.get_providers())
for y in goruntuler:
    detect(s, cv.imread(str(y)), 0.5)
del s
sure = round(time.time() - t0, 1)
dosyalar = sorted(str(x.relative_to(a.artifacts)) for x in a.artifacts.rglob("*") if x.is_file())
ozet = hashlib.sha256(a.model.read_bytes()).hexdigest()
(a.artifacts / "sha256.txt").write_text(ozet + "\n", encoding="utf-8")
rapor = {
    "model": str(a.model),
    "model_sha256": ozet,
    "secenekler": secenek,
    "oturum_saglayicilar": saglayici,
    "kalibrasyon": [y.name for y in goruntuler],
    "sure_s": sure,
    "artifact_dosyalari": dosyalar,
    "derleme": any(d.endswith(".bin") for d in dosyalar),
}
(a.artifacts.parent / (a.artifacts.name + "_rapor.json")).write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(rapor, ensure_ascii=False, indent=2))
