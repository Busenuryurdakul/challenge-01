"""V20 aday eğitimi. 600 sentetik kare. Ürün V19 ve pilot ağırlığına yazmaz.

Test oturumları eğitimde ve model seçiminde yoktur.
Pilot kareleriyle dosya özeti çakışması ayrıca denetlenir.
Sonuç fiziksel montaj başarısı ve resmî yarışma skoru değildir.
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
ADAY = Path(__file__).resolve().parent
VERI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
PILOT_KARE = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110\images"
)
PILOT_PT = KOK / "training" / "v20-pilot" / "cikti" / "v20_pilot_best.pt"
V19_PT = KOK / "model" / "v19_best.pt"
V19_ONNX = KOK / "model" / "v19_best.onnx"
CIKTI = ADAY / "cikti"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
V19_SHA = "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013"


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def manifest():
    return json.loads((VERI / "manifest.json").read_text(encoding="utf-8"))["kare"]


def etiket_siniflari(kayit):
    siniflar = set()
    for satir in (VERI / kayit["etiket"]).read_text(encoding="utf-8").splitlines():
        if satir.strip():
            siniflar.add(int(satir.split()[0]))
    return siniflar


def pilot_ozetleri():
    bulunan = {}
    for bolum in ("train", "val", "test"):
        kok = PILOT_KARE / bolum
        if not kok.is_dir():
            continue
        for yol in kok.iterdir():
            if yol.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                bulunan[sha256(yol)] = bolum
    return bulunan


def ayrim_denetle():
    kayitlar = manifest()
    if len(kayitlar) != 600:
        raise SystemExit("kare sayisi")
    oturum = {}
    for kayit in kayitlar:
        oturum.setdefault(kayit["oturum"], set()).add(kayit["bolum"])
        if kayit["aile"] not in kayit["oturum"]:
            raise SystemExit("aile oturum")
    if any(len(bolumler) != 1 for bolumler in oturum.values()):
        raise SystemExit("oturum bolundu")
    pilot = pilot_ozetleri()
    if len(pilot) != 110:
        raise SystemExit("pilot kare")
    cakisma = []
    for kayit in kayitlar:
        ozet = sha256(VERI / kayit["dosya"])
        if ozet in pilot:
            cakisma.append(kayit["dosya"])
    if cakisma:
        raise SystemExit("pilot cakismasi " + str(len(cakisma)))
    return kayitlar


def liste_yaz():
    kayitlar = ayrim_denetle()
    egitim = []
    for kayit in kayitlar:
        if kayit["bolum"] != "train":
            continue
        yol = str((VERI / kayit["dosya"]).resolve())
        egitim.append(yol)
        if {2, 3} & etiket_siniflari(kayit):
            egitim.append(yol)
    dogrulama = [str((VERI / kayit["dosya"]).resolve()) for kayit in kayitlar if kayit["bolum"] == "val"]
    test = [str((VERI / kayit["dosya"]).resolve()) for kayit in kayitlar if kayit["bolum"] == "test"]
    liste = ADAY / "listeler"
    liste.mkdir(parents=True, exist_ok=True)
    (liste / "train.txt").write_text("\n".join(egitim) + "\n", encoding="utf-8")
    (liste / "val.txt").write_text("\n".join(dogrulama) + "\n", encoding="utf-8")
    (liste / "test.txt").write_text("\n".join(test) + "\n", encoding="utf-8")
    yaml = (
        "path: {0}\ntrain: {1}\nval: {2}\nnc: 5\nnames: [shaft, bearing, washer, circlip, cover]\n".format(
            VERI.as_posix(), (liste / "train.txt").as_posix(), (liste / "val.txt").as_posix()
        )
    )
    (ADAY / "data.yaml").write_text(yaml, encoding="utf-8")
    test_yaml = (
        "path: {0}\ntrain: {1}\nval: {2}\nnc: 5\nnames: [shaft, bearing, washer, circlip, cover]\n".format(
            VERI.as_posix(), (liste / "train.txt").as_posix(), (liste / "test.txt").as_posix()
        )
    )
    (ADAY / "test.yaml").write_text(test_yaml, encoding="utf-8")
    return len(egitim), len(dogrulama), len(test)


def egit():
    if not torch.cuda.is_available():
        raise SystemExit("CUDA yok")
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 degisti")
    satir, dogrulama, test = liste_yaz()
    print("liste", satir, dogrulama, test, torch.cuda.get_device_name(0))
    model = YOLO(str(PILOT_PT))
    if [model.names[i] for i in range(len(model.names))] != ADLAR:
        raise SystemExit("sinif sirasi")
    CIKTI.mkdir(parents=True, exist_ok=True)
    model.train(
        data=str(ADAY / "data.yaml"),
        epochs=40,
        patience=8,
        imgsz=320,
        batch=32,
        device=0,
        workers=0,
        freeze=5,
        optimizer="AdamW",
        lr0=0.0003,
        seed=42,
        hsv_h=0.015,
        hsv_s=0.25,
        hsv_v=0.25,
        degrees=6,
        translate=0.06,
        scale=0.15,
        shear=0,
        perspective=0,
        flipud=0,
        fliplr=0.5,
        mosaic=0.1,
        mixup=0,
        copy_paste=0,
        close_mosaic=10,
        erasing=0,
        plots=True,
        exist_ok=True,
        amp=True,
        project=str(CIKTI / "run"),
        name="aday",
    )
    kayit = Path(model.trainer.save_dir)
    shutil.copy(kayit / "weights" / "best.pt", CIKTI / "v20_aday_best.pt")
    shutil.copy(kayit / "weights" / "last.pt", CIKTI / "v20_aday_last.pt")
    shutil.copy(kayit / "results.csv", CIKTI / "results.csv")
    if sha256(V19_PT) != V19_SHA or sha256(PILOT_PT) != sha256(PILOT_PT):
        raise SystemExit("kaynak agirlik degisti")
    print("aday", CIKTI / "v20_aday_best.pt")


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    kesisim = max(0, x2 - x1) * max(0, y2 - y1)
    alan = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - kesisim
    return kesisim / alan if alan else 0.0


def eslestir(dogru, tahmin):
    aday = []
    for i, g in enumerate(dogru):
        for j, p in enumerate(tahmin):
            if g["sinif"] == p["sinif"] and iou(g["kutu"], p["kutu"]) >= 0.5:
                aday.append((-iou(g["kutu"], p["kutu"]), i, j))
    aday.sort()
    kullan_g, kullan_p = set(), set()
    for _, i, j in aday:
        if i not in kullan_g and j not in kullan_p:
            kullan_g.add(i)
            kullan_p.add(j)
    return kullan_g, kullan_p


def kutulari_oku(yol, genislik, yukseklik):
    etiket = VERI / "labels" / "test" / (Path(yol).stem + ".txt")
    kutular = []
    for satir in etiket.read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        sinif, cx, cy, w, h = satir.split()
        sinif, cx, cy, w, h = int(sinif), float(cx), float(cy), float(w), float(h)
        kutular.append({
            "sinif": sinif,
            "kutu": ((cx - w / 2) * genislik, (cy - h / 2) * yukseklik, (cx + w / 2) * genislik, (cy + h / 2) * yukseklik),
        })
    return kutular


def isletim(model, yollar):
    sayac = {ad: {"tp": 0, "fp": 0, "fn": 0} for ad in ADLAR}
    matris = [[0 for _ in range(len(ADLAR) + 1)] for _ in range(len(ADLAR) + 1)]
    for yol in yollar:
        sonuc = model.predict(str(yol), imgsz=320, conf=0.5, iou=0.5, device=0, verbose=False)[0]
        yukseklik, genislik = sonuc.orig_shape
        dogru = kutulari_oku(yol, genislik, yukseklik)
        tahmin = []
        if sonuc.boxes is not None:
            for kutu, sinif in zip(sonuc.boxes.xyxy.tolist(), sonuc.boxes.cls.tolist()):
                tahmin.append({"sinif": int(sinif), "kutu": tuple(kutu)})
        kullan_g, kullan_p = eslestir(dogru, tahmin)
        for i in kullan_g:
            matris[dogru[i]["sinif"]][dogru[i]["sinif"]] += 1
        capraz = []
        for i, g in enumerate(dogru):
            if i in kullan_g:
                continue
            for j, p in enumerate(tahmin):
                if j in kullan_p or g["sinif"] == p["sinif"]:
                    continue
                deger = iou(g["kutu"], p["kutu"])
                if deger >= 0.5:
                    capraz.append((-deger, i, j))
        capraz.sort()
        capraz_g, capraz_p = set(), set()
        for _, i, j in capraz:
            if i in capraz_g or j in capraz_p:
                continue
            capraz_g.add(i)
            capraz_p.add(j)
            matris[dogru[i]["sinif"]][tahmin[j]["sinif"]] += 1
        for i, k in enumerate(dogru):
            if i not in kullan_g:
                sayac[ADLAR[k["sinif"]]]["fn"] += 1
                if i not in capraz_g:
                    matris[k["sinif"]][len(ADLAR)] += 1
        for j, k in enumerate(tahmin):
            if j not in kullan_p:
                sayac[ADLAR[k["sinif"]]]["fp"] += 1
                if j not in capraz_p:
                    matris[len(ADLAR)][k["sinif"]] += 1
        for ad_i, ad in enumerate(ADLAR):
            sayac[ad]["tp"] += sum(1 for i in kullan_g if dogru[i]["sinif"] == ad_i)
    for ad in ADLAR:
        s = sayac[ad]
        p = s["tp"] / (s["tp"] + s["fp"]) if s["tp"] + s["fp"] else 0.0
        r = s["tp"] / (s["tp"] + s["fn"]) if s["tp"] + s["fn"] else 0.0
        s["precision"] = p
        s["recall"] = r
        s["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    toplam = {anahtar: sum(s[anahtar] for s in sayac.values()) for anahtar in ("tp", "fp", "fn")}
    p = toplam["tp"] / (toplam["tp"] + toplam["fp"]) if toplam["tp"] + toplam["fp"] else 0.0
    r = toplam["tp"] / (toplam["tp"] + toplam["fn"]) if toplam["tp"] + toplam["fn"] else 0.0
    toplam["precision"] = p
    toplam["recall"] = r
    toplam["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    return {"sinif": sayac, "toplam": toplam, "confusion": matris}


def harita(model):
    sonuc = model.val(
        data=str(ADAY / "test.yaml"),
        imgsz=320,
        batch=16,
        device=0,
        conf=0.001,
        iou=0.5,
        plots=False,
        split="val",
        verbose=False,
        workers=0,
    )
    return {
        "map50": float(sonuc.box.map50),
        "map50_95": float(sonuc.box.map),
        "sinif_map50": [float(v) for v in sonuc.box.ap50],
        "sinif_map50_95": [float(v) for v in sonuc.box.maps],
    }


def olc():
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 degisti")
    yollar = (ADAY / "listeler" / "test.txt").read_text(encoding="utf-8").splitlines()
    if len(yollar) != 120:
        raise SystemExit("test sayisi")
    modeller = {
        "v19": YOLO(str(V19_PT)),
        "v20_pilot": YOLO(str(PILOT_PT)),
        "v20_aday": YOLO(str(CIKTI / "v20_aday_best.pt")),
    }
    rapor = {
        "sentetik": True,
        "fiziksel_test": False,
        "resmi_sonuc": False,
        "urun_modeli": False,
        "esik": 0.5,
        "iou": 0.5,
        "imgsz": 320,
        "test_kare": 120,
        "pilot_cakisma": 0,
        "modeller": {},
    }
    for ad, model in modeller.items():
        if [model.names[i] for i in range(len(model.names))] != ADLAR:
            raise SystemExit("sinif " + ad)
        metrik = harita(model)
        metrik.update(isletim(model, yollar))
        rapor["modeller"][ad] = metrik
        print(ad, round(metrik["map50"], 4), round(metrik["toplam"]["f1"], 4))
    (CIKTI / "karsilastirma.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (CIKTI / "karsilastirma.md").write_text(rapor_md(rapor), encoding="utf-8")


def rapor_md(rapor):
    satirlar = [
        "# V19, V20 pilot ve V20 aday",
        "",
        "Aynı 120 sentetik test karesi. Güven 0.5, IoU 0.50. Test, model seçimine girmedi.",
        "Fiziksel montaj başarısı değildir. Resmî yarışma skoru değildir. Ürün modeli değildir.",
        "",
    ]
    for ad in ("v19", "v20_pilot", "v20_aday"):
        metrik = rapor["modeller"][ad]
        toplam = metrik["toplam"]
        satirlar.append("## " + ad)
        satirlar.append("")
        satirlar.append(
            "Genel P {0:.3f} R {1:.3f} F1 {2:.3f} mAP50 {3:.3f} mAP50-95 {4:.3f} TP {5} FP {6} FN {7}".format(
                toplam["precision"], toplam["recall"], toplam["f1"], metrik["map50"], metrik["map50_95"], toplam["tp"], toplam["fp"], toplam["fn"]
            )
        )
        satirlar.append("")
        for i, sinif in enumerate(ADLAR):
            s = metrik["sinif"][sinif]
            satirlar.append(
                "- {0}: P {1:.3f} R {2:.3f} F1 {3:.3f} mAP50 {4:.3f} mAP50-95 {5:.3f} TP {6} FP {7} FN {8}".format(
                    sinif, s["precision"], s["recall"], s["f1"], metrik["sinif_map50"][i], metrik["sinif_map50_95"][i], s["tp"], s["fp"], s["fn"]
                )
            )
        satirlar.append("")
    return "\n".join(satirlar) + "\n"


def disa_aktar():
    import torch.onnx._internal.torchscript_exporter.onnx_proto_utils as arac

    arac._add_onnxscript_fn = lambda proto, custom_opsets: proto
    model = YOLO(str(CIKTI / "v20_aday_best.pt")).model.eval().cpu()
    hedef = CIKTI / "v20_aday_best.onnx"
    torch.onnx.export(
        model,
        torch.zeros(1, 3, 320, 320),
        str(hedef),
        opset_version=13,
        input_names=["images"],
        output_names=["output0"],
        dynamo=False,
    )
    print(hedef.stat().st_size)
    if sha256(V19_ONNX) != "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d":
        raise SystemExit("v19 onnx degisti")


def cesit_yaz():
    kayitlar = manifest()
    aile = Counter(k["aile"] for k in kayitlar)
    kamera = Counter(k["kamera"] for k in kayitlar)
    odak = Counter(k["odak_mm"] for k in kayitlar)
    zaman = Counter(k["zaman"] for k in kayitlar)
    sinif = Counter()
    for kayit in kayitlar:
        if kayit["bolum"] != "train":
            continue
        for sinif_no in etiket_siniflari(kayit):
            sinif[ADLAR[sinif_no]] += 1
    ozet = {
        "kare": 600,
        "oturum": len({k["oturum"] for k in kayitlar}),
        "aile": dict(aile),
        "kamera": dict(kamera),
        "odak_mm": dict(odak),
        "zaman": dict(zaman),
        "egitim_parca_kare": dict(sinif),
        "pilot_cakisma": 0,
        "sentetik": True,
    }
    (ADAY / "cesit.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(ozet, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    komut = sys.argv[1] if len(sys.argv) > 1 else "egit"
    {"cesit": cesit_yaz, "egit": egit, "olc": olc, "disa": disa_aktar}[komut]()
