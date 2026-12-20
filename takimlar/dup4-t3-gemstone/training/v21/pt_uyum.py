"""V21 PyTorch ve ONNX kutularini karsilastirir."""

import json
from pathlib import Path

from ultralytics import YOLO

V21 = Path(__file__).resolve().parent
KOK = V21.parents[1]
CIKTI = V21 / "cikti"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
KARELER = {
    "kutu": KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg",
    "sentetik640": Path(
        r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test\dogru_montaj_o20_T01.jpg"
    ),
    "ornek110": Path(
        r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110\images\test\duzeltme_08_once.jpg"
    ),
}


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    kesisim = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    alan = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - kesisim
    return kesisim / alan if alan else 0.0


def pt_kutular(model, yol):
    sonuc = model.predict(str(yol), imgsz=320, conf=0.5, iou=0.45, verbose=False, device="cpu")[0]
    kutular = []
    if sonuc.boxes is None:
        return kutular
    for kutu, sinif, guven in zip(sonuc.boxes.xyxy.tolist(), sonuc.boxes.cls.tolist(), sonuc.boxes.conf.tolist()):
        kutular.append({"name": ADLAR[int(sinif)], "bbox": kutu, "confidence": float(guven)})
    return kutular


def esle(pt, onnx):
    kullan = set()
    cift = []
    for p in pt:
        en_iyi = -1
        skor = 0.0
        for i, o in enumerate(onnx):
            if i in kullan or o["name"] != p["name"]:
                continue
            deger = iou(p["bbox"], o["bbox"])
            if deger > skor:
                skor = deger
                en_iyi = i
        if en_iyi >= 0 and skor >= 0.5:
            kullan.add(en_iyi)
            cift.append({"name": p["name"], "iou": skor})
    return {"pt": len(pt), "onnx": len(onnx), "eslesen": len(cift), "uyumlu": len(cift) == len(pt) == len(onnx), "cift": cift}


def main():
    zincir = json.loads((CIKTI / "zincir.json").read_text(encoding="utf-8"))
    model = YOLO(str(CIKTI / "v21_best.pt"))
    rapor = {"names": [model.names[i] for i in range(5)], "kareler": {}}
    for ad, yol in KARELER.items():
        rapor["kareler"][ad] = esle(pt_kutular(model, yol), zincir["onnx_kare"][ad]["v21"])
        print(ad, rapor["kareler"][ad]["uyumlu"], rapor["kareler"][ad]["pt"], rapor["kareler"][ad]["onnx"])
    (CIKTI / "pt_uyum.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
