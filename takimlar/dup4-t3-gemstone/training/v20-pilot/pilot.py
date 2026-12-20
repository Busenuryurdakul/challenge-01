"""V20 kontrollü pilot. Sentetik 110 kare. Ürün V19 ağırlığına yazmaz.

Test listesi eğitim, erken durdurma ve eşik seçiminde yoktur.
Eski video görüntüleri paylaşım izni doğrulanmadığı için bu pilota girmez.
Sonuç fiziksel montaj başarısı ve resmî yarışma skoru değildir.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import cv2
import torch
from ultralytics import YOLO

KOK = Path(__file__).resolve().parents[2]
PILOT = Path(__file__).resolve().parent
KAYNAK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110"
)
V19_PT = KOK / "model" / "v19_best.pt"
V19_ONNX = KOK / "model" / "v19_best.onnx"
KOPYA = PILOT / "baslangic" / "v19_best.pt"
CIKTI = PILOT / "cikti"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
V19_SHA = "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013"


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def liste(bolum):
    kok = KAYNAK / "images" / bolum
    return sorted(yol.resolve() for yol in kok.iterdir() if yol.suffix.lower() in {".jpg", ".jpeg", ".png"})


def yaml_yaz(ad, train_bolum, val_bolum):
    metin = (
        "path: {0}\ntrain: images/{1}\nval: images/{2}\nnc: 5\nnames: [shaft, bearing, washer, circlip, cover]\n".format(
            KAYNAK.as_posix(), train_bolum, val_bolum
        )
    )
    yol = PILOT / ad
    yol.write_text(metin, encoding="utf-8")
    return yol


def kopya_dogrula():
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("v19 urun ozeti degisti")
    KOPYA.parent.mkdir(parents=True, exist_ok=True)
    if not KOPYA.is_file() or sha256(KOPYA) != V19_SHA:
        shutil.copyfile(V19_PT, KOPYA)
    if sha256(V19_PT) != V19_SHA or sha256(KOPYA) != V19_SHA:
        raise SystemExit("kopya urun dosyasini bozdu")


def sinif_say(bolum):
    sayac = {ad: 0 for ad in ADLAR}
    for yol in liste(bolum):
        etiket = KAYNAK / "labels" / bolum / (yol.stem + ".txt")
        for satir in etiket.read_text(encoding="utf-8").splitlines():
            if satir.strip():
                sayac[ADLAR[int(satir.split()[0])]] += 1
    return sayac


def egit():
    if not torch.cuda.is_available():
        raise SystemExit("CUDA yok")
    kopya_dogrula()
    train = liste("train")
    val = liste("val")
    test = liste("test")
    if (len(train), len(val), len(test)) != (66, 22, 22):
        raise SystemExit("ayrim sayisi")
    yaml_yaz("data.yaml", "train", "val")
    model = YOLO(str(KOPYA))
    adlar = [model.names[i] for i in range(len(model.names))]
    if adlar != ADLAR:
        raise SystemExit("sinif sirasi " + str(adlar))
    CIKTI.mkdir(parents=True, exist_ok=True)
    model.train(
        data=str(PILOT / "data.yaml"),
        epochs=30,
        patience=8,
        imgsz=320,
        batch=32,
        device=0,
        workers=0,
        freeze=10,
        optimizer="AdamW",
        lr0=0.0005,
        seed=42,
        hsv_h=0.01,
        hsv_s=0.15,
        hsv_v=0.15,
        degrees=4,
        translate=0.05,
        scale=0.10,
        shear=0,
        perspective=0,
        flipud=0,
        fliplr=0.5,
        mosaic=0.05,
        mixup=0,
        copy_paste=0,
        close_mosaic=10,
        erasing=0,
        plots=True,
        exist_ok=True,
        amp=True,
        project=str(CIKTI / "run"),
        name="pilot",
    )
    kayit = Path(model.trainer.save_dir)
    shutil.copy(kayit / "weights" / "best.pt", CIKTI / "v20_pilot_best.pt")
    shutil.copy(kayit / "weights" / "last.pt", CIKTI / "v20_pilot_last.pt")
    shutil.copy(kayit / "results.csv", CIKTI / "results.csv")
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("egitim urun agirligini degistirdi")
    print("aday", CIKTI / "v20_pilot_best.pt")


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
    etiket = KAYNAK / "labels" / yol.parent.name / (yol.stem + ".txt")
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


def isletim(model, bolum):
    sayac = {ad: {"tp": 0, "fp": 0, "fn": 0} for ad in ADLAR}
    matris = [[0 for _ in range(len(ADLAR) + 1)] for _ in range(len(ADLAR) + 1)]
    for yol in liste(bolum):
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
    for s in sayac.values():
        p = s["tp"] / (s["tp"] + s["fp"]) if s["tp"] + s["fp"] else 0.0
        r = s["tp"] / (s["tp"] + s["fn"]) if s["tp"] + s["fn"] else 0.0
        s["precision"] = p
        s["recall"] = r
        s["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    toplam = {"tp": 0, "fp": 0, "fn": 0}
    for s in sayac.values():
        toplam["tp"] += s["tp"]
        toplam["fp"] += s["fp"]
        toplam["fn"] += s["fn"]
    p = toplam["tp"] / (toplam["tp"] + toplam["fp"]) if toplam["tp"] + toplam["fp"] else 0.0
    r = toplam["tp"] / (toplam["tp"] + toplam["fn"]) if toplam["tp"] + toplam["fn"] else 0.0
    toplam["precision"] = p
    toplam["recall"] = r
    toplam["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    return {"sinif": sayac, "toplam": toplam, "confusion": matris}


def harita(model, yaml_yol):
    sonuc = model.val(
        data=str(yaml_yol),
        imgsz=320,
        batch=16,
        device=0,
        conf=0.001,
        iou=0.5,
        plots=True,
        split="val",
        verbose=False,
        workers=0,
    )
    return {
        "map50": float(sonuc.box.map50),
        "map50_95": float(sonuc.box.map),
        "sinif_map50": [float(v) for v in sonuc.box.ap50],
        "sinif_map50_95": [float(v) for v in sonuc.box.maps],
        "kayit": str(sonuc.save_dir),
    }


def olc():
    kopya_dogrula()
    test_yaml = yaml_yaz("test.yaml", "train", "test")
    v19 = YOLO(str(KOPYA))
    v20 = YOLO(str(CIKTI / "v20_pilot_best.pt"))
    for model in (v19, v20):
        if [model.names[i] for i in range(len(model.names))] != ADLAR:
            raise SystemExit("sinif sirasi")
    rapor = {
        "sentetik": True,
        "fiziksel_test": False,
        "resmi_sonuc": False,
        "urun_modeli": False,
        "esik": 0.5,
        "iou": 0.5,
        "imgsz": 320,
        "test_kare": 22,
        "egitim_kare": 66,
        "dogrulama_kare": 22,
        "eski_veri_kullanildi": False,
        "neden_eski_veri_yok": "Onceki video goruntulerinin paylasim izni dogrulanmadi.",
        "sinif_kutulari": {bolum: sinif_say(bolum) for bolum in ("train", "val", "test")},
        "v19_110_referans": {
            "not": "110 sentetik karenin tamami. 22 test sonucuyla dogrudan karsilastirilmaz.",
            "precision": 0.5789473684210527,
            "recall": 0.18333333333333332,
            "f1": 0.27848101265822783,
            "tp": 66,
            "fp": 48,
            "fn": 294,
        },
        "modeller": {},
    }
    for ad, model in (("v19", v19), ("v20", v20)):
        metrik = harita(model, test_yaml)
        metrik.update(isletim(model, "test"))
        rapor["modeller"][ad] = metrik
        print(ad, round(metrik["map50"], 4), metrik["toplam"])
    (CIKTI / "karsilastirma.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (CIKTI / "karsilastirma.md").write_text(rapor_md(rapor), encoding="utf-8")
    if sha256(V19_PT) != V19_SHA:
        raise SystemExit("olcum urun agirligini degistirdi")


def rapor_md(rapor):
    satirlar = [
        "# V20 pilot karşılaştırması",
        "",
        "Sentetik görüntüler. Fiziksel montaj başarısı değildir. Resmî yarışma skoru değildir. V20 ürün modeli değildir.",
        "",
        "Karşılaştırma aynı 22 test görüntüsünde, güven 0.5 ve IoU 0.50 ile yapıldı. Test görüntüleri eğitime ve erken durdurmaya girmedi.",
        "",
        "V19'un 110 görüntüdeki önceki sonucu ayrı referanstır: P {0:.3f}, R {1:.3f}, F1 {2:.3f}, TP {3}, FP {4}, FN {5}. Bu satır 22 test sonucuyla karşılaştırılmaz.".format(
            rapor["v19_110_referans"]["precision"],
            rapor["v19_110_referans"]["recall"],
            rapor["v19_110_referans"]["f1"],
            rapor["v19_110_referans"]["tp"],
            rapor["v19_110_referans"]["fp"],
            rapor["v19_110_referans"]["fn"],
        ),
        "",
    ]
    for ad in ("v19", "v20"):
        metrik = rapor["modeller"][ad]
        satirlar.append("## " + ad + " / 22 test")
        satirlar.append("")
        toplam = metrik["toplam"]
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
        baslik = ADLAR + ["yok"]
        satirlar.append("Confusion: satır gerçek sınıf, sütun tahmin. Son satır eşleşmeyen tahmindir. Son sütun bulunamayan gerçek kutudur. Eşleşme aynı sınıf ve IoU 0.50 ister.")
        satirlar.append("")
        satirlar.append("| | " + " | ".join(baslik) + " |")
        satirlar.append("| --- | " + " | ".join("---" for _ in baslik) + " |")
        for i, sinif in enumerate(baslik):
            satirlar.append("| " + sinif + " | " + " | ".join(str(h) for h in metrik["confusion"][i]) + " |")
        satirlar.append("")
    return "\n".join(satirlar) + "\n"


def disa_aktar():
    model = YOLO(str(CIKTI / "v20_pilot_best.pt"))
    if [model.names[i] for i in range(len(model.names))] != ADLAR:
        raise SystemExit("sinif sirasi")
    model.export(format="onnx", imgsz=320, opset=13, dynamic=False, simplify=False, nms=False)
    uretilen = CIKTI / "v20_pilot_best.onnx"
    if not uretilen.is_file():
        bulunan = list(CIKTI.rglob("v20_pilot_best.onnx"))
        if not bulunan:
            raise SystemExit("onnx yok")
        shutil.copy(bulunan[0], uretilen)
    import onnx

    belge = onnx.load(str(uretilen))
    giris = [boyut.dim_value for boyut in belge.graph.input[0].type.tensor_type.shape.dim]
    cikis = [boyut.dim_value for boyut in belge.graph.output[0].type.tensor_type.shape.dim]
    if giris != [1, 3, 320, 320]:
        raise SystemExit("giris " + str(giris))
    bilgi = {
        "dosya": uretilen.name,
        "bayt": uretilen.stat().st_size,
        "sha256": sha256(uretilen),
        "giris": giris,
        "cikis": cikis,
        "pt_bayt": (CIKTI / "v20_pilot_best.pt").stat().st_size,
        "pt_sha256": sha256(CIKTI / "v20_pilot_best.pt"),
    }
    (CIKTI / "onnx.json").write_text(json.dumps(bilgi, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(bilgi))
    if sha256(V19_PT) != V19_SHA or sha256(V19_ONNX) != "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d":
        raise SystemExit("urun agirligi degisti")


def ornek_ciz():
    v19 = YOLO(str(KOPYA))
    v20 = YOLO(str(CIKTI / "v20_pilot_best.pt"))
    hedef = CIKTI / "ornekler"
    hedef.mkdir(parents=True, exist_ok=True)
    secilen = liste("test")[:6]
    for yol in secilen:
        goruntu = cv2.imread(str(yol))
        paneller = [goruntu]
        for model, renk in ((v19, (80, 80, 255)), (v20, (80, 220, 120))):
            kopya = goruntu.copy()
            sonuc = model.predict(str(yol), imgsz=320, conf=0.5, iou=0.5, device=0, verbose=False)[0]
            if sonuc.boxes is not None:
                for kutu, sinif, guven in zip(sonuc.boxes.xyxy.tolist(), sonuc.boxes.cls.tolist(), sonuc.boxes.conf.tolist()):
                    x1, y1, x2, y2 = [int(v) for v in kutu]
                    cv2.rectangle(kopya, (x1, y1), (x2, y2), renk, 2)
                    cv2.putText(kopya, "{0} {1:.2f}".format(ADLAR[int(sinif)], guven), (x1, max(16, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, renk, 1)
            paneller.append(kopya)
        birlesik = cv2.hconcat(paneller)
        cv2.imwrite(str(hedef / (yol.stem + ".jpg")), birlesik)
    print("ornek", len(secilen))


if __name__ == "__main__":
    import sys
    komut = sys.argv[1] if len(sys.argv) > 1 else "egit"
    {"egit": egit, "olc": olc, "disa": disa_aktar, "ornek": ornek_ciz}[komut]()
