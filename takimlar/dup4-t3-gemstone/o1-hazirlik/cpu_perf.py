"""CPU performans olcumu. Modeli yeniden yazmaz. TIDL kullanmaz."""

from __future__ import annotations

import csv
import json
import os
import statistics
import sys
import time
from pathlib import Path

KOK = Path.home() / "o1-aktarim"
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "olcum"))

import cv2 as cv
import numpy as np
from vision.runtime import NAMES, detect, prep, session

CIKTI = KOK / "sonuclar" / "cpu_perf"
TEST = KOK / "kutu-test-seti"
MODEL = KOK / "model" / "v19_best.onnx"
ESIK = 0.5
ISINMA = 3


def goruntuler():
    kok = TEST / "goruntuler"
    return sorted(p for p in kok.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})


def p95(degerler):
    sirali = sorted(degerler)
    indeks = min(len(sirali) - 1, max(0, int(len(sirali) * 0.95 + 0.999999) - 1))
    return sirali[indeks]


def bellek():
    durum = Path("/proc/self/status")
    if durum.is_file():
        for satir in durum.read_text(encoding="utf-8", errors="replace").splitlines():
            if satir.startswith("VmHWM:"):
                parca = satir.split()
                if len(parca) >= 2 and parca[1].isdigit():
                    return int(parca[1]) * 1024
    return None


class OpenCvOturum:
    def __init__(self, model, threads):
        cv.setNumThreads(threads)
        self.net = cv.dnn.readNetFromONNX(str(model))
        self.net.setPreferableBackend(cv.dnn.DNN_BACKEND_OPENCV)
        self.net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)
        self.threads = threads
        self.yukleme = 1

    def run(self, data):
        self.net.setInput(data)
        return self.net.forward()


def nms_ve_son(raw, img, meta, threshold):
    x, y, sx, sy = meta
    h, w = img.shape[:2]
    if raw.shape != (1, 9, 2100):
        raw = np.reshape(raw, (1, 9, 2100))
    result = []
    nms_bas = time.perf_counter()
    adaylar = []
    for k, name in enumerate(NAMES):
        rows = raw[0].T
        rows = rows[(rows[:, 4:].argmax(1) == k) & (rows[:, k + 4] >= threshold)]
        if not len(rows):
            continue
        boxes = rows[:, :4].copy()
        boxes[:, :2] -= boxes[:, 2:] / 2
        idxs = np.asarray(cv.dnn.NMSBoxes(boxes.tolist(), rows[:, k + 4].tolist(), threshold, 0.45)).flatten()
        for i in idxs:
            adaylar.append((k, name, boxes[i], float(rows[i, k + 4])))
    nms_ms = (time.perf_counter() - nms_bas) * 1000.0
    son_bas = time.perf_counter()
    for k, name, box, conf in adaylar:
        a, b, c, d = box
        l, t, r, q = map(round, [(a - x) / sx, (b - y) / sy, (a + c - x) / sx, (b + d - y) / sy])
        l, t, r, q = max(0, l), max(0, t), min(w, r), min(h, q)
        if r <= l or q <= t:
            continue
        gray = cv.cvtColor(img[t:q, l:r], cv.COLOR_BGR2GRAY)
        edges = cv.Canny(gray, 45, 130)
        pts = cv.findNonZero(edges)
        angle = None
        if name == "shaft" and pts is not None and len(pts) > 12:
            _, v, e = cv.PCACompute2(pts.reshape(-1, 2).astype("float32"), mean=None)
            if e[0, 0] > 2 * e[1, 0]:
                angle = round(float(np.degrees(np.arctan2(v[0, 1], v[0, 0])) % 180), 2)
        result.append(dict(name=name, bbox=[l, t, r, q], confidence=conf, axis_deg=angle))
    son_ms = (time.perf_counter() - son_bas) * 1000.0
    return result, nms_ms, son_ms


