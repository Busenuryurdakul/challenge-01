"""ONNX karesini takımın GorselBaglanti arayüzüne verir."""
from core.pipeline import GorselBaglanti
from vision.runtime import detect, observe, session


class OnnxGozlem:
    def __init__(self, model, config, mode="cpu", artifacts="artifacts"):
        self.config = config
        self.engine = session(model, mode, artifacts)

    def gozlem(self, frame):
        img = frame["pixels"]
        info = frame["image"]
        if (info["height"], info["width"]) != img.shape[:2]:
            raise ValueError("Görüntü boyutu yanlış")
        if frame.get("calibration") != self.config.get("calibration"):
            raise ValueError("Kalibrasyon uyuşmuyor")
        cfg = dict(self.config, session_id=frame["session_id"])
        return observe(img, detect(self.engine, img), cfg, frame["frame_id"],
                       frame["timestamp_ms"], frame["event_type"], frame.get("visibility"))

    def message(self, pixels, *, sid, index, ms, point, event="OBSERVE",
                visibility=None, source="representative"):
        return GorselBaglanti(self).gozlem({
            "session_id": sid, "frame_id": index, "timestamp_ms": ms,
            "decision_point_id": point, "event_type": event,
            "image": {"height": pixels.shape[0], "width": pixels.shape[1]},
            "pixels": pixels, "source": source, "visibility": visibility,
            "calibration": self.config.get("calibration"),
        })
