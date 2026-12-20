"""Kart kimlik kanitini kaydeder. Bayraklari true yapmaz."""

from __future__ import annotations

import json
import os
import platform
import subprocess
from pathlib import Path

CIKTI = Path.home() / "o1-aktarim" / "sonuclar" / "o1_dogrulama"
CIKTI.mkdir(parents=True, exist_ok=True)


def oku(yol):
    p = Path(yol)
    if not p.is_file():
        return None
    return p.read_text(encoding="utf-8", errors="replace")


def calistir(komut):
    p = subprocess.run(komut, capture_output=True, text=True)
    return {"kod": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}


rapor = {
    "hostname": calistir(["hostname"]),
    "uname": calistir(["uname", "-a"]),
    "machine": platform.machine(),
    "system": platform.system(),
    "python": platform.python_version(),
    "device_tree_model": oku("/proc/device-tree/model"),
    "device_tree_compatible": oku("/proc/device-tree/compatible"),
    "os_release": oku("/etc/os-release"),
    "opt_var": Path("/opt").exists(),
    "t3_edgeai_env": Path("/opt/t3-edgeai-env").is_file(),
    "uEnv": oku("/boot/uEnv.txt"),
    "nproc": calistir(["nproc"]),
    "lscpu_model": calistir(["bash", "-lc", "lscpu | grep -E 'Model name|CPU\\(s\\)|Architecture'"]),
    "free": calistir(["free", "-h"]),
    "uid": os.geteuid(),
    "o1_olcumu": False,
    "tidl_aktif": False,
    "neden_o1_olcumu_false": [
        "/opt/t3-edgeai-env yok",
        "kart_izi() linux+aarch64+/opt/t3-edgeai-env ister",
        "TIDLExecutionProvider yok",
    ],
}
hedef = CIKTI / "kart_kimlik.json"
hedef.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(rapor, ensure_ascii=False, indent=2))
