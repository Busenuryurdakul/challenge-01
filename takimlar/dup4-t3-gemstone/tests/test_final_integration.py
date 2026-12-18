"""Teslim ayrımı. Kutu F1, Micro F1 ve eski deneme birbirine karışmaz.

    py -3 tests/test_final_integration.py
"""

import json
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from evaluation.runner import calistir
from vision.adapter import uyarla
from vision.v19_gozlem import V19Gozlem


def test_juri_betigi_kutu_f1_yazmaz():
    metin = (KOK / "degerlendir.sh").read_text(encoding="utf-8")
    assert "python3 src/evaluation/calistir_v13.py" in metin
    assert "python3 src/degerlendir.py" not in metin
    assert "v19_best.onnx" not in metin


def test_kutu_seti_ile_oturum_ayri():
    assert len(list((KOK / "kutu-test-seti" / "goruntuler").iterdir())) == 301
    assert len(list((KOK / "kutu-test-seti" / "etiketler").iterdir())) == 301
    assert not (KOK / "test-seti" / "goruntuler").exists()
    manifest = json.loads((KOK / "test-seti" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["physical_data_collected"] is False
    assert manifest["sessions"] == []
    assert (KOK / "model" / "README.md").is_file()
    assert not (KOK / "model" / "v19_best.onnx").is_file() or (KOK / "model" / "v19_best.onnx").stat().st_size == 10441808
    assert not (KOK / "model" / "agirliklar.json").exists()
    assert "arsiv" not in (KOK / "degerlendir.sh").read_text(encoding="utf-8")


def test_bos_oturum_resmi_sonuc_yazmaz():
    with tempfile.TemporaryDirectory() as klasor:
        kod = calistir(KOK / "test-seti", klasor, KOK / "model")
        durum = json.loads((Path(klasor) / "sonuc.durum.json").read_text(encoding="utf-8"))
    assert kod == 1
    assert durum["resmi_sonuc"] is False
    assert durum["neden"] == "bagimsiz_test_yok"
    assert not (Path(klasor) / "sonuc.json").exists()


def test_gorunurluk_yoksa_kutu_visible_olmaz():
    satirlar = [
        {
            "session_id": "oturum_a",
            "frame_id": "1",
            "timestamp_ms": 1000,
            "part_id": "S1",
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
        image={"width": 320, "height": 320, "path": "kare.jpg"},
    )
    mil = next(parca for parca in gozlem["parts"] if parca["part_id"] == "shaft_1")
    assert mil["visibility"] == "UNKNOWN"
    assert mil["bbox"] == [10, 10, 30, 30]
    assert mil["confidence"] == 0.9
    assert mil["gap_mm"] is None
    assert V19Gozlem(KOK / "model" / "v19_best.onnx", KOK / "configs" / "vision.json").config.is_file()


if __name__ == "__main__":
    test_juri_betigi_kutu_f1_yazmaz()
    test_kutu_seti_ile_oturum_ayri()
    test_bos_oturum_resmi_sonuc_yazmaz()
    test_gorunurluk_yoksa_kutu_visible_olmaz()
    print("nihai entegrasyon testleri gecti")
