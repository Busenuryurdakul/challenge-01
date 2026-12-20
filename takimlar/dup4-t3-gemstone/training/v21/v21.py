"""V21 aday eğitimi. Ürün V19 ve V20 ağırlıklarına yazmaz.

Video paylaşım izni doğrulanmadığı için eski video kareleri eğitime girmez.
Üç resmi test kümesi eğitim, doğrulama ve eşik seçiminde yoktur.
Sonuç fiziksel montaj veya resmi yarışma skoru değildir.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

import cv2
import torch
from ultralytics import YOLO

KOK = Path(__file__).resolve().parents[2]
V21 = Path(__file__).resolve().parent
V19_PT = KOK / "model" / "v19_best.pt"
V19_ONNX = KOK / "model" / "v19_best.onnx"
V20_PT = KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt"
KOPYA = V21 / "baslangic" / "v19_best.pt"
CIKTI = V21 / "cikti"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
V19_SHA = "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013"
YENI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
ORNEK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110"
)
ORNEK55 = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek55"
)
ESKI = KOK / "training" / "v19" / "veri"
WIKI = (
    "mont12_Bearing_(49325506203).jpg",
    "mont12_Si-ri-zange-arbeit.jpg",
    "mont12_Si-ri-zange-ring.jpg",
)


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def kareler(kok, bolum):
    klasor = kok / "images" / bolum
    return sorted(yol for yol in klasor.iterdir() if yol.suffix.lower() in {".jpg", ".jpeg", ".png"})


def siniflar(yol, kok):
    etiket = kok / "labels" / yol.parent.name / (yol.stem + ".txt")
    bulunan = set()
    if not etiket.is_file():
        raise SystemExit("etiket yok " + yol.name)
    for satir in etiket.read_text(encoding="utf-8").splitlines():
        if satir.strip():
            bulunan.add(int(satir.split()[0]))
    return bulunan


def ozet_kumesi(yollar):
    bulunan = {}
    for yol in yollar:
        bulunan[sha256(yol)] = str(yol)
    return bulunan


def liste_yaz():
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 degisti")
    test = []
    test += kareler(YENI, "test")
    test += kareler(ORNEK, "test")
    test += list((KOK / "kutu-test-seti" / "goruntuler").iterdir())
    test_ozet = ozet_kumesi(yol for yol in test if yol.suffix.lower() in {".jpg", ".jpeg", ".png"})
    yeni = kareler(YENI, "train")
    eski_sentetik = kareler(ORNEK, "train")
    wiki = [ESKI / "images" / "train" / ad for ad in WIKI]
    for yol in yeni + eski_sentetik + wiki:
        if sha256(yol) in test_ozet:
            raise SystemExit("test sizintisi " + yol.name)
    hold = []
    for bolum in ("train", "val", "test"):
        hold += kareler(ORNEK55, bolum)
    hold_ozet = ozet_kumesi(hold)
    for yol in yeni + eski_sentetik + wiki:
        if sha256(yol) in hold_ozet:
            raise SystemExit("holdout sizintisi " + yol.name)
    egitim = []
    for yol, kok in ((y, YENI) for y in yeni):
        egitim.append(str(yol.resolve()))
        if {2, 3} & siniflar(yol, kok):
            egitim.append(str(yol.resolve()))
    tekrar = max(1, round(len(yeni) / len(eski_sentetik)))
    for _ in range(tekrar):
        for yol in eski_sentetik:
            egitim.append(str(yol.resolve()))
            if {2, 3} & siniflar(yol, ORNEK):
                egitim.append(str(yol.resolve()))
    for _ in range(tekrar):
        for yol in wiki:
            egitim.append(str(yol.resolve()))
    val_yeni = [str(yol.resolve()) for yol in kareler(YENI, "val")]
    val_eski = [str(yol.resolve()) for yol in kareler(ORNEK, "val")]
    if any(sha256(Path(yol)) in test_ozet for yol in val_yeni + val_eski):
        raise SystemExit("val test sizintisi")
    liste = V21 / "listeler"
    liste.mkdir(parents=True, exist_ok=True)
    (liste / "train.txt").write_text("\n".join(egitim) + "\n", encoding="utf-8")
    (liste / "val_yeni.txt").write_text("\n".join(val_yeni) + "\n", encoding="utf-8")
    (liste / "val_eski.txt").write_text("\n".join(val_eski) + "\n", encoding="utf-8")
    dengeli = val_yeni + val_eski * max(1, round(len(val_yeni) / len(val_eski)))
    (liste / "val.txt").write_text("\n".join(dengeli) + "\n", encoding="utf-8")
    (liste / "holdout.txt").write_text("\n".join(str(yol.resolve()) for yol in hold) + "\n", encoding="utf-8")
    yaml = (
        "path: {0}\ntrain: {1}\nval: {2}\nnc: 5\nnames: [shaft, bearing, washer, circlip, cover]\n".format(
            YENI.as_posix(), (liste / "train.txt").as_posix(), (liste / "val.txt").as_posix()
        )
    )
    (V21 / "data.yaml").write_text(yaml, encoding="utf-8")
    say = Counter()
    for yol in yeni:
        for sinif in siniflar(yol, YENI):
            say["yeni_" + ADLAR[sinif]] += 1
    for yol in eski_sentetik:
        for sinif in siniflar(yol, ORNEK):
            say["ornek110_" + ADLAR[sinif]] += 1
    ozet = {
        "video_haric": 2016,
        "neden_video_yok": "Paylasim izni dogrulanmadi.",
        "yeni_train": len(yeni),
        "ornek110_train": len(eski_sentetik),
        "ornek110_tekrar": tekrar,
        "wikimedia": len(wiki),
        "egitim_satir": len(egitim),
        "val_yeni": len(val_yeni),
        "val_eski": len(val_eski),
        "holdout_ornek55": len(hold),
        "test_cakisma": 0,
        "sinif_kare": dict(say),
        "sentetik": True,
    }
    (V21 / "denge.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(ozet, ensure_ascii=False))
    return ozet


def egit():
    if not torch.cuda.is_available():
        raise SystemExit("CUDA yok")
    liste_yaz()
    KOPYA.parent.mkdir(parents=True, exist_ok=True)
    if not KOPYA.is_file() or sha256(KOPYA) != V19_SHA:
        shutil.copyfile(V19_PT, KOPYA)
    if sha256(V19_PT) != V19_SHA or sha256(KOPYA) != V19_SHA:
        raise SystemExit("kopya bozdu")
    model = YOLO(str(KOPYA))
    if [model.names[i] for i in range(len(model.names))] != ADLAR:
        raise SystemExit("sinif sirasi")
    CIKTI.mkdir(parents=True, exist_ok=True)
    model.train(
        data=str(V21 / "data.yaml"),
        epochs=20,
        patience=8,
        imgsz=320,
        batch=32,
        device=0,
        workers=0,
        freeze=10,
        optimizer="AdamW",
        lr0=0.00005,
        seed=42,
        hsv_h=0.01,
        hsv_s=0.15,
        hsv_v=0.15,
        degrees=3,
        translate=0.04,
        scale=0.08,
        shear=0,
        perspective=0,
        flipud=0,
        fliplr=0.5,
        mosaic=0.05,
        mixup=0,
        copy_paste=0,
        close_mosaic=5,
        erasing=0,
        plots=False,
        exist_ok=True,
        amp=True,
        save_period=1,
        project=str(CIKTI / "run"),
        name="v21",
    )
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 degisti")
    sec()


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    kesisim = max(0, x2 - x1) * max(0, y2 - y1)
    alan = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - kesisim
    return kesisim / alan if alan else 0.0


def f1_kritik(model, yollar, kok_etiket):
    sayac = {ad: {"tp": 0, "fp": 0, "fn": 0} for ad in ("shaft", "washer", "circlip")}
    for yol in yollar:
        sonuc = model.predict(str(yol), imgsz=320, conf=0.5, iou=0.5, device=0, verbose=False)[0]
        h, w = sonuc.orig_shape
        etiket = None
        for kok in (YENI, ORNEK, ORNEK55, ESKI):
            aday = kok / "labels" / Path(yol).parent.name / (Path(yol).stem + ".txt")
            if aday.is_file():
                etiket = aday
                break
        if etiket is None:
            raise SystemExit("etiket " + str(yol))
        dogru = []
        for satir in etiket.read_text(encoding="utf-8").splitlines():
            if not satir.strip():
                continue
            sinif, cx, cy, bw, bh = satir.split()
            sinif = int(sinif)
            if ADLAR[sinif] not in sayac:
                continue
            cx, cy, bw, bh = float(cx), float(cy), float(bw), float(bh)
            dogru.append({"sinif": sinif, "kutu": ((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h)})
        tahmin = []
        if sonuc.boxes is not None:
            for kutu, sinif in zip(sonuc.boxes.xyxy.tolist(), sonuc.boxes.cls.tolist()):
                if ADLAR[int(sinif)] in sayac:
                    tahmin.append({"sinif": int(sinif), "kutu": tuple(kutu)})
        kullan_g, kullan_p = set(), set()
        cift = []
        for i, g in enumerate(dogru):
            for j, p in enumerate(tahmin):
                if g["sinif"] == p["sinif"]:
                    cift.append((-iou(g["kutu"], p["kutu"]), i, j))
        cift.sort()
        for deger, i, j in cift:
            if -deger < 0.5 or i in kullan_g or j in kullan_p:
                continue
            kullan_g.add(i)
            kullan_p.add(j)
            sayac[ADLAR[dogru[i]["sinif"]]]["tp"] += 1
        for i, g in enumerate(dogru):
            if i not in kullan_g:
                sayac[ADLAR[g["sinif"]]]["fn"] += 1
        for j, p in enumerate(tahmin):
            if j not in kullan_p:
                sayac[ADLAR[p["sinif"]]]["fp"] += 1
    skorlar = []
    for ad in ("shaft", "washer", "circlip"):
        s = sayac[ad]
        p = s["tp"] / (s["tp"] + s["fp"]) if s["tp"] + s["fp"] else 0.0
        r = s["tp"] / (s["tp"] + s["fn"]) if s["tp"] + s["fn"] else 0.0
        skorlar.append(0.0 if p + r == 0 else 2 * p * r / (p + r))
    return sum(skorlar) / len(skorlar)


def sec():
    val_yeni = (V21 / "listeler" / "val_yeni.txt").read_text(encoding="utf-8").splitlines()
    val_eski = (V21 / "listeler" / "val_eski.txt").read_text(encoding="utf-8").splitlines()
    agirlik = V21 / "cikti" / "run" / "v21" / "weights"
    adaylar = sorted(agirlik.glob("epoch*.pt")) + [agirlik / "best.pt", agirlik / "last.pt"]
    en_iyi = None
    kayit = []
    for yol in adaylar:
        if not yol.is_file():
            continue
        model = YOLO(str(yol))
        yeni = f1_kritik(model, val_yeni, YENI)
        eski = f1_kritik(model, val_eski, ORNEK)
        skor = (yeni + eski) / 2
        kayit.append({"dosya": yol.name, "val_yeni": yeni, "val_eski": eski, "ortalama": skor})
        print(yol.name, round(yeni, 3), round(eski, 3), round(skor, 3))
        if en_iyi is None or skor > en_iyi[0]:
            en_iyi = (skor, yol)
    shutil.copy(en_iyi[1], CIKTI / "v21_best.pt")
    (CIKTI / "secim.json").write_text(json.dumps({"kayit": kayit, "secilen": en_iyi[1].name, "skor": en_iyi[0]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 degisti")
    print("secildi", en_iyi[1].name, round(en_iyi[0], 4))


if __name__ == "__main__":
    import sys
    komut = sys.argv[1] if len(sys.argv) > 1 else "egit"
    {"veri": liste_yaz, "egit": egit, "sec": sec}[komut]()
