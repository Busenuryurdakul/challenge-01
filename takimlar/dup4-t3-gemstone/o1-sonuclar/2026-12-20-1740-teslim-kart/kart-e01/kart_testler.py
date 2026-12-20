"""pytest olmadan tests/test_*.py içindeki test_ fonksiyonlarını çalıştırır."""

import argparse
import importlib.util
import json
import sys
import time
import traceback
from pathlib import Path


def main():
    ayrac = argparse.ArgumentParser()
    ayrac.add_argument("--tests", required=True)
    ayrac.add_argument("--cikti", required=True)
    arg = ayrac.parse_args()
    klasor = Path(arg.tests).resolve()
    sys.path.insert(0, str(klasor))
    sonuclar = []
    for yol in sorted(klasor.glob("test_*.py")):
        try:
            tanim = importlib.util.spec_from_file_location(yol.stem, yol)
            modul = importlib.util.module_from_spec(tanim)
            sys.modules[yol.stem] = modul
            tanim.loader.exec_module(modul)
        except Exception:
            sonuclar.append({"dosya": yol.name, "test": None, "durum": "ice_aktarma_hatasi", "hata": traceback.format_exc()[-1500:]})
            continue
        for ad in sorted(dir(modul)):
            fonksiyon = getattr(modul, ad)
            if not ad.startswith("test_") or not callable(fonksiyon) or getattr(fonksiyon, "__module__", None) != modul.__name__:
                continue
            baslangic = time.time()
            try:
                fonksiyon()
                durum, hata = "gecti", None
            except Exception:
                durum, hata = "kaldi", traceback.format_exc()[-1500:]
            sonuclar.append({"dosya": yol.name, "test": ad, "durum": durum, "sure_s": round(time.time() - baslangic, 3), "hata": hata})
            print(yol.name, ad, durum, flush=True)
    ozet = {}
    for kayit in sonuclar:
        ozet[kayit["durum"]] = ozet.get(kayit["durum"], 0) + 1
    Path(arg.cikti).write_text(json.dumps({"ozet": ozet, "sonuclar": sonuclar}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OZET", json.dumps(ozet))
    return 0 if set(ozet) <= {"gecti"} else 1


if __name__ == "__main__":
    sys.exit(main())
