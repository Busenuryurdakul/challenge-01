"""TIDL derlemesi. Sağlayıcı yoksa durur. Kart sonucu yazmaz."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

from ortak import kart_izi  # noqa: E402
from vision.runtime import detect, session  # noqa: E402


def _kalibrasyon(klasor):
    uzanti = {".jpg", ".jpeg", ".png"}
    return sorted(yol for yol in Path(klasor).iterdir() if yol.is_file() and yol.suffix.lower() in uzanti)


def main():
    import cv2 as cv
    import onnxruntime as ort

    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--model", type=Path, default=KOK / "model" / "v19_best.onnx")
    ayristirici.add_argument("--kalibrasyon", type=Path, default=KOK / "kalibrasyon")
    ayristirici.add_argument("--artifacts", type=Path, default=KOK / "artifacts")
    ayristirici.add_argument("--cikti", type=Path, default=KOK / "sonuclar")
    argumanlar = ayristirici.parse_args()
    iz = kart_izi()
    saglayicilar = list(ort.get_available_providers())
    rapor = {
        "kart": iz,
        "saglayicilar": saglayicilar,
        "tidl_tools_path": os.environ.get("TIDL_TOOLS_PATH"),
        "o1_olcumu": False,
        "derleme": False,
    }
    if "TIDLCompilationProvider" not in saglayicilar:
        rapor["neden"] = "tidl_derleme_saglayici_yok"
        _yaz(argumanlar.cikti, rapor)
        raise SystemExit("TIDLCompilationProvider yok")
    if not os.environ.get("TIDL_TOOLS_PATH"):
        rapor["neden"] = "tidl_tools_path_yok"
        _yaz(argumanlar.cikti, rapor)
        raise SystemExit("TIDL_TOOLS_PATH yok")
    goruntuler = _kalibrasyon(argumanlar.kalibrasyon)
    if len(goruntuler) < 20:
        rapor["neden"] = "kalibrasyon_yetersiz"
        _yaz(argumanlar.cikti, rapor)
        raise SystemExit("en az 20 kalibrasyon görüntüsü gerekli")
    if argumanlar.artifacts.exists():
        rapor["neden"] = "artifacts_zaten_var"
        rapor["artifacts"] = str(argumanlar.artifacts)
        _yaz(argumanlar.cikti, rapor)
        raise SystemExit("artifacts klasörü zaten var")
    oturum = session(str(argumanlar.model), "compile", str(argumanlar.artifacts), len(goruntuler))
    for yol in goruntuler:
        goruntu = cv.imread(str(yol))
        if goruntu is None:
            raise SystemExit("kalibrasyon okunamadı: {0}".format(yol.name))
        detect(oturum, goruntu, 0.5)
    if not any(argumanlar.artifacts.iterdir()):
        raise SystemExit("TIDL artifact üretilmedi")
    ozet = hashlib.sha256(argumanlar.model.read_bytes()).hexdigest()
    (argumanlar.artifacts / "sha256.txt").write_text(ozet + "\n", encoding="utf-8")
    rapor["derleme"] = True
    rapor["kalibrasyon"] = len(goruntuler)
    rapor["artifacts"] = str(argumanlar.artifacts)
    rapor["model_sha256"] = ozet
    rapor["oturum_saglayicilar"] = list(oturum.get_providers())
    try:
        rapor["profil"] = oturum.end_profiling()
    except Exception as exc:
        rapor["profil_hata"] = str(exc)
    _yaz(argumanlar.cikti, rapor)
    print(json.dumps(rapor, ensure_ascii=False, indent=2))


def _yaz(klasor, rapor):
    Path(klasor).mkdir(parents=True, exist_ok=True)
    (Path(klasor) / "tidl_derleme.json").write_text(
        json.dumps(rapor, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
