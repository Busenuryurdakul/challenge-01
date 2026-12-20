"""Hazırlık çalıştırıcısı. olcum/calistir.py hâlâ degerlendir.sh çağırır.

    py -3 src/evaluation/calistir_v13.py --test-seti test-seti --cikti <klasör>
"""

import argparse
import json
import os
import sys
import traceback
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))

from evaluation.runner import calistir, gercek_agac


def main(argv=None):
    ayrica = argparse.ArgumentParser()
    ayrica.add_argument("--test-seti", default=os.environ.get("TEST_SETI"))
    ayrica.add_argument("--cikti", default=os.environ.get("CIKTI_DIZINI"))
    ayrica.add_argument("--model", default=os.environ.get("MODEL_DIZINI"))
    argumanlar = ayrica.parse_args(argv)
    if not argumanlar.test_seti or not argumanlar.cikti:
        print("TEST_SETI ve CIKTI_DIZINI gerekli", file=sys.stderr)
        return 2
    test_koku, model_koku, recete_yolu = gercek_agac()
    if argumanlar.test_seti:
        test_koku = Path(argumanlar.test_seti)
    if argumanlar.model:
        model_koku = Path(argumanlar.model)
    recete = None
    if recete_yolu.is_file():
        recete = json.loads(recete_yolu.read_text(encoding="utf-8"))
    from app import KararBaglanti
    from evaluation.oturum_cikarim import tahmin_uret
    from vision.v19_gozlem import V19Gozlem

    model = _model_dosyasi(model_koku)
    gorsel = V19Gozlem(model, KOK / "configs" / "vision.json") if model else None
    sureler = []
    kanitlar = {}
    try:
        kod = calistir(
            test_koku,
            argumanlar.cikti,
            model_koku,
            recete,
            karar_motoru=KararBaglanti(recete),
            tahmin_uretici=lambda: tahmin_uret(test_koku, recete, gorsel, sureler, kanitlar),
            sureler=sureler,
            kanitlar=kanitlar,
        )
    except Exception as exc:
        traceback.print_exc()
        _beklenmeyen(Path(argumanlar.cikti), exc)
        kod = 1
    print("degerlendirme durdu" if kod else "sonuc.json yazıldı", file=sys.stderr)
    return kod


def _beklenmeyen(cikti, exc):
    cikti.mkdir(parents=True, exist_ok=True)
    sonuc = cikti / "sonuc.json"
    if sonuc.is_file():
        sonuc.unlink()
    kayit = {"resmi_sonuc": False, "neden": "beklenmeyen_hata", "hata": type(exc).__name__, "cikis_kodu": 1}
    (cikti / "sonuc.durum.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _model_dosyasi(model_koku):
    model_koku = Path(model_koku)
    if (model_koku / "v19_best.onnx").is_file():
        return model_koku / "v19_best.onnx"
    adaylar = sorted(model_koku.glob("*.onnx")) if model_koku.is_dir() else []
    return adaylar[0] if adaylar else None


if __name__ == "__main__":
    sys.exit(main())
