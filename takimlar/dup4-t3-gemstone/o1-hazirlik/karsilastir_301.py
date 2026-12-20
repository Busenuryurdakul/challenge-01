"""Kart ve PC 301 tahminlerini karsilastirir."""

from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1] / "o1-sonuclar" / "2026-12-18-1126"
PC = json.loads((KOK / "pc_301" / "pc_301_tahminler.json").read_text(encoding="utf-8"))
KART = json.loads((KOK / "tam_301" / "kart_301_tahminler.json").read_text(encoding="utf-8"))
PC_HATA = json.loads((KOK / "pc_301" / "pc_301_hatali.json").read_text(encoding="utf-8"))
KART_HATA = json.loads((KOK / "tam_301" / "kart_301_hatali.json").read_text(encoding="utf-8"))
CIKTI = KOK / "karsilastirma_301.json"


def kutu_iou(a, b):
    sol = max(a[0], b[0]); ust = max(a[1], b[1]); sag = min(a[2], b[2]); alt = min(a[3], b[3])
    kesisim = max(0.0, sag - sol) * max(0.0, alt - ust)
    birlesim = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - kesisim
    return kesisim / birlesim if birlesim else 0.0


ayni = 0
sinif_ayni = 0
kutu_ayni = 0
guven_max = 0.0
iou_min = 1.0
aci_fark = 0
fark_kare = []
for ad in sorted(set(PC) | set(KART)):
    p = sorted(PC.get(ad, []), key=lambda t: (t["name"], t["bbox"], -t["confidence"]))
    k = sorted(KART.get(ad, []), key=lambda t: (t["name"], t["bbox"], -t["confidence"]))
    if [t["name"] for t in p] == [t["name"] for t in k]:
        sinif_ayni += 1
    if [t["bbox"] for t in p] == [t["bbox"] for t in k] and [t["name"] for t in p] == [t["name"] for t in k]:
        kutu_ayni += 1
    birebir = True
    if len(p) != len(k):
        birebir = False
    else:
        for pt, kt in zip(p, k):
            if pt["name"] != kt["name"] or pt["bbox"] != kt["bbox"] or pt.get("axis_deg") != kt.get("axis_deg"):
                birebir = False
            guven_max = max(guven_max, abs(float(pt["confidence"]) - float(kt["confidence"])))
            iou_min = min(iou_min, kutu_iou(pt["bbox"], kt["bbox"]))
            if pt.get("axis_deg") != kt.get("axis_deg"):
                aci_fark += 1
            if abs(float(pt["confidence"]) - float(kt["confidence"])) > 1e-6:
                birebir = False
    if birebir:
        ayni += 1
    else:
        fark_kare.append({
            "goruntu": ad,
            "pc_adet": len(p),
            "kart_adet": len(k),
            "pc": p,
            "kart": k,
        })

rapor = {
    "goruntu_pc": len(PC),
    "goruntu_kart": len(KART),
    "birebir_ayni_kare": ayni,
    "sinif_listesi_ayni_kare": sinif_ayni,
    "kutu_ve_sinif_ayni_kare": kutu_ayni,
    "guven_max_mutlak_fark": guven_max,
    "eslesen_kutu_min_iou": iou_min if PC and KART else None,
    "aci_fark_adedi": aci_fark,
    "farkli_kare_sayisi": len(fark_kare),
    "pc_hatali": [h["goruntu"] for h in PC_HATA],
    "kart_hatali": [h["goruntu"] for h in KART_HATA],
    "hatali_listeler_ayni": [h["goruntu"] for h in PC_HATA] == [h["goruntu"] for h in KART_HATA],
    "fark_ornekleri": fark_kare[:20],
}
if CIKTI.exists():
    raise SystemExit("cikti zaten var: " + str(CIKTI))
CIKTI.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: rapor[k] for k in rapor if k != "fark_ornekleri"}, ensure_ascii=False, indent=2))
print("fark_ornek", len(rapor["fark_ornekleri"]))
