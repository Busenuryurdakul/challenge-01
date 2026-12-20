"""E01 boş yuva kanıtı yalnız insan doğrulamalı doluluktan gelir.

    py -3 tests/test_e01_kanit_kaynagi.py
"""

import json
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "tests"))

from evaluation.oturum_cikarim import tahmin_uret
from test_evaluation_runner import _recete


class _DolulukGorsel:
    """Pul kutusu yok. Görüntü katmanı gibi VISIBLE yalnız EMPTY doluluğuyla kalır."""

    def __init__(self):
        self.cerceveler = []

    def gozlem(self, cerceve):
        self.cerceveler.append(cerceve)
        kutular = {"S1": [10, 10, 60, 60], "B1": [70, 10, 120, 60], "C1": [10, 70, 60, 120], "K1": [70, 70, 120, 120]}
        satirlar = [
            {"part_id": yuva, "bbox": kutu, "confidence": 0.9, "visibility": "VISIBLE", "gap_mm": None}
            for yuva, kutu in kutular.items()
        ]
        bos = (cerceve.get("occupancy") or {}).get("W1") == "EMPTY"
        satirlar.append({"part_id": "W1", "bbox": None, "confidence": 0.0, "visibility": "VISIBLE" if bos else "UNKNOWN", "gap_mm": None})
        return satirlar


def _oturum(kok, nokta):
    import cv2
    import numpy as np

    oturum = kok / "oturum_a"
    (oturum / "frames").mkdir(parents=True)
    cv2.imwrite(str(oturum / "frames" / "T01.png"), np.zeros((32, 32, 3), np.uint8))
    (kok / "manifest.json").write_text(
        json.dumps({"role": "independent_evaluation", "physical_data_collected": True, "sessions": ["oturum_a"]}),
        encoding="utf-8",
    )
    taban = {"decision_point_id": "T01", "frame": "T01.png", "timestamp_ms": 1000, "event_type": "OBSERVE", "occupancy": {"W1": "EMPTY"}}
    taban.update(nokta)
    (oturum / "olaylar.json").write_text(json.dumps({"decision_points": [taban]}), encoding="utf-8")


def _calistir(nokta):
    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        _oturum(kok, nokta)
        gorsel = _DolulukGorsel()
        kanitlar = {}
        deneyler = tahmin_uret(kok, _recete(), gorsel, kanitlar=kanitlar)
        return deneyler, kanitlar, gorsel.cerceveler


def _kodlar(deneyler, ad):
    return deneyler[ad][0]["decision_points"][0]["error_codes"]


def test_insan_dogrulamali_bos_yuva_e01_uretir():
    deneyler, kanitlar, cerceveler = _calistir({"occupancy_source": "human"})
    assert cerceveler[0]["occupancy"] == {"W1": "EMPTY"}
    assert "E01" in _kodlar(deneyler, "D")
    assert kanitlar["doluluk"][0]["kullanildi"] is True
    assert kanitlar["e01"] == [{
        "session_id": "oturum_a",
        "decision_point_id": "T01",
        "part_id": "washer_1",
        "yuva": "W1",
        "kanit": "insan_dogrulamali_bos_yuva",
    }]


def test_isaretsiz_veya_otomatik_doluluk_e01_uretmez():
    for nokta in ({}, {"occupancy_source": "otomatik"}, {"occupancy_source": "yuva_otomatik"}):
        deneyler, kanitlar, cerceveler = _calistir(nokta)
        assert "occupancy" not in cerceveler[0]
        for ad in ("A", "B", "C", "D"):
            assert "E01" not in _kodlar(deneyler, ad)
        assert kanitlar["doluluk"][0]["kullanildi"] is False
        assert kanitlar["doluluk"][0]["occupancy_source"] == nokta.get("occupancy_source")
        assert kanitlar["e01"] == []


def test_doluluksuz_nokta_kayit_uretmez():
    deneyler, kanitlar, cerceveler = _calistir({"occupancy": None})
    assert "occupancy" not in cerceveler[0]
    assert "E01" not in _kodlar(deneyler, "D")
    assert kanitlar == {"doluluk": [], "e01": []}


if __name__ == "__main__":
    test_insan_dogrulamali_bos_yuva_e01_uretir()
    test_isaretsiz_veya_otomatik_doluluk_e01_uretmez()
    test_doluluksuz_nokta_kayit_uretmez()
    print("e01 kanit kaynagi testleri gecti")
