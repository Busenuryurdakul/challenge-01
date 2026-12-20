"""Windows yedeklerinin JSON/CSV butunlugunu kontrol eder. Dosya yazmaz."""

from __future__ import annotations

import csv
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1] / "o1-sonuclar"
hatalar = []
json_say = 0
csv_say = 0

for yol in sorted(KOK.rglob("*")):
    if not yol.is_file():
        continue
    if yol.stat().st_size == 0:
        hatalar.append("bos: " + str(yol.relative_to(KOK)))
        continue
    if yol.suffix.lower() == ".json":
        json_say += 1
        try:
            json.loads(yol.read_text(encoding="utf-8"))
        except Exception as exc:
            hatalar.append("json: " + str(yol.relative_to(KOK)) + " " + str(exc))
    elif yol.suffix.lower() == ".csv":
        csv_say += 1
        try:
            with yol.open(encoding="utf-8", newline="") as tutamac:
                satirlar = list(csv.reader(tutamac))
            if len(satirlar) < 2:
                hatalar.append("csv_kisa: " + str(yol.relative_to(KOK)))
        except Exception as exc:
            hatalar.append("csv: " + str(yol.relative_to(KOK)) + " " + str(exc))

zorunlu = [
    "cpu/cpu.json",
    "cpu/cpu.csv",
    "cpu/cpu_kareler.csv",
    "kart_kontrol.json",
    "paket_dogrulama.json",
    "tidl_dogrulama.json",
    "kart_kimlik.json",
    "2026-12-18-1126/cpu_perf/ozet.json",
    "2026-12-18-1126/cpu_perf/ozet.csv",
    "2026-12-18-1126/tam_301/kart_301.json",
    "2026-12-18-1126/tam_301/kart_301.csv",
    "2026-12-18-1126/tam_301/kart_301_sinif.csv",
    "2026-12-18-1126/tam_301/kart_301_hatali.json",
    "2026-12-18-1126/tam_301/kart_301_tahminler.json",
    "2026-12-18-1126/tidl_ortam/tidl_ortam.json",
    "2026-12-18-1126/tidl_ortam/tidl_firmware.json",
    "2026-12-18-1126/tidl_ortam/tidl_remoteproc.json",
    "2026-12-18-1126/o1_dogrulama/kart_kimlik.json",
    "2026-12-18-1126/o1_dogrulama/o1_olcumu_inceleme.json",
    "2026-12-18-1126/pc_ilk40/pc_ilk40.json",
    "2026-12-18-1126/pc_301/pc_301.json",
    "2026-12-18-1126/karsilastirma_301.json",
    "2026-12-18-1126/oturum_ozet.json",
]
for ad in zorunlu:
    if not (KOK / ad).is_file():
        hatalar.append("eksik: " + ad)

kart_301 = json.loads((KOK / "2026-12-18-1126/tam_301/kart_301.json").read_text(encoding="utf-8"))
cpu_perf = json.loads((KOK / "2026-12-18-1126/cpu_perf/ozet.json").read_text(encoding="utf-8"))
tidl = json.loads((KOK / "tidl_dogrulama.json").read_text(encoding="utf-8"))
print(json.dumps({
    "json": json_say,
    "csv": csv_say,
    "hata_sayisi": len(hatalar),
    "hatalar": hatalar,
    "kart_301_ornek": kart_301.get("ornek_sayisi"),
    "kart_301_f1": kart_301.get("f1"),
    "kart_301_o1": kart_301.get("o1_olcumu"),
    "cpu_perf_kosu": len(cpu_perf.get("kosular", [])),
    "tidl_aktif": tidl.get("tidl_aktif"),
    "tidl_o1": tidl.get("o1_olcumu"),
}, ensure_ascii=False, indent=2))
