"""YOLO kaçırması, boş yuva, örtülme, ışık ve ROI. Temsilî sonuç fiziksel başarı değildir.

    py -3 tests/test_yuva_kaniti.py
"""

import copy
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import goruntu_tespit, zincir_isle
from vision.adapter import uyarla
from vision.yuva_kaniti import roi_gecerli, satirlari_ayir


KARE = KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"
YUVALAR = ("S1", "B1", "W1", "C1", "K1")
GORUNUR = {yuva: "VISIBLE" for yuva in YUVALAR}


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _temsil():
    recete = copy.deepcopy(_oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json"))
    recete["recipe_id"] = "yuva-kanit"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["verification"] = {
        "status": "VERIFIED",
        "sequence_verified": True,
        "dependencies_verified": True,
        "access_verified": True,
        "install_remove_verified": True,
        "tolerances_measured": False,
        "close_preconditions_verified": True,
    }
    recete["sequence"] = {
        "status": "VERIFIED",
        "part_ids": ["shaft_1", "bearing_1", "washer_1", "circlip_1", "cover_1"],
    }
    for kayit in recete["dependencies"]:
        kayit["status"] = "VERIFIED"
    for kayit in recete["close_preconditions"]:
        kayit["status"] = "VERIFIED"
    recete["geometry_requirements"][0]["status"] = "UNMEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = None
    recete["operations"].append({
        "action": "INSTALL",
        "part_id": "circlip_1",
        "region_id": "circlip_seat",
        "preconditions": [{"part_id": "washer_1", "assembly_state": "FULL"}],
        "transition": {"from_state": "MISSING", "to_state": "FULL"},
        "status": "REPRESENTATIVE",
    })
    return recete


def _cerceve(yol, oturum, gorunur=None, doluluk=None, olay="OBSERVE"):
    img = cv2.imread(str(yol))
    govde = {
        "image_path": str(yol),
        "decision_point_id": "T01",
        "source": "representative",
        "image": {"width": int(img.shape[1]), "height": int(img.shape[0]), "path": str(yol)},
        "session_id": oturum,
        "event_type": olay,
        "timestamp_ms": 1000,
        "frame_id": "1",
    }
    if gorunur is not None:
        govde["visibility"] = gorunur
    if doluluk is not None:
        govde["occupancy"] = doluluk
    return govde, img


def _model():
    v20 = KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx"
    if v20.is_file():
        return v20
    return KOK / "model" / "v19_best.onnx"


def test_kutu_yoklugu_bos_yuva_degildir():
    img = cv2.imread(str(KARE))
    ayar = _oku(KOK / "configs" / "vision.json")
    satirlar = [{
        "part_id": "W1",
        "bbox": None,
        "confidence": 0.0,
        "visibility": "VISIBLE",
        "gap_mm": None,
    }]
    ayrilan = satirlari_ayir(img, satirlar, ayar, GORUNUR, None)
    assert ayrilan[0]["visibility"] == "UNKNOWN"
    bos = satirlari_ayir(img, satirlar, ayar, GORUNUR, {"W1": "EMPTY"})
    assert bos[0]["visibility"] == "VISIBLE"
    dolu = satirlari_ayir(img, satirlar, ayar, GORUNUR, {"W1": "OCCUPIED"})
    assert dolu[0]["visibility"] == "UNKNOWN"


def test_yanlis_pozitif_e01_yolo_kacirinca_yazilmaz():
    model = KOK / "model" / "v19_best.onnx"
    if not model.is_file() or not KARE.is_file():
        return
    govde, _img = _cerceve(KARE, "session_e01_yanlis", GORUNUR)
    satirlar, gozlem = goruntu_tespit(str(model), str(KOK / "configs" / "vision.json"), govde)
    kutusuz = [satir for satir in satirlar if satir.get("bbox") is None]
    assert kutusuz
    assert all(satir["visibility"] == "UNKNOWN" for satir in kutusuz)
    karar = KararBaglanti(_temsil()).karar(gozlem)
    assert "E01" not in karar["error_codes"]
    assert karar["risk"] == "UNVERIFIED"


def test_guvenilir_bos_yuva_e01_yazar():
    satirlar = []
    for yuva, kutu in (
        ("S1", [10, 10, 40, 40]),
        ("B1", [50, 10, 80, 40]),
        ("W1", None),
        ("C1", None),
        ("K1", None),
    ):
        satirlar.append({
            "session_id": "session_bos",
            "frame_id": "1",
            "timestamp_ms": 1000,
            "part_id": yuva,
            "bbox": kutu,
            "confidence": 0.9 if kutu else 0.0,
            "visibility": "VISIBLE",
            "gap_mm": None,
            "event_type": "OBSERVE",
        })
    img = cv2.imread(str(KARE))
    ayar = _oku(KOK / "configs" / "vision.json")
    ayrilan = satirlari_ayir(img, satirlar, ayar, GORUNUR, {"W1": "EMPTY", "C1": "EMPTY", "K1": "EMPTY"})
    gozlem = uyarla(
        ayrilan,
        decision_point_id="E01",
        source="representative",
        image={"width": int(img.shape[1]), "height": int(img.shape[0])},
    )
    pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
    assert pul["visibility"] == "VISIBLE"
    assert pul["bbox"] is None
    karar = KararBaglanti(_temsil()).karar(gozlem)
    assert "E01" in karar["error_codes"]
    assert karar["parts"][2]["assembly_state"] == "MISSING"


def test_ortulme_e01_yazmaz():
    gorunur = dict(GORUNUR)
    gorunur["W1"] = "OCCLUDED"
    model = _model()
    if not model.is_file() or not KARE.is_file():
        return
    govde, _img = _cerceve(KARE, "session_ortu", gorunur, {"W1": "EMPTY"})
    _satir, gozlem = goruntu_tespit(str(model), str(KOK / "configs" / "vision.json"), govde)
    pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
    assert pul["visibility"] == "OCCLUDED"
    karar = KararBaglanti(_temsil()).karar(gozlem)
    assert karar["parts"][2]["assembly_state"] == "UNKNOWN"
    assert "E01" not in karar["error_codes"] or karar["parts"][2]["assembly_state"] != "MISSING"


def test_yetersiz_isik_unknown_kalir():
    model = _model()
    if not model.is_file() or not KARE.is_file():
        return
    img = cv2.imread(str(KARE))
    karanlik = np.clip(img.astype("int16") // 20, 0, 255).astype("uint8")
    with tempfile.TemporaryDirectory() as klasor:
        yol = Path(klasor) / "karanlik.jpg"
        cv2.imwrite(str(yol), karanlik)
        govde, _ = _cerceve(yol, "session_isik", GORUNUR, {yuva: "EMPTY" for yuva in YUVALAR})
        satirlar, gozlem = goruntu_tespit(str(model), str(KOK / "configs" / "vision.json"), govde)
        assert all(satir["visibility"] == "UNKNOWN" for satir in satirlar)
        assert all(parca["visibility"] == "UNKNOWN" for parca in gozlem["parts"])
        karar = KararBaglanti(_temsil()).karar(gozlem)
        assert karar["error_codes"] == []
        assert karar["risk"] == "UNVERIFIED"


def test_gecersiz_roi_unknown_kalir():
    model = _model()
    if not model.is_file() or not KARE.is_file():
        return
    ayar = _oku(KOK / "configs" / "vision.json")
    ayar["slots"]["W1"]["roi"] = [200, 200, 40, 40]
    img = cv2.imread(str(KARE))
    assert roi_gecerli(ayar["slots"]["W1"]["roi"], ayar["size"], img) is False
    with tempfile.TemporaryDirectory() as klasor:
        yol = Path(klasor) / "vision.json"
        yol.write_text(json.dumps(ayar), encoding="utf-8")
        govde, _ = _cerceve(KARE, "session_roi", GORUNUR, {"W1": "EMPTY"})
        _satir, gozlem = goruntu_tespit(str(model), str(yol), govde)
        pul = next(parca for parca in gozlem["parts"] if parca["part_id"] == "washer_1")
        assert pul["visibility"] == "UNKNOWN"
        assert pul["bbox"] is None
        karar = KararBaglanti(_temsil()).karar(gozlem)
        assert karar["parts"][2]["assembly_state"] == "UNKNOWN"


def test_zincir_dama_adg_recover_verify():
    recete = _temsil()
    satirlar = []
    for yuva, kutu in (
        ("S1", [10, 10, 40, 40]),
        ("B1", [50, 10, 80, 40]),
        ("W1", None),
        ("C1", None),
        ("K1", None),
    ):
        satirlar.append({
            "session_id": "session_zincir",
            "frame_id": "1",
            "timestamp_ms": 1000,
            "part_id": yuva,
            "bbox": kutu,
            "confidence": 0.9 if kutu else 0.0,
            "visibility": "VISIBLE",
            "gap_mm": None,
            "event_type": "OBSERVE",
        })
    img = cv2.imread(str(KARE))
    ayrilan = satirlari_ayir(
        img,
        satirlar,
        _oku(KOK / "configs" / "vision.json"),
        GORUNUR,
        {"W1": "EMPTY", "C1": "EMPTY", "K1": "EMPTY"},
    )
    ilk = uyarla(
        ayrilan,
        decision_point_id="Z1",
        source="representative",
        image={"width": int(img.shape[1]), "height": int(img.shape[0])},
    )
    with tempfile.TemporaryDirectory() as klasor:
        paket = zincir_isle(recete, ilk, ortam="test", kayit_koku=klasor)
        assert paket["karar"]["producer"] == "decision_engine"
        assert "E01" in paket["karar"]["error_codes"]
        assert paket["dama"]["processed"] == ["Z1"]
        assert paket["adg"]["kenarlar"]
        assert paket["adg"]["beklenen_parcalar"]
        assert paket["kurtarma"]["mesaj"]["status"] == "PLAN_FOUND"
        assert paket["kurtarma"]["uygulandi"] is False
        sonraki_satir = []
        for yuva in YUVALAR:
            sonraki_satir.append({
                "session_id": "session_zincir",
                "frame_id": "2",
                "timestamp_ms": 2000,
                "part_id": yuva,
                "bbox": [10, 10, 40, 40],
                "confidence": 0.9,
                "visibility": "VISIBLE",
                "gap_mm": None,
                "event_type": "RECHECK",
            })
        sonraki = uyarla(
            sonraki_satir,
            decision_point_id="Z2",
            source="representative",
            image={"width": int(img.shape[1]), "height": int(img.shape[0])},
        )
        yeni = KararBaglanti(recete).karar(sonraki)
        dogrulama = zincir_isle(
            recete,
            ilk,
            ortam="test",
            yeni_gozlemler=[sonraki],
            yeni_karar=yeni,
        )
        assert dogrulama["dogrulama"]["mesaj"]["result"] == "SUCCESS"
        assert dogrulama["fiziksel_basari"] is False
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    kapali = zincir_isle(uretim, ilk, ortam="production")
    assert kapali["karar"]["error_codes"] == []
    assert kapali["karar"]["risk"] == "UNVERIFIED"
    assert kapali["kurtarma"]["neden"] == "uretim_kapisi"
    assert uretim["geometry_requirements"][0]["tolerance_mm"] is None
    assert _oku(KOK / "configs" / "vision.json")["calibration"] is None


def main():
    test_kutu_yoklugu_bos_yuva_degildir()
    test_yanlis_pozitif_e01_yolo_kacirinca_yazilmaz()
    test_guvenilir_bos_yuva_e01_yazar()
    test_ortulme_e01_yazmaz()
    test_yetersiz_isik_unknown_kalir()
    test_gecersiz_roi_unknown_kalir()
    test_zincir_dama_adg_recover_verify()
    print("yuva kaniti testleri gecti")


if __name__ == "__main__":
    main()
