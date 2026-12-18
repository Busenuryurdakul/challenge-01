"""Bağımsız montaj oturumu kayıt altyapısı.

Fiziksel kare uydurmaz. expected.json çıkarım klasörüne yazılmaz.
manifest physical_data_collected değerini bu modül true yapmaz.
"""

import json
import re
from pathlib import Path

from core.contracts import mesaj_dogrula, sizinti_var
from core.init import UygulamaHatasi


OTURUM_ADI = re.compile(r"^session_[0-9]{3}$")
KARE_ADI = re.compile(r"^[a-z0-9_-]+$")


def oturum_hazirla(test_koku, session_id):
    """Boş oturum klasörü açar. Manifest'e oturum eklemez."""
    if not isinstance(session_id, str) or not OTURUM_ADI.match(session_id):
        raise UygulamaHatasi("oturum_gecersiz")
    kok = Path(test_koku) / session_id
    (kok / "frames").mkdir(parents=True, exist_ok=True)
    (kok / "observations").mkdir(parents=True, exist_ok=True)
    return kok


def gozlem_kaydet(test_koku, gozlem):
    """Observation kaydı. Hata kodu ve expected alanı kabul edilmez."""
    if not isinstance(gozlem, dict):
        raise UygulamaHatasi("gozlem_gecersiz")
    if sizinti_var(gozlem) or "error_codes" in gozlem or gozlem.get("role") == "evaluation_only":
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    kayit = mesaj_dogrula("observation", gozlem)
    session_id = kayit["session_id"]
    if not OTURUM_ADI.match(session_id):
        raise UygulamaHatasi("oturum_gecersiz")
    kok = oturum_hazirla(test_koku, session_id)
    hedef = kok / "observations" / "{0}.json".format(kayit["decision_point_id"])
    if hedef.name == "expected.json":
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hedef


def kare_yolu(test_koku, session_id, frame_id, uzanti=".jpg"):
    if not OTURUM_ADI.match(session_id or ""):
        raise UygulamaHatasi("oturum_gecersiz")
    if not isinstance(frame_id, str) or not KARE_ADI.match(frame_id):
        raise UygulamaHatasi("kare_yok")
    if uzanti not in (".jpg", ".jpeg", ".png"):
        raise UygulamaHatasi("kare_yok")
    return Path(test_koku) / session_id / "frames" / (frame_id + uzanti)


def beklenen_taslak(session_id):
    """Puanlama taslağı. Karar noktası ve hata kodu yazılmaz."""
    if not OTURUM_ADI.match(session_id or ""):
        raise UygulamaHatasi("oturum_gecersiz")
    return {
        "role": "evaluation_only",
        "session_id": session_id,
        "decision_points": [],
        "note": "Fiziksel karar noktası yazılmadan bu taslak skor üretmez.",
    }


def manifest_oku(test_koku):
    yol = Path(test_koku) / "manifest.json"
    return json.loads(yol.read_text(encoding="utf-8"))
