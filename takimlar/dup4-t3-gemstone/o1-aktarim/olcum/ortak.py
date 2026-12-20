"""O1 ölçüm yardımcıları. Kart yokken kart sonucu yazmaz."""

from __future__ import annotations

import csv
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

SINIFLAR = ("shaft", "bearing", "washer", "circlip", "cover")
GORUNTU_UZANTILARI = {".jpg", ".jpeg", ".png"}
MODEL_SHA256 = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"
BEKLENEN_GIRIS = [1, 3, 320, 320]
BEKLENEN_CIKIS = [1, 9, 2100]


def paket_koku():
    return Path(__file__).resolve().parents[1]


def kart_izi():
    makine = platform.machine().lower()
    linux = platform.system() == "Linux"
    aarch64 = makine in {"aarch64", "arm64"}
    env = Path("/opt/t3-edgeai-env").is_file()
    o1 = linux and aarch64 and env
    return {
        "sistem": platform.system(),
        "makine": platform.machine(),
        "python": sys.version.split()[0],
        "linux": linux,
        "aarch64": aarch64,
        "edgeai_env": env,
        "o1_uzerinde": o1,
        "uid": os.geteuid() if hasattr(os, "geteuid") else None,
    }


def bellek_bayt():
    if sys.platform == "win32":
        return _windows_tepe()
    durum = Path("/proc/self/status")
    if durum.is_file():
        for satir in durum.read_text(encoding="utf-8", errors="replace").splitlines():
            if satir.startswith("VmHWM:"):
                parca = satir.split()
                if len(parca) >= 2 and parca[1].isdigit():
                    return int(parca[1]) * 1024
    try:
        import resource
    except ImportError:
        return None
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return int(rss)
    return int(rss) * 1024


def kutu_iou(a, b):
    sol = max(a[0], b[0])
    ust = max(a[1], b[1])
    sag = min(a[2], b[2])
    alt = min(a[3], b[3])
    kesisim = max(0.0, sag - sol) * max(0.0, alt - ust)
    birlesim = (
        max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
        + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
        - kesisim
    )
    return kesisim / birlesim if birlesim else 0.0


def etiket_oku(yol, genislik, yukseklik):
    kutular = []
    for satir in Path(yol).read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        sinif, x, y, w, h = satir.split()
        cx = float(x) * genislik
        cy = float(y) * yukseklik
        bw = float(w) * genislik
        bh = float(h) * yukseklik
        kutular.append((SINIFLAR[int(sinif)], [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2]))
    return kutular


def esle(etiketler, tahminler, iou_esik=0.5):
    kalan = list(etiketler)
    dogru = 0
    for tahmin in sorted(tahminler, key=lambda kayit: -kayit["confidence"]):
        en_iyi = 0.0
        secilen = None
        for i, (sinif, kutu) in enumerate(kalan):
            if sinif != tahmin["name"]:
                continue
            skor = kutu_iou(tahmin["bbox"], kutu)
            if skor > en_iyi:
                en_iyi = skor
                secilen = i
        if secilen is not None and en_iyi >= iou_esik:
            dogru += 1
            kalan.pop(secilen)
    fazla = len(tahminler) - dogru
    kacan = len(kalan)
    return dogru, fazla, kacan


def p95(degerler):
    if not degerler:
        return None
    sirali = sorted(degerler)
    indeks = min(len(sirali) - 1, max(0, int(len(sirali) * 0.95 + 0.999999) - 1))
    return sirali[indeks]


def goruntuleri_listele(test_seti):
    kok = Path(test_seti)
    goruntu_kok = kok / "goruntuler"
    etiket_kok = kok / "etiketler"
    if not goruntu_kok.is_dir() or not etiket_kok.is_dir():
        raise SystemExit("test-seti/goruntuler ve test-seti/etiketler gerekli")
    sinif_yolu = kok / "siniflar.txt"
    if sinif_yolu.is_file():
        siniflar = [
            satir.strip()
            for satir in sinif_yolu.read_text(encoding="utf-8-sig").splitlines()
            if satir.strip()
        ]
        if tuple(siniflar) != SINIFLAR:
            raise SystemExit("siniflar.txt V19 sırasıyla uyuşmuyor: {0}".format(siniflar))
    ornekler = sorted(
        yol
        for yol in goruntu_kok.iterdir()
        if yol.is_file() and yol.suffix.lower() in GORUNTU_UZANTILARI
    )
    if not ornekler:
        raise SystemExit("test görüntüsü bulunamadı")
    for yol in ornekler:
        etiket = etiket_kok / (yol.stem + ".txt")
        if not etiket.is_file():
            raise SystemExit("etiket yok: {0}".format(etiket.name))
    return ornekler, etiket_kok


