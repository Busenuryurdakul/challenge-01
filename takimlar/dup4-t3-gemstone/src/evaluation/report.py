"""Rapor ve sonuc.json gövdesi. Ölçülmemiş donanım alanı yazılmaz."""

import json
import math
from pathlib import Path

from .init import DegerlendirmeHatasi


_DONANIM = ("fps", "gecikme_ort_ms", "gecikme_p95_ms", "ram")


def raporla(deneyler, duzeltme=None, dogrulama=None):
    rapor = {
        "ana_metrik": "micro_f1",
        "formul": "2TP/(2TP+FP+FN)",
        "deneyler": deneyler,
        "duzeltme": duzeltme,
        "dogrulama": dogrulama,
        "resmi_sonuc": False,
    }
    _donanim_yok(rapor)
    return rapor


def sonuc_govdesi(metrik):
    """olcum/README.md alanları. ornek_sayisi etiketli karar noktası sayısıdır.

    Hata kodu evreninin genişliği bu alana yazılmaz. Donanım sayıları girmez.
    """
    deger = metrik.get("micro_f1")
    if deger is None:
        raise DegerlendirmeHatasi("sifir_payda")
    if type(deger) not in (int, float) or isinstance(deger, bool):
        raise DegerlendirmeHatasi("metrik_gecersiz")
    ek = {"tp": metrik["tp"], "fp": metrik["fp"], "fn": metrik["fn"]}
    if metrik.get("precision") is not None:
        ek["precision"] = metrik["precision"]
    if metrik.get("recall") is not None:
        ek["recall"] = metrik["recall"]
    for kod, ozet in metrik.get("kodlar", {}).items():
        if ozet.get("f1") is not None:
            ek["{0}_f1".format(kod.lower())] = ozet["f1"]
    govde = {
        "metrik_adi": "micro_f1",
        "metrik_degeri": deger,
        "ornek_sayisi": metrik["karar_noktasi_sayisi"],
        "ek_metrikler": ek,
    }
    _donanim_yok(govde)
    _donanim_yok(ek)
    return govde


def sure_ozeti(sureler):
    """Bu koşuda ölçülen karar noktası süreleri (ms). İlk nokta model yüklemesini içerir, sayılmaz."""
    if not sureler:
        return {}
    olcum = list(sureler[1:]) if len(sureler) > 1 else list(sureler)
    if any(type(sure) not in (int, float) or isinstance(sure, bool) or not math.isfinite(sure) or sure <= 0 for sure in olcum):
        raise DegerlendirmeHatasi("olcum_gecersiz")
    sirali = sorted(olcum)
    ortalama = sum(sirali) / len(sirali)
    return {
        "fps": 1000.0 / ortalama,
        "gecikme_ort_ms": ortalama,
        "gecikme_p95_ms": sirali[math.ceil(0.95 * len(sirali)) - 1],
    }


def sonuc_yaz(yol, metrik, kosul, donanim=None):
    """Gerçek bağımsız set ve çalışan model yoksa dosya oluşturmaz.

    donanim yalnız sure_ozeti çıktısıdır; aynı koşuda ölçülmeyen sayı buraya girmez.
    """
    if not isinstance(kosul, dict):
        raise DegerlendirmeHatasi("resmi_sonuc_yok")
    if kosul.get("temsil") is True:
        raise DegerlendirmeHatasi("temsil_skor_yazilmaz")
    if kosul.get("bagimsiz_test") is not True:
        raise DegerlendirmeHatasi("bagimsiz_test_yok")
    if kosul.get("calisan_model") is not True:
        raise DegerlendirmeHatasi("model_yok")
    govde = sonuc_govdesi(metrik)
    if donanim:
        if set(donanim) - {"fps", "gecikme_ort_ms", "gecikme_p95_ms"}:
            raise DegerlendirmeHatasi("olcum_gecersiz")
        govde.update(donanim)
    hedef = Path(yol)
    if hedef.exists():
        raise DegerlendirmeHatasi("sonuc_zaten_var")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(json.dumps(govde, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return govde


def _donanim_yok(kayit):
    if any(alan in kayit for alan in _DONANIM):
        raise DegerlendirmeHatasi("olculmemis_metrik")
