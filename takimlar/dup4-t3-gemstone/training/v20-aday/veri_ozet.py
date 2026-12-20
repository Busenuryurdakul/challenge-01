"""600 sentetik karenin oturum, aile ve çeşit özeti. Ürün dosyasına yazmaz."""

import json
from collections import Counter, defaultdict
from pathlib import Path

import cv2

VERI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
CIKTI = Path(__file__).resolve().parent / "cikti" / "veri_ozet.json"


def kutu_say(kayit):
    sayac = Counter()
    for satir in (VERI / kayit["etiket"]).read_text(encoding="utf-8").splitlines():
        if satir.strip():
            sayac[ADLAR[int(satir.split()[0])]] += 1
    return sayac


def main():
    kayitlar = json.loads((VERI / "manifest.json").read_text(encoding="utf-8"))["kare"]
    bolum_aile = defaultdict(Counter)
    bolum_zaman = defaultdict(Counter)
    bolum_kamera = defaultdict(Counter)
    bolum_odak = defaultdict(Counter)
    kutu = {bolum: Counter() for bolum in ("train", "val", "test")}
    kare_sinif = {bolum: Counter() for bolum in ("train", "val", "test")}
    ortulu = Counter()
    boyut = Counter()
    oturum_bolum = defaultdict(set)
    for kayit in kayitlar:
        bolum = kayit["bolum"]
        bolum_aile[bolum][kayit["aile"]] += 1
        bolum_zaman[bolum][kayit["zaman"]] += 1
        bolum_kamera[bolum][str(kayit["kamera"])] += 1
        bolum_odak[bolum][str(kayit["odak_mm"])] += 1
        oturum_bolum[kayit["oturum"]].add(bolum)
        say = kutu_say(kayit)
        kutu[bolum].update(say)
        for ad, n in say.items():
            if n:
                kare_sinif[bolum][ad] += 1
        beklenen = set(kayit.get("beklenen_sinif") or [])
        gorunen = set(kayit.get("gorunen_sinif") or [])
        if beklenen - gorunen:
            ortulu[bolum] += 1
        img = cv2.imread(str(VERI / kayit["dosya"]))
        if img is None:
            raise SystemExit("okunamadi " + kayit["dosya"])
        boyut["{0}x{1}".format(img.shape[1], img.shape[0])] += 1
    ozet = {
        "kare": len(kayitlar),
        "oturum": len(oturum_bolum),
        "oturum_bolunmus": sum(1 for bolumler in oturum_bolum.values() if len(bolumler) != 1),
        "boyut": dict(boyut),
        "aile": {bolum: dict(say) for bolum, say in bolum_aile.items()},
        "zaman": {bolum: dict(say) for bolum, say in bolum_zaman.items()},
        "kamera": {bolum: dict(say) for bolum, say in bolum_kamera.items()},
        "odak_mm": {bolum: dict(say) for bolum, say in bolum_odak.items()},
        "kutu": {bolum: dict(say) for bolum, say in kutu.items()},
        "kare_sinif": {bolum: dict(say) for bolum, say in kare_sinif.items()},
        "beklenen_ama_gorunmeyen_kare": dict(ortulu),
        "sentetik": True,
        "fiziksel_test": False,
    }
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(ozet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(ozet, ensure_ascii=False))


if __name__ == "__main__":
    main()
