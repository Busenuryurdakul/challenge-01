"""Temsilî Observation, karar motoru, MCRA ve Verify. Fiziksel başarı değildir.

    py -3 tests/test_temsil_zincir.py
"""

import copy
import json
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import zincir_isle
from recovery.recover import kurtar
from recovery.verify import dogrula_plani
from ui_feed import anlik


PARCALAR = (
    ("shaft_1", 0, "shaft", "shaft_seat"),
    ("bearing_1", 1, "bearing", "bearing_seat"),
    ("washer_1", 2, "washer", "washer_seat"),
    ("circlip_1", 3, "circlip", "circlip_seat"),
    ("cover_1", 4, "cover", "cover_seat"),
)


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _parca(kimlik, sinif, ad, bolge, gorunurluk="VISIBLE", kutu=None, guven=None, bosluk=None):
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sinif,
        "class_name": ad,
        "bbox": kutu,
        "confidence": guven,
        "visibility": gorunurluk,
        "gap_mm": bosluk,
        "evidence_id": "ev_{0}".format(kimlik),
    }


def _kutu(kayit, bosluk=None):
    return _parca(*kayit, "VISIBLE", [10, 10, 20, 20], 0.9, bosluk)


def _bos(kayit):
    return _parca(*kayit, "VISIBLE", None, None, None)


def _gozlem(nokta, zaman, parcalar, olay="OBSERVE"):
    return {
        "schema_version": "1.3.0",
        "session_id": "session_001",
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": olay,
        "image": {"width": 320, "height": 320},
        "parts": parcalar,
    }


def _hepsi(degis=None, bosluk=0.4):
    parcalar = []
    for kayit in PARCALAR:
        if degis and kayit[0] in degis:
            parcalar.append(degis[kayit[0]](kayit))
        else:
            parcalar.append(_kutu(kayit, bosluk if kayit[0] == "bearing_1" else None))
    return parcalar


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


def test_e01_e04_motor_ciktisi():
    recete = _temsil()
    e01 = _gozlem("E01", 1000, _hepsi({"washer_1": _bos, "circlip_1": _bos, "cover_1": _bos}))
    karar = KararBaglanti(recete).karar(e01)
    assert karar["producer"] == "decision_engine"
    assert "E01" in karar["error_codes"]
    assert karar["parts"][2]["assembly_state"] == "MISSING"
    e02 = _gozlem("E02", 2000, _hepsi(bosluk=0.8))
    karar = KararBaglanti(recete).karar(e02)
    assert karar["error_codes"] == ["E02"]
    assert karar["parts"][1]["assembly_state"] == "PARTIAL"
    e03 = _gozlem("E03", 3000, _hepsi({"bearing_1": _bos, "cover_1": _bos}))
    karar = KararBaglanti(recete).karar(e03)
    assert "E03" in karar["error_codes"]
    e04 = _gozlem("E04", 4000, _hepsi({"shaft_1": _bos}), "CLOSE")
    karar = KararBaglanti(recete).karar(e04)
    assert "E04" in karar["error_codes"]
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    assert KararBaglanti(uretim).karar(e01)["error_codes"] == []
    assert uretim["verification"]["status"] == "UNVERIFIED"
    assert uretim["geometry_requirements"][0]["tolerance_mm"] is None


def test_motor_karari_mcra_ve_verify():
    recete = _temsil()
    ilk = _gozlem("M1", 1000, _hepsi(bosluk=0.8))
    paket = zincir_isle(recete, ilk, ortam="test")
    assert paket["karar"]["error_codes"] == ["E02"]
    assert paket["karar"]["producer"] == "decision_engine"
    plan = kurtar(recete, paket["karar"], ortam="test", plan_id="plan_e02")
    assert plan.mesaj["status"] == "PLAN_FOUND"
    assert plan.mesaj["ordered_actions"][0]["action"] == "ADJUST"
    sonraki = _gozlem("M2", 2000, _hepsi(bosluk=0.4), "RECHECK")
    yeni = KararBaglanti(recete).karar(sonraki)
    assert yeni["error_codes"] == []
    assert yeni["parts"][1]["assembly_state"] == "FULL"
    sonuc = dogrula_plani(recete, plan.mesaj, [ilk, sonraki], yeni, ortam="test")
    assert sonuc.mesaj["result"] == "SUCCESS"
    assert sonuc.gercek_basari is False
    e01 = _gozlem("M3", 3000, _hepsi({"washer_1": _bos, "circlip_1": _bos, "cover_1": _bos}))
    karar = KararBaglanti(recete).karar(e01)
    plan = kurtar(recete, karar, ortam="test", plan_id="plan_e01")
    assert plan.mesaj["status"] == "PLAN_FOUND"
    assert plan.mesaj["ordered_actions"][0]["part_id"] == "washer_1"


def test_dama_adg_ekran_kaydi():
    recete = _temsil()
    gozlem = _gozlem("U1", 1000, _hepsi())
    with tempfile.TemporaryDirectory() as klasor:
        paket = zincir_isle(recete, gozlem, ortam="test", kayit_koku=klasor)
        ekran = anlik(klasor)
        assert ekran["dama"]["processed"] == ["U1"]
        assert ekran["adg"]["kenarlar"]
        assert ekran["adg"]["beklenen_parcalar"]
        assert paket["adg"]["kenarlar"] == ekran["adg"]["kenarlar"]
        assert ekran["temsil"] is True
        assert ekran["cikarim_yapildi"] is False


def main():
    test_e01_e04_motor_ciktisi()
    test_motor_karari_mcra_ve_verify()
    test_dama_adg_ekran_kaydi()
    print("temsil zincir testleri gecti")


if __name__ == "__main__":
    main()
