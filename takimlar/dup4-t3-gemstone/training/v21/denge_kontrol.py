"""V21 eğitim ve doğrulama dengesini sayar. Test kümesine bakmaz."""

import json
from collections import Counter
from pathlib import Path

V21 = Path(__file__).resolve().parent
YENI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
ORNEK = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110"
)
ESKI = V21.parents[1] / "training" / "v19" / "veri"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
WIKI = (
    "mont12_Bearing_(49325506203).jpg",
    "mont12_Si-ri-zange-arbeit.jpg",
    "mont12_Si-ri-zange-ring.jpg",
)


def kutu_say(etiket):
    say = Counter()
    if not etiket.is_file():
        return say
    for satir in etiket.read_text(encoding="utf-8").splitlines():
        if satir.strip():
            say[ADLAR[int(satir.split()[0])]] += 1
    return say


def yeni_bolum(bolum):
    kayitlar = json.loads((YENI / "manifest.json").read_text(encoding="utf-8"))["kare"]
    sec = [k for k in kayitlar if k["bolum"] == bolum]
    kutu = Counter()
    for kayit in sec:
        kutu.update(kutu_say(YENI / kayit["etiket"]))
    return {
        "kare": len(sec),
        "aile": dict(Counter(k["aile"] for k in sec)),
        "kamera": dict(Counter(str(k["kamera"]) for k in sec)),
        "zaman": dict(Counter(k["zaman"] for k in sec)),
        "odak_mm": dict(Counter(str(k["odak_mm"]) for k in sec)),
        "kutu": dict(kutu),
    }


def ornek_bolum(bolum):
    kayitlar = json.loads((ORNEK / "manifest.json").read_text(encoding="utf-8"))["kare"]
    sec = [k for k in kayitlar if k["bolum"] == bolum]
    kutu = Counter()
    for kayit in sec:
        kutu.update(kutu_say(ORNEK / kayit["etiket"]))
    return {
        "kare": len(sec),
        "aile": dict(Counter(k["aile"] for k in sec)),
        "kamera": dict(Counter(str(k["kamera"]) for k in sec)),
        "asama": dict(Counter(k["asama"] for k in sec)),
        "kutu": dict(kutu),
    }


def wiki():
    kutu = Counter()
    for ad in WIKI:
        kutu.update(kutu_say(ESKI / "labels" / "train" / (Path(ad).stem + ".txt")))
    return {"kare": len(WIKI), "kutu": dict(kutu), "lisans": "CC0/CC-BY-SA"}


def main():
    rapor = {
        "yeni_train": yeni_bolum("train"),
        "yeni_val": yeni_bolum("val"),
        "ornek110_train": ornek_bolum("train"),
        "ornek110_val": ornek_bolum("val"),
        "wikimedia_train": wiki(),
        "video_haric": 2016,
        "test_dahil": False,
    }
    hedef = V21 / "cikti" / "denge_kontrol.json"
    hedef.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "yeni_train_aile": rapor["yeni_train"]["aile"],
        "yeni_train_kamera": rapor["yeni_train"]["kamera"],
        "yeni_train_zaman": rapor["yeni_train"]["zaman"],
        "yeni_train_kutu": rapor["yeni_train"]["kutu"],
        "ornek110_train_asama": rapor["ornek110_train"]["asama"],
        "ornek110_train_kutu": rapor["ornek110_train"]["kutu"],
        "wiki_kutu": rapor["wikimedia_train"]["kutu"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
