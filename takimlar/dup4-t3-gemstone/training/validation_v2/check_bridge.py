"""Temsili veride modelin gerçek çıkarımını ve ortak sözleşmeyi sınar."""
import json
import sys
import hashlib
from pathlib import Path
import cv2
from vision.bridge import OnnxGozlem


def check(model, folder):
    cfg = json.loads(Path("configs/vision.json").read_text())
    bridge = OnnxGozlem(model, cfg)
    paths = sorted(Path(folder).glob("*.jpg"))
    if not paths:
        raise ValueError("Test karesi bulunamadı")
    boxes = 0
    for i, path in enumerate(paths):
        img = cv2.imread(str(path))
        if img is None:
            raise ValueError(path)
        for visible in (False, True):
            msg = bridge.message(img, sid="pilot-" + str(int(visible)), index=i,
                                 ms=i*100, point="T04",
                                 visibility={k:"VISIBLE" for k in cfg["slots"]} if visible else {})
            from core.contracts import mesaj_dogrula
            mesaj_dogrula("observation",msg)
            parts = msg["parts"]
            if len(parts) != 5 or any(p["gap_mm"] is not None for p in parts):
                raise ValueError("Parça sayısı veya kalibrasyon hatası")
            if not visible and any(p["visibility"] != "UNKNOWN" or p["bbox"] for p in parts):
                raise ValueError("Görünürlük koruması çalışmadı")
            boxes += sum(p["bbox"] is not None for p in parts)
    if not boxes:
        raise ValueError("Hiç kutu algılanmadı")
    return dict(model_sha256=hashlib.sha256(Path(model).read_bytes()).hexdigest(),
                source="synthetic", frames=len(paths), messages=2*len(paths),
                boxes_with_simulated_visibility=boxes, providers=bridge.engine.get_providers())


if __name__ == "__main__":
    print(json.dumps(check(*sys.argv[1:]), indent=2))
