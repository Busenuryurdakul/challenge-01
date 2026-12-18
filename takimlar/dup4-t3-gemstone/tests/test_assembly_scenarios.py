"""E01–E04 sentetik doğrulama senaryoları. Fiziksel test ve yarışma skoru değildir.

    py -3 tests/test_assembly_scenarios.py
"""

import copy
import json
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.pipeline import GorselBaglanti
from evaluation.experiment_runner import deneyleri_karsilastir
from evaluation.oturum_kayit import beklenen_taslak, gozlem_kaydet, manifest_oku, oturum_hazirla
from evaluation.runner import calistir, karar_noktalarini_isle, oturum_gozlemleri
from recovery.recover import kurtar
from recovery.verify import dogrula_plani
from ui_feed import anlik
from vision.adapter import uyarla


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


def _ortu(kayit, gorunurluk):
    return _parca(*kayit, gorunurluk, None, None, None)


def _gozlem(nokta, zaman, parcalar, olay="OBSERVE", oturum="session_001"):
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


def _sentetik():
    recete = _oku(KOK / "configs" / "assembly_recipe.json")
    recete["recipe_id"] = "sentetik-senaryo"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["description"] = "Sentetik senaryo reçetesi. Fiziksel ölçüm değildir."
    recete["verification"] = {
        "status": "VERIFIED",
        "sequence_verified": False,
        "dependencies_verified": False,
        "access_verified": False,
        "install_remove_verified": False,
        "tolerances_measured": False,
        "close_preconditions_verified": False,
    }
    return recete


def _uretim():
    return _oku(KOK / "configs" / "assembly_recipe.json")


def test_uretim_recetesi_kod_uretmez():
    parcalar = [_bos(kayit) if kayit[0] == "washer_1" else _kutu(kayit) for kayit in PARCALAR]
    karar = KararBaglanti(_uretim()).karar(_gozlem("T01", 1000, parcalar, "CLOSE"))
    assert karar["error_codes"] == []
    assert karar["risk"] == "UNVERIFIED"
    assert karar["parts"][2]["assembly_state"] == "MISSING"
    assert KararBaglanti().hazir() is False


def test_e01_senaryosu_kod_yazmaz():
    recete = _sentetik()
    recete["verification"]["sequence_verified"] = True
    recete["sequence"] = {"status": "VERIFIED", "part_ids": ["washer_1"]}
    bos = [_bos(kayit) if kayit[0] == "washer_1" else _kutu(kayit) for kayit in PARCALAR]
    karar = KararBaglanti(recete).karar(_gozlem("E01", 1000, bos))
    assert "E01" in karar["error_codes"]
    assert karar["parts"][2]["assembly_state"] == "MISSING"
    ortulu = [_ortu(kayit, "OCCLUDED") if kayit[0] == "washer_1" else _kutu(kayit) for kayit in PARCALAR]
    assert "E01" not in KararBaglanti(recete).karar(_gozlem("E01b", 1100, ortulu))["error_codes"]
    assert KararBaglanti(recete).karar(_gozlem("E01c", 1200, ortulu))["parts"][2]["assembly_state"] == "UNKNOWN"


def test_e02_senaryosu_sentetik_tolerans():
    recete = _sentetik()
    recete["verification"]["tolerances_measured"] = True
    recete["geometry_requirements"][0]["status"] = "MEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = 0.5
    recete["geometry_requirements"][0]["comparator"] = "lte"
    ihlal = [_kutu(kayit, 0.8) if kayit[0] == "bearing_1" else _kutu(kayit) for kayit in PARCALAR]
    karar = KararBaglanti(recete).karar(_gozlem("E02", 1000, ihlal))
    assert karar["error_codes"] == ["E02"]
    assert karar["risk"] == "FAULTY"
    uygun = [_kutu(kayit, 0.4) if kayit[0] == "bearing_1" else _kutu(kayit) for kayit in PARCALAR]
    assert KararBaglanti(recete).karar(_gozlem("E02b", 1100, uygun))["error_codes"] == []
    assert "E02" not in KararBaglanti(_uretim()).karar(_gozlem("E02c", 1200, ihlal))["error_codes"]
    assert _uretim()["geometry_requirements"][0]["tolerance_mm"] is None


