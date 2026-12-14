"""V1.3 değerlendirme çalıştırıcısı. Jüri betiğinin yerine geçmez.

expected.json yalnız bu katmanda okunur. Çıkarım paketine konmaz.
Resmî sonuc.json, bağımsız oturum, V1.3 modeli, karar motoru ve
doğrulanmış üretim reçetesi birlikte yoksa yazılmaz.
"""

import json
from pathlib import Path

from app import KararBaglanti, ac
from core.init import UygulamaHatasi
from recovery.mcra import uretim_kapisi_acik

from .init import DegerlendirmeHatasi, degerlendirme_hazirla, resmi_kosullar, takim_koku
from .metrics import beklenen_oku
from .report import sonuc_govdesi, sonuc_yaz


def calistir(test_koku, cikti, model_koku=None, recete=None, tahminler=None, planlar=None, referanslar=None, dogrulamalar=None, karar_motoru=None):
    """Çıkış 0 yalnız geçerli sonuc.json yazılırsa. Aksi halde 1.

    Eski sonuc.json varsa silinir. Başarısız çalışma onu güncel sonuç olarak bırakmaz.
    """
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    _eski_sonucu_kaldir(cikti)
    try:
        beklenen = _hazirlik(test_koku, model_koku, recete, karar_motoru)
        if tahminler is None:
            raise DegerlendirmeHatasi("tahmin_yok")
        _motor_paketini_dene(test_koku, beklenen, karar_motoru)
        rapor = degerlendirme_hazirla(beklenen, tahminler, planlar, referanslar, dogrulamalar, recete)
        if "D" not in rapor["deneyler"]:
            raise DegerlendirmeHatasi("deney_gecersiz")
        kosul = resmi_kosullar(test_koku, model_koku)
        kosul["temsil"] = False
        rapor["resmi_kosul"] = kosul
        govde = sonuc_govdesi(rapor["deneyler"]["D"])
        if any(alan in govde for alan in ("fps", "gecikme_ort_ms", "gecikme_p95_ms", "ram")):
            raise DegerlendirmeHatasi("olculmemis_metrik")
        sonuc_yaz(cikti / "sonuc.json", rapor["deneyler"]["D"], kosul)
        rapor["resmi_sonuc"] = True
        (cikti / "rapor.json").write_text(
            json.dumps(rapor, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return 0
    except DegerlendirmeHatasi as exc:
        _durum_yaz(cikti, exc.kod)
        _eski_sonucu_kaldir(cikti)
        return 1


def cikarim_paketi(test_koku, oturum_adi):
    """Karar motoruna giden kayıt. Puan dosyası ve hata kodu içermez."""
    frames = Path(test_koku) / oturum_adi / "frames"
    adlar = []
    if frames.is_dir():
        adlar = sorted(yol.name for yol in frames.iterdir() if yol.is_file() and yol.name != "expected.json")
    return {"session_id": oturum_adi, "frames": adlar}


def _hazirlik(test_koku, model_koku, recete, karar_motoru):
    test_koku = Path(test_koku)
    if not test_koku.is_dir():
        raise DegerlendirmeHatasi("bagimsiz_test_yok")
    if (test_koku / "goruntuler").is_dir():
        raise DegerlendirmeHatasi("kare_daire_seti")
    kosul = resmi_kosullar(test_koku, model_koku)
    if kosul["neden"] == "kare_daire_seti":
        raise DegerlendirmeHatasi("kare_daire_seti")
    if not kosul["bagimsiz_test"]:
        raise DegerlendirmeHatasi("bagimsiz_test_yok")
    if not kosul["calisan_model"]:
        raise DegerlendirmeHatasi("model_yok")
    beklenen = _oturumlari_oku(test_koku)
    if not isinstance(recete, dict) or not uretim_kapisi_acik(recete):
        raise DegerlendirmeHatasi("recete_dogrulanmadi")
    if not _motor_hazir(karar_motoru):
        raise DegerlendirmeHatasi("karar_motoru_yok")
    return beklenen


def _oturumlari_oku(test_koku):
    manifest_yolu = test_koku / "manifest.json"
    try:
        manifest = json.loads(manifest_yolu.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DegerlendirmeHatasi("bagimsiz_test_yok") from exc
    if manifest.get("role") != "independent_evaluation" or manifest.get("physical_data_collected") is not True:
        raise DegerlendirmeHatasi("bagimsiz_test_yok")
    oturumlar = manifest.get("sessions")
    if not isinstance(oturumlar, list) or not oturumlar:
        raise DegerlendirmeHatasi("oturum_gecersiz")
    kayitlar = []
    for ad in oturumlar:
        if not isinstance(ad, str) or not ad:
            raise DegerlendirmeHatasi("oturum_gecersiz")
        kayit = beklenen_oku(test_koku / ad / "expected.json")
        if kayit.get("session_id") != ad:
            raise DegerlendirmeHatasi("oturum_gecersiz")
        if _kronoloji_bozuk(kayit.get("decision_points")):
            raise DegerlendirmeHatasi("oturum_gecersiz")
        kayitlar.append(kayit)
    return kayitlar


def _kronoloji_bozuk(noktalar):
    if not isinstance(noktalar, list) or not noktalar:
        return True
    onceki = None
    kimlikler = set()
    for nokta in noktalar:
        if not isinstance(nokta, dict):
            return True
        kimlik = nokta.get("decision_point_id")
        zaman = nokta.get("timestamp_ms")
        if not isinstance(kimlik, str) or not kimlik or kimlik in kimlikler:
            return True
        if type(zaman) is not int or (onceki is not None and zaman <= onceki):
            return True
        kimlikler.add(kimlik)
        onceki = zaman
    return False


def _motor_hazir(karar_motoru):
    if karar_motoru is None:
        karar_motoru = KararBaglanti()
    if not hasattr(karar_motoru, "karar"):
        return False
    try:
        karar_motoru.karar({"frames": []})
    except UygulamaHatasi as exc:
        return exc.kod != "karar_motoru_yok"
    except DegerlendirmeHatasi:
        return False
    return True


def _motor_paketini_dene(test_koku, beklenen, karar_motoru):
    if karar_motoru is None:
        return
    for kayit in beklenen:
        paket = cikarim_paketi(test_koku, kayit["session_id"])
        if "error_codes" in paket or "expected" in paket or paket.get("role") == "evaluation_only":
            raise DegerlendirmeHatasi("gercek_cevap_sizintisi")
        karar_motoru.karar(paket)


def _eski_sonucu_kaldir(cikti):
    hedef = Path(cikti) / "sonuc.json"
    if hedef.is_file():
        hedef.unlink()


def _durum_yaz(cikti, neden):
    kayit = {"resmi_sonuc": False, "neden": neden, "cikis_kodu": 1}
    (Path(cikti) / "sonuc.durum.json").write_text(
        json.dumps(kayit, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def gercek_agac():
    """Bu depodaki test-seti ve model. Resmî sonuç kapısını açmaz."""
    kok = takim_koku()
    return kok / "test-seti", kok / "model", kok / "configs" / "assembly_recipe.json"


def uygulama_durumu(recete, kayit_koku):
    """Ana uygulamanın üretim kapısı. Beklenen cevap argümanı yoktur."""
    return ac("production", recete, kayit_koku).isle(None, None)
