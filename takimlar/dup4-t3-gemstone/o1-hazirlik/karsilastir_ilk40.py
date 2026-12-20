"""Kart ve PC ilk 40 tahminlerini birebir karsilastirir."""

from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1] / "o1-sonuclar" / "2026-12-18-1126"
PC = json.loads((KOK / "pc_ilk40" / "pc_ilk40_tahminler.json").read_text(encoding="utf-8"))
KART = json.loads((KOK / "kart_ilk40" / "kart_ilk40_tahminler.json").read_text(encoding="utf-8"))
CIKTI = KOK / "karsilastirma_ilk40.json"


def kutu_iou(a, b):
    sol = max(a[0], b[0]); ust = max(a[1], b[1]); sag = min(a[2], b[2]); alt = min(a[3], b[3])
    kesisim = max(0.0, sag - sol) * max(0.0, alt - ust)
    birlesim = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - kesisim
    return kesisim / birlesim if birlesim else 0.0


def anahtar(t):
    return (t["name"], tuple(t["bbox"]), round(float(t["confidence"]), 6), t.get("axis_deg"))


farklar = []
ayni_kutu = 0
ayni_sinif_sayisi = 0
for ad in sorted(set(PC) | set(KART)):
    p = PC.get(ad, [])
    k = KART.get(ad, [])
    if len(p) == len(k) and {t["name"] for t in p} == {t["name"] for t in k}:
        ayni_sinif_sayisi += 1
    p_sirali = sorted(p, key=lambda t: (t["name"], t["bbox"], -t["confidence"]))
    k_sirali = sorted(k, key=lambda t: (t["name"], t["bbox"], -t["confidence"]))
    if [anahtar(t) for t in p_sirali] == [anahtar(t) for t in k_sirali]:
        ayni_kutu += 1
        continue
    eslesen = []
    kullanilan = set()
    for pt in p_sirali:
        en_iyi = None
        en_iou = -1.0
        for i, kt in enumerate(k_sirali):
            if i in kullanilan or kt["name"] != pt["name"]:
                continue
            skor = kutu_iou(pt["bbox"], kt["bbox"])
            if skor > en_iou:
                en_iou = skor
                en_iyi = i
        if en_iyi is None:
            eslesen.append({"pc": pt, "kart": None, "iou": None})
        else:
            kullanilan.add(en_iyi)
            kt = k_sirali[en_iyi]
            eslesen.append({
                "pc": pt,
                "kart": kt,
                "iou": en_iou,
                "bbox_ayni": pt["bbox"] == kt["bbox"],
                "guven_fark": abs(float(pt["confidence"]) - float(kt["confidence"])),
                "aci_ayni": pt.get("axis_deg") == kt.get("axis_deg"),
            })
    for i, kt in enumerate(k_sirali):
        if i not in kullanilan:
            eslesen.append({"pc": None, "kart": kt, "iou": None})
    farklar.append({"goruntu": ad, "pc_adet": len(p), "kart_adet": len(k), "eslesme": eslesen})

rapor = {
    "goruntu_sayisi_pc": len(PC),
    "goruntu_sayisi_kart": len(KART),
    "birebir_ayni_kare": ayni_kutu,
    "sinif_sayisi_ayni_kare": ayni_sinif_sayisi,
    "farkli_kare": len(farklar),
    "farklar": farklar,
}
if CIKTI.exists():
    raise SystemExit("cikti zaten var: " + str(CIKTI))
CIKTI.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: rapor[k] for k in rapor if k != "farklar"}, ensure_ascii=False, indent=2))
