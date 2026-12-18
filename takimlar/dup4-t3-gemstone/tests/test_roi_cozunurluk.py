"""320 model girişi ile kaynak çözünürlük ayrımı. Fiziksel kalibrasyon üretmez.

    py -3 tests/test_roi_cozunurluk.py
"""

import sys
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from vision.runtime import observe, prep, roi_kaynak


def _cfg():
    return {
        "session_id": "demo",
        "size": [320, 320],
        "min_conf": 0.5,
        "calibration": None,
        "slots": {
            "S1": {"name": "shaft", "roi": [0, 0, 320, 320]},
            "B1": {"name": "bearing", "roi": [0, 0, 160, 320]},
            "W1": {"name": "washer", "roi": [0, 0, 320, 320]},
            "C1": {"name": "circlip", "roi": [0, 0, 320, 320]},
            "K1": {"name": "cover", "roi": [0, 0, 320, 320]},
        },
    }


def test_letterbox_640_kaynak_320_giris():
    img = np.zeros((640, 640, 3), np.uint8)
    blob, (x, y, sx, sy) = prep(img)
    assert blob.shape == (1, 3, 320, 320)
    assert (x, y) == (0, 0)
    assert (sx, sy) == (0.5, 0.5)
    assert (10 - x) / sx == 20
    kare = np.zeros((320, 320, 3), np.uint8)
    blob320, (x0, y0, sx0, sy0) = prep(kare)
    assert blob320.shape == (1, 3, 320, 320)
    assert (x0, y0, sx0, sy0) == (0, 0, 1.0, 1.0)


def test_roi_kaynak_cozunurluge_olceklenir():
    img = np.zeros((640, 640, 3), np.uint8)
    assert roi_kaynak([0, 0, 160, 320], [320, 320], img) == (0.0, 0.0, 320.0, 640.0)
    kare = np.zeros((320, 320, 3), np.uint8)
    assert roi_kaynak([0, 0, 160, 320], [320, 320], kare) == (0.0, 0.0, 160.0, 320.0)


def test_640_karede_roi_eslesir_gap_null_kalir():
    img = np.zeros((640, 640, 3), np.uint8)
    dets = [
        {"name": "bearing", "bbox": [180, 300, 240, 360], "center": [210, 330], "confidence": 0.9},
        {"name": "shaft", "bbox": [40, 40, 80, 80], "center": [60, 60], "confidence": 0.9},
    ]
    satirlar = observe(img, dets, _cfg(), 0, 0)
    by_id = {satir["part_id"]: satir for satir in satirlar}
    assert by_id["B1"]["bbox"] == [180, 300, 240, 360]
    assert by_id["S1"]["bbox"] == [40, 40, 80, 80]
    assert by_id["B1"]["gap_mm"] is None
    assert by_id["B1"]["visibility"] == "UNKNOWN"


def test_320_roi_disindaki_640_merkez_eslesmez():
    img = np.zeros((640, 640, 3), np.uint8)
    dets = [{"name": "bearing", "bbox": [400, 40, 460, 100], "center": [430, 70], "confidence": 0.9}]
    satirlar = observe(img, dets, _cfg(), 0, 0)
    bearing = [satir for satir in satirlar if satir["part_id"] == "B1"][0]
    assert bearing["bbox"] is None


if __name__ == "__main__":
    test_letterbox_640_kaynak_320_giris()
    test_roi_kaynak_cozunurluge_olceklenir()
    test_640_karede_roi_eslesir_gap_null_kalir()
    test_320_roi_disindaki_640_merkez_eslesmez()
    print("PASS")
