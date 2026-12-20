"""O1 sabit kamera segman ve pul kaydı. Karar üretmez, eşik seçmez.

Kartın sistem Python'u ile çalışır: yalnız OpenCV ve NumPy. Paket kurmaz.
Her adımda operatör düzeneği yönergeye göre kurar ve boşluk tuşuna basar.
Kalibrasyon kareleri referanstır. Tutulan oturumlar kalibrasyondan sonra,
parçalar yeniden takılarak çekilir ve eşik seçiminde kullanılmaz.
`beklenen_sinif` operatörün beyan ettiği düzenektir; karar motoruna verilmez.

Kullanım:
    python3 segman_cek.py --kamera 0
    python3 segman_cek.py --kamera 0 --konsol   # pencere açılamazsa Enter ile çeker
Tuşlar: boşluk çek, r son adımı yeniden çek, q çık.
"""

import argparse
import hashlib
import json
import platform
import tarfile
import time
from datetime import datetime
from pathlib import Path

import cv2 as cv

MIL, RULMAN, PUL, SEGMAN, KAPAK = 0, 1, 2, 3, 4
TAM = [MIL, RULMAN, PUL, SEGMAN]

# (grup, durum veya aile, kare adı, yönerge, beklenen sınıflar, kare sayısı)
ADIMLAR = [
    ("kalibrasyon", "pul_dolu", "pul_dolu", "Mil, rulman, pul ve segman takili. Kapak YOK. Elini kadrajdan cek.", TAM, 3),
    ("kalibrasyon", "segman_bos", "segman_bos", "Segmani cikar. Pul takili kalsin. Kapak yok.", [MIL, RULMAN, PUL], 3),
    ("kalibrasyon", "pul_bos", "pul_bos", "Pulu da cikar. Yalniz mil ve rulman kalsin. Kapak yok.", [MIL, RULMAN], 3),
    ("kalibrasyon", "ortulu", "ortulu", "Pulu ve segmani tak, sonra kapagi tak.", TAM + [KAPAK], 3),
    ("kalibrasyon", "kapak_yok", "kapak_yok", "Kapagi cikar. Pul ve segman takili kalsin.", TAM, 3),
    ("ara", None, None, "Pulu ve segmani cikarip YENIDEN tak. Kamera ve govde yerinde kalsin. Hazir olunca bosluk.", None, 0),
    ("tutulan", "dogru_montaj", "T01", "Dogru montaj: pul ve segman takili, kapak yok.", TAM, 2),
    ("tutulan", "eksik_segman", "T01", "Segmani cikar. Pul takili. Kapak yok.", [MIL, RULMAN, PUL], 2),
    ("tutulan", "eksik_segman", "T03", "Segmani geri tak.", TAM, 2),
    ("tutulan", "eksik_pul", "T01", "Segmani ve pulu cikar.", [MIL, RULMAN], 2),
    ("tutulan", "eksik_pul", "T03", "Pulu tak. Segman henuz yok.", [MIL, RULMAN, PUL], 2),
    ("tutulan", "eksik_pul", "T05", "Segmani tak.", TAM, 2),
    ("tutulan", "ortulu_yuva", "T01", "Kapagi tak. Pul ve segman takili.", TAM + [KAPAK], 2),
    ("ara", None, None, "Mumkunse isigi degistir (lamba ac/kapa veya perde). Kamera yerinde kalsin. Hazir olunca bosluk.", None, 0),
    ("tutulan", "eksik_segman_isik", "T01", "Kapagi cikar, segmani cikar. Pul takili.", [MIL, RULMAN, PUL], 2),
    ("tutulan", "eksik_segman_isik", "T03", "Segmani geri tak.", TAM, 2),
]


def _ac(indeks, genislik, yukseklik):
    kamera = cv.VideoCapture(indeks, cv.CAP_V4L2) if platform.system() == "Linux" else cv.VideoCapture(indeks)
    if not kamera.isOpened():
        kamera = cv.VideoCapture(indeks)
    if not kamera.isOpened():
        raise SystemExit("Kamera acilamadi: {0}. --kamera ile baska indeks dene.".format(indeks))
    kamera.set(cv.CAP_PROP_FRAME_WIDTH, genislik)
    kamera.set(cv.CAP_PROP_FRAME_HEIGHT, yukseklik)
    return kamera


def _taze(kamera, atla=5):
    kare = None
    for _ in range(atla):
        tamam, okunan = kamera.read()
        if tamam:
            kare = okunan
    return kare


def _yaz(kare, satirlar):
    goster = kare.copy()
    y = 24
    for metin in satirlar:
        cv.putText(goster, metin, (10, y), cv.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv.LINE_AA)
        cv.putText(goster, metin, (10, y), cv.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv.LINE_AA)
        y += 24
    return goster


