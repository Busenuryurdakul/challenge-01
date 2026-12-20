"""V19 CPU ile temsilî oturum: kare → V19 → yuva kanıtı → karar → E01 kanıt kaynağı.

Reçete bellek içi temsilî test reçetesidir (tests/test_evaluation_runner._recete). Üretim
reçetesi UNVERIFIED kalır. Kareler kutu test setindendir; montaj oturumu ve skor değildir.
"""

import argparse
import json
import shutil
import sys
import time
from pathlib import Path


def main():
    ayrac = argparse.ArgumentParser()
    ayrac.add_argument("--takim", required=True)
    ayrac.add_argument("--model", required=True)
    ayrac.add_argument("--kareler", required=True)
    ayrac.add_argument("--etiketler", help="Yalnız kare seçimi: pulsuz iki kare ve pullu bir kare. Çıkarıma girmez.")
    ayrac.add_argument("--cikti", required=True)
    arg = ayrac.parse_args()
    takim = Path(arg.takim).resolve()
    sys.path.insert(0, str(takim / "src"))
    sys.path.insert(0, str(takim / "tests"))
    from evaluation.oturum_cikarim import tahmin_uret
    from test_evaluation_runner import _recete
    from vision.v19_gozlem import V19Gozlem

    cikti = Path(arg.cikti)
    cikti.mkdir(parents=True, exist_ok=False)
    kok = cikti / "oturum-seti"
    kareler = kok / "oturum_temsil" / "frames"
    kareler.mkdir(parents=True)
    tum = sorted(yol for yol in Path(arg.kareler).iterdir() if yol.suffix.lower() in (".jpg", ".jpeg", ".png"))
    secilen = tum[:3]
    if arg.etiketler:
        pulsuz, pullu = [], []
        for yol in tum:
            etiket = Path(arg.etiketler) / (yol.stem + ".txt")
            if not etiket.is_file():
                continue
            siniflar = {satir.split()[0] for satir in etiket.read_text().splitlines() if satir.strip()}
            (pullu if "2" in siniflar else pulsuz).append(yol)
        secilen = pulsuz[:2] + pullu[:1]
    for sira, yol in enumerate(secilen, start=1):
        shutil.copy(yol, kareler / "T{0:02d}{1}".format(sira, yol.suffix.lower()))
    adlar = sorted(yol.name for yol in kareler.iterdir())
    gorunur = {yuva: "VISIBLE" for yuva in ("S1", "B1", "W1", "C1", "K1")}
    noktalar = [
        {"decision_point_id": "T01", "frame": adlar[0], "timestamp_ms": 1000, "event_type": "OBSERVE", "visibility": gorunur, "occupancy": {"W1": "EMPTY"}, "occupancy_source": "human"},
        {"decision_point_id": "T02", "frame": adlar[1], "timestamp_ms": 2000, "event_type": "OBSERVE", "visibility": gorunur, "occupancy": {"W1": "EMPTY"}},
        {"decision_point_id": "T03", "frame": adlar[2], "timestamp_ms": 3000, "event_type": "OBSERVE", "visibility": gorunur},
    ]
    (kok / "oturum_temsil" / "olaylar.json").write_text(json.dumps({"decision_points": noktalar}, indent=2), encoding="utf-8")
    (kok / "manifest.json").write_text(json.dumps({"role": "representative_chain", "sessions": ["oturum_temsil"]}), encoding="utf-8")
    gorsel = V19Gozlem(Path(arg.model), takim / "configs" / "vision.json")
    sureler = []
    kanitlar = {}
    baslangic = time.time()
    deneyler = tahmin_uret(kok, _recete(), gorsel, sureler, kanitlar)
    kayit = {
        "source": "representative",
        "metrik_degil": True,
        "kaynak_kareler": [yol.name for yol in secilen],
        "saglayicilar": gorsel._oturum.get_providers() if gorsel._oturum is not None else None,
        "toplam_s": round(time.time() - baslangic, 3),
        "nokta_sureleri_ms": [round(sure, 1) for sure in sureler],
        "deneyler": deneyler,
        "e01_kanit": kanitlar,
    }
    (cikti / "v19_oturum.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"saglayicilar": kayit["saglayicilar"], "D": [n["error_codes"] for n in deneyler["D"][0]["decision_points"]], "e01": kanitlar["e01"], "doluluk": [(d["decision_point_id"], d["kullanildi"]) for d in kanitlar["doluluk"]]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