def test_e03_senaryosu_kod_yazmaz():
    recete = _sentetik()
    recete["verification"]["dependencies_verified"] = True
    recete["dependencies"] = [{"part_id": "washer_1", "depends_on": ["bearing_1"], "status": "VERIFIED"}]
    parcalar = []
    for kayit in PARCALAR:
        if kayit[0] == "bearing_1":
            parcalar.append(_bos(kayit))
        else:
            parcalar.append(_kutu(kayit))
    karar = KararBaglanti(recete).karar(_gozlem("E03", 1000, parcalar))
    assert "E03" in karar["error_codes"]
    assert karar["parts"][1]["assembly_state"] == "MISSING"
    assert karar["parts"][2]["assembly_state"] == "FULL"


def test_e04_senaryosu_kod_yazmaz():
    recete = _sentetik()
    recete["verification"]["close_preconditions_verified"] = True
    recete["close_preconditions"] = [
        {
            "action": "CLOSE",
            "part_id": "cover_1",
            "region_id": "cover_seat",
            "required_states": [{"part_id": "shaft_1", "assembly_state": "FULL"}],
            "status": "VERIFIED",
        }
    ]
    bos = [_bos(kayit) if kayit[0] == "shaft_1" else _kutu(kayit) for kayit in PARCALAR]
    karar = KararBaglanti(recete).karar(_gozlem("E04", 1000, bos, "CLOSE"))
    assert "E04" in karar["error_codes"]
    assert karar["parts"][0]["assembly_state"] == "MISSING"
    assert karar["risk"] == "FAULTY"


def test_gorunurluk_yoksa_yolo_satiri_unknown_kalir():
    satirlar = [
        {
            "session_id": "session_001",
            "frame_id": "1",
            "timestamp_ms": 1000,
            "part_id": "W1",
            "bbox": [10, 10, 40, 40],
            "confidence": 0.9,
            "visibility": "UNKNOWN",
            "gap_mm": None,
            "event_type": "OBSERVE",
        }
    ]
    gozlem = uyarla(
        satirlar,
        decision_point_id="T01",
        source="representative",
        image={"width": 320, "height": 320},
    )
    pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
    assert pul["visibility"] == "UNKNOWN"
    assert pul["bbox"] == [10, 10, 30, 30]
    assert pul["confidence"] == 0.9
    assert pul["gap_mm"] is None
    try:
        GorselBaglanti().gozlem({"image_path": "yok.jpg"})
    except Exception as exc:
        assert getattr(exc, "kod", None) == "gorsel_modul_yok"
    else:
        raise AssertionError("gorsel_modul_yok")


def test_oturum_kaydi_expected_sizdirmaz():
    gozlem = _gozlem("T01", 1000, [_kutu(kayit) for kayit in PARCALAR])
    with tempfile.TemporaryDirectory() as klasor:
        oturum_hazirla(klasor, "session_001")
        yol = gozlem_kaydet(klasor, gozlem)
        kayitlar = oturum_gozlemleri(klasor, "session_001")
        assert yol.name == "T01.json"
        assert len(kayitlar) == 1
        assert "error_codes" not in kayitlar[0]
        sizan = copy.deepcopy(gozlem)
        sizan["error_codes"] = ["E01"]
        try:
            gozlem_kaydet(klasor, sizan)
        except Exception as exc:
            assert getattr(exc, "kod", None) == "gercek_cevap_sizintisi"
        else:
            raise AssertionError("sizinti")
        taslak = beklenen_taslak("session_001")
        assert taslak["role"] == "evaluation_only"
        assert taslak["decision_points"] == []
        kararlar = karar_noktalarini_isle(KararBaglanti(_uretim()), kayitlar)
        assert kararlar[0]["error_codes"] == []
    manifest = manifest_oku(KOK / "test-seti")
    assert manifest["physical_data_collected"] is False
    assert manifest["sessions"] == []


