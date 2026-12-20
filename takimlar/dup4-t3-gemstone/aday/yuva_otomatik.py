"""Pul ve segman yuvası için otomatik doluluk kanıtı.

YOLO kutusunun yokluğu boş yuva değildir. Bağımsız referans, hizalama,
geometrik yuva ve ardışık kare birlikte okunur. Kanıt yetmezse UNKNOWN kalır.
Eşikler fiziksel kalibrasyon değildir. expected.json ve test etiketi girmez.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import cv2 as cv
import numpy as np

from hizalama import aktar, hizala

ADAY = Path(__file__).resolve().parent
KOK = ADAY.parent
PARCALAR = (("washer", "W1"), ("circlip", "C1"))
ISIK_ORTALAMA = 18.0
ISIK_SAPMA = 4.0
BULANIKLIK = 12.0
YUVA_MEDYAN_ALT = 24.0
YUVA_STD_ALT = 8.0
MIL_STD_ALT = 4.0


def referans_kok():
    cevre = os.environ.get("DUP4_YUVA_REFERANS")
    if cevre and Path(cevre).is_dir():
        return Path(cevre)
    kardes = KOK.parents[2] / "challenge-01-vision-final" / "takimlar" / "dup4-t3-gemstone" / "gelistirme" / "v20" / "referans"
    if kardes.is_dir():
        return kardes
    return None


_BELLEK = {}


def _yukle():
    if _BELLEK:
        return _BELLEK
    kok = referans_kok()
    if kok is None:
        return None
    profiller = {}
    referanslar = {}
    for kamera in range(8):
        profil_yol = kok / "profil" / "kamera_{0:02d}.json".format(kamera)
        goruntu_yol = kok / "referans_{0:02d}.jpg".format(kamera)
        if not profil_yol.is_file() or not goruntu_yol.is_file():
            return None
        profil = json.loads(profil_yol.read_text(encoding="utf-8"))
        goruntu = cv.imread(str(goruntu_yol))
        if goruntu is None or not isinstance(profil, dict):
            return None
        profiller[kamera] = profil
        referanslar[kamera] = goruntu
    _BELLEK["kok"] = kok
    _BELLEK["profil"] = profiller
    _BELLEK["referans"] = referanslar
    return _BELLEK


def _daireler(profil):
    daireler = []
    for ad, _yuva in PARCALAR:
        yuva = ((profil.get("yuvalar") or {}).get(ad) or {})
        merkez = yuva.get("merkez")
        yaricap = yuva.get("yaricap")
        if not isinstance(merkez, (list, tuple)) or len(merkez) != 2:
            continue
        if type(yaricap) not in (int, float):
            continue
        daireler.append((float(merkez[0]), float(merkez[1]), float(yaricap) * 2.4))
    return daireler


def _en_iyi(img, bellek):
    aday = None
    for kamera, referans in bellek["referans"].items():
        bilgi = hizala(referans, img, _daireler(bellek["profil"][kamera]))
        if not bilgi.get("guvenilir") or bilgi.get("matris") is None:
            continue
        skor = (int(bilgi.get("iceride") or 0), -float(bilgi.get("hata_px") or 99.0))
        if aday is None or skor > aday[0]:
            aday = (skor, kamera, bilgi)
    return aday


def _isik(img):
    gri = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    return float(gri.mean()) >= ISIK_ORTALAMA and float(gri.std()) >= ISIK_SAPMA


def _bulanik(img):
    gri = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    return float(cv.Laplacian(gri, cv.CV_64F).var()) < BULANIKLIK


def _kutu(tespitler, ad):
    for tespit in tespitler or []:
        if tespit.get("name") == ad and isinstance(tespit.get("bbox"), (list, tuple)) and len(tespit["bbox"]) == 4:
            return tespit
    return None


def _ortusur(kutu, cx, cy, yaricap):
    if kutu is None:
        return False
    x1, y1, x2, y2 = [float(v) for v in kutu]
    return not (x2 < cx - yaricap or x1 > cx + yaricap or y2 < cy - yaricap or y1 > cy + yaricap)


def _bolge(img, cx, cy, yaricap):
    gri = cv.cvtColor(img, cv.COLOR_BGR2GRAY).astype(np.float32)
    sol = int(round(cx - yaricap))
    ust = int(round(cy - yaricap))
    sag = int(round(cx + yaricap))
    alt = int(round(cy + yaricap))
    if sol < 1 or ust < 1 or sag >= gri.shape[1] - 1 or alt >= gri.shape[0] - 1 or sag - sol < 6:
        return None
    parca = gri[ust:alt, sol:sag]
    gx = cv.Sobel(parca, cv.CV_32F, 1, 0, ksize=3)
    gy = cv.Sobel(parca, cv.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(gx * gx + gy * gy)
    return {
        "medyan": float(np.median(parca)),
        "std": float(parca.std()),
        "kenar": float(np.percentile(mag, 90)),
    }


def _kayit(durum, gerekce, occupancy, visibility):
    return {
        "durum": durum,
        "gerekce": gerekce,
        "occupancy": occupancy,
        "visibility": visibility,
    }


def degerlendir(img, tespitler, onceki=None):
    """Her yuva için dolu, boş, örtülü veya belirsiz. Karar kodu yazmaz."""
    onceki = onceki if isinstance(onceki, dict) else {}
    rapor = {
        "referans_var": False,
        "hizalama": None,
        "kamera": None,
        "yuvalar": {},
    }
    if img is None or getattr(img, "size", 0) == 0:
        for _ad, yuva in PARCALAR:
            rapor["yuvalar"][yuva] = _kayit("belirsiz", "Goruntu yok.", "UNKNOWN", "UNKNOWN")
        return rapor
    if not _isik(img) or _bulanik(img):
        for _ad, yuva in PARCALAR:
            rapor["yuvalar"][yuva] = _kayit("belirsiz", "Isik veya netlik yetersiz. Yuva UNKNOWN kalir.", "UNKNOWN", "UNKNOWN")
        return rapor
    bellek = _yukle()
    if bellek is None:
        for _ad, yuva in PARCALAR:
            rapor["yuvalar"][yuva] = _kayit("belirsiz", "Bagimsiz referans yok. Yuva UNKNOWN kalir.", "UNKNOWN", "UNKNOWN")
        return rapor
    rapor["referans_var"] = True
    aday = _en_iyi(img, bellek)
    if aday is None:
        rapor["hizalama"] = {"guvenilir": False, "gerekce": "Kamera hizalamasi guvenilir degil."}
        for _ad, yuva in PARCALAR:
            rapor["yuvalar"][yuva] = _kayit("belirsiz", "Kamera hizalamasi guvenilir degil. Yuva UNKNOWN kalir.", "UNKNOWN", "UNKNOWN")
        return rapor
    _skor, kamera, bilgi = aday
    rapor["kamera"] = kamera
    rapor["hizalama"] = {
        "guvenilir": True,
        "yontem": bilgi.get("yontem"),
        "iceride": bilgi.get("iceride"),
        "hata_px": bilgi.get("hata_px"),
        "olcek": bilgi.get("olcek"),
    }
    profil = bellek["profil"][kamera]
    olcek = float(bilgi.get("olcek") or 1.0)
    kapak = _kutu(tespitler, "cover")
    kapak_kutu = None if kapak is None else kapak.get("bbox")
    for ad, yuva_id in PARCALAR:
        rapor["yuvalar"][yuva_id] = _yuva(
            img,
            tespitler,
            profil,
            bilgi.get("matris"),
            olcek,
            ad,
            yuva_id,
            kapak_kutu,
            onceki.get(yuva_id),
        )
    return rapor


def _yuva(img, tespitler, profil, matris, olcek, ad, yuva_id, kapak_kutu, onceki):
    ayar = ((profil.get("yuvalar") or {}).get(ad) or {})
    merkez = ayar.get("merkez")
    komsu = ayar.get("komsu_merkez")
    yaricap = ayar.get("yaricap")
    if not isinstance(merkez, (list, tuple)) or not isinstance(komsu, (list, tuple)) or type(yaricap) not in (int, float):
        return _kayit("belirsiz", "Yuva geometrisi yok.", "UNKNOWN", "UNKNOWN")
    yer = aktar(matris, float(merkez[0]), float(merkez[1]))
    komsu_yer = aktar(matris, float(komsu[0]), float(komsu[1]))
    if yer is None or komsu_yer is None:
        return _kayit("belirsiz", "Yuva hedefe aktarilamadi.", "UNKNOWN", "UNKNOWN")
    yaricap = float(yaricap) * olcek
    if yaricap < 4:
        return _kayit("belirsiz", "Yuva olcegi yetersiz.", "UNKNOWN", "UNKNOWN")
    if _ortusur(kapak_kutu, yer[0], yer[1], yaricap * 1.6):
        return _kayit("ortulu", "Kapak yuvayi ortuyor. Eksik sayilmadi.", "UNKNOWN", "OCCLUDED")
    tespit = _kutu(tespitler, ad)
    if tespit is not None and _ortusur(tespit.get("bbox"), yer[0], yer[1], yaricap * 1.8):
        return _kayit("dolu", "Yuva uzerinde parca kutusu var.", "OCCUPIED", "VISIBLE")
    if tespit is not None:
        return _kayit("belirsiz", "Sinif baska yerde gorundu. Kutu yoklugu eksiklik degildir.", "UNKNOWN", "UNKNOWN")
    vx = yer[0] - komsu_yer[0]
    vy = yer[1] - komsu_yer[1]
    uzunluk = max(1.0, (vx * vx + vy * vy) ** 0.5)
    # Komsu halka yuva kirpintisina girmesin. Olcum komsudan uzak ic bolgededir.
    olcum_x = yer[0] + vx / uzunluk * yaricap * 0.28
    olcum_y = yer[1] + vy / uzunluk * yaricap * 0.28
    yuva = _bolge(img, olcum_x, olcum_y, yaricap * 0.55)
    mil = _bolge(img, yer[0] + vx / uzunluk * yaricap * 2.3, yer[1] + vy / uzunluk * yaricap * 2.3, yaricap * 0.55)
    if yuva is None or mil is None:
        return _kayit("belirsiz", "Yuva kadrajda okunamadi.", "UNKNOWN", "UNKNOWN")
    if yuva["medyan"] < YUVA_MEDYAN_ALT or mil["medyan"] < YUVA_MEDYAN_ALT:
        return _kayit("belirsiz", "Yuva veya mil seridi okunaksiz. Bos kaniti yok.", "UNKNOWN", "UNKNOWN")
    benzer = yuva["kenar"] <= mil["kenar"] * 1.15 + 8.0 and abs(yuva["std"] - mil["std"]) <= 12.0
    if not benzer:
        return _kayit("belirsiz", "Bos mil yuzeyi dogrulanamadi. Kutu yoklugu eksiklik degildir.", "UNKNOWN", "UNKNOWN")
    onceki_durum = onceki.get("durum") if isinstance(onceki, dict) else None
    if onceki_durum not in ("bos_aday", "bos"):
        return _kayit("bos_aday", "Bos yuzey bu karede goruldu. Ardisik kare bekleniyor.", "UNKNOWN", "UNKNOWN")
    return _kayit("bos", "Hizalanmis yuva ardisik karede mil yuzeyi gibi. Bos kaniti.", "EMPTY", "VISIBLE")
