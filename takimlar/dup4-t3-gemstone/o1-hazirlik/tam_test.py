"""301 goruntuluk V19 tespit olcumu. Esik 0.5, IoU 0.5. Modeli degistirmez."""

from __future__ import annotations

import csv
import json
import statistics
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent
# Kartta ~/o1-aktarim altina kopyalanir; PC'de takim kokunden de calisabilir.
if (KOK / "src" / "vision" / "runtime.py").is_file():
    TAKIM = KOK
elif (KOK.parent / "src" / "vision" / "runtime.py").is_file():
    TAKIM = KOK.parent
else:
    TAKIM = Path.home() / "o1-aktarim"

sys.path.insert(0, str(TAKIM / "src"))
sys.path.insert(0, str(TAKIM / "olcum"))

import cv2 as cv
from vision.runtime import detect, session

SINIFLAR = ("shaft", "bearing", "washer", "circlip", "cover")
ESIK = 0.5
IOU = 0.5
ISINMA = 3


def kutu_iou(a, b):
    sol = max(a[0], b[0]); ust = max(a[1], b[1]); sag = min(a[2], b[2]); alt = min(a[3], b[3])
    kesisim = max(0.0, sag - sol) * max(0.0, alt - ust)
    birlesim = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - kesisim
    return kesisim / birlesim if birlesim else 0.0


def etiket_oku(yol, genislik, yukseklik):
    kutular = []
    for satir in Path(yol).read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        sinif, x, y, w, h = satir.split()
        cx, cy, bw, bh = float(x) * genislik, float(y) * yukseklik, float(w) * genislik, float(h) * yukseklik
        kutular.append((SINIFLAR[int(sinif)], [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2]))
    return kutular


def esle_sinifli(etiketler, tahminler):
    kalan = list(etiketler)
    dogru = []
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
        if secilen is not None and en_iyi >= IOU:
            dogru.append(tahmin["name"])
            kalan.pop(secilen)
        else:
            dogru.append(None)
    return dogru, kalan


def p95(degerler):
    sirali = sorted(degerler)
    indeks = min(len(sirali) - 1, max(0, int(len(sirali) * 0.95 + 0.999999) - 1))
    return sirali[indeks]


