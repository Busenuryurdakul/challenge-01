"""Pilot gözlemini dondurulmuş Observation şemasına çevirir.

Kaynak satırlar origin/feature/ai-vision içindeki observe() çıktısıdır.
Bu dosya tespit, oturum veya karar üretmez.
OpenCV Apache-2.0, NumPy BSD-3-Clause ve ONNX Runtime MIT bu modülde içe aktarılmaz.
"""

from pathlib import Path
import math

from core.contracts import mesaj_dogrula
from core.init import UygulamaHatasi


SINIFLAR = ("shaft", "bearing", "washer", "circlip", "cover")
GIRIS_BOYUTU = (320, 320)
YUVALAR = {
    "S1": "shaft_1",
    "B1": "bearing_1",
    "W1": "washer_1",
    "C1": "circlip_1",
    "K1": "cover_1",
}
PARCALAR = {
    "shaft_1": ("shaft", 0, "shaft_seat"),
    "bearing_1": ("bearing", 1, "bearing_seat"),
    "washer_1": ("washer", 2, "washer_seat"),
    "circlip_1": ("circlip", 3, "circlip_seat"),
    "cover_1": ("cover", 4, "cover_seat"),
}


def model_kapisi(yol):
    """Dosya yoksa çıkarım başlamaz. ONNX oturumu açılmaz."""
    if not isinstance(yol, str) or not yol:
        raise UygulamaHatasi("model_yok")
    try:
        var = Path(yol).is_file()
    except OSError as exc:
        raise UygulamaHatasi("model_yok") from exc
    if not var:
        raise UygulamaHatasi("model_yok")
    return yol


def uyarla(satirlar, *, decision_point_id, source, image, session_id=None, event_type=None, timestamp_ms=None, frame_id=None, kalibrasyon=None):
    if not isinstance(decision_point_id, str) or not decision_point_id:
        raise UygulamaHatasi("karar_noktasi_yok")
    if source not in ("camera", "representative"):
        raise UygulamaHatasi("kaynak_yok")
    genislik, yukseklik, yol = _goruntu(image)
    gruplar = _grupla(satirlar or [])
    oturum, olay, zaman, kare = _ortak(gruplar, session_id, event_type, timestamp_ms, frame_id)
    parcalar = []
    for kimlik, (sinif, sira, bolge) in PARCALAR.items():
        parcalar.append(_parca(kimlik, sinif, sira, bolge, gruplar.get(kimlik), oturum, kare, kalibrasyon))
    return mesaj_dogrula("observation", {
        "schema_version": "1.3.0",
        "session_id": oturum,
        "decision_point_id": decision_point_id,
        "frame_id": kare,
        "timestamp_ms": zaman,
        "source": source,
        "event_type": olay,
        "image": _resim(genislik, yukseklik, yol),
        "parts": parcalar,
    })


def kutuyu_cevir(kutu):
    """Pilot sol-üst-sağ-alt kutusunu sol, üst, genişlik, yükseklik yapar."""
    if kutu is None:
        return None
    if not isinstance(kutu, (list, tuple)) or len(kutu) != 4:
        return None
    if any(type(deger) not in (int, float) or not math.isfinite(deger) for deger in kutu):
        return None
    sol, ust, sag, alt = kutu
    genislik = sag - sol
    yukseklik = alt - ust
    if sol < 0 or ust < 0 or genislik <= 0 or yukseklik <= 0:
        return None
    return [sol, ust, genislik, yukseklik]


def _grupla(satirlar):
    if not isinstance(satirlar, list):
        raise UygulamaHatasi("gozlem_uyumsuz")
    gruplar = {kimlik: [] for kimlik in PARCALAR}
    for satir in satirlar:
        if not isinstance(satir, dict):
            raise UygulamaHatasi("gozlem_uyumsuz")
        kimlik = _kimlik(satir.get("part_id"))
        if kimlik is None:
            continue
        gruplar[kimlik].append(satir)
    return gruplar


def _kimlik(ham):
    if ham in YUVALAR:
        return YUVALAR[ham]
    if ham in PARCALAR:
        return ham
    return None


