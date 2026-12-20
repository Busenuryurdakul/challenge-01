"""V19 ve V20 adayı eski ve yeni bağımsız kümelerde ONNX ile ölçer. Ürün modeline yazmaz."""

import json
import sys
from pathlib import Path

import cv2

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
from vision.runtime import detect, session

ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
CIKTI = Path(__file__).resolve().parent / "cikti"
MODELLER = {
    "v19": KOK / "model" / "v19_best.onnx",
    "v20_aday": CIKTI / "v20_aday_best.onnx",
}
KUTU = KOK / "kutu-test-seti"
ORNEK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110"
)
YENI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    kesisim = max(0, x2 - x1) * max(0, y2 - y1)
    alan = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - kesisim
    return kesisim / alan if alan else 0.0


def etiket_oku(yol, w, h):
    kutular = []
    if not yol.is_file():
        return kutular
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        sinif, cx, cy, bw, bh = satir.split()
        sinif, cx, cy, bw, bh = int(sinif), float(cx), float(cy), float(bw), float(bh)
        kutular.append({
            "sinif": sinif,
            "kutu": ((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h),
        })
    return kutular


def esle(dogru, tahmin):
    aday = []
    for i, g in enumerate(dogru):
        for j, p in enumerate(tahmin):
            if g["sinif"] == p["sinif"] and iou(g["kutu"], p["kutu"]) >= 0.5:
                aday.append((-iou(g["kutu"], p["kutu"]), i, j))
    aday.sort()
    kg, kp = set(), set()
    for _, i, j in aday:
        if i not in kg and j not in kp:
            kg.add(i)
            kp.add(j)
    return kg, kp


def olc(model, ornekler):
    oturum = session(str(model))
    sayac = {ad: {"tp": 0, "fp": 0, "fn": 0} for ad in ADLAR}
    sinif_tahmin = {ad: 0 for ad in ADLAR}
    boyut = {}
    for goruntu_yol, etiket_yol in ornekler:
        img = cv2.imread(str(goruntu_yol))
        h, w = img.shape[:2]
        boyut["{0}x{1}".format(w, h)] = boyut.get("{0}x{1}".format(w, h), 0) + 1
        dogru = etiket_oku(etiket_yol, w, h)
        tahmin = []
        for det in detect(oturum, img, 0.5):
            tahmin.append({"sinif": ADLAR.index(det["name"]), "kutu": tuple(det["bbox"])})
            sinif_tahmin[det["name"]] += 1
        kg, kp = esle(dogru, tahmin)
        for i in kg:
            sayac[ADLAR[dogru[i]["sinif"]]]["tp"] += 1
        for i, g in enumerate(dogru):
            if i not in kg:
                sayac[ADLAR[g["sinif"]]]["fn"] += 1
        for j, p in enumerate(tahmin):
            if j not in kp:
                sayac[ADLAR[p["sinif"]]]["fp"] += 1
    for ad in ADLAR:
        s = sayac[ad]
        p = s["tp"] / (s["tp"] + s["fp"]) if s["tp"] + s["fp"] else 0.0
        r = s["tp"] / (s["tp"] + s["fn"]) if s["tp"] + s["fn"] else 0.0
        s["precision"] = p
        s["recall"] = r
        s["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    toplam = {k: sum(s[k] for s in sayac.values()) for k in ("tp", "fp", "fn")}
    p = toplam["tp"] / (toplam["tp"] + toplam["fp"]) if toplam["tp"] + toplam["fp"] else 0.0
    r = toplam["tp"] / (toplam["tp"] + toplam["fn"]) if toplam["tp"] + toplam["fn"] else 0.0
    toplam["precision"] = p
    toplam["recall"] = r
    toplam["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    return {"kare": len(ornekler), "boyut": boyut, "sinif": sayac, "toplam": toplam, "tahmin_sinif": sinif_tahmin}


def kutu_ornekleri():
    kok = KUTU / "goruntuler"
    ornek = []
    for yol in sorted(kok.iterdir()):
        if yol.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        ornek.append((yol, KUTU / "etiketler" / (yol.stem + ".txt")))
    return ornek


def klasor_ornek(kok, bolum):
    ornek = []
    for yol in sorted((kok / "images" / bolum).iterdir()):
        if yol.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        ornek.append((yol, kok / "labels" / bolum / (yol.stem + ".txt")))
    return ornek


def main():
    kumeler = {
        "kutu_eski": kutu_ornekleri(),
        "ornek110_test": klasor_ornek(ORNEK, "test"),
        "v20_600_test": klasor_ornek(YENI, "test"),
    }
    rapor = {
        "esik": 0.5,
        "iou": 0.5,
        "hat": "vision.runtime.detect ONNX",
        "urun_modeli": False,
        "fiziksel_test": False,
        "kumeler": {},
    }
    for ad, ornek in kumeler.items():
        rapor["kumeler"][ad] = {}
        for model_ad, model in MODELLER.items():
            sonuc = olc(model, ornek)
            rapor["kumeler"][ad][model_ad] = sonuc
            print(ad, model_ad, sonuc["kare"], round(sonuc["toplam"]["f1"], 4), sonuc["tahmin_sinif"])
    (CIKTI / "set_kiyas.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
