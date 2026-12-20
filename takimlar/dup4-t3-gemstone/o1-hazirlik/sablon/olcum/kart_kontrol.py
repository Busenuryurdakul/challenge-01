"""Kart ortam kaydı. Çıkarım yapmaz, metrik doldurmaz."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "edge"))

from ortak import kart_izi  # noqa: E402
from o1_probe import incele  # noqa: E402


def _komut(ad):
    import subprocess

    try:
        cikti = subprocess.check_output(ad, text=True, stderr=subprocess.STDOUT)
    except (OSError, subprocess.CalledProcessError) as exc:
        return str(exc)
    return cikti.strip()


def main():
    iz = kart_izi()
    saglayicilar = None
    ort_surum = None
    try:
        import onnxruntime as ort

        saglayicilar = list(ort.get_available_providers())
        ort_surum = getattr(ort, "__version__", None)
    except ImportError:
        saglayicilar = None
    rapor = {
        "kart": iz,
        "o1_probe": incele(),
        "uname_m": _komut(["uname", "-m"]) if iz["linux"] else None,
        "nproc": _komut(["nproc"]) if iz["linux"] else None,
        "free": _komut(["free", "-h"]) if iz["linux"] else None,
        "onnxruntime": ort_surum,
        "saglayicilar": saglayicilar,
        "tidl_listelendi": bool(saglayicilar and "TIDLExecutionProvider" in saglayicilar),
        "tidl_tools_path": os.environ.get("TIDL_TOOLS_PATH"),
        "tidl_aktif": False,
        "o1_olcumu": False,
        "metrik": None,
        "neden": "cikarim_yapilmadi",
    }
    cikti = KOK / "sonuclar"
    cikti.mkdir(parents=True, exist_ok=True)
    yol = cikti / "kart_kontrol.json"
    yol.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rapor, ensure_ascii=False, indent=2))
    if not iz["o1_uzerinde"]:
        raise SystemExit(3)


if __name__ == "__main__":
    main()