def _ortak(gruplar, session_id, event_type, timestamp_ms, frame_id):
    satirlar = [satir for grup in gruplar.values() for satir in grup]
    oturumlar = {satir.get("session_id") for satir in satirlar if satir.get("session_id")}
    olaylar = {satir.get("event_type") for satir in satirlar if satir.get("event_type")}
    zamanlar = {satir.get("timestamp_ms") for satir in satirlar if "timestamp_ms" in satir}
    kareler = {satir.get("frame_id") for satir in satirlar if "frame_id" in satir}
    if len(oturumlar) > 1 or len(olaylar) > 1 or len(zamanlar) > 1 or len(kareler) > 1:
        raise UygulamaHatasi("gozlem_uyumsuz")
    oturum = session_id or (next(iter(oturumlar)) if oturumlar else None)
    olay = event_type or (next(iter(olaylar)) if olaylar else None)
    zaman = next(iter(zamanlar)) if zamanlar else timestamp_ms
    kare = next(iter(kareler)) if kareler else frame_id
    if zamanlar and timestamp_ms is not None and timestamp_ms not in zamanlar:
        raise UygulamaHatasi("kronoloji")
    if kareler and frame_id is not None and frame_id not in kareler and str(frame_id) not in {str(k) for k in kareler}:
        raise UygulamaHatasi("gozlem_uyumsuz")
    if oturumlar and session_id and session_id not in oturumlar:
        raise UygulamaHatasi("oturum_farkli")
    if olaylar and event_type and event_type not in olaylar:
        raise UygulamaHatasi("gozlem_uyumsuz")
    if not isinstance(oturum, str) or not oturum:
        raise UygulamaHatasi("oturum_yok")
    if olay not in ("OBSERVE", "INSTALL", "REMOVE", "CHANGE", "CLOSE", "RECHECK"):
        raise UygulamaHatasi("olay_yok")
    if type(zaman) is not int:
        raise UygulamaHatasi("zaman_gecersiz")
    if isinstance(kare, int) and not isinstance(kare, bool):
        kare = str(kare)
    if not isinstance(kare, str) or not kare:
        raise UygulamaHatasi("kare_yok")
    return oturum, olay, zaman, kare


def _parca(kimlik, sinif, sira, bolge, satirlar, oturum, kare, kalibrasyon):
    if not satirlar or len(satirlar) != 1:
        return _bos(kimlik, sinif, sira, bolge, oturum, kare)
    satir = satirlar[0]
    gorunur = satir.get("visibility")
    kutu = kutuyu_cevir(satir.get("bbox"))
    if (gorunur == "VISIBLE" and "bbox" in satir and satir["bbox"] is None
            and "confidence" in satir and satir["confidence"] is None):
        # Görünür bölgede tespit yok. Montaj durumuna karar motoru karar verir.
        return _bos(kimlik, sinif, sira, bolge, oturum, kare, "VISIBLE", satir.get("evidence_id"))
    if gorunur not in ("VISIBLE", "OCCLUDED", "UNKNOWN") or kutu is None or gorunur != "VISIBLE":
        return _bos(kimlik, sinif, sira, bolge, oturum, kare, gorunur if gorunur in ("OCCLUDED", "UNKNOWN") else "UNKNOWN")
    guven = satir.get("confidence")
    if type(guven) not in (int, float) or isinstance(guven, bool) or not math.isfinite(guven) or not 0 <= guven <= 1:
        return _bos(kimlik, sinif, sira, bolge, oturum, kare)
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sira,
        "class_name": sinif,
        "bbox": kutu,
        "confidence": guven,
        "visibility": "VISIBLE",
        "gap_mm": _bosluk(kimlik, satir.get("gap_mm"), kalibrasyon),
        "evidence_id": satir.get("evidence_id") if isinstance(satir.get("evidence_id"), str) and satir.get("evidence_id") else "ev_{0}_{1}".format(kimlik, kare),
    }


def _bosluk(kimlik, deger, kalibrasyon):
    if kimlik != "bearing_1" or not _olculmus(kalibrasyon):
        return None
    if type(deger) not in (int, float) or isinstance(deger, bool) or not math.isfinite(deger) or deger < 0:
        return None
    return deger


def _olculmus(kalibrasyon):
    if not isinstance(kalibrasyon, dict) or kalibrasyon.get("validated") is not True:
        return False
    olcek = kalibrasyon.get("mm_per_px")
    return type(olcek) in (int, float) and not isinstance(olcek, bool) and math.isfinite(olcek) and olcek > 0


def _bos(kimlik, sinif, sira, bolge, oturum, kare, gorunur="UNKNOWN", kanit=None):
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sira,
        "class_name": sinif,
        "bbox": None,
        "confidence": None,
        "visibility": gorunur if gorunur in ("VISIBLE", "OCCLUDED", "UNKNOWN") else "UNKNOWN",
        "gap_mm": None,
        "evidence_id": kanit if isinstance(kanit, str) and kanit else "ev_{0}_{1}_{2}".format(oturum, kare, kimlik),
    }


def _goruntu(image):
    if not isinstance(image, dict):
        raise UygulamaHatasi("goruntu_yok")
    genislik = image.get("width")
    yukseklik = image.get("height")
    if type(genislik) is not int or type(yukseklik) is not int or genislik < 1 or yukseklik < 1:
        raise UygulamaHatasi("goruntu_yok")
    yol = image.get("path")
    if yol is not None and not isinstance(yol, str):
        raise UygulamaHatasi("goruntu_yok")
    return genislik, yukseklik, yol


def _resim(genislik, yukseklik, yol):
    resim = {"width": genislik, "height": yukseklik}
    if yol:
        resim["path"] = yol
    return resim
