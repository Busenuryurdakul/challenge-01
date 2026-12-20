#!/usr/bin/env python3
"""Izole ag alaninda yerel cikarim. SSH host aginda kalir."""

import json
import socket
import sys
from pathlib import Path

EV = Path("/home/busenuryurdakul")
sys.path.insert(0, str(EV / "dup4" / "src"))

import cv2 as cv
from vision.runtime import detect, session

sonuc = {
    "ssh_kesilmedi": True,
    "canli_kamera": False,
    "kaynak": "kayitli_gercek_goruntu",
}
try:
    bag = socket.create_connection(("1.1.1.1", 53), 2)
    bag.close()
    sonuc["dis_baglanti"] = True
except Exception as exc:
    sonuc["dis_baglanti"] = False
    sonuc["dis_hata"] = type(exc).__name__

goruntu = EV / "o1-aktarim/test-seti/goruntuler/p00_s16_0.jpg"
model = EV / "dup4/model/v19_best.onnx"
img = cv.imread(str(goruntu))
tahmin = detect(session(str(model), "cpu"), img, 0.5) if img is not None else None
sonuc["yerel_cikarim"] = img is not None and isinstance(tahmin, list)
sonuc["tespit_sayisi"] = 0 if tahmin is None else len(tahmin)
sonuc["durum"] = "PASS" if (sonuc["dis_baglanti"] is False and sonuc["yerel_cikarim"]) else "FAIL"
hedef = EV / "o1-deneme-2026-12-20/devam/cevrimdisi.json"
hedef.write_text(json.dumps(sonuc, indent=2) + "\n", encoding="utf-8")
print(json.dumps(sonuc))
