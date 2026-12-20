"""V20 cover tespiti, PT/ONNX tutarliligi ve letterbox olcumu. Urun dosyasina yazmaz."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))

ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
CIKTI = Path(__file__).resolve().parent / "cikti"
V19_PT = KOK / "model" / "v19_best.pt"
V19_ONNX = KOK / "model" / "v19_best.onnx"
ADAY_PT = CIKTI / "v20_aday_best.pt"
ADAY_ONNX = CIKTI / "v20_aday_best.onnx"
KUTU = KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"
SENTETIK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test\dogru_montaj_o20_T01.jpg"
)
ORNEK110 = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110\images\test\duzeltme_08_once.jpg"
)


def ham_onnx(yol, goruntu, esik=0.25):
    import onnxruntime as ort
    from vision.runtime import prep

    oturum = ort.InferenceSession(str(yol), providers=["CPUExecutionProvider"])
    data, meta = prep(goruntu)
    raw = oturum.run(None, {oturum.get_inputs()[0].name: data})[0]
    satir = raw[0].T
    skor = satir[:, 4:]
    sinif = skor.argmax(1)
    guven = skor.max(1)
    sec = guven >= esik
    say = {ad: int(((sinif == i) & sec).sum()) for i, ad in enumerate(ADLAR)}
    eniyi = []
    for i in np.argsort(-guven)[:8]:
        if guven[i] < esik:
            break
        eniyi.append({
            "sinif": ADLAR[int(sinif[i])],
            "guven": float(guven[i]),
            "skorlar": {ad: float(skor[i, k]) for k, ad in enumerate(ADLAR)},
            "cxcywh": [float(v) for v in satir[i, :4]],
        })
    return {
        "girdi": list(oturum.get_inputs()[0].shape),
        "cikti": list(raw.shape),
        "letterbox": {"pad_x": meta[0], "pad_y": meta[1], "sx": meta[2], "sy": meta[3]},
        "esik_ustu_hucre": say,
        "eniyi": eniyi,
        "kanal_max": [float(skor[:, k].max()) for k in range(5)],
    }


def pt_tahmin(yol, goruntu_yol, esik=0.5):
    from ultralytics import YOLO

    model = YOLO(str(yol))
    adlar = [model.names[i] for i in range(len(model.names))]
    sonuc = model.predict(str(goruntu_yol), imgsz=320, conf=esik, iou=0.5, verbose=False, device="cpu")[0]
    kutular = []
    if sonuc.boxes is not None:
        for kutu, sinif, guven in zip(sonuc.boxes.xyxy.tolist(), sonuc.boxes.cls.tolist(), sonuc.boxes.conf.tolist()):
            kutular.append({"name": adlar[int(sinif)], "bbox": [round(v, 2) for v in kutu], "confidence": float(guven)})
    return {"names": adlar, "kutular": kutular}


def onnx_tahmin(yol, goruntu, esik=0.5):
    from vision.runtime import detect, session

    return detect(session(str(yol)), goruntu, esik)


def kutu_ozet(kutular):
    return [{"name": k["name"], "bbox": k["bbox"], "confidence": round(float(k["confidence"]), 4)} for k in kutular]


def letterbox_kontrol(goruntu):
    from vision.runtime import prep

    h, w = goruntu.shape[:2]
    data, (x, y, sx, sy) = prep(goruntu)
    return {
        "kaynak": [w, h],
        "model_giris": [320, 320],
        "blob": list(data.shape),
        "pad": [x, y],
        "olcek": [sx, sy],
        "geri_ornek": {
            "model_nokta": [x + 10, y + 10],
            "kaynak_nokta": [(x + 10 - x) / sx, (y + 10 - y) / sy],
        },
    }


def main():
    kutu = cv2.imread(str(KUTU))
    sentetik = cv2.imread(str(SENTETIK))
    ornek = cv2.imread(str(ORNEK110))
    rapor = {
        "kutu_boyut": [kutu.shape[1], kutu.shape[0]],
        "sentetik_boyut": [sentetik.shape[1], sentetik.shape[0]],
        "ornek110_boyut": [ornek.shape[1], ornek.shape[0]],
        "letterbox_kutu": letterbox_kontrol(kutu),
        "letterbox_sentetik": letterbox_kontrol(sentetik),
        "kareler": {},
    }
    kip = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    if kip in ("pt", "hepsi"):
        from ultralytics import YOLO

        rapor["v19_pt_names"] = [YOLO(str(V19_PT)).names[i] for i in range(5)]
        rapor["aday_pt_names"] = [YOLO(str(ADAY_PT)).names[i] for i in range(5)]
    for ad, yol, img in (
        ("kutu", KUTU, kutu),
        ("sentetik640", SENTETIK, sentetik),
        ("ornek110", ORNEK110, ornek),
    ):
        kayit = {}
        if kip in ("pt", "hepsi"):
            kayit["v19_pt"] = pt_tahmin(V19_PT, yol)
            kayit["aday_pt"] = pt_tahmin(ADAY_PT, yol)
            print(ad, "aday_pt", [k["name"] for k in kayit["aday_pt"]["kutular"]])
        if kip in ("onnx", "hepsi"):
            kayit["v19_onnx"] = kutu_ozet(onnx_tahmin(V19_ONNX, img))
            kayit["aday_onnx"] = kutu_ozet(onnx_tahmin(ADAY_ONNX, img))
            kayit["v19_ham"] = ham_onnx(V19_ONNX, img)
            kayit["aday_ham"] = ham_onnx(ADAY_ONNX, img)
            print(ad, "aday_onnx", [k["name"] for k in kayit["aday_onnx"]])
        rapor["kareler"][ad] = kayit
    hedef = CIKTI / ("uyum_tani_%s.json" % kip)
    hedef.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("yazildi", hedef)


if __name__ == "__main__":
    main()
