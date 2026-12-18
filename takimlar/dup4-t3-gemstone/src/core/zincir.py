"""Uçtan uca bağlantı. YOLO, DAMA, ADG, MCRA, Recover ve Verify yeniden yazılmaz.

Görüntü satırı Observation olur. Decision, DAMA hafızası ve ADG kenarı kayda alınır.
Recover ve Verify mevcut kapıları kullanır. expected.json bu zincire girmez.
"""

from pathlib import Path

from app import GorselBaglanti, KararBaglanti
from core.contracts import mesaj_dogrula, sizinti_var
from core.init import UygulamaHatasi
from core.storage import yaz
from decision.adg import beklenen_parcalar, fiziksel_kenarlar
from recovery.recover import kurtar
from recovery.verify import dogrula_plani
from vision.v19_gozlem import V19Gozlem


def goruntu_tespit(model, config, cerceve):
    """YOLO ve OpenCV satırını döner. Görünürlük uydurulmaz."""
    if not isinstance(cerceve, dict):
        raise UygulamaHatasi("cerceve_yok")
    modul = V19Gozlem(model, config)
    satirlar = modul.gozlem(cerceve)
    gozlem = GorselBaglanti(modul).gozlem(cerceve)
    return satirlar, gozlem


def zincir_isle(
    recete,
    gozlem,
    *,
    ortam="test",
    hafiza=None,
    yeni_gozlemler=None,
    yeni_karar=None,
    kayit_koku=None,
    tespit=None,
):
    """Observation'dan Decision, Recover ve Verify üretir. Temsilî sonuç fiziksel başarı değildir."""
    if not isinstance(recete, dict):
        raise UygulamaHatasi("recete_yok")
    if sizinti_var(gozlem) or (isinstance(gozlem, dict) and "error_codes" in gozlem):
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    gozlem = mesaj_dogrula("observation", gozlem)
    bag = KararBaglanti(recete, hafiza)
    karar = bag.karar(gozlem)
    kurtarma = kurtar(recete, karar, ortam=ortam)
    dogrulama = _dogrula(recete, kurtarma, gozlem, karar, yeni_gozlemler, yeni_karar, ortam)
    paket = {
        "temsil": recete.get("role") == "representative" or gozlem.get("source") == "representative",
        "cikarim_yapildi": False,
        "fiziksel_basari": False,
        "tespit": tespit,
        "gozlem": gozlem,
        "karar": karar,
        "dama": _dama_ozet(bag.hafiza),
        "adg": {
            "kenarlar": [{"once": once, "sonra": sonra} for once, sonra in fiziksel_kenarlar(recete)],
            "beklenen_parcalar": beklenen_parcalar(recete),
        },
        "kurtarma": {
            "mesaj": kurtarma.mesaj,
            "neden": kurtarma.neden,
            "arama_durumu": kurtarma.arama_durumu,
            "uygulandi": False,
        },
        "dogrulama": dogrulama,
        "hazir": bag.hazir(),
    }
    if kayit_koku is not None:
        _kaydet(kayit_koku, paket)
    return paket


def _dogrula(recete, kurtarma, gozlem, karar, yeni_gozlemler, yeni_karar, ortam):
    if kurtarma.mesaj is None:
        return {"mesaj": None, "neden": kurtarma.neden, "uygulandi": False, "gercek_basari": False}
    if kurtarma.mesaj.get("status") != "PLAN_FOUND":
        return {"mesaj": None, "neden": kurtarma.neden, "uygulandi": False, "gercek_basari": False}
    if not yeni_gozlemler or yeni_karar is None:
        return {"mesaj": None, "neden": "kanit_bekleniyor", "uygulandi": False, "gercek_basari": False}
    for kayit in yeni_gozlemler:
        mesaj_dogrula("observation", kayit)
        if kayit["timestamp_ms"] <= karar["timestamp_ms"]:
            raise UygulamaHatasi("kronoloji")
    mesaj_dogrula("decision", yeni_karar)
    if yeni_karar["timestamp_ms"] <= karar["timestamp_ms"]:
        raise UygulamaHatasi("kronoloji")
    sonuc = dogrula_plani(recete, kurtarma.mesaj, [gozlem, *yeni_gozlemler], yeni_karar, ortam=ortam)
    return {
        "mesaj": sonuc.mesaj,
        "neden": sonuc.neden,
        "uygulandi": False,
        "gercek_basari": False if sonuc.temsil else sonuc.gercek_basari,
        "temsil": sonuc.temsil,
    }


def _dama_ozet(hafiza):
    if not isinstance(hafiza, dict):
        return None
    gecmis = []
    for kayit in hafiza.get("history") or []:
        gecmis.append({
            "decision_point_id": kayit.get("decision_point_id"),
            "timestamp_ms": kayit.get("timestamp_ms"),
            "event_type": kayit.get("event_type"),
        })
    return {
        "session_id": hafiza.get("session_id"),
        "session_status": hafiza.get("session_status"),
        "processed": list(hafiza.get("processed") or []),
        "history": gecmis,
        "part_ids": sorted((hafiza.get("parts") or {}).keys()),
    }


def _kaydet(kayit_koku, paket):
    gozlem = paket["gozlem"]
    oturum = gozlem["session_id"]
    nokta = gozlem["decision_point_id"]
    yaz(kayit_koku, oturum, nokta, "observation.json", gozlem)
    yaz(kayit_koku, oturum, nokta, "decision.json", paket["karar"])
    yaz(kayit_koku, oturum, nokta, "recovery_durum.json", paket["kurtarma"])
    yaz(kayit_koku, oturum, nokta, "verification_durum.json", paket["dogrulama"])
    yaz(kayit_koku, oturum, nokta, "kayit_turu.json", {"temsil": bool(paket.get("temsil")), "uretim": False})
    if paket.get("tespit") is not None:
        yaz(kayit_koku, oturum, nokta, "tespit.json", {"satirlar": paket["tespit"]})
    if paket.get("dama") is not None:
        yaz(kayit_koku, oturum, nokta, "dama.json", paket["dama"])
    yaz(kayit_koku, oturum, nokta, "adg.json", paket["adg"])
    return Path(kayit_koku) / oturum / nokta
