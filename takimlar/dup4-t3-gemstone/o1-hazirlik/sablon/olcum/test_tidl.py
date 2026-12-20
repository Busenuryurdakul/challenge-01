"""TIDL çıkarım testi. TIDL aktif değilse ölçüm yazılmaz."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

from ortak import kart_izi, kaydet, olc  # noqa: E402
from tidl_dogrula import dogrula  # noqa: E402
from vision.runtime import detect, session  # noqa: E402


def main():
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--model", type=Path, default=KOK / "model" / "v19_best.onnx")
    ayristirici.add_argument("--test-seti", type=Path, default=KOK / "test-seti")
    ayristirici.add_argument("--artifacts", type=Path, default=KOK / "artifacts")
    ayristirici.add_argument("--cikti", type=Path, default=KOK / "sonuclar" / "tidl")
    ayristirici.add_argument("--esik", type=float, default=0.5)
    ayristirici.add_argument("--kart-zorunlu", action="store_true")
    argumanlar = ayristirici.parse_args()
    iz = kart_izi()
    if argumanlar.kart_zorunlu and not iz["o1_uzerinde"]:
        raise SystemExit("kart_yok: TIDL kart testi O1 üzerinde çalışır")
    ornekler = sorted((argumanlar.test_seti / "goruntuler").glob("*"))
    if not ornekler:
        raise SystemExit("test görüntüsü yok")
    kontrol = dogrula(argumanlar.model, argumanlar.artifacts, ornekler[0])
    if not kontrol.get("tidl_aktif"):
        Path(argumanlar.cikti).mkdir(parents=True, exist_ok=True)
        (Path(argumanlar.cikti) / "tidl_red.json").write_text(
            json.dumps(kontrol, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        raise SystemExit("tidl_aktif_degil: {0}".format(kontrol.get("neden")))
    oturum = session(str(argumanlar.model), "tidl", str(argumanlar.artifacts))
    sonuc = olc(oturum, detect, argumanlar.test_seti, argumanlar.esik)
    sonuc["yol"] = "tidl"
    sonuc["saglayicilar"] = list(oturum.get_providers())
    sonuc["tidl_aktif"] = True
    sonuc["tidl_dogrulama"] = {k: kontrol[k] for k in kontrol if k != "kart"}
    sonuc["model"] = str(argumanlar.model)
    try:
        sonuc["profil"] = oturum.end_profiling()
    except Exception as exc:
        sonuc["profil_hata"] = str(exc)
    yollar = kaydet(sonuc, argumanlar.cikti, "tidl")
    print(json.dumps({"sonuc": {k: sonuc[k] for k in sonuc if k != "kareler"}, "kayit": yollar}, ensure_ascii=False))


if __name__ == "__main__":
    main()
