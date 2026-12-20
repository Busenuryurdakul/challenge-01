"""PC ilk-40 kosusu icin tepe RAM. Mevcut sonuc dosyasinin uzerine yazmaz."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HAZIRLIK = Path(__file__).resolve().parent
TAKIM = HAZIRLIK.parent
sys.path.insert(0, str(HAZIRLIK))
sys.path.insert(0, str(TAKIM / "src"))

import cv2 as cv
from tam_test import bellek
from vision.runtime import detect, session

MODEL = TAKIM / "model" / "v19_best.onnx"
TEST = TAKIM / "kutu-test-seti" / "goruntuler"
CIKTI = TAKIM / "o1-sonuclar" / "2026-12-18-1126" / "pc_ilk40" / "pc_ilk40_ram.json"


def main():
    ornekler = sorted(p for p in TEST.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})[:40]
    net = session(str(MODEL), "cpu")
    ilk = cv.imread(str(ornekler[0]))
    for _ in range(3):
        detect(net, ilk, 0.5)
    for yol in ornekler:
        img = cv.imread(str(yol))
        detect(net, img, 0.5)
    rapor = {
        "etiket": "pc_ilk40_ram",
        "ornek_sayisi": 40,
        "ram_bayt": bellek(),
        "not": "pc_ilk40.json uzerine yazilmadi; onceki RAM alani HANDLE kesilmesi nedeniyle 0 idi",
        "o1_olcumu": False,
    }
    if CIKTI.exists():
        raise SystemExit("cikti zaten var: " + str(CIKTI))
    CIKTI.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rapor, ensure_ascii=False))


if __name__ == "__main__":
    main()