def bellek():
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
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

            sayac = PROCESS_MEMORY_COUNTERS()
            sayac.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
            ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
            ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [
                wintypes.HANDLE,
                ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
                wintypes.DWORD,
            ]
            ctypes.windll.psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
            ok = ctypes.windll.psapi.GetProcessMemoryInfo(
                ctypes.windll.kernel32.GetCurrentProcess(),
                ctypes.byref(sayac),
                sayac.cb,
            )
            if not ok:
                return None
            return int(sayac.PeakWorkingSetSize)
        except Exception:
            return None
    durum = Path("/proc/self/status")
    if durum.is_file():
        for satir in durum.read_text(encoding="utf-8", errors="replace").splitlines():
            if satir.startswith("VmHWM:"):
                parca = satir.split()
                if len(parca) >= 2 and parca[1].isdigit():
                    return int(parca[1]) * 1024
    return None


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--test-seti", type=Path, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--cikti", type=Path, required=True)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--etiket", default="tam")
    args = p.parse_args()

    goruntu_kok = args.test_seti / "goruntuler"
    etiket_kok = args.test_seti / "etiketler"
    ornekler = sorted(y for y in goruntu_kok.iterdir() if y.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if args.limit:
        ornekler = ornekler[: args.limit]
    net = session(str(args.model), "cpu")
    ilk_id = id(net)
    ilk = cv.imread(str(ornekler[0]))
    isinma = []
    for _ in range(ISINMA):
        t0 = time.perf_counter()
        detect(net, ilk, ESIK)
        isinma.append((time.perf_counter() - t0) * 1000.0)

    sinif_tp = {s: 0 for s in SINIFLAR}
    sinif_fp = {s: 0 for s in SINIFLAR}
    sinif_fn = {s: 0 for s in SINIFLAR}
    gecikmeler = []
    hatali = []
    tahmin_kayit = {}
    t_bas = time.perf_counter()
    for yol in ornekler:
        img = cv.imread(str(yol))
        if img is None:
            hatali.append({"goruntu": yol.name, "neden": "okunamadi"})
            continue
        t0 = time.perf_counter()
        tahminler = detect(net, img, ESIK)
        gecikmeler.append((time.perf_counter() - t0) * 1000.0)
        h, w = img.shape[:2]
        etiketler = etiket_oku(etiket_kok / (yol.stem + ".txt"), w, h)
        eslesen, kalan = esle_sinifli(etiketler, tahminler)
        fp_ad = []
        for tahmin, ad in zip(sorted(tahminler, key=lambda k: -k["confidence"]), eslesen):
            if ad is None:
                sinif_fp[tahmin["name"]] += 1
                fp_ad.append(tahmin["name"])
            else:
                sinif_tp[ad] += 1
        fn_ad = []
        for sinif, _kutu in kalan:
            sinif_fn[sinif] += 1
            fn_ad.append(sinif)
        if fp_ad or fn_ad:
            hatali.append({"goruntu": yol.name, "fp": fp_ad, "fn": fn_ad, "tahmin": tahminler})
        tahmin_kayit[yol.name] = tahminler
    sure = time.perf_counter() - t_bas
    tp = sum(sinif_tp.values()); fp = sum(sinif_fp.values()); fn = sum(sinif_fn.values())
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else 0.0
    sinif_rapor = {}
    for s in SINIFLAR:
        p_s = sinif_tp[s] / (sinif_tp[s] + sinif_fp[s]) if (sinif_tp[s] + sinif_fp[s]) else 0.0
        r_s = sinif_tp[s] / (sinif_tp[s] + sinif_fn[s]) if (sinif_tp[s] + sinif_fn[s]) else 0.0
        f_s = (2 * p_s * r_s / (p_s + r_s)) if (p_s + r_s) else 0.0
        sinif_rapor[s] = {"tp": sinif_tp[s], "fp": sinif_fp[s], "fn": sinif_fn[s], "precision": p_s, "recall": r_s, "f1": f_s}
    ortalama = statistics.fmean(gecikmeler)
    rapor = {
        "etiket": args.etiket,
        "model": str(args.model),
        "esik": ESIK,
        "iou": IOU,
        "ornek_sayisi": len(ornekler),
        "isinma": ISINMA,
        "isinma_ms": isinma,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "sinif": sinif_rapor,
        "fps_tespit": 1000.0 / ortalama if ortalama else 0.0,
        "fps_uctan_uca": len(gecikmeler) / sure if sure else 0.0,
        "gecikme_ort_ms": ortalama,
        "gecikme_p95_ms": p95(gecikmeler),
        "sure_s": sure,
        "ram_bayt": bellek(),
        "hatali_goruntu_sayisi": len(hatali),
        "model_yeniden_yuklenmedi": id(net) == ilk_id,
        "saglayicilar": list(net.get_providers()),
        "o1_olcumu": False,
        "tidl_aktif": False,
        "yol": "cpu",
    }
    args.cikti.mkdir(parents=True, exist_ok=True)
    (args.cikti / (args.etiket + ".json")).write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.cikti / (args.etiket + "_hatali.json")).write_text(json.dumps(hatali, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.cikti / (args.etiket + "_tahminler.json")).write_text(json.dumps(tahmin_kayit, ensure_ascii=False) + "\n", encoding="utf-8")
    with (args.cikti / (args.etiket + ".csv")).open("w", encoding="utf-8", newline="") as tutamac:
        alanlar = ["ornek_sayisi", "tp", "fp", "fn", "precision", "recall", "f1", "fps_tespit", "fps_uctan_uca", "gecikme_ort_ms", "gecikme_p95_ms", "ram_bayt"]
        yazici = csv.DictWriter(tutamac, fieldnames=alanlar)
        yazici.writeheader()
        yazici.writerow({a: rapor[a] for a in alanlar})
    with (args.cikti / (args.etiket + "_sinif.csv")).open("w", encoding="utf-8", newline="") as tutamac:
        yazici = csv.DictWriter(tutamac, fieldnames=["sinif", "tp", "fp", "fn", "precision", "recall", "f1"])
        yazici.writeheader()
        for s in SINIFLAR:
            satir = {"sinif": s}
            satir.update(sinif_rapor[s])
            yazici.writerow(satir)
    print(json.dumps(rapor, ensure_ascii=False))


if __name__ == "__main__":
    main()
