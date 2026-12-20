"""Bağımsız oturum karelerinden A–D deneyi tahmini. expected.json okunmaz.

A ve B aynı gözlemden yalnız görsel kanıtla, C ve D karar motoruyla üretilir.

Karar noktası, olay türü ve operatör görünürlüğü isteğe bağlı
`<oturum>/olaylar.json` dosyasından gelir. Dosya yoksa `frames/` içindeki
her kare ad sırasıyla bir OBSERVE karar noktasıdır; kimlik dosya adının köküdür.

Yuva doluluğu (`occupancy`) yalnız `"occupancy_source": "human"` ile işaretli
karar noktasında kullanılır. İşaretsiz veya otomatik doluluk yok sayılır; kutusuz
yuva UNKNOWN kalır ve E01 yazılmaz.
"""

import json
import time
from pathlib import Path

from app import GorselBaglanti, KararBaglanti
from decision.tespit import gorsel_kodlar

from .init import DENEYLER, DegerlendirmeHatasi
from .metrics import sizinti_denetle
from .runner import karar_noktalarini_isle


UZANTILAR = frozenset({".jpg", ".jpeg", ".png", ".bmp"})
INSAN = "human"


def tahmin_uret(test_koku, recete, gorsel_modul, sureler=None, kanitlar=None):
    """Her oturum kendi karar hafızasıyla işlenir. Oturum sırası manifesttir.

    sureler verilirse her karar noktasının kare okuma, gözlem ve karar süresi (ms) eklenir.
    kanitlar verilirse doluluk kaydı ve D deneyindeki her E01 bulgusunun kanıt kaynağı yazılır.
    """
    if kanitlar is not None:
        kanitlar.setdefault("doluluk", [])
        kanitlar.setdefault("e01", [])
    test_koku = Path(test_koku)
    try:
        manifest = json.loads((test_koku / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DegerlendirmeHatasi("bagimsiz_test_yok") from exc
    gorsel = GorselBaglanti(gorsel_modul)
    deneyler = {ad: [] for ad in DENEYLER}
    for oturum in manifest.get("sessions") or []:
        gozlemler = []
        oturum_sureleri = []
        for nokta in karar_noktalari(test_koku / oturum):
            baslangic = time.perf_counter()
            gozlemler.append(gorsel.gozlem(_cerceve(oturum, nokta, kanitlar)))
            oturum_sureleri.append((time.perf_counter() - baslangic) * 1000)
        baslangic = time.perf_counter()
        kararlar = karar_noktalarini_isle(KararBaglanti(recete), gozlemler)
        karar_payi = (time.perf_counter() - baslangic) * 1000 / max(len(kararlar), 1)
        if sureler is not None:
            sureler.extend(sure + karar_payi for sure in oturum_sureleri)
        gozlem_haritasi = {gozlem["decision_point_id"]: gozlem for gozlem in gozlemler}
        noktalar = {ad: [] for ad in DENEYLER}
        for karar in kararlar:
            kimlik = karar["decision_point_id"]
            gozlem = gozlem_haritasi[kimlik]
            kodlar = {
                "A": gorsel_kodlar(recete, gozlem),
                "B": gorsel_kodlar(recete, gozlem, olcum=True),
                "C": list(karar["error_codes"]),
                "D": list(karar["error_codes"]),
            }
            for ad in DENEYLER:
                noktalar[ad].append({"decision_point_id": kimlik, "error_codes": kodlar[ad]})
            if kanitlar is not None:
                _e01_kaynagi(kanitlar, oturum, karar)
        for ad, kural in DENEYLER.items():
            deneyler[ad].append({
                "session_id": oturum,
                "experiment": ad,
                "producer": kural["producer"],
                "decision_points": noktalar[ad],
            })
    return deneyler


def karar_noktalari(oturum_koku):
    kareler = Path(oturum_koku) / "frames"
    if not kareler.is_dir():
        raise DegerlendirmeHatasi("kare_yok")
    olaylar = Path(oturum_koku) / "olaylar.json"
    if olaylar.is_file():
        return _olaylari_oku(olaylar, kareler)
    yollar = sorted(yol for yol in kareler.iterdir() if yol.is_file() and yol.suffix.lower() in UZANTILAR)
    if not yollar:
        raise DegerlendirmeHatasi("kare_yok")
    return [
        {"decision_point_id": yol.stem, "frame": yol, "timestamp_ms": 1000 * sira, "event_type": "OBSERVE"}
        for sira, yol in enumerate(yollar, start=1)
    ]


def _olaylari_oku(yol, kareler):
    try:
        kayit = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DegerlendirmeHatasi("olay_gecersiz") from exc
    sizinti_denetle(kayit)
    if "error_codes" in json.dumps(kayit):
        raise DegerlendirmeHatasi("gercek_cevap_sizintisi")
    noktalar = kayit.get("decision_points") if isinstance(kayit, dict) else None
    if not isinstance(noktalar, list) or not noktalar:
        raise DegerlendirmeHatasi("olay_gecersiz")
    sonuc = []
    for nokta in noktalar:
        if not isinstance(nokta, dict):
            raise DegerlendirmeHatasi("olay_gecersiz")
        kare = nokta.get("frame")
        if not isinstance(kare, str) or not kare or Path(kare).name != kare or not (kareler / kare).is_file():
            raise DegerlendirmeHatasi("kare_yok")
        sonuc.append({**nokta, "frame": kareler / kare})
    return sonuc


def _cerceve(oturum, nokta, kanitlar=None):
    import cv2

    yol = nokta["frame"]
    goruntu = cv2.imread(str(yol))
    if goruntu is None:
        raise DegerlendirmeHatasi("kare_okunamadi")
    cerceve = {
        "image_path": str(yol),
        "decision_point_id": nokta.get("decision_point_id"),
        "source": "camera",
        "image": {"width": int(goruntu.shape[1]), "height": int(goruntu.shape[0]), "path": yol.name},
        "session_id": oturum,
        "event_type": nokta.get("event_type") or "OBSERVE",
        "timestamp_ms": nokta.get("timestamp_ms"),
        "frame_id": nokta.get("frame_id") or yol.stem,
    }
    if nokta.get("visibility") is not None:
        cerceve["visibility"] = nokta["visibility"]
    doluluk = nokta.get("occupancy")
    if doluluk is not None:
        insan = nokta.get("occupancy_source") == INSAN
        if insan:
            cerceve["occupancy"] = doluluk
        if kanitlar is not None:
            kanitlar["doluluk"].append({
                "session_id": oturum,
                "decision_point_id": nokta.get("decision_point_id"),
                "occupancy": doluluk,
                "occupancy_source": nokta.get("occupancy_source"),
                "kullanildi": insan,
            })
    return cerceve


def _e01_kaynagi(kanitlar, oturum, karar):
    """D deneyindeki E01 bulgusu insan doğrulamalı EMPTY kaydına dayanıyor mu."""
    from vision.yuva_kaniti import YUVA, doluluk_oku

    kimlik = karar["decision_point_id"]
    insan = [
        kayit["occupancy"]
        for kayit in kanitlar["doluluk"]
        if kayit["session_id"] == oturum and kayit["decision_point_id"] == kimlik and kayit["kullanildi"]
    ]
    for bulgu in karar.get("findings") or []:
        if bulgu.get("error_code") != "E01":
            continue
        yuva = YUVA.get(bulgu.get("part_id"))
        dayanak = any(doluluk_oku(harita, yuva) == "EMPTY" for harita in insan)
        kanitlar["e01"].append({
            "session_id": oturum,
            "decision_point_id": kimlik,
            "part_id": bulgu.get("part_id"),
            "yuva": yuva,
            "kanit": "insan_dogrulamali_bos_yuva" if dayanak else "insan_kaniti_yok",
        })