def olc(oturum, tespit, test_seti, esik=0.5, isinma=3):
    import cv2 as cv

    ornekler, etiket_kok = goruntuleri_listele(test_seti)
    ilk = cv.imread(str(ornekler[0]))
    if ilk is None:
        raise SystemExit("görüntü okunamadı: {0}".format(ornekler[0].name))
    for _ in range(max(0, isinma)):
        tespit(oturum, ilk, esik)

    dogru = fazla = kacan = 0
    gecikmeler = []
    satirlar = []
    baslangic = time.perf_counter()
    for yol in ornekler:
        goruntu = cv.imread(str(yol))
        if goruntu is None:
            raise SystemExit("görüntü okunamadı: {0}".format(yol.name))
        t0 = time.perf_counter()
        tahminler = tespit(oturum, goruntu, esik)
        gecikme = (time.perf_counter() - t0) * 1000.0
        gecikmeler.append(gecikme)
        yukseklik, genislik = goruntu.shape[:2]
        d, f, k = esle(etiket_oku(etiket_kok / (yol.stem + ".txt"), genislik, yukseklik), tahminler)
        dogru += d
        fazla += f
        kacan += k
        satirlar.append(
            {
                "goruntu": yol.name,
                "gecikme_ms": round(gecikme, 4),
                "tahmin": len(tahminler),
                "dogru": d,
                "fazla": f,
                "kacan": k,
            }
        )
    sure = time.perf_counter() - baslangic
    payda = 2 * dogru + fazla + kacan
    f1 = (2 * dogru / payda) if payda else 0.0
    ortalama = statistics.fmean(gecikmeler)
    iz = kart_izi()
    return {
        "ornek_sayisi": len(ornekler),
        "isinma": isinma,
        "fps": (len(ornekler) / sure) if sure else 0.0,
        "gecikme_ort_ms": ortalama,
        "gecikme_p95_ms": p95(gecikmeler),
        "sure_s": sure,
        "ram_bayt": bellek_bayt(),
        "kutu_f1": f1,
        "precision": dogru / (dogru + fazla) if (dogru + fazla) else 0.0,
        "recall": dogru / (dogru + kacan) if (dogru + kacan) else 0.0,
        "dogru": dogru,
        "fazla": fazla,
        "kacan": kacan,
        "iou": 0.5,
        "guven_esigi": esik,
        "o1_olcumu": bool(iz["o1_uzerinde"]),
        "olcum_yeri": "o1" if iz["o1_uzerinde"] else "yerel",
        "kart": iz,
        "kareler": satirlar,
    }


def kaydet(sonuc, cikti_kok, ad):
    cikti = Path(cikti_kok)
    cikti.mkdir(parents=True, exist_ok=True)
    govde = dict(sonuc)
    kareler = govde.pop("kareler", [])
    json_yol = cikti / (ad + ".json")
    csv_yol = cikti / (ad + ".csv")
    kare_csv = cikti / (ad + "_kareler.csv")
    json_yol.write_text(json.dumps(govde, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    alanlar = [
        "yol",
        "ornek_sayisi",
        "fps",
        "gecikme_ort_ms",
        "gecikme_p95_ms",
        "ram_bayt",
        "kutu_f1",
        "precision",
        "recall",
        "dogru",
        "fazla",
        "kacan",
        "o1_olcumu",
        "olcum_yeri",
        "tidl_aktif",
    ]
    satir = {alan: govde.get(alan) for alan in alanlar}
    satir["yol"] = govde.get("yol", ad)
    with csv_yol.open("w", encoding="utf-8", newline="") as tutamac:
        yazici = csv.DictWriter(tutamac, fieldnames=alanlar)
        yazici.writeheader()
        yazici.writerow(satir)
    if kareler:
        with kare_csv.open("w", encoding="utf-8", newline="") as tutamac:
            yazici = csv.DictWriter(tutamac, fieldnames=list(kareler[0].keys()))
            yazici.writeheader()
            yazici.writerows(kareler)
    return {"json": str(json_yol), "csv": str(csv_yol), "kare_csv": str(kare_csv) if kareler else None}


def _windows_tepe():
    import ctypes
    from ctypes import wintypes

    class Sayac(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    sayac = Sayac()
    sayac.cb = ctypes.sizeof(Sayac)
    cekirdek = ctypes.WinDLL("kernel32")
    fonksiyon = cekirdek.K32GetProcessMemoryInfo
    fonksiyon.argtypes = [wintypes.HANDLE, ctypes.POINTER(Sayac), wintypes.DWORD]
    fonksiyon.restype = wintypes.BOOL
    if not fonksiyon(cekirdek.GetCurrentProcess(), ctypes.byref(sayac), sayac.cb):
        return None
    return int(sayac.PeakWorkingSetSize)
