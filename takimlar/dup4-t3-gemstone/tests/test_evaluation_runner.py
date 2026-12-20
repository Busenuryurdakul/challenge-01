"""V1.3 değerlendirme çalıştırıcısı. Resmî takım sonucu yazılmaz.

    py -3 tests/test_evaluation_runner.py
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(REPO))

from app import KararBaglanti
from core.init import UygulamaHatasi
from evaluation.metrics import hesapla
from evaluation.report import sonuc_govdesi
from evaluation.runner import calistir, cikarim_paketi, karar_noktalarini_isle, uygulama_durumu
from evaluation.init import DegerlendirmeHatasi
from olcum.calistir import sonucu_dogrula
from recovery.mcra import uretim_kapisi_acik


class _Motor:
    def __init__(self):
        self.paketler = []

    def karar(self, paket):
        self.paketler.append(paket)
        return None


def test_eksik_model_ve_veri():
    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        _manifest(kok / "test", fizik=True)
        kod = calistir(kok / "test", kok / "cikti", kok / "model", _recete(), _tahminler(["E01"]), karar_motoru=_Motor())
        assert kod == 1
        assert not (kok / "cikti" / "sonuc.json").exists()
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "model_yok"
        kod = calistir(kok / "yok", kok / "cikti", kok / "model", _recete(), _tahminler(["E01"]), karar_motoru=_Motor())
        assert kod == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "bagimsiz_test_yok"


def test_kare_daire_resmi_sonuc_yazmaz():
    with tempfile.TemporaryDirectory() as klasor:
        cikti = Path(klasor)
        (cikti / "sonuc.json").write_text(
            json.dumps({"metrik_adi": "dogruluk", "metrik_degeri": 1, "fps": 10}) + "\n",
            encoding="utf-8",
        )
        kare = cikti / "kare"
        (kare / "goruntuler").mkdir(parents=True)
        kod = calistir(kare, cikti, KOK / "model")
        assert kod == 1
        assert not (cikti / "sonuc.json").exists()
        durum = json.loads((cikti / "sonuc.durum.json").read_text(encoding="utf-8"))
        assert durum["neden"] == "kare_daire_seti"
        assert durum["resmi_sonuc"] is False
        assert "metrik_degeri" not in durum
    assert (KOK / "degerlendir.sh").read_text(encoding="utf-8").find("calistir_v13.py") > 0
    assert (KOK / "kutu-test-seti" / "goruntuler").is_dir()
    assert (KOK / "kutu-test-seti" / "etiketler").is_dir()
    assert (KOK / "model" / "README.md").is_file()
    assert "AGPL-3.0" in (KOK / "model" / "README.md").read_text(encoding="utf-8")


def test_oturum_tahmin_payda_ve_sizinti():
    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        _manifest(kok / "test", fizik=True)
        (kok / "model").mkdir()
        (kok / "model" / "model.onnx").write_bytes(b"onnx-yok")
        bozuk = json.loads((kok / "test" / "oturum_a" / "expected.json").read_text(encoding="utf-8"))
        bozuk["session_id"] = "baska"
        (kok / "test" / "oturum_a" / "expected.json").write_text(json.dumps(bozuk), encoding="utf-8")
        assert calistir(kok / "test", kok / "cikti", kok / "model", _recete(), _tahminler(["E01"]), karar_motoru=_Motor()) == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "oturum_gecersiz"
        _manifest(kok / "test", fizik=True)
        hatali = _tahminler(["E02"])
        hatali["A"][0]["decision_points"][0]["error_codes"] = ["E02"]
        assert calistir(kok / "test", kok / "cikti", kok / "model", _recete(), hatali, karar_motoru=_Motor()) == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "deney_gecersiz"
        (kok / "test" / "oturum_a" / "expected.json").write_text(json.dumps(_beklenen([])), encoding="utf-8")
        assert calistir(kok / "test", kok / "cikti", kok / "model", _recete(), _tahminler([]), karar_motoru=_Motor()) == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "sifir_payda"
        _manifest(kok / "test", fizik=True)
        _gozlemleri_yaz(kok / "test" / "oturum_a")
        sizinti = _tahminler(["E01"])
        sizinti["D"][0]["expected_error_codes"] = ["E01"]
        motor = _Motor()
        assert calistir(kok / "test", kok / "cikti", kok / "model", _recete(), sizinti, karar_motoru=motor) == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "gercek_cevap_sizintisi"
        assert [paket["decision_point_id"] for paket in motor.paketler] == ["T01", "T02"]
        assert [paket["timestamp_ms"] for paket in motor.paketler] == [1000, 2000]
        assert all("error_codes" not in paket and "frames" not in paket for paket in motor.paketler)
        assert "expected.json" not in json.dumps(motor.paketler)
        assert not (kok / "cikti" / "sonuc.json").exists()


def test_sonuc_bicimi_ve_basarisiz_calisma():
    beklenen = [_beklenen(["E01"])]
    metrik = hesapla(beklenen, [_tahmin(["E01"], "D", "decision_engine")], "D")
    govde = sonuc_govdesi(metrik)
    assert govde["metrik_adi"] == "micro_f1"
    assert govde["metrik_degeri"] == 1
    assert govde["ornek_sayisi"] == 1
    assert "fps" not in govde and "gecikme_p95_ms" not in govde and "ram" not in govde
    with tempfile.TemporaryDirectory() as klasor:
        yol = Path(klasor) / "sonuc.json"
        yol.write_text(json.dumps(govde), encoding="utf-8")
        okunan = sonucu_dogrula(yol)
        assert okunan["metrik_adi"] == "micro_f1"
        assert okunan["ornek_sayisi"] == 1
        kok = Path(klasor) / "kosu"
        _manifest(kok / "test", fizik=True)
        (kok / "model").mkdir()
        (kok / "model" / "model.onnx").write_bytes(b"onnx-yok")
        (kok / "cikti").mkdir()
        (kok / "cikti" / "sonuc.json").write_text(
            json.dumps({"metrik_adi": "dogruluk", "metrik_degeri": 0.5, "fps": 3}),
            encoding="utf-8",
        )
        kod = calistir(
            kok / "test",
            kok / "cikti",
            kok / "model",
            _recete(),
            _tahminler(["E01"]),
            karar_motoru=_Motor(),
        )
        assert kod == 0
        assert not (KOK / "test-seti" / "sonuc.json").exists()
        dogrulanan = sonucu_dogrula(kok / "cikti" / "sonuc.json")
        assert dogrulanan["metrik_adi"] == "micro_f1"
        assert "fps" not in dogrulanan
        rapor = json.loads((kok / "cikti" / "rapor.json").read_text(encoding="utf-8"))
        assert rapor["duzeltme"] is None
        assert rapor["dogrulama"] is None
        assert rapor["deneyler"]["A"]["micro_f1"] == rapor["deneyler"]["D"]["micro_f1"]
        paket = cikarim_paketi(kok / "test", "oturum_a")
        assert paket["frames"] == []
        assert "error_codes" not in paket


def test_recete_ve_uygulama_kapisi():
    disk = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        _manifest(kok / "test", fizik=True)
        (kok / "model").mkdir()
        (kok / "model" / "model.onnx").write_bytes(b"onnx-yok")
        kod = calistir(kok / "test", kok / "cikti", kok / "model", disk, _tahminler(["E01"]), karar_motoru=_Motor())
        assert kod == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "recete_dogrulanmadi"
    with tempfile.TemporaryDirectory() as kayit_koku:
        kayit = uygulama_durumu(disk, kayit_koku)
    assert kayit["gozlem"] is None
    assert kayit["cikarim_yapildi"] is False
    if (KOK / "model" / "v19_best.onnx").is_file():
        assert "model_yok" not in kayit["nedenler"]
    else:
        assert "model_yok" in kayit["nedenler"]
    assert "karar_motoru_yok" in kayit["nedenler"]
    try:
        KararBaglanti().karar({"frames": []})
    except UygulamaHatasi as exc:
        assert exc.kod == "karar_motoru_yok"
    else:
        raise AssertionError("karar motoru varmış gibi çalıştı")


def test_karar_noktalari_ayri_ve_hafiza_korunur():
    ilk = _gozlem("T01", 1000)
    sonra = _gozlem("T02", 2000)
    motor = _Motor()
    karar_noktalarini_isle(motor, [sonra, ilk])
    assert [paket["decision_point_id"] for paket in motor.paketler] == ["T01", "T02"]
    try:
        karar_noktalarini_isle(motor, [ilk, _gozlem("T01", 3000)])
    except DegerlendirmeHatasi as exc:
        assert exc.kod == "oturum_gecersiz"
    else:
        raise AssertionError("tekrarlanan karar noktası işlendi")
    try:
        karar_noktalarini_isle(motor, [ilk, {"frames": []}])
    except DegerlendirmeHatasi as exc:
        assert exc.kod == "gozlem_gecersiz"
    else:
        raise AssertionError("kare paketi gözlem sayıldı")
    recete = json.loads((KOK / "tests" / "fixtures" / "assembly_recipe_mock.json").read_text(encoding="utf-8"))
    bag = KararBaglanti(recete)
    assert bag.hazir() is False
    karar_noktalarini_isle(bag, [sonra, ilk])
    assert bag.hazir() is False
    assert bag.hafiza["processed"] == ["T01", "T02"]
    assert bag.hafiza["last_timestamp_ms"] == 2000
    assert bag.hafiza["session_status"] == "ACTIVE"


class _SahteGorsel:
    """Pul yuvası görünür ve boş. Diğer dört parça kutulu."""

    def gozlem(self, cerceve):
        kutular = {"S1": [10, 10, 60, 60], "B1": [70, 10, 120, 60], "C1": [10, 70, 60, 120], "K1": [70, 70, 120, 120]}
        satirlar = [
            {"part_id": yuva, "bbox": kutu, "confidence": 0.9, "visibility": "VISIBLE", "gap_mm": None}
            for yuva, kutu in kutular.items()
        ]
        satirlar.append({"part_id": "W1", "bbox": None, "confidence": 0.0, "visibility": "VISIBLE", "gap_mm": None})
        return satirlar


def test_karar_motoru_dogrulanmis_recetede_hazir():
    sahte = json.loads((KOK / "tests" / "fixtures" / "assembly_recipe_mock.json").read_text(encoding="utf-8"))
    assert KararBaglanti().hazir() is False
    assert KararBaglanti(sahte).hazir() is False
    assert KararBaglanti(_recete()).hazir() is True


def test_karelerden_sonuc_json():
    import cv2
    import numpy as np
    from evaluation.oturum_cikarim import tahmin_uret

    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        _manifest(kok / "test", fizik=True)
        oturum = kok / "test" / "oturum_a"
        cv2.imwrite(str(oturum / "frames" / "T01.png"), np.zeros((32, 32, 3), np.uint8))
        beklenen = _beklenen(["E01", "E03"])
        beklenen["decision_points"][0]["frame_id"] = "T01"
        (oturum / "expected.json").write_text(json.dumps(beklenen), encoding="utf-8")
        (kok / "model").mkdir()
        (kok / "model" / "model.onnx").write_bytes(b"onnx-yok")
        recete = _recete()
        tahmin = tahmin_uret(kok / "test", recete, _SahteGorsel())
        assert "expected.json" not in json.dumps(tahmin)
        sureler = []
        kod = calistir(
            kok / "test",
            kok / "cikti",
            kok / "model",
            recete,
            karar_motoru=KararBaglanti(recete),
            tahmin_uretici=lambda: tahmin_uret(kok / "test", recete, _SahteGorsel(), sureler),
            sureler=sureler,
        )
        assert kod == 0
        assert len(sureler) == 1
        sonuc = sonucu_dogrula(kok / "cikti" / "sonuc.json")
        assert sonuc["metrik_adi"] == "micro_f1"
        assert sonuc["metrik_degeri"] == 1
        assert sonuc["fps"] > 0 and sonuc["gecikme_p95_ms"] == sonuc["gecikme_ort_ms"] == sureler[0]
        assert sorted(tahmin) == ["A", "B", "C", "D"]
        deneyler = json.loads((kok / "cikti" / "rapor.json").read_text(encoding="utf-8"))["deneyler"]
        assert deneyler["A"]["fn"] == 1 and deneyler["A"]["tp"] == 1
        assert deneyler["B"]["micro_f1"] == deneyler["A"]["micro_f1"]
        assert deneyler["C"]["micro_f1"] == deneyler["D"]["micro_f1"] == 1
        (oturum / "olaylar.json").write_text(
            json.dumps({"decision_points": [{"decision_point_id": "T01", "frame": "T01.png", "timestamp_ms": 1000, "event_type": "OBSERVE", "error_codes": ["E01"]}]}),
            encoding="utf-8",
        )
        kod = calistir(
            kok / "test",
            kok / "cikti",
            kok / "model",
            recete,
            karar_motoru=KararBaglanti(recete),
            tahmin_uretici=lambda: tahmin_uret(kok / "test", recete, _SahteGorsel()),
        )
        assert kod == 1
        assert json.loads((kok / "cikti" / "sonuc.durum.json").read_text(encoding="utf-8"))["neden"] == "gercek_cevap_sizintisi"
        assert not (kok / "cikti" / "sonuc.json").exists()


def test_sure_ozeti_isinmayi_atlar():
    from evaluation.report import sure_ozeti

    assert sure_ozeti([]) == {}
    ozet = sure_ozeti([500.0] + [10.0] * 19 + [30.0])
    assert ozet["gecikme_p95_ms"] == 10.0
    assert abs(ozet["gecikme_ort_ms"] - 11.0) < 1e-9
    assert abs(ozet["fps"] - 1000 / 11.0) < 1e-9
    for bozuk in ([1.0, 0.0], [1.0, float("nan")], [1.0, True]):
        try:
            sure_ozeti(bozuk)
        except DegerlendirmeHatasi as exc:
            assert exc.kod == "olcum_gecersiz"
        else:
            raise AssertionError("geçersiz süre kabul edildi")


def _gozlem(nokta, zaman, oturum="oturum_a"):
    return {
        "schema_version": "1.3.0",
        "session_id": oturum,
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": "OBSERVE",
        "image": {"width": 320, "height": 320},
        "parts": [
            {
                "part_id": "shaft_1",
                "class_id": 0,
                "class_name": "shaft",
                "bbox": [1, 1, 2, 2],
                "confidence": 0.5,
                "visibility": "VISIBLE",
                "gap_mm": None,
                "evidence_id": "ev_{0}".format(nokta),
            }
        ],
    }


def _gozlemleri_yaz(oturum):
    kok = oturum / "observations"
    kok.mkdir()
    (kok / "z_sonra.json").write_text(json.dumps(_gozlem("T01", 1000)), encoding="utf-8")
    (kok / "a_once.json").write_text(json.dumps(_gozlem("T02", 2000)), encoding="utf-8")


def _manifest(test_koku, fizik):
    if test_koku.exists():
        shutil.rmtree(test_koku)
    oturum = test_koku / "oturum_a"
    (oturum / "frames").mkdir(parents=True)
    (oturum / "expected.json").write_text(json.dumps(_beklenen(["E01"])), encoding="utf-8")
    (test_koku / "manifest.json").write_text(
        json.dumps({
            "role": "independent_evaluation",
            "physical_data_collected": fizik,
            "sessions": ["oturum_a"],
        }),
        encoding="utf-8",
    )


def _beklenen(kodlar):
    return {
        "role": "evaluation_only",
        "session_id": "oturum_a",
        "decision_points": [
            {"decision_point_id": "T01", "frame_id": "kare_1", "timestamp_ms": 1000, "error_codes": kodlar}
        ],
    }


def _tahmin(kodlar, deney, producer):
    return {
        "session_id": "oturum_a",
        "experiment": deney,
        "producer": producer,
        "decision_points": [{"decision_point_id": "T01", "error_codes": kodlar}],
    }


def _tahminler(kodlar):
    return {
        "A": [_tahmin(["E01"] if "E01" in kodlar else [], "A", "yolo")],
        "B": [_tahmin(["E01"] if "E01" in kodlar else [], "B", "yolo_opencv")],
        "C": [_tahmin(kodlar, "C", "decision_engine")],
        "D": [_tahmin(kodlar, "D", "decision_engine")],
    }


def _recete():
    recete = json.loads((KOK / "tests" / "fixtures" / "assembly_recipe_mock.json").read_text(encoding="utf-8"))
    recete["role"] = "production"
    recete["production_plan_allowed"] = True
    recete["verification"]["status"] = "VERIFIED"
    for bayrak in (
        "sequence_verified",
        "dependencies_verified",
        "access_verified",
        "install_remove_verified",
        "tolerances_measured",
        "close_preconditions_verified",
    ):
        recete["verification"][bayrak] = True
    recete["sequence"]["status"] = "VERIFIED"
    for alan in ("dependencies", "access_constraints", "operations", "close_preconditions"):
        for kayit in recete[alan]:
            kayit["status"] = "VERIFIED"
    olcu = recete["geometry_requirements"][0]
    olcu["tolerance_mm"] = 1
    olcu["comparator"] = "lte"
    olcu["status"] = "MEASURED"
    assert uretim_kapisi_acik(recete)
    return recete


if __name__ == "__main__":
    test_eksik_model_ve_veri()
    test_kare_daire_resmi_sonuc_yazmaz()
    test_oturum_tahmin_payda_ve_sizinti()
    test_sonuc_bicimi_ve_basarisiz_calisma()
    test_recete_ve_uygulama_kapisi()
    test_karar_noktalari_ayri_ve_hafiza_korunur()
    test_karar_motoru_dogrulanmis_recetede_hazir()
    test_karelerden_sonuc_json()
    test_sure_ozeti_isinmayi_atlar()
    print("degerlendirme calistirici testleri gecti")