def test_a_d_sentetik_puan_ve_canli_kapi():
    beklenen = [
        {
            "role": "evaluation_only",
            "session_id": "session_001",
            "decision_points": [
                {"decision_point_id": "T01", "frame_id": "kare_T01", "timestamp_ms": 1000, "error_codes": ["E02"]}
            ],
        }
    ]
    tahmin = {
        "session_id": "session_001",
        "decision_points": [{"decision_point_id": "T01", "error_codes": ["E02"]}],
    }
    rapor = deneyleri_karsilastir(
        beklenen,
        {
            "A": [{**tahmin, "experiment": "A", "producer": "yolo", "decision_points": [{"decision_point_id": "T01", "error_codes": []}]}],
            "B": [{**tahmin, "experiment": "B", "producer": "yolo_opencv"}],
            "C": [{**tahmin, "experiment": "C", "producer": "decision_engine"}],
            "D": [{**tahmin, "experiment": "D", "producer": "decision_engine"}],
        },
    )
    assert set(rapor) == {"A", "B", "C", "D"}
    with tempfile.TemporaryDirectory() as klasor:
        kod = calistir(KOK / "test-seti", klasor, KOK / "model", _uretim())
        durum = json.loads((Path(klasor) / "sonuc.durum.json").read_text(encoding="utf-8"))
    assert kod == 1
    assert durum["resmi_sonuc"] is False
    assert durum["neden"] == "bagimsiz_test_yok"
    assert not (Path(klasor) / "sonuc.json").exists()


def test_ekran_karar_kodunu_kayittan_okur():
    recete = _sentetik()
    recete["verification"]["tolerances_measured"] = True
    recete["geometry_requirements"][0]["status"] = "MEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = 0.5
    recete["geometry_requirements"][0]["comparator"] = "lte"
    gozlem = _gozlem("T04", 4000, [_kutu(kayit, 0.8) if kayit[0] == "bearing_1" else _kutu(kayit) for kayit in PARCALAR])
    karar = KararBaglanti(recete).karar(gozlem)
    temsil = _oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json")
    kurtarma = kurtar(temsil, karar, ortam="test")
    with tempfile.TemporaryDirectory() as klasor:
        hedef = Path(klasor) / gozlem["session_id"] / gozlem["decision_point_id"]
        hedef.mkdir(parents=True)
        (hedef / "observation.json").write_text(json.dumps(gozlem), encoding="utf-8")
        (hedef / "decision.json").write_text(json.dumps(karar), encoding="utf-8")
        (hedef / "recovery_durum.json").write_text(
            json.dumps({"mesaj": kurtarma.mesaj, "neden": kurtarma.neden, "uygulandi": False}),
            encoding="utf-8",
        )
        (hedef / "verification_durum.json").write_text(
            json.dumps({"mesaj": None, "neden": "kanit_bekleniyor", "uygulandi": False}),
            encoding="utf-8",
        )
        (hedef / "kayit_turu.json").write_text(json.dumps({"temsil": True, "uretim": False}), encoding="utf-8")
        goruntu = anlik(klasor)
    assert goruntu["karar"]["error_codes"] == ["E02"]
    assert goruntu["karar"]["risk"] == "FAULTY"
    assert goruntu["cikarim_yapildi"] is False
    assert goruntu["kurtarma"]["uygulandi"] is False
    if goruntu["kurtarma"]["mesaj"] is not None:
        assert goruntu["kurtarma"]["mesaj"]["status"] != "SUCCESS"
    dogrulama = dogrula_plani(temsil, kurtarma.mesaj, [gozlem], karar, ortam="test") if kurtarma.mesaj else None
    if dogrulama is not None and dogrulama.mesaj is not None:
        assert dogrulama.mesaj.get("result") != "SUCCESS" or dogrulama.gercek_basari is False


def main():
    test_uretim_recetesi_kod_uretmez()
    test_e01_senaryosu_kod_yazmaz()
    test_e02_senaryosu_sentetik_tolerans()
    test_e03_senaryosu_kod_yazmaz()
    test_e04_senaryosu_kod_yazmaz()
    test_gorunurluk_yoksa_yolo_satiri_unknown_kalir()
    test_oturum_kaydi_expected_sizdirmaz()
    test_a_d_sentetik_puan_ve_canli_kapi()
    test_ekran_karar_kodunu_kayittan_okur()
    print("montaj dogrulama senaryolari gecti")


if __name__ == "__main__":
    main()
