"""Tek karede urun zinciri gorunurlugunu olcer. Urun dosyasina yazmaz."""

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
from core.zincir import goruntu_tespit

KARE = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test\dogru_montaj_o20_T01.jpg"
)
MODEL = KOK / "model" / "v19_best.onnx"
AYAR = KOK / "configs" / "vision.json"


def cerceve(gorunur):
    kayit = {
        "image_path": str(KARE),
        "decision_point_id": "T01",
        "source": "representative",
        "image": {"width": 640, "height": 640, "path": str(KARE)},
        "session_id": "tani",
        "event_type": "OBSERVE",
        "timestamp_ms": 0,
        "frame_id": "0",
        "model": str(MODEL),
    }
    if gorunur is not None:
        kayit["visibility"] = gorunur
    return kayit


def main():
    satir, gozlem = goruntu_tespit(str(MODEL), str(AYAR), cerceve(None))
    print("varsayilan", [(p["part_id"], p["visibility"], p["bbox"] is not None) for p in gozlem["parts"]])
    gorunur = {ad: "VISIBLE" for ad in ("S1", "B1", "W1", "C1", "K1")}
    satir, gozlem = goruntu_tespit(str(MODEL), str(AYAR), cerceve(gorunur))
    print("visible", [(p["part_id"], p["visibility"], p["bbox"] is not None) for p in gozlem["parts"]])
    print("satir", [(s["part_id"], s["visibility"], s["bbox"] is not None) for s in satir])


if __name__ == "__main__":
    main()