def olc_motor(ad, ileri, ornekler):
    ilk = cv.imread(str(ornekler[0]))
    isinma_ms = []
    for _ in range(ISINMA):
        t0 = time.perf_counter()
        data, meta = prep(ilk)
        raw = ileri(data)
        nms_ve_son(raw, ilk, meta, ESIK)
        isinma_ms.append((time.perf_counter() - t0) * 1000.0)
    asamalar = []
    tespit_ms = []
    uctan_ms = []
    kopya = {
        "prep_blob_kopya": True,
        "imread_her_kare": True,
        "model_yeniden_yukleme": False,
    }
    duvar0 = time.perf_counter()
    for yol in ornekler:
        t_uctan = time.perf_counter()
        img = cv.imread(str(yol))
        t0 = time.perf_counter()
        t_prep = time.perf_counter()
        data, meta = prep(img)
        prep_ms = (time.perf_counter() - t_prep) * 1000.0
        t_inf = time.perf_counter()
        raw = ileri(data)
        inf_ms = (time.perf_counter() - t_inf) * 1000.0
        _, nms_ms, son_ms = nms_ve_son(raw, img, meta, ESIK)
        tespit = (time.perf_counter() - t0) * 1000.0
        tespit_ms.append(tespit)
        uctan_ms.append((time.perf_counter() - t_uctan) * 1000.0)
        asamalar.append({
            "goruntu": yol.name,
            "on_isleme_ms": prep_ms,
            "cikarim_ms": inf_ms,
            "nms_ms": nms_ms,
            "son_isleme_ms": son_ms,
            "tespit_ms": tespit,
        })
    sure = time.perf_counter() - duvar0
    ort_tespit = statistics.fmean(tespit_ms)
    ort_uctan = statistics.fmean(uctan_ms)
    return {
        "motor": ad,
        "ornek_sayisi": len(ornekler),
        "isinma": ISINMA,
        "isinma_ms": isinma_ms,
        "fps_tespit": 1000.0 / ort_tespit if ort_tespit else 0.0,
        "fps_uctan_uca": len(ornekler) / sure if sure else 0.0,
        "gecikme_ort_ms": ort_tespit,
        "gecikme_p95_ms": p95(tespit_ms),
        "uctan_uca_ort_ms": ort_uctan,
        "uctan_uca_p95_ms": p95(uctan_ms),
        "sure_s": sure,
        "ram_bayt": bellek(),
        "asama_ort_ms": {
            "on_isleme": statistics.fmean(a["on_isleme_ms"] for a in asamalar),
            "cikarim": statistics.fmean(a["cikarim_ms"] for a in asamalar),
            "nms": statistics.fmean(a["nms_ms"] for a in asamalar),
            "son_isleme": statistics.fmean(a["son_isleme_ms"] for a in asamalar),
        },
        "fps_tutarlilik": {
            "fps_tespit_1000_bolu_ort": 1000.0 / ort_tespit if ort_tespit else 0.0,
            "fps_uctan_uca_n_bolu_sure": len(ornekler) / sure if sure else 0.0,
            "fark": abs((1000.0 / ort_tespit) - (len(ornekler) / sure)) if ort_tespit and sure else None,
            "neden": "imread ve dongu yuku uctan uca sureye girer, tespit suresine girmez",
        },
        "kopya": kopya,
        "kareler": asamalar,
        "o1_olcumu": False,
        "tidl_aktif": False,
    }


def ort_ileri(model, threads):
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = threads
    opts.inter_op_num_threads = 1
    oturum = ort.InferenceSession(str(model), sess_options=opts, providers=["CPUExecutionProvider"])
    girdi = oturum.get_inputs()[0].name
    kimlik = id(oturum)

    def ileri(data):
        if id(oturum) != kimlik:
            raise RuntimeError("model yeniden yuklendi")
        return oturum.run(None, {girdi: data})[0]

    return ileri, oturum.get_providers(), kimlik


def opencv_ileri(model, threads):
    oturum = OpenCvOturum(model, threads)
    kimlik = id(oturum)

    def ileri(data):
        if id(oturum) != kimlik:
            raise RuntimeError("model yeniden yuklendi")
        return oturum.run(data)

    return ileri, ["OpenCV-DNN-CPU"], kimlik


