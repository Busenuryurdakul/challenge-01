"""V20 adayını mevcut operatör kaydına yazar. Ürün modeli değişmez.

    py -3 aday/v20_ui.py --kayit kayitlar-v20-aday
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from core.zincir import goruntu_tespit, zincir_isle

MODEL = KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx"
AYAR = KOK / "configs" / "v20_aday.json"
VARSAYILAN_KARE = KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"


def main():
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--kayit", type=Path, default=KOK / "kayitlar-v20-aday")
    ayristirici.add_argument("--goruntu", type=Path, default=VARSAYILAN_KARE)
    ayristirici.add_argument("--model", type=Path, default=MODEL)
    argumanlar = ayristirici.parse_args()
    urun = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    if urun["verification"]["status"] != "UNVERIFIED":
        raise SystemExit("uretim_recetesi_degisti")
    if not argumanlar.model.is_file():
        raise SystemExit("model_yok")
    import cv2

    img = cv2.imread(str(argumanlar.goruntu))
    if img is None:
        raise SystemExit("goruntu_yok")
    gorunur = {yuva: "VISIBLE" for yuva in ("S1", "B1", "W1", "C1", "K1")}
    satirlar, gozlem = goruntu_tespit(
        str(argumanlar.model),
        str(AYAR),
        {
            "image_path": str(argumanlar.goruntu),
            "decision_point_id": "V20A",
            "source": "representative",
            "image": {"width": int(img.shape[1]), "height": int(img.shape[0]), "path": str(argumanlar.goruntu)},
            "session_id": "session_v20_aday",
            "event_type": "OBSERVE",
            "timestamp_ms": 1000,
            "frame_id": "1",
            "visibility": gorunur,
        },
    )
    paket = zincir_isle(urun, gozlem, ortam="production", kayit_koku=argumanlar.kayit, tespit=satirlar)
    print(json.dumps({
        "aday": "v20",
        "urun_modeli_degisti": False,
        "risk": paket["karar"]["risk"],
        "error_codes": paket["karar"]["error_codes"],
        "unknown": all(parca["visibility"] == "UNKNOWN" or parca.get("bbox") for parca in gozlem["parts"]),
        "kurtarma": paket["kurtarma"]["neden"],
        "fiziksel_basari": False,
        "kayit": str(argumanlar.kayit),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
