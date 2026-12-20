"""V19 CPU ile V19 TIDL karsilastirmasi. Ayni goruntu, ayni on/son isleme.

CPU: urun modeli v19_best.onnx. TIDL: sekil bilgisi eklenmis kopya + artifacts.
Sonuc O1 uzerinde root ile alinir. Kamera kullanilmaz; kayitli goruntu.
"""

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

KOK = Path.home() / "o1-aktarim"
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

import cv2 as cv  # noqa: E402
from ortak import bellek_bayt, esle, etiket_oku, goruntuleri_listele, kart_izi, kutu_iou, p95  # noqa: E402
from vision.runtime import detect, prep, session  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--cpu-model", type=Path, required=True)
p.add_argument("--tidl-model", type=Path, required=True)
p.add_argument("--artifacts", type=Path, required=True)
p.add_argument("--test-seti", type=Path, required=True)
p.add_argument("--cikti", type=Path, required=True)
p.add_argument("--esik", type=float, default=0.5)
a = p.parse_args()

ornekler, etiket_kok = goruntuleri_listele(a.test_seti)
cpu = session(str(a.cpu_model), "cpu")
tidl = session(str(a.tidl_model), "tidl", str(a.artifacts))
ad = tidl.get_inputs()[0].name


def calistir(s, ad_):
    ilk = cv.imread(str(ornekler[0]))
    for _ in range(3):
        detect(s, ilk, a.esik)
    top = {"dogru": 0, "fazla": 0, "kacan": 0}
    uctan, model_ms, tahminler = [], [], {}
    for yol in ornekler:
        g = cv.imread(str(yol))
        veri, _ = prep(g)
        t0 = time.perf_counter()
        s.run(None, {ad_: veri})
        model_ms.append((time.perf_counter() - t0) * 1000.0)
        t0 = time.perf_counter()
        t = detect(s, g, a.esik)
        uctan.append((time.perf_counter() - t0) * 1000.0)
        h, w = g.shape[:2]
        d, f, k = esle(etiket_oku(etiket_kok / (yol.stem + ".txt"), w, h), t)
        top["dogru"] += d
        top["fazla"] += f
        top["kacan"] += k
        tahminler[yol.name] = t
    payda = 2 * top["dogru"] + top["fazla"] + top["kacan"]
    return {
        **top,
        "kutu_f1": 2 * top["dogru"] / payda if payda else 0.0,
        "model_ort_ms": statistics.fmean(model_ms),
        "model_p95_ms": p95(model_ms),
        "uctan_uca_ort_ms": statistics.fmean(uctan),
        "uctan_uca_p95_ms": p95(uctan),
        "fps_uctan_uca": 1000.0 / statistics.fmean(uctan),
    }, tahminler


sonuc_cpu, t_cpu = calistir(cpu, cpu.get_inputs()[0].name)
sonuc_tidl, t_tidl = calistir(tidl, ad)

uyum = {"ayni_sayi_goruntu": 0, "eslesen_kutu": 0, "cpu_kutu": 0, "tidl_kutu": 0, "farkli_goruntuler": []}
for isim in t_cpu:
    c, t = t_cpu[isim], t_tidl[isim]
    uyum["cpu_kutu"] += len(c)
    uyum["tidl_kutu"] += len(t)
    if len(c) == len(t):
        uyum["ayni_sayi_goruntu"] += 1
    kalan = list(t)
    for kc in c:
        en, sec = 0.0, None
        for i, kt in enumerate(kalan):
            if kt["name"] == kc["name"]:
                s_ = kutu_iou(kc["bbox"], kt["bbox"])
                if s_ > en:
                    en, sec = s_, i
        if sec is not None and en >= 0.5:
            uyum["eslesen_kutu"] += 1
            kalan.pop(sec)
    if len(c) != len(t) or kalan:
        uyum["farkli_goruntuler"].append({"goruntu": isim, "cpu": len(c), "tidl": len(t)})

profil = None
try:
    profil = tidl.end_profiling()
except Exception as exc:  # noqa: BLE001
    profil = "hata: {0}".format(exc)

rapor = {
    "kaynak": "kayitli_gercek_goruntu",
    "canli_kamera_testi": False,
    "test_seti": str(a.test_seti),
    "ornek_sayisi": len(ornekler),
    "guven_esigi": a.esik,
    "iou": 0.5,
    "kart": kart_izi(),
    "cpu_model": str(a.cpu_model),
    "tidl_model": str(a.tidl_model),
    "tidl_saglayicilar": list(tidl.get_providers()),
    "cpu": sonuc_cpu,
    "tidl": sonuc_tidl,
    "hizlanma_model": sonuc_cpu["model_ort_ms"] / sonuc_tidl["model_ort_ms"],
    "hizlanma_uctan_uca": sonuc_cpu["uctan_uca_ort_ms"] / sonuc_tidl["uctan_uca_ort_ms"],
    "cpu_tidl_uyum": uyum,
    "ram_bayt_tepe": bellek_bayt(),
    "tidl_profil": profil,
}
a.cikti.mkdir(parents=True, exist_ok=True)
(a.cikti / "karsilastirma.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(a.cikti / "tahminler.json").write_text(json.dumps({"cpu": t_cpu, "tidl": t_tidl}, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
ozet = {k: rapor[k] for k in ("ornek_sayisi", "hizlanma_model", "hizlanma_uctan_uca")}
ozet["cpu"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in sonuc_cpu.items()}
ozet["tidl"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in sonuc_tidl.items()}
ozet["uyum"] = {k: v for k, v in uyum.items() if k != "farkli_goruntuler"}
ozet["farkli_goruntu_sayisi"] = len(uyum["farkli_goruntuler"])
print(json.dumps(ozet, ensure_ascii=False, indent=2))
