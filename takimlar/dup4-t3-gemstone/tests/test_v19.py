"""V19 model dosyası, Windows etiket yolu ve tespit değerlendirmesi.

    py -3 tests/test_v19.py
"""

import hashlib
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "training" / "v19"))

from degerlendir import esle, kutu_iou, olc


def test_model_ozetleri():
    beklenen = {
        "v19_best.onnx": "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d",
        "v19_best.pt": "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013",
    }
    notu = (KOK / "model" / "README.md").read_text(encoding="utf-8")
    assert "AGPL-3.0" in notu
    assert "depoya konmaz" in notu
    for ad, ozet in beklenen.items():
        assert ozet in notu
        yol = KOK / "model" / ad
        if not yol.is_file():
            continue
        assert hashlib.sha256(yol.read_bytes()).hexdigest() == ozet


def _vision_modulleri():
    return [ad for ad in sys.modules if ad == "vision" or ad.startswith("vision.")]


def test_windows_etiket_yolu():
    # training/v19 kendi src/vision paketini ister; src/vision önbellekteyse yanlış paket yüklenir.
    onceki = {ad: sys.modules.pop(ad) for ad in _vision_modulleri()}
    try:
        from kutu import etiket_yolu, gt
    finally:
        for ad in _vision_modulleri():
            del sys.modules[ad]
        sys.modules.update(onceki)

    sahte = KOK / "training" / "v19" / "veri" / "images" / "test" / "p00_s16_0.jpg"
    etiket = etiket_yolu(sahte)
    assert etiket.name == "p00_s16_0.txt"
    assert "labels" in etiket.parts
    if not sahte.is_file() or not etiket.is_file():
        return
    kutular = gt(str(sahte))
    assert {ad for ad, _ in kutular} == {"shaft", "washer", "circlip", "cover"}


def test_kutu_esleme():
    assert kutu_iou([0, 0, 10, 10], [0, 0, 10, 10]) == 1
    dogru, fazla, kacan = esle(
        [("shaft", [0, 0, 10, 10])],
        [{"name": "shaft", "bbox": [0, 0, 10, 10], "confidence": 0.9}],
    )
    assert (dogru, fazla, kacan) == (1, 0, 0)


def test_degerlendirme_bir_ornek():
    kaynak = KOK / "kutu-test-seti"
    with tempfile.TemporaryDirectory() as klasor:
        kok = Path(klasor)
        (kok / "goruntuler").mkdir()
        (kok / "etiketler").mkdir()
        ornek = next((kaynak / "goruntuler").glob("p00_s16_0.jpg"))
        (kok / "goruntuler" / ornek.name).write_bytes(ornek.read_bytes())
        (kok / "etiketler" / "p00_s16_0.txt").write_text(
            (kaynak / "etiketler" / "p00_s16_0.txt").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (kok / "siniflar.txt").write_text((kaynak / "siniflar.txt").read_text(encoding="utf-8-sig"), encoding="utf-8")
        model = KOK / "model" / "v19_best.onnx"
        if not model.is_file():
            assert (KOK / "degerlendir.sh").read_text(encoding="utf-8").find("calistir_v13.py") > 0
            return
        sonuc, tahminler = olc(kok, model)
    assert sonuc["metrik_adi"] == "f1"
    assert sonuc["ornek_sayisi"] == 1
    assert sonuc["ek_metrikler"]["kacan"] == 0
    assert tahminler["p00_s16_0.jpg"]
    assert (KOK / "degerlendir.sh").read_text(encoding="utf-8").find("calistir_v13.py") > 0


if __name__ == "__main__":
    test_model_ozetleri()
    test_windows_etiket_yolu()
    test_kutu_esleme()
    test_degerlendirme_bir_ornek()
    print("v19 testleri gecti")
