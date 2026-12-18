"""Uçtan uca zincir. Temsilî sonuç fiziksel başarı ve yarışma skoru değildir.

    py -3 tests/test_uctan_uca.py
"""

import copy
import json
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import goruntu_tespit, zincir_isle
from evaluation.experiment_runner import deneyleri_karsilastir
from evaluation.runner import calistir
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


def _ortu(kayit, gorunurluk):
    return _parca(*kayit, gorunurluk, None, None, None)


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


def _hepsi(degis=None, bosluk=None):
    parcalar = []
    for kayit in PARCALAR:
        if degis and kayit[0] in degis:
            parcalar.append(degis[kayit[0]](kayit))
        else:
            parcalar.append(_kutu(kayit, bosluk if kayit[0] == "bearing_1" else None))
    return parcalar


def _uretim():
    return _oku(KOK / "configs" / "assembly_recipe.json")


def _temsil():
    return _oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json")


def _karar_girdisi(durumlar, bulgular, nokta="T04", zaman=4000):
    kayit = copy.deepcopy(_oku(KOK / "examples" / "decision.json"))
    for parca in kayit["parts"]:
        parca["assembly_state"] = durumlar[parca["part_id"]]
        parca["visibility"] = "VISIBLE"
    kayit["session_id"] = "session_001"
    kayit["decision_point_id"] = nokta
    kayit["frame_id"] = "kare_{0}".format(nokta)
    kayit["timestamp_ms"] = zaman
    kayit["error_codes"] = [bulgu["error_code"] for bulgu in bulgular]
    kayit["findings"] = bulgular
    kayit["risk"] = "FAULTY" if bulgular else "VALID"
    kayit["blocked_actions"] = []
    kayit["experiment"] = None
    return kayit


