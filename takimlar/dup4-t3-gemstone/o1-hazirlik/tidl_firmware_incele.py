"""TIDL/vision firmware ve kutuphane izlerini kaydeder. Kurulum yapmaz."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

CIKTI = Path.home() / "o1-aktarim" / "sonuclar" / "tidl_ortam"
CIKTI.mkdir(parents=True, exist_ok=True)


def calistir(komut):
    try:
        p = subprocess.run(komut, capture_output=True, text=True, timeout=20)
        return {"kod": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    except Exception as exc:
        return {"kod": -1, "stdout": "", "stderr": str(exc)}


def liste(yol):
    p = Path(yol)
    if not p.exists():
        return None
    if p.is_file():
        return {"dosya": str(p), "boyut": p.stat().st_size}
    kayit = []
    for alt in sorted(p.iterdir()):
        kayit.append({"ad": alt.name, "dizin": alt.is_dir(), "boyut": None if alt.is_dir() else alt.stat().st_size})
    return kayit


rapor = {
    "kurulum_yapilmadi": True,
    "firmware_vision_apps_eaik": liste("/usr/lib/firmware/vision_apps_eaik"),
    "firmware_lib": liste("/lib/firmware/vision_apps_eaik"),
    "libtivision_apps": liste("/usr/lib/libtivision_apps.so"),
    "usr_lib_vision": [],
    "ldconfig_tidl": calistir(["bash", "-lc", "ldconfig -p | grep -Ei 'tidl|openvx|tivision|vx_|onnx' || true"]),
    "lsmod": calistir(["bash", "-lc", "lsmod | grep -Ei 'tidl|c7x|vision|remoteproc|rpmsg' || true"]),
    "remoteproc": liste("/sys/class/remoteproc"),
    "python_moduller": {},
}

for kok in (Path("/usr/lib"), Path("/usr/lib/aarch64-linux-gnu"), Path("/lib")):
    if not kok.exists():
        continue
    for p in kok.glob("*"):
        n = p.name.lower()
        if any(k in n for k in ("tidl", "openvx", "tivision", "vx_", "c7x", "onnx")):
            rapor["usr_lib_vision"].append({"yol": str(p), "boyut": p.stat().st_size if p.is_file() else None})

for ad in ("tidl", "tvm", "onnxruntime", "cv2", "edgeai"):
    try:
        mod = __import__(ad)
        rapor["python_moduller"][ad] = {"var": True, "dosya": getattr(mod, "__file__", None), "surum": getattr(mod, "__version__", None)}
    except Exception as exc:
        rapor["python_moduller"][ad] = {"var": False, "hata": str(exc)}

try:
    import onnxruntime as ort
    rapor["python_moduller"]["onnxruntime_providers"] = ort.get_available_providers()
except Exception as exc:
    rapor["python_moduller"]["onnxruntime_providers_hata"] = str(exc)

hedef = CIKTI / "tidl_firmware.json"
hedef.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: rapor[k] for k in rapor if k != "usr_lib_vision"}, ensure_ascii=False, indent=2))
print("usr_lib_vision", len(rapor["usr_lib_vision"]))
for satir in rapor["usr_lib_vision"]:
    print(satir)
