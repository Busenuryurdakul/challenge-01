"""TIDL gerçekten aktif mi bakar. Sağlayıcı adı tek başına yeterli değildir."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

from ortak import kart_izi  # noqa: E402
from vision.runtime import detect, session  # noqa: E402


def profil_oku(yol):
    veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    tidl = 0
    cpu = 0
    diger = 0
    for kayit in veri:
        if not isinstance(kayit, dict) or kayit.get("cat") != "Node":
            continue
        saglayici = str((kayit.get("args") or {}).get("provider") or "")
        if "TIDL" in saglayici:
            tidl += 1
        elif "CPU" in saglayici:
            cpu += 1
        elif saglayici:
            diger += 1
    return {"tidl_dugum": tidl, "cpu_dugum": cpu, "diger_dugum": diger}


def dogrula(model, artifacts, ornek):
    import cv2 as cv
    import onnxruntime as ort

    iz = kart_izi()
    mevcut = list(ort.get_available_providers())
    rapor = {
        "kart": iz,
        "mevcut_saglayicilar": mevcut,
        "tidl_listelendi": "TIDLExecutionProvider" in mevcut,
        "tidl_aktif": False,
        "o1_olcumu": False,
        "neden": None,
    }
    if "TIDLExecutionProvider" not in mevcut:
        rapor["neden"] = "tidl_saglayici_yok"
        return rapor
    artifacts = Path(artifacts)
    if not artifacts.is_dir() or not (artifacts / "sha256.txt").is_file():
        rapor["neden"] = "tidl_artifact_yok"
        return rapor
    oturum = session(str(model), "tidl", str(artifacts))
    oturum_saglayici = list(oturum.get_providers())
    rapor["oturum_saglayicilar"] = oturum_saglayici
    if "TIDLExecutionProvider" not in oturum_saglayici:
        rapor["neden"] = "oturum_tidl_yok"
        return rapor
    goruntu = cv.imread(str(ornek))
    if goruntu is None:
        rapor["neden"] = "ornek_okunamadi"
        return rapor
    detect(oturum, goruntu, 0.5)
    profil_yol = oturum.end_profiling()
    rapor["profil"] = profil_yol
    dugum = profil_oku(profil_yol)
    rapor.update(dugum)
    if dugum["tidl_dugum"] <= 0:
        rapor["neden"] = "profilde_tidl_yok"
        return rapor
    rapor["tidl_aktif"] = True
    rapor["neden"] = None
    rapor["o1_olcumu"] = bool(iz["o1_uzerinde"])
    return rapor


def main():
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--model", type=Path, default=KOK / "model" / "v19_best.onnx")
    ayristirici.add_argument("--artifacts", type=Path, default=KOK / "artifacts")
    ayristirici.add_argument("--ornek", type=Path, default=None)
    ayristirici.add_argument("--cikti", type=Path, default=KOK / "sonuclar")
    argumanlar = ayristirici.parse_args()
    ornek = argumanlar.ornek
    if ornek is None:
        adaylar = sorted((KOK / "test-seti" / "goruntuler").glob("*"))
        if not adaylar:
            raise SystemExit("örnek görüntü yok")
        ornek = adaylar[0]
    rapor = dogrula(argumanlar.model, argumanlar.artifacts, ornek)
    Path(argumanlar.cikti).mkdir(parents=True, exist_ok=True)
    yol = Path(argumanlar.cikti) / "tidl_dogrulama.json"
    yol.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rapor, ensure_ascii=False, indent=2))
    if not rapor["tidl_aktif"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
