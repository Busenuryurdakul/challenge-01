"""Temsilî V20 aday zinciri. Fiziksel başarı ve yarışma skoru değildir."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import zincir_isle


PARCALAR = (
    ("shaft_1", 0, "shaft", "shaft_seat"),
    ("bearing_1", 1, "bearing", "bearing_seat"),
    ("washer_1", 2, "washer", "washer_seat"),
    ("circlip_1", 3, "circlip", "circlip_seat"),
    ("cover_1", 4, "cover", "cover_seat"),
)


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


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


def _gozlem(nokta, zaman, bosluk, olay="OBSERVE"):
    parcalar = []
    for kayit in PARCALAR:
        parcalar.append(_parca(*kayit, [10, 10, 20, 20], 0.9, bosluk if kayit[0] == "bearing_1" else None))
    return {
        "schema_version": "1.3.0",
        "session_id": "session_temsil",
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": olay,
        "image": {"width": 320, "height": 320},
        "parts": parcalar,
    }


def _temsil_recete():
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
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--kayit", type=Path, default=KOK / "kayitlar")
    argumanlar = ayristirici.parse_args()
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    if uretim["verification"]["status"] != "UNVERIFIED":
        raise SystemExit("uretim_recetesi_degisti")
    recete = _temsil_recete()
    ilk = _gozlem("E02", 1000, 0.8)
    sonraki = _gozlem("E02R", 2000, 0.4, "RECHECK")
    yeni = KararBaglanti(recete).karar(sonraki)
    paket = zincir_isle(
        recete,
        ilk,
        ortam="test",
        yeni_gozlemler=[sonraki],
        yeni_karar=yeni,
        kayit_koku=argumanlar.kayit,
    )
    print(json.dumps({
        "yol": "temsil_e02",
        "aday": "v20",
        "error_codes": paket["karar"]["error_codes"],
        "plan": None if paket["kurtarma"]["mesaj"] is None else paket["kurtarma"]["mesaj"]["status"],
        "uygulandi": paket["kurtarma"]["uygulandi"],
        "verify": None if paket["dogrulama"]["mesaj"] is None else paket["dogrulama"]["mesaj"]["result"],
        "fiziksel_basari": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