def _bekle(kamera, baslik, yonerge, konsol):
    """Boşluk: çek. r: önceki adım. q: çık."""
    print("\n>>", baslik)
    print("   ", yonerge)
    if konsol:
        cevap = input("    Enter: cek | r: onceki adimi yeniden cek | q: cik > ").strip().lower()
        return {"": "cek"}.get(cevap, {"r": "geri", "q": "cik"}.get(cevap, "cek"))
    while True:
        tamam, kare = kamera.read()
        if not tamam:
            time.sleep(0.05)
            continue
        cv.imshow("DUP4 segman kaydi", _yaz(kare, [baslik, yonerge, "BOSLUK cek | r onceki adim | q cik"]))
        tus = cv.waitKey(30) & 0xFF
        if tus == ord(" "):
            return "cek"
        if tus == ord("r"):
            return "geri"
        if tus in (ord("q"), 27):
            return "cik"


def _sha256(yol):
    ozet = hashlib.sha256()
    with open(yol, "rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def main():
    ayristirici = argparse.ArgumentParser(description="O1 sabit kamera segman ve pul kaydi")
    ayristirici.add_argument("--kamera", type=int, default=0)
    ayristirici.add_argument("--genislik", type=int, default=640)
    ayristirici.add_argument("--yukseklik", type=int, default=480)
    ayristirici.add_argument("--cikti", default=str(Path.home()))
    ayristirici.add_argument("--konsol", action="store_true", help="Pencere yerine terminalde Enter ile cek")
    arg = ayristirici.parse_args()

    damga = datetime.now().strftime("%Y%m%d-%H%M")
    kok = Path(arg.cikti).expanduser() / "dup4-segman-{0}".format(damga)
    (kok / "kareler").mkdir(parents=True, exist_ok=True)
    kamera = _ac(arg.kamera, arg.genislik, arg.yukseklik)
    ilk = _taze(kamera, 10)
    if ilk is None:
        raise SystemExit("Kameradan kare okunamadi.")
    bilgi = {
        "kamera": arg.kamera,
        "cozunurluk": [int(ilk.shape[1]), int(ilk.shape[0])],
        "fps_beyan": float(kamera.get(cv.CAP_PROP_FPS) or 0),
        "opencv": cv.__version__,
        "makine": platform.machine(),
        "sistem": platform.platform(),
        "o1": Path("/opt/t3-edgeai-env").is_file(),
        "baslangic": datetime.now().isoformat(timespec="seconds"),
    }
    print("Kamera:", json.dumps(bilgi, ensure_ascii=False))
    print("Kayit klasoru:", kok)

    kayitlar = []
    i = 0
    while i < len(ADIMLAR):
        grup, aile, ad, yonerge, beklenen, adet = ADIMLAR[i]
        baslik = "Adim {0}/{1}: {2}".format(i + 1, len(ADIMLAR), "ara" if grup == "ara" else "{0} {1} {2}".format(grup, aile, ad))
        secim = _bekle(kamera, baslik, yonerge, arg.konsol)
        if secim == "cik":
            print("Operator cikti. Alinan kareler kaydedildi.")
            break
        if secim == "geri":
            i = max(0, i - 1)
            onceki = ADIMLAR[i]
            kayitlar = [k for k in kayitlar if not (k["grup"] == onceki[0] and k["aile"] == onceki[1] and k["adim"] == onceki[2])]
            continue
        if grup == "ara":
            i += 1
            continue
        kayitlar = [k for k in kayitlar if not (k["grup"] == grup and k["aile"] == aile and k["adim"] == ad)]
        for n in range(adet):
            time.sleep(0.6 if n else 0.3)
            kare = _taze(kamera)
            if kare is None:
                print("   Kare okunamadi, atlandi.")
                continue
            dosya = "kareler/{0}_{1}_{2}_{3}.jpg".format(grup, aile, ad, n)
            cv.imwrite(str(kok / dosya), kare, [cv.IMWRITE_JPEG_QUALITY, 95])
            kayitlar.append({
                "grup": grup,
                "aile": aile,
                "durum": aile if grup == "kalibrasyon" else None,
                "adim": ad,
                "sira": n,
                "dosya": dosya,
                "zaman": datetime.now().isoformat(timespec="milliseconds"),
                "beklenen_sinif": beklenen,
            })
            print("   kaydedildi:", dosya)
        i += 1

    kamera.release()
    if not arg.konsol:
        cv.destroyAllWindows()
    manifest = {
        "fiziksel": True,
        "sentetik": False,
        "resmi_bagimsiz_test": False,
        "beklenen_sinif_kaynagi": "operator_beyani",
        "sinif_sirasi": ["shaft", "bearing", "washer", "circlip", "cover"],
        "kamera": bilgi,
        "bitis": datetime.now().isoformat(timespec="seconds"),
        "kare": kayitlar,
    }
    (kok / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    arsiv = kok.with_suffix(".tar.gz")
    with tarfile.open(arsiv, "w:gz") as tar:
        tar.add(kok, arcname=kok.name)
    ozet = _sha256(arsiv)
    Path(str(arsiv) + ".sha256").write_text("{0}  {1}\n".format(ozet, arsiv.name), encoding="utf-8")
    print("\nKare sayisi:", len(kayitlar))
    print("Arsiv:", arsiv)
    print("SHA256:", ozet)


if __name__ == "__main__":
    main()
