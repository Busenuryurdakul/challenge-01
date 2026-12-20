"""Entegrasyon sonrası yerel kayıt. Fiziksel başarı değildir."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import goruntu_tespit, zincir_isle

CIKTI = KOK / "dogrulama-entegrasyon"
UI_KAYIT = Path.home() / "AppData" / "Local" / "Temp" / "dup4-t79u-ui-kayit"

PARCALAR = (
    ("shaft_1", 0, "shaft", "shaft_seat"),
    ("bearing_1", 1, "bearing", "bearing_seat"),
    ("washer_1", 2, "washer", "washer_seat"),
    ("circlip_1", 3, "circlip", "circlip_seat"),
    ("cover_1", 4, "cover", "cover_seat"),
)


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _yaz(yol, veri):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _parca(kimlik, sinif, ad, bolge, kutu, guven, bosluk=None):
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sinif,
        "class_name": ad,
        "bbox": kutu,
        "confidence": guven,
        "visibility": "VISIBLE",
        "gap_mm": bosluk,
        "evidence_id": "ev_{0}".format(kimlik),
    }


def _gozlem(nokta, zaman, bosluk, olay="OBSERVE", oturum="session_temsil"):
    parcalar = [_parca(*kayit, [10, 10, 20, 20], 0.9, bosluk if kayit[0] == "bearing_1" else None) for kayit in PARCALAR]
    return {
        "schema_version": "1.3.0",
        "session_id": oturum,
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": olay,
        "image": {"width": 320, "height": 320},
        "parts": parcalar,
    }


def _temsil():
    recete = copy.deepcopy(_oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json"))
    recete["recipe_id"] = "temsil-calisma"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["verification"] = {
        "status": "VERIFIED",
        "sequence_verified": True,
        "dependencies_verified": True,
        "access_verified": True,
        "install_remove_verified": True,
        "tolerances_measured": True,
        "close_preconditions_verified": True,
    }
    recete["sequence"] = {"status": "VERIFIED", "part_ids": [kayit[0] for kayit in PARCALAR]}
    for kayit in recete["dependencies"]:
        kayit["status"] = "VERIFIED"
    for kayit in recete["close_preconditions"]:
        kayit["status"] = "VERIFIED"
    recete["geometry_requirements"][0]["status"] = "MEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = 0.5
    recete["geometry_requirements"][0]["comparator"] = "lte"
    recete["operations"].append({
        "action": "INSTALL",
        "part_id": "circlip_1",
        "region_id": "circlip_seat",
        "preconditions": [{"part_id": "washer_1", "assembly_state": "FULL"}],
        "transition": {"from_state": "MISSING", "to_state": "FULL"},
        "status": "REPRESENTATIVE",
    })
    return recete


def main():
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    satirlar, gozlem = goruntu_tespit(
        KOK / "model" / "v19_best.onnx",
        KOK / "configs" / "vision.json",
        {
            "image_path": str(KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"),
            "decision_point_id": "Y01",
            "source": "representative",
            "image": {
                "width": 320,
                "height": 320,
                "path": "kutu-test-seti/goruntuler/p00_s16_0.jpg",
            },
            "session_id": "session_yolo",
            "event_type": "OBSERVE",
            "timestamp_ms": 1000,
            "frame_id": "1",
        },
    )
    yolo = zincir_isle(uretim, gozlem, ortam="production", kayit_koku=CIKTI / "kayit", tespit=satirlar)
    kutular = [
        {
            "part_id": parca["part_id"],
            "bbox": parca["bbox"],
            "confidence": parca["confidence"],
            "visibility": parca["visibility"],
            "assembly_state": next(k["assembly_state"] for k in yolo["karar"]["parts"] if k["part_id"] == parca["part_id"]),
        }
        for parca in gozlem["parts"]
    ]
    recete = _temsil()
    ilk = _gozlem("E02", 2000, 0.8)
    motor = zincir_isle(recete, ilk, ortam="test")
    sonraki = _gozlem("E02R", 3000, 0.4, "RECHECK")
    yeni = KararBaglanti(recete).karar(sonraki)
    temsil = zincir_isle(
        recete,
        ilk,
        ortam="test",
        yeni_gozlemler=[sonraki],
        yeni_karar=yeni,
        kayit_koku=CIKTI / "kayit",
    )
    zincir_isle(uretim, gozlem, ortam="production", kayit_koku=UI_KAYIT, tespit=satirlar)
    ozet = {
        "temsil": True,
        "fiziksel_basari": False,
        "yolo": {
            "satir_kutu": sum(1 for satir in satirlar if satir.get("bbox")),
            "gozlem_kutu": sum(1 for parca in gozlem["parts"] if parca.get("bbox")),
            "visibility": sorted({parca["visibility"] for parca in gozlem["parts"]}),
            "assembly_state": sorted({parca["assembly_state"] for parca in yolo["karar"]["parts"]}),
            "risk": yolo["karar"]["risk"],
            "error_codes": yolo["karar"]["error_codes"],
            "kurtarma": yolo["kurtarma"]["neden"],
            "parcalar": kutular,
        },
        "temsil_e02": {
            "producer": motor["karar"]["producer"],
            "error_codes": motor["karar"]["error_codes"],
            "plan": None if temsil["kurtarma"]["mesaj"] is None else temsil["kurtarma"]["mesaj"]["status"],
            "uygulandi": temsil["kurtarma"]["uygulandi"],
            "verify": None if temsil["dogrulama"]["mesaj"] is None else temsil["dogrulama"]["mesaj"]["result"],
            "gercek_basari": temsil["dogrulama"]["gercek_basari"],
            "dama": temsil["dama"]["processed"],
            "adg_kenar": len(temsil["adg"]["kenarlar"]),
        },
        "uretim_recete": uretim["verification"]["status"],
        "ui_kayit": str(UI_KAYIT),
    }
    _yaz(CIKTI / "OZET.json", ozet)
    print(json.dumps(ozet, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
