"""Operatör ekranına giden kayıt özeti. Algoritma ve skor üretmez."""

import json
import time
from pathlib import Path

from core.contracts import sizinti_var


MESAJ_ADLARI = (
    "observation.json",
    "decision.json",
    "recovery_durum.json",
    "verification_durum.json",
)
KAYIT_ADLARI = MESAJ_ADLARI + ("kayit_turu.json", "dama.json", "adg.json", "tespit.json")


def anlik(kayit_koku, simdi=None, eski_saniye=120):
    simdi = time.time() if simdi is None else simdi
    bos = _bos()
    kok = Path(kayit_koku)
    if not kok.is_dir():
        bos["uyari"] = "kayit_yok"
        return bos
    klasor, damga = _son_klasor(kok)
    if klasor is None:
        bos["uyari"] = "kayit_yok"
        return bos
    try:
        dosyalar = _oku(klasor)
    except _Okuma as exc:
        bos["hata"] = exc.kod
        bos["tutarli"] = False
        bos["uyari"] = exc.kod
        return bos
    gozlem = dosyalar.get("observation.json")
    karar = dosyalar.get("decision.json")
    kurtarma = _sarmal(dosyalar.get("recovery_durum.json"))
    dogrulama = _sarmal(dosyalar.get("verification_durum.json"))
    uyari = _tutarlilik(gozlem, karar, kurtarma, dogrulama)
    temsil = _temsil(dosyalar.get("kayit_turu.json"), gozlem)
    return {
        "bagli": True,
        "cikarim_yapildi": False,
        "temsil": temsil,
        "uretim": False,
        "eski": damga is not None and (simdi - damga) > eski_saniye,
        "tutarli": uyari is None,
        "uyari": uyari,
        "oturum": None if uyari else _kimlik(gozlem, karar),
        "karar_noktasi": None if uyari else _nokta(gozlem, karar),
        "zaman_ms": None if not gozlem else gozlem.get("timestamp_ms"),
        "gozlem": gozlem,
        "karar": karar,
        "kurtarma": kurtarma,
        "dogrulama": dogrulama,
        "dama": dosyalar.get("dama.json"),
        "adg": dosyalar.get("adg.json"),
        "tespit": dosyalar.get("tespit.json"),
        "hata": None,
    }


def _bos():
    return {
        "bagli": True,
        "cikarim_yapildi": False,
        "temsil": False,
        "uretim": False,
        "eski": False,
        "tutarli": True,
        "uyari": None,
        "oturum": None,
        "karar_noktasi": None,
        "zaman_ms": None,
        "gozlem": None,
        "karar": None,
        "kurtarma": None,
        "dogrulama": None,
        "dama": None,
        "adg": None,
        "tespit": None,
        "hata": None,
    }


def _son_klasor(kok):
    secilen = None
    damga = None
    for oturum in kok.iterdir():
        if not oturum.is_dir() or not _guvenli_ad(oturum.name):
            continue
        for nokta in oturum.iterdir():
            if not nokta.is_dir() or not _guvenli_ad(nokta.name):
                continue
            zaman = _damga(nokta)
            if zaman is None:
                continue
            if damga is None or zaman >= damga:
                secilen = nokta
                damga = zaman
    return secilen, damga


def _damga(klasor):
    zamanlar = []
    for ad in MESAJ_ADLARI:
        yol = klasor / ad
        if yol.is_file():
            zamanlar.append(yol.stat().st_mtime)
    if not zamanlar:
        return None
    return max(zamanlar)


def _oku(klasor):
    dosyalar = {}
    for ad in KAYIT_ADLARI:
        yol = klasor / ad
        if not yol.is_file():
            continue
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            raise _Okuma("kismi_json")
        if not isinstance(veri, dict):
            raise _Okuma("kismi_json")
        if sizinti_var(veri):
            raise _Okuma("gercek_cevap_sizintisi")
        dosyalar[ad] = veri
    return dosyalar


class _Okuma(Exception):
    def __init__(self, kod):
        self.kod = kod


def _temsil(tur, gozlem):
    if isinstance(tur, dict) and tur.get("temsil") is True:
        return True
    return isinstance(gozlem, dict) and gozlem.get("source") == "representative"


def _sarmal(kayit):
    if kayit is None:
        return None
    mesaj = kayit.get("mesaj")
    if mesaj is not None and not isinstance(mesaj, dict):
        mesaj = None
    return {
        "mesaj": mesaj,
        "neden": kayit.get("neden"),
        "uygulandi": False,
    }


def _tutarlilik(gozlem, karar, kurtarma, dogrulama):
    kimlikler = []
    noktalar = []
    zamanlar = []
    for kayit in (gozlem, karar, _mesaj(kurtarma), _mesaj(dogrulama)):
        if not isinstance(kayit, dict):
            continue
        if isinstance(kayit.get("session_id"), str):
            kimlikler.append(kayit["session_id"])
        if isinstance(kayit.get("decision_point_id"), str):
            noktalar.append(kayit["decision_point_id"])
        if "timestamp_ms" in kayit:
            zamanlar.append((kayit.get("timestamp_ms"), kayit.get("decision_point_id")))
    if len(set(kimlikler)) > 1:
        return "oturum_farkli"
    if len(set(noktalar)) > 1:
        return "karar_noktasi_farkli"
    son = None
    son_nokta = None
    for zaman, nokta in zamanlar:
        if type(zaman) is not int:
            return "kronoloji"
        if son is not None and zaman < son:
            return "kronoloji"
        if son is not None and zaman == son and nokta != son_nokta:
            return "kronoloji"
        son = zaman
        son_nokta = nokta
    return None


def _mesaj(sarmal):
    if not sarmal:
        return None
    return sarmal.get("mesaj")


def _kimlik(gozlem, karar):
    if isinstance(gozlem, dict) and gozlem.get("session_id"):
        return gozlem.get("session_id")
    if isinstance(karar, dict):
        return karar.get("session_id")
    return None


def _nokta(gozlem, karar):
    if isinstance(gozlem, dict) and gozlem.get("decision_point_id"):
        return gozlem.get("decision_point_id")
    if isinstance(karar, dict):
        return karar.get("decision_point_id")
    return None


def _guvenli_ad(ad):
    return ad not in ("", ".", "..") and "expected.json" not in ad and "/" not in ad and "\\" not in ad
