"""V19 ve V20 ONNX dosyalarını aynı CPU oturumunda ölçer. Ürün dosyasına yazmaz."""

import json
import sys
import time
from pathlib import Path

import cv2

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
from vision.runtime import detect, session

KAYNAK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110\images\test"
)
CIKTI = Path(__file__).resolve().parent / "cikti"
MODELLER = {
    "v19": KOK / "model" / "v19_best.onnx",
    "v20": CIKTI / "v20_pilot_best.onnx",
}


def main():
    goruntuler = sorted(yol for yol in KAYNAK.iterdir() if yol.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if len(goruntuler) != 22:
        raise SystemExit("test sayisi")
    kayit = {}
    for ad, yol in MODELLER.items():
        oturum = session(str(yol))
        sureler = []
        for goruntu_yol in goruntuler:
            goruntu = cv2.imread(str(goruntu_yol))
            detect(oturum, goruntu, 0.5)
            bas = time.perf_counter()
            detect(oturum, goruntu, 0.5)
            sureler.append((time.perf_counter() - bas) * 1000)
        sureler.sort()
        kayit[ad] = {
            "kare": len(sureler),
            "ortalama_ms": sum(sureler) / len(sureler),
            "p95_ms": sureler[max(0, int(len(sureler) * 0.95) - 1)],
            "cihaz": "cpu",
            "ortam": "ayni yerel onnxruntime ve vision.runtime.detect",
        }
        print(ad, round(kayit[ad]["ortalama_ms"], 2), round(kayit[ad]["p95_ms"], 2))
    (CIKTI / "cpu.json").write_text(json.dumps(kayit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
