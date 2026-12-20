"""Yuva olcumu. Etiket yalniz skor icindir, cikarim girdisi degildir. Sentetik taramadir."""

import json
import sys
from pathlib import Path

import cv2 as cv

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "aday"))

from vision.runtime import detect, session
from yuva_otomatik import _bolge, _en_iyi, _yukle, degerlendir
from hizalama import aktar

VERI = Path(r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri")
MODEL = KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx"
CIKTI = Path(__file__).resolve().parent / "olcum_yuva_t104.json"


def etiket(dosya):
    yol = VERI / "labels" / dosya.parent.name / (dosya.stem + ".txt")
    var = set()
    if yol.is_file():
        for satir in yol.read_text(encoding="utf-8").splitlines():
            parca = satir.split()
            if parca and parca[0].isdigit():
                var.add(int(parca[0]))
    return var


def olcu(img, rapor, ad):
    bellek = _yukle()
    if bellek is None or rapor.get("kamera") is None:
        return None
    kamera = rapor["kamera"]
    aday = _en_iyi(img, bellek)
    if aday is None:
        return None
    _skor, kamera, bilgi = aday
    ayar = ((bellek["profil"][kamera].get("yuvalar") or {}).get(ad) or {})
    merkez = ayar.get("merkez")
    komsu = ayar.get("komsu_merkez")
    yaricap = ayar.get("yaricap")
    if not isinstance(merkez, (list, tuple)) or not isinstance(komsu, (list, tuple)):
        return None
    yer = aktar(bilgi.get("matris"), float(merkez[0]), float(merkez[1]))
    komsu_yer = aktar(bilgi.get("matris"), float(komsu[0]), float(komsu[1]))
    if yer is None or komsu_yer is None:
        return None
    olcek = float(bilgi.get("olcek") or 1.0)
    yaricap = float(yaricap) * olcek
    vx = yer[0] - komsu_yer[0]
    vy = yer[1] - komsu_yer[1]
    uzunluk = max(1.0, (vx * vx + vy * vy) ** 0.5)
    olcum_x = yer[0] + vx / uzunluk * yaricap * 0.28
    olcum_y = yer[1] + vy / uzunluk * yaricap * 0.28
    yuva = _bolge(img, olcum_x, olcum_y, yaricap * 0.55)
    mil = _bolge(img, yer[0] + vx / uzunluk * yaricap * 2.3, yer[1] + vy / uzunluk * yaricap * 2.3, yaricap * 0.55)
    if yuva is None or mil is None:
        return None
    benzer = yuva["kenar"] <= mil["kenar"] * 1.15 + 8.0 and abs(yuva["std"] - mil["std"]) <= 12.0
    return {
        "yuva_medyan": round(yuva["medyan"], 2),
        "mil_medyan": round(mil["medyan"], 2),
        "yuva_std": round(yuva["std"], 2),
        "mil_std": round(mil["std"], 2),
        "yuva_kenar": round(yuva["kenar"], 2),
        "mil_kenar": round(mil["kenar"], 2),
        "benzer": benzer,
        "merkez": [round(yer[0], 1), round(yer[1], 1)],
    }


def main():
    oturum = session(str(MODEL))
    kayitlar = []
    onceki = {}
    for bolum in ("val", "test"):
        for dosya in sorted((VERI / "images" / bolum).glob("*_T0[1234].jpg")):
            img = cv.imread(str(dosya))
            tespitler = detect(oturum, img, 0.5)
            adlar = sorted({t.get("name") for t in tespitler})
            oturum_id = dosya.stem.rsplit("_", 1)[0]
            rapor = degerlendir(img, tespitler, onceki.get(oturum_id))
            onceki[oturum_id] = rapor.get("yuvalar")
            var = etiket(dosya)
            satir = {
                "dosya": "{0}/{1}".format(bolum, dosya.name),
                "aile": dosya.stem.split("_o")[0],
                "kamera": rapor.get("kamera"),
                "hiza": None if not rapor.get("hizalama") else rapor["hizalama"].get("guvenilir"),
                "yolo": adlar,
                "yuva": {},
            }
            for yuva, sinif, ad in (("W1", 2, "washer"), ("C1", 3, "circlip")):
                bilgi = (rapor.get("yuvalar") or {}).get(yuva) or {}
                satir["yuva"][yuva] = {
                    "durum": bilgi.get("durum"),
                    "occupancy": bilgi.get("occupancy"),
                    "gerekce": bilgi.get("gerekce"),
                    "etiket_var": sinif in var,
                    "olcu": olcu(img, rapor, ad),
                }
            kayitlar.append(satir)
            w = satir["yuva"]["W1"]
            c = satir["yuva"]["C1"]
            print(
                satir["dosya"],
                "W",
                w["durum"],
                int(w["etiket_var"]),
                "C",
                c["durum"],
                int(c["etiket_var"]),
                "yolo",
                ",".join(adlar),
            )
    CIKTI.write_text(json.dumps(kayitlar, ensure_ascii=False, indent=2), encoding="utf-8")
    yanlis_bos = []
    dogru_bos = []
    kacirilan = []
    for satir in kayitlar:
        for yuva in ("W1", "C1"):
            bilgi = satir["yuva"][yuva]
            if bilgi["occupancy"] == "EMPTY" and bilgi["etiket_var"]:
                yanlis_bos.append(satir["dosya"] + " " + yuva)
            if bilgi["occupancy"] == "EMPTY" and not bilgi["etiket_var"]:
                dogru_bos.append(satir["dosya"] + " " + yuva)
            if bilgi["occupancy"] != "EMPTY" and not bilgi["etiket_var"] and satir["dosya"].endswith(("T01.jpg", "T02.jpg")):
                kacirilan.append(satir["dosya"] + " " + yuva + " " + str(bilgi["durum"]))
    print("yanlis_bos", yanlis_bos)
    print("dogru_bos", dogru_bos)
    print("kacirilan_t01_t02", len(kacirilan))


if __name__ == "__main__":
    main()
