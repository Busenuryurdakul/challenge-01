"""Uçtan uca O1 entegrasyon paketini kurar. o1-aktarim silinmez. Ağırlık kopyalanmaz."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

TAKIM = Path(__file__).resolve().parents[1]
HEDEF = TAKIM / "o1-uctan-uca"
YASAK_UZANTI = {".onnx", ".pt", ".pth", ".engine"}
KOPYA_KLASOR = (
    "src",
    "ui",
    "configs",
    "schemas",
    "examples",
    "edge",
)
KOPYA_DOSYA = (
    "requirements.txt",
    "apt.txt",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
)
ATLA_AD = {"__pycache__", ".pyc"}


def _lf_yaz(yol, metin):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if not metin.endswith("\n"):
        metin += "\n"
    yol.write_bytes(metin.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8"))


def _kopyala_agac(kaynak, hedef):
    kaynak = Path(kaynak)
    hedef = Path(hedef)
    if not kaynak.exists():
        raise SystemExit("eksik: {0}".format(kaynak))
    for yol in kaynak.rglob("*"):
        if any(parca in ATLA_AD or parca.endswith(".pyc") for parca in yol.parts):
            continue
        if yol.suffix.lower() in YASAK_UZANTI:
            continue
        goreli = yol.relative_to(kaynak)
        cikti = hedef / goreli
        if yol.is_dir():
            cikti.mkdir(parents=True, exist_ok=True)
            continue
        cikti.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(yol, cikti)


def _manifest(kok):
    satirlar = []
    for yol in sorted(kok.rglob("*")):
        if not yol.is_file():
            continue
        if yol.name == "MANIFEST.sha256":
            continue
        ozet = hashlib.sha256(yol.read_bytes()).hexdigest()
        satirlar.append("{0}  {1}".format(ozet, yol.relative_to(kok).as_posix()))
    _lf_yaz(kok / "MANIFEST.sha256", "\n".join(satirlar) + "\n")


OKU = """DUP4 T3 GEMSTONE O1 uçtan uca entegrasyon paketi.

Bu paket mevcut o1-aktarim görüntü test paketinin yerine geçmez. o1-aktarim silinmedi.

Kapsam:
- görüntü modülü ve Observation uyarlaması
- karar motoru, DAMA, ADG
- MCRA, Recover, Verify
- ana uygulama
- operatör arayüzü
- değerlendirme çalıştırıcısı
- yapılandırmalar ve dondurulmuş şemalar

Ağırlık:
V19 .onnx ve .pt dosyaları lisans kararı verilmeden bu pakete konmaz.
Yerel ürün yolu model/v19_best.onnx olarak kalır. Dosya yokken görüntü kapısı model_yok verir.
Bu paket herkese açık ağırlık yayını değildir.

Üretim:
configs/assembly_recipe.json UNVERIFIED kalır. production_plan_allowed false kalır.
KararBaglanti.hazir() false kalır. Üretim Recover/Verify kapıları kapalıdır.

Yerel doğrulama:
    py -3 dogrula.py

Temsilî zincir kaydı:
    py -3 calistir.py --kayit kayitlar

Operatör ekranı, yalnız 127.0.0.1:
    py -3 src/ui_server.py --kayit kayitlar --port 8768

Kart FPS, TIDL, fiziksel montaj ve yarışma skoru bu paketle üretilmez.
"""

CALISTIR = '''"""Temsilî uçtan uca zincir kaydı. Fiziksel başarı ve yarışma skoru değildir."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import goruntu_tespit, zincir_isle


PARCALAR = (
    ("shaft_1", 0, "shaft", "shaft_seat"),
    ("bearing_1", 1, "bearing", "bearing_seat"),
    ("washer_1", 2, "washer", "washer_seat"),
    ("circlip_1", 3, "circlip", "circlip_seat"),
    ("cover_1", 4, "cover", "cover_seat"),
)


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _parca(kimlik, sinif, ad, bolge, kutu, guven, bosluk=None):
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sinif,
        "class_name": ad,
        "bbox": kutu,
        "confidence": guven,
        "visibility": "VISIBLE",
        "gap_mm": bosluk,
        "evidence_id": "ev_{0}".format(kimlik),
    }


def _gozlem(nokta, zaman, bosluk, olay="OBSERVE"):
    parcalar = []
    for kayit in PARCALAR:
        parcalar.append(_parca(*kayit, [10, 10, 20, 20], 0.9, bosluk if kayit[0] == "bearing_1" else None))
    return {
        "schema_version": "1.3.0",
        "session_id": "session_temsil",
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": olay,
        "image": {"width": 320, "height": 320},
        "parts": parcalar,
    }


