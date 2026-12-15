"""Bağımsız referans karelerinden yerel ölçek doğrulaması."""
import argparse
import json
import math
from pathlib import Path


def verify(cfg, checks, tolerance):
    cal = cfg["calibration"]
    scale = cal["mm_per_px"]
    if not all(math.isfinite(v) and v > 0 for v in (scale, tolerance)):
        raise ValueError("Geçersiz tolerans veya ölçek")
    if len(checks) < 3 or len({r["frame"] for r in checks}) != len(checks):
        raise ValueError("En az üç ayrı kontrol karesi gerekli")
    errors = []
    for r in checks:
        if not r["frame"] or r["size"] != cfg["size"] or r["size"] != cal["size"]:
            raise ValueError("Kare veya çözünürlük hatası")
        mm, px = r["reference_mm"], r["pixels"]
        if not all(math.isfinite(v) and v > 0 for v in (mm, px)):
            raise ValueError("Geçersiz ölçüm")
        errors.append(abs(px * scale - mm))
    if max(errors) > tolerance:
        raise ValueError(f"En yüksek hata {max(errors):.4f} mm, kalibrasyon reddedildi")
    return dict(cfg, calibration=dict(cal, validated=True, checks=checks,
                                      tolerance_mm=tolerance, errors_mm=errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    parser.add_argument("checks", type=Path)
    parser.add_argument("tolerance_mm", type=float)
    parser.add_argument("out", type=Path)
    a = parser.parse_args()
    result = verify(json.loads(a.config.read_text()), json.loads(a.checks.read_text()), a.tolerance_mm)
    with a.out.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
