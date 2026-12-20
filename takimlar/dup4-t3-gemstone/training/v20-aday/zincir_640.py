"""640 kaynak kareyi urun vision.json ile zincire verir. Config yazmaz."""

import json
import sys
from pathlib import Path

import cv2

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
from app import GorselBaglanti, KararBaglanti
from vision.v19_gozlem import V19Gozlem

KARE = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test\dogru_montaj_o20_T01.jpg"
)
MODEL = Path(__file__).resolve().parent / "cikti" / "v20_aday_best.onnx"


def main():
    img = cv2.imread(str(KARE))
    ayar = json.loads((KOK / "configs" / "vision.json").read_text(encoding="utf-8"))
    gozlem = GorselBaglanti(V19Gozlem(str(MODEL), str(KOK / "configs" / "vision.json"))).gozlem({
        "image_path": str(KARE),
        "decision_point_id": "dp_v20_640",
        "source": "representative",
        "image": {"width": img.shape[1], "height": img.shape[0], "path": str(KARE)},
        "session_id": "demo",
        "event_type": "OBSERVE",
        "timestamp_ms": 0,
        "frame_id": "0",
        "model": str(MODEL),
    })
    recete = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    karar = KararBaglanti(recete).karar(gozlem)
    rapor = {
        "kaynak": [img.shape[1], img.shape[0]],
        "model_giris": [320, 320],
        "config_size": ayar["size"],
        "config_roi": ayar["slots"]["S1"]["roi"],
        "calibration": ayar["calibration"],
        "kutular": [
            {
                "part_id": p["part_id"],
                "bbox": p["bbox"],
                "confidence": p["confidence"],
                "visibility": p["visibility"],
                "gap_mm": p["gap_mm"],
            }
            for p in gozlem["parts"]
        ],
        "risk": karar["risk"],
        "recete": recete["verification"]["status"],
        "production_plan_allowed": recete["production_plan_allowed"],
    }
    hedef = Path(__file__).resolve().parent / "cikti" / "zincir_640.json"
    hedef.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"kutu": sum(1 for p in rapor["kutular"] if p["bbox"]), "risk": rapor["risk"], "gap": [p["gap_mm"] for p in rapor["kutular"]]}))


if __name__ == "__main__":
    main()
