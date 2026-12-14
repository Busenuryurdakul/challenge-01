"""Oturum ve karar noktası kaydı. expected.json yazılmaz."""

import json
from pathlib import Path

from .contracts import sizinti_var
from .init import UygulamaHatasi


def yaz(kok, oturum, nokta, ad, veri):
    if ad == "expected.json" or ad.endswith("/expected.json"):
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    if sizinti_var(veri):
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    klasor = Path(kok) / oturum / nokta
    klasor.mkdir(parents=True, exist_ok=True)
    hedef = klasor / ad
    if hedef.name == "expected.json":
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    hedef.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hedef
