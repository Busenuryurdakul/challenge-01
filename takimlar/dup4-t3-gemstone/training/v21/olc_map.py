"""Uc test kumesi ve holdout icin mAP. Model ve esik seciminde kullanilmaz."""

import json
import os
import shutil
from pathlib import Path

from ultralytics import YOLO

V21 = Path(__file__).resolve().parent
KOK = V21.parents[1]
CIKTI = V21 / "cikti"
HAZIR = CIKTI / "olcum_set"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
MODELLER = {
    "v19": KOK / "model" / "v19_best.pt",
    "v20_aday": KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt",
    "v21": CIKTI / "v21_best.pt",
}
KUTU = KOK / "kutu-test-seti"
ORNEK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110"
)
YENI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
ORNEK55 = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek55"
)


def bagla(kaynak, hedef):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    if hedef.exists():
        hedef.unlink()
    try:
        os.link(kaynak, hedef)
    except OSError:
        shutil.copyfile(kaynak, hedef)


def kume_yaz(ad, ciftler):
    kok = HAZIR / ad
    if kok.exists():
        shutil.rmtree(kok)
    for i, (goruntu, etiket) in enumerate(ciftler):
        stem = "{0:04d}_{1}".format(i, goruntu.stem)
        bagla(goruntu, kok / "images" / (stem + goruntu.suffix.lower()))
        hedef = kok / "labels" / (stem + ".txt")
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(etiket.read_text(encoding="utf-8") if etiket.is_file() else "", encoding="utf-8")
    yaml = (
        "path: {0}\ntrain: images\nval: images\nnc: 5\nnames: [shaft, bearing, washer, circlip, cover]\n".format(
            kok.as_posix()
        )
    )
    (kok / "data.yaml").write_text(yaml, encoding="utf-8")
    return kok / "data.yaml"


def kutu_cift():
    cift = []
    for yol in sorted((KUTU / "goruntuler").iterdir()):
        if yol.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            cift.append((yol, KUTU / "etiketler" / (yol.stem + ".txt")))
    return cift


def klasor_cift(kok, bolum):
    cift = []
    for yol in sorted((kok / "images" / bolum).iterdir()):
        if yol.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            cift.append((yol, kok / "labels" / bolum / (yol.stem + ".txt")))
    return cift


def holdout_cift():
    cift = []
    for satir in (V21 / "listeler" / "holdout.txt").read_text(encoding="utf-8").splitlines():
        yol = Path(satir)
        cift.append((yol, ORNEK55 / "labels" / yol.parent.name / (yol.stem + ".txt")))
    return cift


def harita(model, yaml):
    sonuc = model.val(
        data=str(yaml),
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
        "sinif": ADLAR,
    }


def main():
    yaml_map = {
        "kutu_eski": kume_yaz("kutu_eski", kutu_cift()),
        "ornek110_test": kume_yaz("ornek110_test", klasor_cift(ORNEK, "test")),
        "v20_600_test": kume_yaz("v20_600_test", klasor_cift(YENI, "test")),
        "ornek55_holdout": kume_yaz("ornek55_holdout", holdout_cift()),
    }
    rapor = {
        "map_esik": 0.001,
        "iou": 0.5,
        "imgsz": 320,
        "secim_icin_kullanilmadi": True,
        "urun_modeli": False,
        "kumeler": {},
    }
    yuklu = {ad: YOLO(str(yol)) for ad, yol in MODELLER.items()}
    for kume, yaml in yaml_map.items():
        rapor["kumeler"][kume] = {}
        for ad, model in yuklu.items():
            sonuc = harita(model, yaml)
            rapor["kumeler"][kume][ad] = sonuc
            print(kume, ad, round(sonuc["map50"], 4), round(sonuc["map50_95"], 4))
    (CIKTI / "olc_map.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(HAZIR)


if __name__ == "__main__":
    main()
