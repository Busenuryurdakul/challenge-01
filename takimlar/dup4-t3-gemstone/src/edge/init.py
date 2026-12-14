"""Ayar yükleme ve mevcut O1 denetimine bağ. Kart izini yeniden hesaplamaz."""

import importlib.util
import json
from pathlib import Path


class ErisimHatasi(Exception):
    """Donanım veya model erişilemediğinde kod taşır. Ölçüm üretmez."""

    def __init__(self, kod):
        self.kod = kod
        super().__init__(kod)


def takim_koku():
    return Path(__file__).resolve().parents[2]


def ayar_yukle(yol=None):
    if yol is None:
        yol = takim_koku() / "configs" / "edge_config.json"
    yol = Path(yol)
    if not yol.is_file():
        raise ErisimHatasi("ayar_yok")
    try:
        metin = yol.read_text(encoding="utf-8")
    except OSError as exc:
        raise ErisimHatasi("ayar_okunamadi") from exc
    try:
        veri = json.loads(metin)
    except json.JSONDecodeError as exc:
        raise ErisimHatasi("ayar_okunamadi") from exc
    if not isinstance(veri, dict):
        raise ErisimHatasi("ayar_eksik")
    for anahtar in ("input", "model", "camera", "calibration", "runtime"):
        if anahtar not in veri or not isinstance(veri[anahtar], dict):
            raise ErisimHatasi("ayar_eksik")
    return veri


def o1_incele(kok=None):
    """edge/o1_probe.incele çağrısı. İkinci bir ortam taraması değildir."""
    yol = takim_koku() / "edge" / "o1_probe.py"
    if not yol.is_file():
        raise ErisimHatasi("o1_denetim_yok")
    spec = importlib.util.spec_from_file_location("dup4_o1_probe", yol)
    if spec is None or spec.loader is None:
        raise ErisimHatasi("o1_denetim_yok")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul.incele(kok)


def sistemi_hazirla(kok=None, ayar_yolu=None):
    from .healthcheck import denetle

    return denetle(kok=kok, ayar=ayar_yukle(ayar_yolu))
