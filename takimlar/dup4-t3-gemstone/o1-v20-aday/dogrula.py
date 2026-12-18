"""V20 aday paket doğrulaması. Ağırlık yayımlamaz. Kart ölçümü değildir."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
TAKIM = KOK.parent
sys.path.insert(0, str(KOK / "src"))

GEREKLI = (
    "src/vision/runtime.py",
    "src/vision/adapter.py",
    "src/vision/v19_gozlem.py",
    "src/vision/yuva_kaniti.py",
    "src/decision/karar.py",
    "src/decision/dama.py",
    "src/decision/adg.py",
    "src/decision/tespit.py",
    "src/recovery/mcra.py",
    "src/recovery/recover.py",
    "src/recovery/verify.py",
    "src/evaluation/calistir_v13.py",
    "src/evaluation/runner.py",
    "src/core/zincir.py",
    "configs/assembly_recipe.json",
    "configs/vision.json",
    "configs/v20_aday.json",
    "CPU.md",
    "TIDL.md",
    "OKU.txt",
    "calistir.py",
)


def _hata(kod):
    raise SystemExit(kod)


def _model_durumu():
    from core.init import UygulamaHatasi
    from vision.adapter import model_kapisi

    adaylar = (
        KOK / "model" / "v20_aday_best.onnx",
        TAKIM / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx",
    )
    for hedef in adaylar:
        try:
            model_kapisi(str(hedef))
            return "model_var"
        except UygulamaHatasi as exc:
            if getattr(exc, "kod", None) != "model_yok":
                raise
    return "model_yok"


def main():
    for goreli in GEREKLI:
        if not (KOK / goreli).is_file():
            _hata("eksik:" + goreli)
    for yol in KOK.rglob("*"):
        if yol.suffix.lower() in {".onnx", ".pt", ".pth"}:
            _hata("agirlik_var:" + yol.name)
    adapter = (KOK / "src" / "vision" / "adapter.py").read_text(encoding="utf-8")
    if "ham_kutu is None" not in adapter:
        _hata("adapter_eski")
    runtime = (KOK / "src" / "vision" / "runtime.py").read_text(encoding="utf-8")
    if "def roi_kaynak" not in runtime:
        _hata("roi_yok")
    recete = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    if recete["verification"]["status"] != "UNVERIFIED":
        _hata("uretim_verified")
    if recete.get("production_plan_allowed") is not False:
        _hata("uretim_plani_acik")
    if recete["geometry_requirements"][0].get("tolerance_mm") is not None:
        _hata("tolerans_uyduruldu")
    vision = json.loads((KOK / "configs" / "vision.json").read_text(encoding="utf-8"))
    if vision.get("calibration") is not None:
        _hata("kalibrasyon_degisti")
    aday = json.loads((KOK / "configs" / "v20_aday.json").read_text(encoding="utf-8"))
    if aday.get("role") != "candidate" or aday.get("product_model") is not False:
        _hata("aday_degil")
    from app import KararBaglanti
    from core.zincir import zincir_isle
    from recovery.recover import kurtar

    if KararBaglanti(recete).hazir() is not False:
        _hata("hazir_acik")
    sys.path.insert(0, str(KOK))
    import calistir

    temsil = calistir._temsil_recete()
    ilk = calistir._gozlem("E02", 1000, 0.8)
    paket = zincir_isle(temsil, ilk, ortam="test")
    if paket["karar"]["error_codes"] != ["E02"]:
        _hata("e02_yok")
    plan = kurtar(temsil, paket["karar"], ortam="test")
    if plan.mesaj is None or plan.mesaj.get("status") != "PLAN_FOUND":
        _hata("plan_yok")
    uretim_paket = zincir_isle(recete, calistir._gozlem("P01", 1000, 0.4), ortam="production")
    if uretim_paket["karar"]["error_codes"]:
        _hata("uretim_kod_yazdi")
    if uretim_paket["kurtarma"]["neden"] != "uretim_kapisi":
        _hata("uretim_kapisi_kalkti")
    manifest = (KOK / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    for satir in manifest:
        if not satir.strip():
            continue
        ozet, goreli = satir.split("  ", 1)
        yol = KOK / goreli
        if not yol.is_file():
            _hata("eksik:" + goreli)
        if hashlib.sha256(yol.read_bytes()).hexdigest() != ozet:
            _hata("manifest:" + goreli)
    print("o1-v20-aday dogrulandi")
    print("agirlik_yok")
    print(_model_durumu())
    print("uretim_kapisi_kapali")


if __name__ == "__main__":
    main()
