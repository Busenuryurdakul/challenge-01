"""TIDL oturumunu adim adim dener. Her adim aninda yazdirilir; takilan adim gorulur."""

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort

p = argparse.ArgumentParser()
p.add_argument("--model", type=Path, required=True)
p.add_argument("--artifacts", type=Path, required=True)
p.add_argument("--cikti", type=Path, required=True)
p.add_argument("--profil", action="store_true")
p.add_argument("--is-parcacigi", type=int, default=0)
p.add_argument("--debug", type=int, default=1)
p.add_argument("--cekirdek", type=int, default=0, help="TIDL core_number; 0 ise verilmez")
a = p.parse_args()


def adim(metin):
    print("[adim {0:.1f}s] {1}".format(time.perf_counter() - T0, metin), flush=True)


T0 = time.perf_counter()
sonuc = {"model": str(a.model), "artifacts": str(a.artifacts), "profil": a.profil, "is_parcacigi": a.is_parcacigi}
cpu = ort.InferenceSession(str(a.model), providers=["CPUExecutionProvider"])
g = cpu.get_inputs()[0]
sekil = [d if isinstance(d, int) else 1 for d in g.shape]
girdi = np.random.default_rng(0).random(sekil, dtype=np.float32) if "float" in g.type else \
    np.random.default_rng(0).integers(0, 255, size=sekil).astype(np.uint8)
adim("girdi {0} {1}".format(g.name, sekil))
so = ort.SessionOptions()
if a.is_parcacigi:
    so.intra_op_num_threads = a.is_parcacigi
so.enable_profiling = a.profil
secenek = {"artifacts_folder": str(a.artifacts), "debug_level": a.debug}
if a.cekirdek:
    secenek["core_number"] = a.cekirdek
sonuc["tidl_secenek"] = secenek
adim("oturum olusturuluyor")
s = ort.InferenceSession(str(a.model), sess_options=so,
                         providers=[("TIDLExecutionProvider", secenek), "CPUExecutionProvider"])
sonuc["saglayicilar"] = s.get_providers()
adim("oturum hazir {0}".format(sonuc["saglayicilar"]))
cikti_tidl = s.run(None, {g.name: girdi})
adim("ilk calistirma tamam")
sureler = []
for _ in range(20):
    t = time.perf_counter()
    cikti_tidl = s.run(None, {g.name: girdi})
    sureler.append((time.perf_counter() - t) * 1000)
sureler.sort()
sonuc["tidl_ort_ms"] = statistics.fmean(sureler)
sonuc["tidl_p95_ms"] = sureler[18]
cikti_cpu = cpu.run(None, {g.name: girdi})
sonuc["cikti_sekil"] = [list(x.shape) for x in cikti_tidl]
sonuc["cpu_tidl_max_abs_fark"] = [float(np.abs(x - y).max()) if x.shape == y.shape else None
                                  for x, y in zip(cikti_tidl, cikti_cpu)]
if a.profil:
    sonuc["profil_dosyasi"] = s.end_profiling()
adim("bitti")
a.cikti.parent.mkdir(parents=True, exist_ok=True)
a.cikti.write_text(json.dumps(sonuc, indent=2) + "\n", encoding="utf-8")
print(json.dumps(sonuc, indent=2), flush=True)
