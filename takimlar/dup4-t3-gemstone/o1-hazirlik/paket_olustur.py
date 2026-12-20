"""O1 test paketini kurar. V19 modelini ve karar motorunu değiştirmez."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from collections import Counter
from pathlib import Path

TAKIM = Path(__file__).resolve().parents[1]
SABLON = Path(__file__).resolve().parent / "sablon"
HEDEF = TAKIM / "o1-aktarim"
ZIP_YOL = TAKIM / "o1-aktarim.zip"
PC_HEDEF = TAKIM / "o1-pc"
SINIFLAR = ("shaft", "bearing", "washer", "circlip", "cover")
MODEL_SHA256 = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"

TEST_ADAY = (
    "p00_s16_0.jpg",
    "p00_s16_5.jpg",
    "p00_s17_2.jpg",
    "p00_s18_4.jpg",
    "p00_s19_8.jpg",
    "p09_h00.png",
    "p09_h03.png",
    "p09_h07.png",
    "p09_h12.png",
    "p09_h15.png",
    "p10_s16_1.jpg",
    "p10_s17_6.jpg",
    "p10_s18_3.jpg",
    "p10_s19_9.jpg",
    "p11_s16_0.jpg",
    "p11_s17_4.jpg",
    "p11_s18_7.jpg",
    "p11_s19_2.jpg",
    "p12_s16_8.jpg",
    "p12_s17_1.jpg",
    "p12_s18_5.jpg",
    "p12_s19_0.jpg",
    "p13_s16_3.jpg",
    "p13_s17_9.jpg",
    "p13_s18_2.jpg",
    "p13_s19_6.jpg",
    "p14_s16_4.jpg",
    "p14_s17_0.jpg",
    "p14_s18_8.jpg",
    "p14_s19_1.jpg",
    "p15_s16_7.jpg",
    "p15_s17_3.jpg",
    "p15_s18_6.jpg",
    "p15_s19_5.jpg",
    "s59_v4_kare_0013.jpg",
    "s59_v8_kare_0055.jpg",
    "v1_kare_0003.jpg",
    "v1_kare_0004.jpg",
    "yesil.png",
    "p00_s16_9.jpg",
)


def _lf_yaz(yol, metin):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if not metin.endswith("\n"):
        metin += "\n"
    yol.write_bytes(metin.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8"))


def _lf_kopyala(kaynak, hedef):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    veri = Path(kaynak).read_bytes()
    if Path(kaynak).suffix.lower() in {".py", ".sh", ".txt", ".json", ".md", ".ps1"}:
        metin = veri.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        if not metin.endswith("\n"):
            metin += "\n"
        hedef.write_bytes(metin.encode("utf-8"))
    else:
        shutil.copy2(kaynak, hedef)


def _siniflar(etiket):
    adlar = set()
    kutular = Counter()
    for satir in Path(etiket).read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        indeks = int(satir.split()[0])
        adlar.add(SINIFLAR[indeks])
        kutular[SINIFLAR[indeks]] += 1
    return adlar, kutular


def _kalibrasyon_sec(adet=24):
    kok = TAKIM / "training" / "v19" / "veri" / "images" / "train"
    etiket_kok = TAKIM / "training" / "v19" / "veri" / "labels" / "train"
    adaylar = []
    for yol in sorted(kok.iterdir()):
        if not yol.is_file() or yol.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        if "blur" in yol.name.lower():
            continue
        etiket = etiket_kok / (yol.stem + ".txt")
        if not etiket.is_file():
            continue
        adlar, _ = _siniflar(etiket)
        adaylar.append((yol, adlar))
    if len(adaylar) < adet:
        raise SystemExit("kalibrasyon adayı yetersiz")
    secilen = []
    kalan = {ad: 1 for ad in SINIFLAR}
    for yol, adlar in adaylar:
        if any(kalan.get(ad, 0) > 0 and ad in adlar for ad in SINIFLAR):
            secilen.append(yol)
            for ad in adlar:
                if ad in kalan:
                    kalan[ad] = 0
        if len(secilen) >= 5 and all(deger == 0 for deger in kalan.values()):
            break
    adim = max(1, len(adaylar) // adet)
    for i in range(0, len(adaylar), adim):
        yol = adaylar[i][0]
        if yol not in secilen:
            secilen.append(yol)
        if len(secilen) >= adet:
            break
    return secilen[:adet]


def paketle():
    if HEDEF.exists():
        shutil.rmtree(HEDEF)
    HEDEF.mkdir(parents=True)

    model = TAKIM / "model" / "v19_best.onnx"
    if hashlib.sha256(model.read_bytes()).hexdigest() != MODEL_SHA256:
        raise SystemExit("V19 ONNX özeti beklenen değerle uyuşmuyor")
    _lf_kopyala(model, HEDEF / "model" / "v19_best.onnx")
    _lf_kopyala(TAKIM / "model" / "README.md", HEDEF / "model" / "README.md")
    _lf_kopyala(TAKIM / "src" / "vision" / "runtime.py", HEDEF / "src" / "vision" / "runtime.py")
    _lf_kopyala(SABLON / "src" / "vision" / "__init__.py", HEDEF / "src" / "vision" / "__init__.py")
    _lf_kopyala(TAKIM / "edge" / "o1_probe.py", HEDEF / "edge" / "o1_probe.py")

    for yol in SABLON.rglob("*"):
        if yol.is_file():
            _lf_kopyala(yol, HEDEF / yol.relative_to(SABLON))

    goruntu_kok = TAKIM / "kutu-test-seti" / "goruntuler"
    etiket_kok = TAKIM / "kutu-test-seti" / "etiketler"
    (HEDEF / "test-seti" / "goruntuler").mkdir(parents=True)
    (HEDEF / "test-seti" / "etiketler").mkdir(parents=True)
    secim = []
    kutu = Counter()
    gorulen = set()
    for ad in TEST_ADAY:
        kaynak = goruntu_kok / ad
        etiket = etiket_kok / (Path(ad).stem + ".txt")
        if not kaynak.is_file() or not etiket.is_file():
            raise SystemExit("temsilî örnek eksik: {0}".format(ad))
        shutil.copy2(kaynak, HEDEF / "test-seti" / "goruntuler" / ad)
        shutil.copy2(etiket, HEDEF / "test-seti" / "etiketler" / etiket.name)
        adlar, kutular = _siniflar(etiket)
        gorulen.update(adlar)
        kutu.update(kutular)
        secim.append({"goruntu": ad, "etiket": etiket.name, "siniflar": sorted(adlar)})
    if set(SINIFLAR) - gorulen:
        raise SystemExit("temsilî sette sınıf eksik: {0}".format(sorted(set(SINIFLAR) - gorulen)))
    _lf_yaz(HEDEF / "test-seti" / "siniflar.txt", "\n".join(SINIFLAR) + "\n")
    _lf_yaz(
        HEDEF / "test-seti" / "README.md",
        "O1 temsilî tespit seti. Eğitim görüntüsü yoktur. Kutu F1 içindir.\n",
    )
    _lf_yaz(
        HEDEF / "test-seti" / "secim.json",
        json.dumps(
            {
                "kaynak": "test-seti",
                "adet": len(secim),
                "sinif_kutulari": dict(kutu),
                "ornekler": secim,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )

    kalibrasyon = _kalibrasyon_sec(24)
    (HEDEF / "kalibrasyon").mkdir()
    for yol in kalibrasyon:
        shutil.copy2(yol, HEDEF / "kalibrasyon" / yol.name)
    _lf_yaz(
        HEDEF / "kalibrasyon" / "README.md",
        "TIDL derlemesi için eğitim bölümünden 24 görüntü. Test ölçümüne girmez.\n",
    )

    (HEDEF / "sonuclar").mkdir()
    _lf_yaz(
        HEDEF / "sonuclar" / "README.txt",
        "Kart testinden sonra JSON ve CSV buraya yazılır. Bu klasör hazırlıkta boştur.\n",
    )

    manifest = []
    for yol in sorted(HEDEF.rglob("*")):
        if yol.is_file() and yol.name != "MANIFEST.sha256":
            manifest.append(
                "{0}  {1}".format(
                    hashlib.sha256(yol.read_bytes()).hexdigest(),
                    yol.relative_to(HEDEF).as_posix(),
                )
            )
    _lf_yaz(HEDEF / "MANIFEST.sha256", "\n".join(manifest) + "\n")

    if ZIP_YOL.exists():
        ZIP_YOL.unlink()
    with zipfile.ZipFile(ZIP_YOL, "w", compression=zipfile.ZIP_DEFLATED) as arsiv:
        for yol in sorted(HEDEF.rglob("*")):
            if yol.is_file():
                arsiv.write(yol, arcname=str(Path("o1-aktarim") / yol.relative_to(HEDEF)))

    if PC_HEDEF.exists():
        shutil.rmtree(PC_HEDEF)
    PC_HEDEF.mkdir()
    _lf_kopyala(SABLON / "pc" / "aktar.ps1", PC_HEDEF / "aktar.ps1")
    _lf_kopyala(SABLON / "pc" / "sonuc_al.ps1", PC_HEDEF / "sonuc_al.ps1")
    return {
        "paket": str(HEDEF),
        "zip": str(ZIP_YOL),
        "zip_bayt": ZIP_YOL.stat().st_size,
        "test": len(secim),
        "kalibrasyon": len(kalibrasyon),
        "sinif_kutulari": dict(kutu),
    }


if __name__ == "__main__":
    print(json.dumps(paketle(), ensure_ascii=False, indent=2))
