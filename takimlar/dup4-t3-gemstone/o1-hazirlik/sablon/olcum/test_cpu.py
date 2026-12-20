"""CPU çıkarım testi. TIDL kullanmaz. Kart yokken o1_olcumu false kalır."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

from ortak import kart_izi, kaydet, olc  # noqa: E402
from vision.runtime import detect, session  # noqa: E402


def main():
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--model", type=Path, default=KOK / "model" / "v19_best.onnx")
    ayristirici.add_argument("--test-seti", type=Path, default=KOK / "test-seti")
    ayristirici.add_argument("--cikti", type=Path, default=KOK / "sonuclar" / "cpu")
    ayristirici.add_argument("--esik", type=float, default=0.5)
    ayristirici.add_argument("--kart-zorunlu", action="store_true")
    argumanlar = ayristirici.parse_args()
    iz = kart_izi()
    if argumanlar.kart_zorunlu and not iz["o1_uzerinde"]:
        raise SystemExit("kart_yok: CPU kart testi O1 üzerinde çalışır")
    oturum = session(str(argumanlar.model), "cpu")
    if list(oturum.get_inputs()[0].shape) != [1, 3, 320, 320]:
        raise SystemExit("giris_sekli")
    sonuc = olc(oturum, detect, argumanlar.test_seti, argumanlar.esik)
    sonuc["yol"] = "cpu"
    sonuc["saglayicilar"] = list(oturum.get_providers())
    sonuc["tidl_aktif"] = False
    sonuc["model"] = str(argumanlar.model)
    yollar = kaydet(sonuc, argumanlar.cikti, "cpu")
    print(json.dumps({"sonuc": {k: sonuc[k] for k in sonuc if k != "kareler"}, "kayit": yollar}, ensure_ascii=False))


if __name__ == "__main__":
    main()
