"""Duzeltme sonrasi V19 ve V20 ayni sentetik oturumlarda olculur.

Yeni egitim yoktur. Etiket karar motoruna girmez. Sonuc fiziksel dogrulama degildir.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
SECIM = KOK / "training" / "model-secim"
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(SECIM))

from olc import (
    HASH,
    MODELLER,
    e04_olc,
    kareler,
    onnx_bilgi,
    sha256,
    temsil_recete,
    tespit_olc,
    zincir_olc,
)

CIKTI = Path(__file__).resolve().parent / "cikti"


def main():
    if sha256(KOK / "model" / "v19_best.pt") != HASH["v19_pt"]:
        raise SystemExit("v19 pt")
    if sha256(KOK / "model" / "v19_best.onnx") != HASH["v19_onnx"]:
        raise SystemExit("v19 onnx")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt") != HASH["v20_pt"]:
        raise SystemExit("v20 pt")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx") != HASH["v20_onnx"]:
        raise SystemExit("v20 onnx")
    if sha256(KOK / "training" / "v21" / "cikti" / "v21_best.onnx") != HASH["v21_onnx"]:
        raise SystemExit("v21 onnx")
    urun = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    temsil = temsil_recete()
    oturumlar = kareler()
    CIKTI.mkdir(parents=True, exist_ok=True)
    rapor = {
        "fiziksel_veri": False,
        "physical_data_collected": False,
        "sentetik": True,
        "resmi_micro_f1": False,
        "etiket_motora_girmedi": True,
        "oturum": 30,
        "kare": 120,
        "esik": 0.5,
        "uretim_recetesi_degisti": False,
        "urun_modeli_degisti": False,
        "modeller": {},
    }
    for ad in ("v19", "v20"):
        bilgi = MODELLER[ad]
        print("olcum", ad)
        onnx = onnx_bilgi(bilgi["onnx"])
        if not onnx["uyumlu"]:
            raise SystemExit("onnx " + ad)
        tespit = tespit_olc(bilgi["onnx"], oturumlar)
        uretim = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, urun, "production", False)
        temsil_urun_gorunum = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil, "test", False)
        temsil_visible = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil, "test", True)
        e04 = e04_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil)
        rapor["modeller"][ad] = {
            "onnx": onnx,
            "tespit": tespit,
            "uretim_zinciri": uretim,
            "temsil_varsayilan_gorunurluk": temsil_urun_gorunum,
            "temsil_visible_test": temsil_visible,
            "e04_close": e04,
        }
        print(
            ad,
            "f1",
            round(tespit["f1"], 3),
            "micro",
            round(temsil_visible["micro"]["micro_f1"], 3),
            "unknown",
            round(temsil_visible["unknown_oran"], 3),
            "plan",
            temsil_visible["plan"]["plan_found"],
            "/",
            temsil_visible["plan"]["gerek"],
        )
    if sha256(KOK / "model" / "v19_best.onnx") != HASH["v19_onnx"]:
        raise SystemExit("v19 sonra")
    (CIKTI / "sonuc.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("yazildi", CIKTI / "sonuc.json")


if __name__ == "__main__":
    main()