def kaydet(sonuc, ad):
    CIKTI.mkdir(parents=True, exist_ok=True)
    govde = dict(sonuc)
    kareler = govde.pop("kareler")
    (CIKTI / (ad + ".json")).write_text(json.dumps(govde, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (CIKTI / (ad + ".csv")).open("w", encoding="utf-8", newline="") as tutamac:
        alanlar = [
            "motor", "threads", "ornek_sayisi", "fps_tespit", "fps_uctan_uca",
            "gecikme_ort_ms", "gecikme_p95_ms", "ram_bayt",
            "on_isleme_ms", "cikarim_ms", "nms_ms", "son_isleme_ms",
        ]
        yazici = csv.DictWriter(tutamac, fieldnames=alanlar)
        yazici.writeheader()
        yazici.writerow({
            "motor": govde["motor"],
            "threads": govde.get("threads"),
            "ornek_sayisi": govde["ornek_sayisi"],
            "fps_tespit": govde["fps_tespit"],
            "fps_uctan_uca": govde["fps_uctan_uca"],
            "gecikme_ort_ms": govde["gecikme_ort_ms"],
            "gecikme_p95_ms": govde["gecikme_p95_ms"],
            "ram_bayt": govde["ram_bayt"],
            "on_isleme_ms": govde["asama_ort_ms"]["on_isleme"],
            "cikarim_ms": govde["asama_ort_ms"]["cikarim"],
            "nms_ms": govde["asama_ort_ms"]["nms"],
            "son_isleme_ms": govde["asama_ort_ms"]["son_isleme"],
        })
    with (CIKTI / (ad + "_kareler.csv")).open("w", encoding="utf-8", newline="") as tutamac:
        yazici = csv.DictWriter(tutamac, fieldnames=list(kareler[0].keys()))
        yazici.writeheader()
        yazici.writerows(kareler)


def main():
    ornekler = goruntuler()
    ozet = []
    yukleme_sayaci = {"ort": 0, "opencv": 0}
    for threads in (1, 2, 4):
        ileri, saglayici, kimlik = ort_ileri(MODEL, threads)
        yukleme_sayaci["ort"] += 1
        sonuc = olc_motor("onnxruntime_cpu", ileri, ornekler)
        sonuc["threads"] = threads
        sonuc["saglayicilar"] = saglayici
        sonuc["oturum_kimlik"] = kimlik
        sonuc["model_yukleme_sayisi"] = 1
        kaydet(sonuc, "ort_t{0}".format(threads))
        ozet.append({k: sonuc[k] for k in sonuc if k not in {"kareler", "isinma_ms"}})
        print("ort", threads, sonuc["fps_tespit"], sonuc["gecikme_ort_ms"])
    for threads in (1, 2, 4):
        try:
            ileri, saglayici, kimlik = opencv_ileri(MODEL, threads)
            yukleme_sayaci["opencv"] += 1
            sonuc = olc_motor("opencv_dnn_cpu", ileri, ornekler)
            sonuc["threads"] = threads
            sonuc["saglayicilar"] = saglayici
            sonuc["oturum_kimlik"] = kimlik
            sonuc["model_yukleme_sayisi"] = 1
            kaydet(sonuc, "opencv_t{0}".format(threads))
            ozet.append({k: sonuc[k] for k in sonuc if k not in {"kareler", "isinma_ms"}})
            print("opencv", threads, sonuc["fps_tespit"], sonuc["gecikme_ort_ms"])
        except Exception as exc:
            hata = {"motor": "opencv_dnn_cpu", "threads": threads, "hata": str(exc), "o1_olcumu": False}
            (CIKTI / "opencv_t{0}_hata.json".format(threads)).write_text(
                json.dumps(hata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            ozet.append(hata)
            print("opencv", threads, "HATA", exc)
    # Mevcut runtime.session bir kez acilir; detect ayni nesneyi kullanir.
    net = session(str(MODEL), "cpu")
    ilk_id = id(net)
    img = cv.imread(str(ornekler[0]))
    detect(net, img, ESIK)
    detect(net, img, ESIK)
    dogrulama = {
        "runtime_session_id_sabit": id(net) == ilk_id,
        "runtime_session_providers": list(net.get_providers()),
        "yukleme_sayaci": yukleme_sayaci,
        "kopya_inceleme": {
            "prep": "her karede 320x320 tuval ve blobFromImage yeni dizi uretir",
            "kutu": "NMS oncesi boxes.copy() vardir",
            "imread": "her kare diskten yeniden okunur",
            "model": "oturum dongu disinda bir kez acilir",
        },
        "o1_olcumu": False,
    }
    (CIKTI / "ozet.json").write_text(json.dumps({"kosular": ozet, "dogrulama": dogrulama}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (CIKTI / "ozet.csv").open("w", encoding="utf-8", newline="") as tutamac:
        alanlar = ["motor", "threads", "fps_tespit", "fps_uctan_uca", "gecikme_ort_ms", "gecikme_p95_ms", "ram_bayt", "hata"]
        yazici = csv.DictWriter(tutamac, fieldnames=alanlar)
        yazici.writeheader()
        for satir in ozet:
            yazici.writerow({
                "motor": satir.get("motor"),
                "threads": satir.get("threads"),
                "fps_tespit": satir.get("fps_tespit"),
                "fps_uctan_uca": satir.get("fps_uctan_uca"),
                "gecikme_ort_ms": satir.get("gecikme_ort_ms"),
                "gecikme_p95_ms": satir.get("gecikme_p95_ms"),
                "ram_bayt": satir.get("ram_bayt"),
                "hata": satir.get("hata"),
            })
    print(json.dumps(dogrulama, ensure_ascii=False))


if __name__ == "__main__":
    main()
