"""V19 kutusunu Observation satırına bağlar. Görünürlük uydurmaz.

Tespit `runtime.detect` içindedir. Bu modül NMS ve sınıf sırasını değiştirmez.
Operatör görünürlüğü yoksa satır UNKNOWN kalır. gap_mm yazılmaz.
"""

import json
from pathlib import Path

from core.init import UygulamaHatasi

YUVA = {
    "shaft": "S1",
    "bearing": "B1",
    "washer": "W1",
    "circlip": "C1",
    "cover": "K1",
}


class V19Gozlem:
    """GorselBaglanti için gözlem modülü. Üretim kapısını açmaz."""

    def __init__(self, model, config):
        self.model = Path(model)
        self.config = Path(config)
        self._oturum = None

    def gozlem(self, cerceve):
        if not isinstance(cerceve, dict):
            raise UygulamaHatasi("cerceve_yok")
        yol = cerceve.get("image_path") or cerceve.get("path")
        if not isinstance(yol, str) or not yol:
            raise UygulamaHatasi("goruntu_yok")
        import cv2 as cv
        from vision.runtime import detect, observe, session

        goruntu = cv.imread(yol)
        if goruntu is None:
            raise UygulamaHatasi("goruntu_yok")
        if self._oturum is None:
            if not self.model.is_file():
                raise UygulamaHatasi("model_yok")
            self._oturum = session(str(self.model))
        ayar = json.loads(self.config.read_text(encoding="utf-8"))
        if cerceve.get("session_id"):
            ayar["session_id"] = cerceve["session_id"]
        tespitler = detect(self._oturum, goruntu, ayar.get("min_conf", 0.5))
        gorunur = cerceve.get("visibility")
        if gorunur is not None and not isinstance(gorunur, dict):
            raise UygulamaHatasi("gorunurluk_yok")
        from vision.yuva_kaniti import satirlari_ayir

        try:
            satirlar = observe(
                goruntu,
                tespitler,
                ayar,
                cerceve.get("frame_id") or 0,
                cerceve.get("timestamp_ms") if type(cerceve.get("timestamp_ms")) is int else 0,
                cerceve.get("event_type") or "OBSERVE",
                gorunur,
            )
        except (TypeError, ValueError, KeyError):
            satirlar = _roi_yok(ayar, cerceve, gorunur)
        satirlar = satirlari_ayir(goruntu, satirlar, ayar, gorunur, cerceve.get("occupancy"))
        for satir in satirlar:
            satir["part_id"] = YUVA.get(_ad(satir.get("part_id"), ayar), satir.get("part_id"))
            if satir.get("visibility") != "VISIBLE":
                satir["gap_mm"] = None
        return satirlar


def _ad(part_id, ayar):
    yuva = (ayar.get("slots") or {}).get(part_id) or {}
    return yuva.get("name")


def _roi_yok(ayar, cerceve, gorunur):
    satirlar = []
    for pid in (ayar.get("slots") or {}):
        vis = (gorunur or {}).get(pid, "UNKNOWN")
        if vis not in ("VISIBLE", "OCCLUDED", "UNKNOWN"):
            vis = "UNKNOWN"
        satirlar.append({
            "session_id": ayar.get("session_id") or cerceve.get("session_id"),
            "frame_id": cerceve.get("frame_id") or 0,
            "timestamp_ms": cerceve.get("timestamp_ms") if type(cerceve.get("timestamp_ms")) is int else 0,
            "part_id": pid,
            "bbox": None,
            "confidence": 0.0,
            "visibility": "UNKNOWN",
            "gap_mm": None,
            "evidence_id": "{0}-{1}-{2}".format(ayar.get("session_id") or "demo", cerceve.get("frame_id") or 0, pid),
            "event_type": cerceve.get("event_type") or "OBSERVE",
        })
    return satirlar