def test_goruntu_zinciri_unknown_kalir():
    model = KOK / "model" / "v19_best.onnx"
    if not model.is_file():
        return
    satirlar, gozlem = goruntu_tespit(
        model,
        KOK / "configs" / "vision.json",
        {
            "image_path": str(KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"),
            "decision_point_id": "T01",
            "source": "representative",
            "image": {"width": 320, "height": 320},
            "session_id": "session_001",
            "event_type": "OBSERVE",
            "timestamp_ms": 1000,
            "frame_id": "1",
        },
    )
    assert satirlar
    assert all(satir.get("visibility") == "UNKNOWN" for satir in satirlar)
    assert all(parca["visibility"] == "UNKNOWN" for parca in gozlem["parts"])
    assert all(parca["gap_mm"] is None for parca in gozlem["parts"])
    assert any(satir.get("bbox") and satir.get("confidence") for satir in satirlar)
    assert any(parca.get("bbox") and parca.get("confidence") is not None for parca in gozlem["parts"])
    assert all(parca["assembly_state"] == "UNKNOWN" for parca in zincir_isle(_uretim(), gozlem, ortam="production")["karar"]["parts"])
    paket = zincir_isle(_uretim(), gozlem, ortam="production", tespit=satirlar)
    assert paket["karar"]["error_codes"] == []
    assert paket["karar"]["risk"] == "UNVERIFIED"
    assert paket["kurtarma"]["neden"] == "uretim_kapisi"
    assert paket["dogrulama"]["mesaj"] is None
    assert paket["hazir"] is False
    assert paket["fiziksel_basari"] is False
    assert paket["dama"]["processed"] == ["T01"]
    assert paket["adg"]["kenarlar"] == []


def test_temsil_senaryolari_motor_kod_yazmaz():
    senaryolar = {
        "dogru": _gozlem("S1", 1000, _hepsi()),
        "eksik_pul": _gozlem("S2", 2000, _hepsi({"washer_1": _bos})),
        "eksik_segman": _gozlem("S3", 3000, _hepsi({"circlip_1": _bos})),
        "kismi_rulman": _gozlem("S4", 4000, _hepsi(bosluk=1.8)),
        "yanlis_sira": _gozlem("S5", 5000, _hepsi({"bearing_1": _bos})),
        "erken_kapatma": _gozlem("S6", 6000, _hepsi({"shaft_1": _bos}), "CLOSE"),
        "gorunmeyen": _gozlem("S7", 7000, _hepsi({"washer_1": lambda kayit: _ortu(kayit, "OCCLUDED")})),
        "coklu": _gozlem("S8", 8000, _hepsi({"washer_1": _bos, "circlip_1": _bos}), "CLOSE"),
    }
    with tempfile.TemporaryDirectory() as klasor:
        for ad, gozlem in senaryolar.items():
            paket = zincir_isle(_uretim(), gozlem, ortam="test", kayit_koku=klasor)
            assert paket["karar"]["error_codes"] == [], ad
            assert paket["karar"]["risk"] == "UNVERIFIED"
            assert paket["kurtarma"]["mesaj"] is None
            assert paket["fiziksel_basari"] is False
            assert "error_codes" not in paket["gozlem"]
            ekran = anlik(klasor)
            assert ekran["karar"]["decision_point_id"] == gozlem["decision_point_id"]
            assert ekran["karar"]["error_codes"] == paket["karar"]["error_codes"]
            assert ekran["cikarim_yapildi"] is False


def test_e02_bellek_senaryosu_motor_ciktisi():
    recete = copy.deepcopy(_uretim())
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["verification"]["status"] = "VERIFIED"
    recete["verification"]["tolerances_measured"] = True
    recete["geometry_requirements"][0]["status"] = "MEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = 0.5
    recete["geometry_requirements"][0]["comparator"] = "lte"
    paket = zincir_isle(recete, _gozlem("S4b", 4100, _hepsi(bosluk=0.8)), ortam="test")
    assert paket["karar"]["error_codes"] == ["E02"]
    assert paket["karar"]["risk"] == "FAULTY"
    assert paket["karar"]["parts"][1]["assembly_state"] == "PARTIAL"
    assert paket["kurtarma"]["uygulandi"] is False
    assert _uretim()["geometry_requirements"][0]["tolerance_mm"] is None


def test_mcra_ve_verify_karar_girdisiyle():
    durumlar = {
        "shaft_1": "FULL",
        "bearing_1": "FULL",
        "washer_1": "MISSING",
        "circlip_1": "FULL",
        "cover_1": "MISSING",
    }
    karar = _karar_girdisi(durumlar, [{
        "error_code": "E01",
        "part_id": "washer_1",
        "rule_id": "presence.washer_1",
        "explanation": "Sentetik test bulgusu. Fiziksel ölçüm değildir.",
    }])
    plan = kurtar(_temsil(), karar, ortam="test", plan_id="plan_e01")
    assert plan.mesaj["status"] == "PLAN_FOUND"
    assert plan.mesaj["ordered_actions"][0]["action"] == "INSTALL"
    gozlemler = [
        _gozlem("T04", 4000, _hepsi()),
        _gozlem("T05", 8000, _hepsi(), "INSTALL"),
    ]
    duzelmis = _karar_girdisi(
        {**durumlar, "washer_1": "FULL"},
        [],
        nokta="T05",
        zaman=9000,
    )
    sonuc = dogrula_plani(_temsil(), plan.mesaj, gozlemler, duzelmis, ortam="test")
    assert sonuc.mesaj["result"] == "SUCCESS"
    assert sonuc.gercek_basari is False
    motor = KararBaglanti(_temsil()).karar(gozlemler[1])
    assert all(parca["assembly_state"] == "FULL" for parca in motor["parts"])
    motor_sonuc = dogrula_plani(_temsil(), plan.mesaj, gozlemler, motor, ortam="test")
    assert motor_sonuc.mesaj["result"] == "UNVERIFIED"
    assert motor_sonuc.neden == "hedef_uyusmadi"
    assert motor_sonuc.gercek_basari is False


def test_a_d_ayni_nokta_ve_sizinti():
    beklenen = [{
        "role": "evaluation_only",
        "session_id": "session_001",
        "decision_points": [{
            "decision_point_id": "T01",
            "frame_id": "kare_T01",
            "timestamp_ms": 1000,
            "error_codes": ["E02"],
        }],
    }]
    tahmin = {
        "session_id": "session_001",
        "decision_points": [{"decision_point_id": "T01", "error_codes": ["E02"]}],
    }
    rapor = deneyleri_karsilastir(beklenen, {
        "A": [{**tahmin, "experiment": "A", "producer": "yolo", "decision_points": [{"decision_point_id": "T01", "error_codes": []}]}],
        "B": [{**tahmin, "experiment": "B", "producer": "yolo_opencv"}],
        "C": [{**tahmin, "experiment": "C", "producer": "decision_engine"}],
        "D": [{**tahmin, "experiment": "D", "producer": "decision_engine"}],
    })
    assert set(rapor) == {"A", "B", "C", "D"}
    with tempfile.TemporaryDirectory() as klasor:
        kod = calistir(KOK / "test-seti", klasor, KOK / "model", _uretim())
        durum = json.loads((Path(klasor) / "sonuc.durum.json").read_text(encoding="utf-8"))
        assert kod == 1
        assert durum["neden"] == "bagimsiz_test_yok"
        assert not (Path(klasor) / "sonuc.json").exists()
    sizan = _gozlem("SX", 9000, _hepsi())
    sizan["error_codes"] = ["E01"]
    try:
        zincir_isle(_uretim(), sizan)
    except Exception as exc:
        assert getattr(exc, "kod", None) == "gercek_cevap_sizintisi"
    else:
        raise AssertionError("sizinti")
    kaynak = (KOK / "src" / "evaluation" / "runner.py").read_text(encoding="utf-8")
    assert "expected.json" in kaynak
    ui = (KOK / "src" / "ui_server.py").read_text(encoding="utf-8")
    assert "expected.json" in ui


def main():
    test_goruntu_zinciri_unknown_kalir()
    test_temsil_senaryolari_motor_kod_yazmaz()
    test_e02_bellek_senaryosu_motor_ciktisi()
    test_mcra_ve_verify_karar_girdisiyle()
    test_a_d_ayni_nokta_ve_sizinti()
    print("uctan uca zincir testleri gecti")


if __name__ == "__main__":
    main()
