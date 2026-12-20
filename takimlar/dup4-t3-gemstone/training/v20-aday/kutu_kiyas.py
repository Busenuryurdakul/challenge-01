"""Ayni 320 kutu karesinde uc ONNX kutusunu sayar. Urun dosyasina yazmaz."""

import json
import sys
from pathlib import Path

import cv2

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
from vision.runtime import detect, session

KARE = KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"
MODELLER = {
    "v19": KOK / "model" / "v19_best.onnx",
    "v20_pilot": KOK / "training" / "v20-pilot" / "cikti" / "v20_pilot_best.onnx",
    "v20_aday": Path(__file__).resolve().parent / "cikti" / "v20_aday_best.onnx",
}


def main():
    goruntu = cv2.imread(str(KARE))
    kayit = {"kare": str(KARE), "boyut": [goruntu.shape[1], goruntu.shape[0]], "esik": 0.5, "modeller": {}}
    for ad, yol in MODELLER.items():
        tespit = detect(session(str(yol)), goruntu, 0.5)
        kayit["modeller"][ad] = [
            {"name": t["name"], "bbox": t["bbox"], "confidence": t["confidence"]} for t in tespit
        ]
        print(ad, len(tespit), [t["name"] for t in tespit])
    hedef = Path(__file__).resolve().parent / "cikti" / "kutu_kiyas.json"
    hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
