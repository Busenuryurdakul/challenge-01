"""Observation kanıtının karar motoruna ulaşması. Temsilî sonuç fiziksel başarı değildir.

    py -3 tests/test_kanit_zincir.py
"""

import copy
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import zincir_isle
from decision.tespit import parca_kaniti
from recovery.recover import kurtar
from recovery.verify import dogrula_plani
from vision.adapter import uyarla


PARCALAR = (
    ("S1", "shaft_1", 0, "shaft", "shaft_seat"),
    ("B1", "bearing_1", 1, "bearing", "bearing_seat"),
    ("W1", "washer_1", 2, "washer", "washer_seat"),
    ("C1", "circlip_1", 3, "circlip", "circlip_seat"),
    ("K1", "cover_1", 4, "cover", "cover_seat"),
)


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _temsil():
    recete = copy.deepcopy(_oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json"))
    recete["recipe_id"] = "kanit-zincir"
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
    recete["sequence"] = {"status": "VERIFIED", "part_ids": [kayit[1] for kayit in PARCALAR]}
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


def _satir(yuva, kutu, gorunur, bosluk=None, zaman=1000, olay="OBSERVE"):
    return {
        "session_id": "session_kanit",
        "frame_id": "1",
        "timestamp_ms": zaman,
        "part_id": yuva,
        "bbox": kutu,
        "confidence": 0.9 if kutu else 0.0,
        "visibility": gorunur,
        "gap_mm": bosluk,
        "evidence_id": "ev-" + yuva,
        "event_type": olay,
    }


def _gozlem(nokta, zaman, bos=(), gorunur="VISIBLE", olay="OBSERVE", bosluk=None, ortu=()):
    satirlar = []
    for yuva, kimlik, _sinif, _ad, _bolge in PARCALAR:
        if kimlik in ortu:
            satirlar.append(_satir(yuva, None, "OCCLUDED", zaman=zaman, olay=olay))
        elif kimlik in bos:
            satirlar.append(_satir(yuva, None, gorunur, zaman=zaman, olay=olay))
        else:
            gap = bosluk if kimlik == "bearing_1" else None
            satirlar.append(_satir(yuva, [10, 10, 40, 40], gorunur, gap, zaman, olay))
    return uyarla(
        satirlar,
        decision_point_id=nokta,
        source="representative",
        image={"width": 320, "height": 320},
        kalibrasyon={"validated": True, "mm_per_px": 0.05} if bosluk is not None else None,
    )


def test_bos_visible_yuva_motora_ulasir():
    gozlem = _gozlem("T01", 1000, bos=("washer_1",))
    pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
    assert pul["visibility"] == "VISIBLE"
    assert pul["bbox"] is None
    assert pul["confidence"] is None
    assert pul["region_id"] == "washer_seat"
    assert "assembly_state" not in pul
    kanit = parca_kaniti(pul)
    assert kanit["assembly_state"] == "MISSING"
    assert kanit["yok"] is True


def test_tespit_yoklugu_tek_basina_eksik_degildir():
    gozlem = _gozlem("T02", 1000, bos=("washer_1",), gorunur="UNKNOWN")
    pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
    assert pul["visibility"] == "UNKNOWN"
    assert pul["bbox"] is None
    assert parca_kaniti(pul)["assembly_state"] == "UNKNOWN"
    recete = _temsil()
    karar = KararBaglanti(recete).karar(gozlem)
    assert karar["error_codes"] == []
    assert karar["parts"][2]["assembly_state"] == "UNKNOWN"
    assert karar["risk"] == "UNVERIFIED"


def test_ortulu_parca_eksik_sayilmaz():
    gozlem = _gozlem("T03", 1000, ortu=("washer_1",))
    karar = KararBaglanti(_temsil()).karar(gozlem)
    assert "E01" not in karar["error_codes"]
    assert karar["parts"][2]["assembly_state"] == "UNKNOWN"


def test_e01_e04_temsil_ve_uretim_ayri():
    recete = _temsil()
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    e01 = _gozlem("E01", 1000, bos=("washer_1", "circlip_1", "cover_1"))
    karar = KararBaglanti(recete).karar(e01)
    assert karar["producer"] == "decision_engine"
    assert "E01" in karar["error_codes"]
    assert karar["parts"][2]["assembly_state"] == "MISSING"
    assert KararBaglanti(uretim).karar(e01)["error_codes"] == []
    assert KararBaglanti(uretim).karar(e01)["risk"] == "UNVERIFIED"
    e02 = _gozlem("E02", 2000, bosluk=0.8)
    karar = KararBaglanti(recete).karar(e02)
    assert karar["error_codes"] == ["E02"]
    assert karar["parts"][1]["assembly_state"] == "PARTIAL"
    e03 = _gozlem("E03", 3000, bos=("bearing_1", "cover_1"))
    karar = KararBaglanti(recete).karar(e03)
    assert "E03" in karar["error_codes"]
    e04 = _gozlem("E04", 4000, bos=("shaft_1",), olay="CLOSE")
    karar = KararBaglanti(recete).karar(e04)
    assert "E04" in karar["error_codes"]
    assert uretim["verification"]["status"] == "UNVERIFIED"
    assert uretim["geometry_requirements"][0]["tolerance_mm"] is None
    assert uretim["production_plan_allowed"] is False


def test_motor_karari_recover_verify():
    recete = _temsil()
    ilk = _gozlem("M1", 1000, bos=("washer_1", "circlip_1", "cover_1"))
    paket = zincir_isle(recete, ilk, ortam="test")
    assert paket["karar"]["producer"] == "decision_engine"
    assert "E01" in paket["karar"]["error_codes"]
    assert paket["kurtarma"]["mesaj"]["status"] == "PLAN_FOUND"
    assert paket["kurtarma"]["uygulandi"] is False
    assert paket["fiziksel_basari"] is False
    sonraki = _gozlem("M2", 2000, olay="RECHECK")
    yeni = KararBaglanti(recete).karar(sonraki)
    assert yeni["error_codes"] == []
    sonuc = dogrula_plani(recete, paket["kurtarma"]["mesaj"], [ilk, sonraki], yeni, ortam="test")
    assert sonuc.mesaj["result"] == "SUCCESS"
    assert sonuc.gercek_basari is False
    uretim = zincir_isle(_oku(KOK / "configs" / "assembly_recipe.json"), ilk, ortam="production")
    assert uretim["kurtarma"]["neden"] == "uretim_kapisi"
    assert uretim["karar"]["error_codes"] == []
    plan = kurtar(recete, paket["karar"], ortam="test", plan_id="plan_e01")
    assert plan.mesaj["addressed_error_codes"]


def main():
    test_bos_visible_yuva_motora_ulasir()
    test_tespit_yoklugu_tek_basina_eksik_degildir()
    test_ortulu_parca_eksik_sayilmaz()
    test_e01_e04_temsil_ve_uretim_ayri()
    test_motor_karari_recover_verify()
    print("kanit zincir testleri gecti")


if __name__ == "__main__":
    main()
