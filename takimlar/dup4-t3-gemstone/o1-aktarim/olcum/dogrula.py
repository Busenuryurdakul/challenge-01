"""Paket, model, etiket, Linux/ARM ve bağımlılık denetimi. Kart sonucu yazmaz."""

from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "olcum"))
sys.path.insert(0, str(KOK / "src"))

from ortak import (  # noqa: E402
    BEKLENEN_CIKIS,
    BEKLENEN_GIRIS,
    MODEL_SHA256,
    SINIFLAR,
    goruntuleri_listele,
    kart_izi,
)

YASAK_IKILI = {".dll", ".pyd", ".exe", ".so"}
GEREKLI_MODULLER = ("numpy", "cv2", "onnxruntime")


def _sha256(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def _sozdizimi(yol):
    kaynak = Path(yol).read_text(encoding="utf-8")
    ast.parse(kaynak, filename=str(yol), feature_version=(3, 10))


def _model_sekil(model):
    try:
        import onnxruntime as ort
    except ImportError:
        return {"durum": "ATLANDI", "neden": "onnxruntime_yok"}
    oturum = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
    girdiler = [{"ad": uc.name, "sekil": list(uc.shape), "tur": uc.type} for uc in oturum.get_inputs()]
    ciktilar = [{"ad": uc.name, "sekil": list(uc.shape), "tur": uc.type} for uc in oturum.get_outputs()]
    giris_ok = len(girdiler) == 1 and girdiler[0]["sekil"] == BEKLENEN_GIRIS
    cikis_ok = len(ciktilar) == 1 and ciktilar[0]["sekil"] == BEKLENEN_CIKIS
    return {
        "durum": "OK" if giris_ok and cikis_ok else "HATA",
        "girdiler": girdiler,
        "ciktilar": ciktilar,
        "giris_ok": giris_ok,
        "cikis_ok": cikis_ok,
        "saglayicilar": list(oturum.get_providers()),
    }


def _bagimlilik():
    bulunan = {}
    for ad in GEREKLI_MODULLER:
        try:
            modul = __import__(ad)
            bulunan[ad] = getattr(modul, "__version__", "var")
        except ImportError:
            bulunan[ad] = None
    return bulunan


def _linux_arm_uyumu():
    sorunlar = []
    for yol in sorted(KOK.rglob("*")):
        if not yol.is_file():
            continue
        if yol.suffix.lower() in YASAK_IKILI:
            sorunlar.append("ikili_dosya:{0}".format(yol.relative_to(KOK).as_posix()))
        if yol.suffix in {".py", ".sh"}:
            ham = yol.read_bytes()
            if b"\r\n" in ham:
                sorunlar.append("crlf:{0}".format(yol.relative_to(KOK).as_posix()))
            if yol.suffix == ".py":
                try:
                    _sozdizimi(yol)
                except SyntaxError as exc:
                    sorunlar.append("sozdizimi:{0}:{1}".format(yol.name, exc.msg))
        if yol.suffix == ".sh":
            ilk = yol.read_text(encoding="utf-8").splitlines()[:1]
            if not ilk or not ilk[0].startswith("#!"):
                sorunlar.append("shebang_yok:{0}".format(yol.name))
    return sorunlar


def denetle():
    hatalar = []
    model = KOK / "model" / "v19_best.onnx"
    if not model.is_file():
        hatalar.append("v19_onnx_yok")
        ozet = None
    else:
        ozet = _sha256(model)
        if ozet != MODEL_SHA256:
            hatalar.append("v19_sha256_uyusmuyor")
    try:
        ornekler, etiket_kok = goruntuleri_listele(KOK / "test-seti")
        siniflar = set()
        for yol in ornekler:
            for satir in (etiket_kok / (yol.stem + ".txt")).read_text(encoding="utf-8").splitlines():
                if satir.strip():
                    siniflar.add(SINIFLAR[int(satir.split()[0])])
        if set(SINIFLAR) - siniflar:
            hatalar.append("temsil_sinif_eksik")
    except SystemExit as exc:
        hatalar.append(str(exc))
        ornekler = []
        siniflar = set()
    kalibrasyon = sorted(
        yol
        for yol in (KOK / "kalibrasyon").glob("*")
        if yol.is_file() and yol.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )
    if len(kalibrasyon) < 20:
        hatalar.append("kalibrasyon_20_alti")
    uyum = _linux_arm_uyumu()
    hatalar.extend(uyum)
    sekil = _model_sekil(model) if model.is_file() else {"durum": "MODEL_YOK"}
    if sekil.get("durum") == "HATA":
        hatalar.append("model_sekil")
    bagimlilik = _bagimlilik()
    iz = kart_izi()
    rapor = {
        "paket": str(KOK),
        "model_var": model.is_file(),
        "model_sha256": ozet,
        "model_sha256_beklenen": MODEL_SHA256,
        "model_sekil": sekil,
        "test_goruntu": len(ornekler),
        "test_siniflar": sorted(siniflar),
        "kalibrasyon": len(kalibrasyon),
        "linux_arm_sorunlari": uyum,
        "bagimlilik": bagimlilik,
        "pip_onnxruntime_kurulmaz": True,
        "kart": iz,
        "o1_olcumu": False,
        "kart_sonucu": None,
        "hatalar": hatalar,
        "gecti": not hatalar,
    }
    return rapor


def main():
    rapor = denetle()
    cikti = KOK / "sonuclar"
    cikti.mkdir(parents=True, exist_ok=True)
    yol = cikti / "paket_dogrulama.json"
    yol.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rapor, ensure_ascii=False, indent=2))
    if not rapor["gecti"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