def _temsil_recete():
    recete = copy.deepcopy(_oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json"))
    recete["recipe_id"] = "temsil-calisma"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["verification"] = {
        "status": "VERIFIED",
        "sequence_verified": True,
        "dependencies_verified": True,
        "access_verified": True,
        "install_remove_verified": True,
        "tolerances_measured": True,
        "close_preconditions_verified": True,
    }
    recete["sequence"] = {"status": "VERIFIED", "part_ids": [kayit[0] for kayit in PARCALAR]}
    for kayit in recete["dependencies"]:
        kayit["status"] = "VERIFIED"
    for kayit in recete["close_preconditions"]:
        kayit["status"] = "VERIFIED"
    recete["geometry_requirements"][0]["status"] = "MEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = 0.5
    recete["geometry_requirements"][0]["comparator"] = "lte"
    recete["operations"].append({
        "action": "INSTALL",
        "part_id": "circlip_1",
        "region_id": "circlip_seat",
        "preconditions": [{"part_id": "washer_1", "assembly_state": "FULL"}],
        "transition": {"from_state": "MISSING", "to_state": "FULL"},
        "status": "REPRESENTATIVE",
    })
    return recete


def main():
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--kayit", type=Path, default=KOK / "kayitlar")
    ayristirici.add_argument("--goruntu", type=Path)
    ayristirici.add_argument("--model", type=Path, default=KOK / "model" / "v19_best.onnx")
    argumanlar = ayristirici.parse_args()
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    if uretim["verification"]["status"] != "UNVERIFIED":
        raise SystemExit("uretim_recetesi_degisti")
    tespit = None
    if argumanlar.goruntu:
        satirlar, gozlem = goruntu_tespit(
            argumanlar.model,
            KOK / "configs" / "vision.json",
            {
                "image_path": str(argumanlar.goruntu),
                "decision_point_id": "Y01",
                "source": "representative",
                "image": {
                    "width": 320,
                    "height": 320,
                    "path": "kutu-test-seti/goruntuler/p00_s16_0.jpg",
                },
                "session_id": "session_yolo",
                "event_type": "OBSERVE",
                "timestamp_ms": 1000,
                "frame_id": "1",
            },
        )
        tespit = satirlar
        paket = zincir_isle(uretim, gozlem, ortam="production", kayit_koku=argumanlar.kayit, tespit=tespit)
        print(json.dumps({
            "yol": "yolo_uretim",
            "risk": paket["karar"]["risk"],
            "error_codes": paket["karar"]["error_codes"],
            "kurtarma": paket["kurtarma"]["neden"],
            "fiziksel_basari": False,
        }, ensure_ascii=False))
        return
    recete = _temsil_recete()
    ilk = _gozlem("E02", 1000, 0.8)
    paket = zincir_isle(recete, ilk, ortam="test")
    sonraki = _gozlem("E02R", 2000, 0.4, "RECHECK")
    yeni = KararBaglanti(recete).karar(sonraki)
    paket = zincir_isle(
        recete,
        ilk,
        ortam="test",
        yeni_gozlemler=[sonraki],
        yeni_karar=yeni,
        kayit_koku=argumanlar.kayit,
    )
    print(json.dumps({
        "yol": "temsil_e02",
        "error_codes": paket["karar"]["error_codes"],
        "plan": None if paket["kurtarma"]["mesaj"] is None else paket["kurtarma"]["mesaj"]["status"],
        "uygulandi": paket["kurtarma"]["uygulandi"],
        "verify": None if paket["dogrulama"]["mesaj"] is None else paket["dogrulama"]["mesaj"]["result"],
        "gercek_basari": paket["dogrulama"]["gercek_basari"],
        "fiziksel_basari": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
'''

DOGRULA = '''"""Yerel uçtan uca paket doğrulaması. Ağırlık yayımlamaz. Kart ölçümü değildir."""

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
    "src/decision/karar.py",
    "src/decision/dama.py",
    "src/decision/adg.py",
    "src/decision/tespit.py",
    "src/recovery/mcra.py",
    "src/recovery/recover.py",
    "src/recovery/verify.py",
    "src/app.py",
    "src/core/zincir.py",
    "src/ui_server.py",
    "src/ui_feed.py",
    "ui/index.html",
    "ui/app.js",
    "src/evaluation/calistir_v13.py",
    "src/evaluation/runner.py",
    "configs/assembly_recipe.json",
    "configs/vision.json",
    "configs/edge_config.json",
    "configs/class_mapping.json",
    "schemas/observation.schema.json",
    "schemas/decision.schema.json",
    "schemas/recovery.schema.json",
    "schemas/verification.schema.json",
    "model/README.md",
    "OKU.txt",
    "calistir.py",
)


def _hata(kod):
    raise SystemExit(kod)


def _model_durumu():
    from core.init import UygulamaHatasi
    from vision.adapter import model_kapisi

    ayar = json.loads((KOK / "configs" / "edge_config.json").read_text(encoding="utf-8"))
    goreli = ayar.get("model", {}).get("path")
    if not isinstance(goreli, str) or not goreli:
        return "model_yok"
    yol = Path(goreli)
    if yol.is_absolute():
        _hata("model_yolu_mutlak")
    hedef = (KOK / yol).resolve()
    try:
        hedef.relative_to(KOK.resolve())
    except ValueError:
        _hata("model_yolu_paket_disi")
    try:
        model_kapisi(str(hedef))
    except UygulamaHatasi as exc:
        if getattr(exc, "kod", None) == "model_yok":
            return "model_yok"
        raise
    return "model_var"


def main():
    for goreli in GEREKLI:
        if not (KOK / goreli).is_file():
            _hata("eksik:" + goreli)
    for yol in KOK.rglob("*"):
        if yol.suffix.lower() in {".onnx", ".pt", ".pth"}:
            _hata("agirlik_var:" + yol.name)
    recete = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    if recete["verification"]["status"] != "UNVERIFIED":
        _hata("uretim_verified")
    if recete.get("production_plan_allowed") is not False:
        _hata("uretim_plani_acik")
    if recete["geometry_requirements"][0].get("tolerance_mm") is not None:
        _hata("tolerans_uyduruldu")
    vision = json.loads((KOK / "configs" / "vision.json").read_text(encoding="utf-8"))
    if vision.get("min_conf") != 0.5:
        _hata("esik_degisti")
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
    if paket["karar"]["producer"] != "decision_engine":
        _hata("karar_uretici")
    if paket["karar"]["error_codes"] != ["E02"]:
        _hata("e02_yok")
    plan = kurtar(temsil, paket["karar"], ortam="test")
    if plan.mesaj is None or plan.mesaj.get("status") != "PLAN_FOUND":
        _hata("plan_yok")
    if paket["kurtarma"]["uygulandi"] is not False:
        _hata("plan_uygulandi_gosterildi")
    uretim_gozlem = calistir._gozlem("P01", 1000, 0.4)
    uretim_paket = zincir_isle(recete, uretim_gozlem, ortam="production")
    if uretim_paket["karar"]["error_codes"]:
        _hata("uretim_kod_yazdi")
    if uretim_paket["kurtarma"]["neden"] != "uretim_kapisi":
        _hata("uretim_kapisi_kalkti")
    if uretim_paket["dogrulama"]["mesaj"] is not None:
        _hata("uretim_verify_acik")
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
    print("o1-uctan-uca dogrulandi")
    print("agirlik_yok")
    print(_model_durumu())
    print("uretim_kapisi_kapali")


if __name__ == "__main__":
    main()
'''


def main():
    if HEDEF.exists():
        shutil.rmtree(HEDEF)
    HEDEF.mkdir(parents=True)
    for ad in KOPYA_KLASOR:
        _kopyala_agac(TAKIM / ad, HEDEF / ad)
    for ad in KOPYA_DOSYA:
        kaynak = TAKIM / ad
        if kaynak.is_file():
            shutil.copy2(kaynak, HEDEF / ad)
    (HEDEF / "model").mkdir(parents=True, exist_ok=True)
    shutil.copy2(TAKIM / "model" / "README.md", HEDEF / "model" / "README.md")
    fixture = TAKIM / "tests" / "fixtures" / "assembly_recipe_mock.json"
    hedef_fixture = HEDEF / "tests" / "fixtures" / "assembly_recipe_mock.json"
    hedef_fixture.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(fixture, hedef_fixture)
    _lf_yaz(HEDEF / "OKU.txt", OKU)
    _lf_yaz(HEDEF / "calistir.py", CALISTIR)
    _lf_yaz(HEDEF / "dogrula.py", DOGRULA)
    _manifest(HEDEF)
    print(HEDEF)


if __name__ == "__main__":
    main()
