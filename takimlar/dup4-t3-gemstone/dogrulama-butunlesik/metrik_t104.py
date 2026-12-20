"""Senaryo skorunu çıkarım bittikten sonra hesaplar. Etiket sunucuya girmez."""

import json
from pathlib import Path

KOK = Path(__file__).resolve().parent
KODLAR = ("E01", "E02", "E03", "E04")

# Puanlama beklentisi. Çıkarım girdisi değildir.
BEKLENEN = {
    "dogru_montaj": {"nokta": -1, "kodlar": []},
    "eksik_pul": {"nokta": -1, "kodlar": ["E01", "E03"]},
    "eksik_segman": {"nokta": -1, "kodlar": ["E01", "E03"]},
    "yanlis_sira": {"nokta": -1, "kodlar": ["E01", "E03"]},
    "erken_kapatma": {"nokta": -1, "kodlar": ["E01", "E03", "E04"]},
    "basarili_duzeltme": {"nokta": 4, "kodlar": []},
    "basarisiz_duzeltme": {"nokta": 4, "kodlar": ["E01", "E03"]},
    "yetersiz_kanit": {"nokta": -1, "kodlar": []},
}


def karar_karesi(senaryo):
    ayar = BEKLENEN[senaryo["senaryo"]]
    kareler = [kare for kare in senaryo["kareler"] if "ozet" in kare]
    if not kareler:
        return None
    indeks = ayar["nokta"]
    if indeks < 0:
        return kareler[indeks]
    return kareler[indeks]


def ozetle(yol):
    senaryolar = json.loads(Path(yol).read_text(encoding="utf-8"))
    tp = fp = fn = 0
    yanlis_alarm = 0
    kacirilan = 0
    unknown = 0
    parca_sayisi = 0
    plan_var = 0
    plan_beklenen = 0
    satirlar = []
    for senaryo in senaryolar:
        kare = karar_karesi(senaryo)
        if kare is None:
            satirlar.append({"senaryo": senaryo["senaryo"], "hata": "kare_yok"})
            continue
        ozet = kare["ozet"]
        beklenen = set(BEKLENEN[senaryo["senaryo"]]["kodlar"])
        gelen = set(ozet.get("error_codes") or [])
        tp += len(beklenen & gelen)
        fp += len(gelen - beklenen)
        fn += len(beklenen - gelen)
        if gelen - beklenen:
            yanlis_alarm += 1
        if beklenen - gelen:
            kacirilan += 1
        for parca in ozet.get("parts") or []:
            parca_sayisi += 1
            if parca.get("assembly_state") == "UNKNOWN" or parca.get("visibility") == "UNKNOWN":
                unknown += 1
        plan = (ozet.get("plan") or {}).get("status")
        if senaryo["senaryo"] in ("eksik_segman", "basarisiz_duzeltme"):
            plan_beklenen += 1
            if plan == "PLAN_FOUND":
                plan_var += 1
        verify = ozet.get("verify")
        if senaryo["senaryo"] == "basarili_duzeltme":
            verify = kare["ozet"].get("verify")
        satirlar.append({
            "senaryo": senaryo["senaryo"],
            "risk": ozet.get("risk"),
            "kodlar": sorted(gelen),
            "beklenen": sorted(beklenen),
            "plan": plan,
            "plan_neden": ozet.get("plan_neden"),
            "verify": verify,
            "verify_neden": ozet.get("verify_neden"),
            "unknown_parca": sum(
                1
                for parca in ozet.get("parts") or []
                if parca.get("assembly_state") == "UNKNOWN" or parca.get("visibility") == "UNKNOWN"
            ),
        })
    payda = 2 * tp + fp + fn
    return {
        "kaynak": str(yol),
        "sentetik": True,
        "resmi_micro_f1": False,
        "micro_f1": None if payda == 0 else round(2 * tp / payda, 4),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "yanlis_alarm_senaryo": yanlis_alarm,
        "kacirilan_senaryo": kacirilan,
        "unknown_oran": None if parca_sayisi == 0 else round(unknown / parca_sayisi, 4),
        "unknown_parca": unknown,
        "parca_sayisi": parca_sayisi,
        "gecerli_plan": plan_var,
        "plan_beklenen_senaryo": plan_beklenen,
        "satirlar": satirlar,
    }


def main():
    otomatik = ozetle(KOK / "senaryo_t104.json")
    taban = ozetle(KOK / "senaryo_t104_taban.json") if (KOK / "senaryo_t104_taban.json").is_file() else None
    rapor = {"otomatik": otomatik, "taban_unknown": taban}
    (KOK / "metrik_t104.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rapor, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
