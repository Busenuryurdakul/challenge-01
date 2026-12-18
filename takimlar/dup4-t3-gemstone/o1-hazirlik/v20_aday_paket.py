"""V20 O1 aday paketini kurar. o1-uctan-uca ve o1-aktarim değişmez. Ağırlık kopyalanmaz."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

TAKIM = Path(__file__).resolve().parents[1]
HEDEF = TAKIM / "o1-v20-aday"
ESKI_UCTAN = TAKIM / "o1-uctan-uca"
YASAK_UZANTI = {".onnx", ".pt", ".pth", ".engine"}
KOPYA_KLASOR = ("src", "ui", "configs", "schemas", "examples", "edge")
KOPYA_DOSYA = ("requirements.txt", "apt.txt", "LICENSE", "THIRD_PARTY_NOTICES.md")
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
        if not yol.is_file() or yol.name == "MANIFEST.sha256":
            continue
        ozet = hashlib.sha256(yol.read_bytes()).hexdigest()
        satirlar.append("{0}  {1}".format(ozet, yol.relative_to(kok).as_posix()))
    _lf_yaz(kok / "MANIFEST.sha256", "\n".join(satirlar) + "\n")


OKU = """DUP4 T3 GEMSTONE O1 V20 aday paketi.

Bu paket o1-uctan-uca ve o1-aktarim yerine geçmez. Eski paketler silinmedi.
Ürün modeli kendiliğinden değişmez. V19 yedek yoldur. V21 arşiv adayıdır.

Kapsam:
- güncel adapter ve ROI dönüşümü
- YOLO kaçırması ile boş yuva kanıtı ayrımı
- karar motoru, DAMA, ADG
- MCRA, Recover, Verify
- değerlendirme çalıştırıcısı
- aday yapılandırması configs/v20_aday.json

Ağırlık:
V20 .onnx ve .pt lisans kararı verilmeden bu pakete konmaz.
Yerel aday yolu training/v20-aday/cikti/v20_aday_best.onnx olur.
Dosya yokken görüntü kapısı model_yok verir.
Bu paket herkese açık ağırlık yayını değildir.

Üretim:
configs/assembly_recipe.json UNVERIFIED kalır. production_plan_allowed false kalır.
calibration null kalır. tolerance_mm null kalır.

Yerel doğrulama:
    py -3 dogrula.py

Temsilî zincir:
    py -3 calistir.py --kayit kayitlar

O1 CPU adımları: CPU.md
O1 TIDL adımları: TIDL.md

Kart FPS, TIDL başarısı, fiziksel montaj ve yarışma skoru bu paketle üretilmez.
"""

CPU = """# O1 CPU test adımları

Bu liste kartta yapılacak CPU işini ayırır. Bu makinede yeni kart oturumu yoktur.
Komutların bu belgede durması FPS, P95, RAM veya fiziksel başarı değildir.

1. Paketi karta kopyala. `.onnx` / `.pt` bu pakette yoktur.
2. `source /opt/t3-edgeai-env` yalnız kartta.
3. `python3 dogrula.py` paket içeriğini ve kapıları kontrol eder.
4. Model kapısı dosya yokken `model_yok` vermelidir.
5. Yerel aday ağırlık ayrıca ve lisans kararıyla karta alınırsa yol `training/v20-aday/cikti/v20_aday_best.onnx` olur. Bu depo o dosyayı yayımlamaz.
6. CPU çıkarımı `CPUExecutionProvider` ile denenir. TIDL bu adımda açılmaz.
7. `configs/v20_aday.json` aday ayarıdır. `configs/vision.json` ürün ayarı olarak kalır.
8. `configs/assembly_recipe.json` UNVERIFIED kalır. Üretim planı kurulmaz.
9. Kalibrasyon yokken `gap_mm` null kalır.
10. Ölçülen FPS, P95 ve RAM ayrı karta yazılır. Bu dosya sayı taşımaz.
"""

TIDL = """# O1 TIDL test adımları

Bu liste TIDL işini CPU kaydından ayırır. TIDL bu makinede çalıştırılmadı.
`tidl_dogrulandi` false kalır. Sağlayıcı adı listede görünse de hızlandırma `NOT_TESTED` kalır.

1. CPU adımları bitmeden TIDL derlemesi başlatılmaz.
2. Kartta `python3 -c "import onnxruntime as ort; print(ort.get_available_providers())"` ile liste okunur. Bu satır hızlandırma ölçümü değildir.
3. `TIDLExecutionProvider` yoksa derleme başlatılmaz.
4. `TIDL_TOOLS_PATH` ve model dosyası yoksa derleme başlatılmaz.
5. Derleme `src/vision/runtime.py` içindeki `compile` kapısından geçer. Başarı yazılmaz.
6. TIDL çıkarımı ayrı oturumdur. CPU süresi TIDL süresi yerine yazılmaz.
7. Ağırlık AGPL-3.0 dağıtımı kapanmadan yayımlanmaz.
8. TIDL sonucu, kart ölçümü olmadan rapora yazılmaz.
"""

CALISTIR = '''"""Temsilî V20 aday zinciri. Fiziksel başarı ve yarışma skoru değildir."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK / "src"))

from app import KararBaglanti
from core.zincir import zincir_isle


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
    argumanlar = ayristirici.parse_args()
    uretim = _oku(KOK / "configs" / "assembly_recipe.json")
    if uretim["verification"]["status"] != "UNVERIFIED":
        raise SystemExit("uretim_recetesi_degisti")
    recete = _temsil_recete()
    ilk = _gozlem("E02", 1000, 0.8)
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
        "aday": "v20",
        "error_codes": paket["karar"]["error_codes"],
        "plan": None if paket["kurtarma"]["mesaj"] is None else paket["kurtarma"]["mesaj"]["status"],
        "uygulandi": paket["kurtarma"]["uygulandi"],
        "verify": None if paket["dogrulama"]["mesaj"] is None else paket["dogrulama"]["mesaj"]["result"],
        "fiziksel_basari": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
'''

DOGRULA = '''"""V20 aday paket doğrulaması. Ağırlık yayımlamaz. Kart ölçümü değildir."""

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
'''


def main():
    if not ESKI_UCTAN.is_dir():
        raise SystemExit("o1-uctan-uca yok; eski paket korunmali")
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
    _lf_yaz(HEDEF / "CPU.md", CPU)
    _lf_yaz(HEDEF / "TIDL.md", TIDL)
    _lf_yaz(HEDEF / "calistir.py", CALISTIR)
    _lf_yaz(HEDEF / "dogrula.py", DOGRULA)
    _manifest(HEDEF)
    print(HEDEF)


if __name__ == "__main__":
    main()
