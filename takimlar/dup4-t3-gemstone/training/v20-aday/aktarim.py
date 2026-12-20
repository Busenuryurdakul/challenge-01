"""ONNX, CPU ve algoritma zinciri kontrolü. Ürün dosyasına ve kayda yazmaz."""

import copy
import hashlib
import json
import sys
import time
from pathlib import Path

import cv2
import onnxruntime as ort

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))

from app import GorselBaglanti, KararBaglanti
from core.zincir import zincir_isle
from vision.runtime import detect, session
from vision.v19_gozlem import V19Gozlem

ADAY = Path(__file__).resolve().parent
CIKTI = ADAY / "cikti"
TEST = (ADAY / "listeler" / "test.txt").read_text(encoding="utf-8").splitlines()
MODELLER = {
    "v19": KOK / "model" / "v19_best.onnx",
    "v20_pilot": KOK / "training" / "v20-pilot" / "cikti" / "v20_pilot_best.onnx",
    "v20_aday": CIKTI / "v20_aday_best.onnx",
}
V19_PT = "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013"
V19_ONNX = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def onnx_bilgi(yol):
    oturum = ort.InferenceSession(str(yol), providers=["CPUExecutionProvider"])
    girdi = oturum.get_inputs()[0]
    cikti = oturum.get_outputs()[0]
    return {
        "bayt": Path(yol).stat().st_size,
        "sha256": sha256(yol),
        "girdi": {"ad": girdi.name, "sekil": list(girdi.shape), "tip": girdi.type},
        "cikti": {"ad": cikti.name, "sekil": list(cikti.shape), "tip": cikti.type},
        "runtime_session": True,
    }


def cpu_olc():
    if len(TEST) != 120:
        raise SystemExit("test sayisi")
    kayit = {}
    for ad, yol in MODELLER.items():
        oturum = session(str(yol))
        sureler = []
        for goruntu_yol in TEST:
            goruntu = cv2.imread(goruntu_yol)
            detect(oturum, goruntu, 0.5)
            bas = time.perf_counter()
            detect(oturum, goruntu, 0.5)
            sureler.append((time.perf_counter() - bas) * 1000)
        sureler.sort()
        kayit[ad] = {
            "kare": len(sureler),
            "ortalama_ms": sum(sureler) / len(sureler),
            "p95_ms": sureler[max(0, int(len(sureler) * 0.95) - 1)],
            "cihaz": "cpu",
            "ortam": "ayni yerel onnxruntime ve vision.runtime.detect",
            "o1_olcumu": False,
            "tidl": False,
        }
        print(ad, round(kayit[ad]["ortalama_ms"], 2), round(kayit[ad]["p95_ms"], 2))
    return kayit


def zincir_bir(model, goruntu_yol, ayar, genislik, yukseklik):
    if isinstance(ayar, dict):
        gecici = CIKTI / "_zincir_ayar.json"
        gecici.write_text(json.dumps(ayar), encoding="utf-8")
        ayar = gecici
    gozlemci = V19Gozlem(str(model), str(ayar))
    bag = GorselBaglanti(gozlemci)
    cerceve = {
        "image_path": str(goruntu_yol),
        "path": str(goruntu_yol),
        "decision_point_id": "dp_v20_aday",
        "source": "representative",
        "image": {"width": genislik, "height": yukseklik, "path": str(goruntu_yol)},
        "session_id": "demo",
        "event_type": "OBSERVE",
        "timestamp_ms": 0,
        "frame_id": "0",
        "model": str(model),
    }
    gozlem = bag.gozlem(cerceve)
    recete = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    karar_bag = KararBaglanti(recete)
    karar = karar_bag.karar(gozlem)
    paket = zincir_isle(recete, gozlem, ortam="production")
    parcalar = []
    for parca in gozlem["parts"]:
        parcalar.append({
            "part_id": parca["part_id"],
            "class_name": parca["class_name"],
            "bbox": parca["bbox"],
            "confidence": parca["confidence"],
            "visibility": parca["visibility"],
            "gap_mm": parca["gap_mm"],
        })
    return {
        "kare": str(goruntu_yol),
        "boyut": [genislik, yukseklik],
        "schema_version": gozlem["schema_version"],
        "parcalar": parcalar,
        "kutu_sayisi": sum(1 for p in parcalar if p["bbox"] is not None),
        "gorunurluk": sorted({p["visibility"] for p in parcalar}),
        "karar_risk": karar.get("risk"),
        "error_codes": karar.get("error_codes"),
        "assembly": [p.get("assembly_state") for p in karar.get("parts", [])],
        "hazir": karar_bag.hazir(),
        "recete": recete["verification"]["status"],
        "production_plan_allowed": recete["production_plan_allowed"],
        "kurtarma_neden": paket["kurtarma"]["neden"],
        "kurtarma_uygulandi": paket["kurtarma"]["uygulandi"],
        "fiziksel_basari": paket["fiziksel_basari"],
        "adg_kenar": len(paket["adg"]["kenarlar"]),
    }


def zincir():
    urun_ayar = KOK / "configs" / "vision.json"
    urun = json.loads(urun_ayar.read_text(encoding="utf-8"))
    kutu = KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg"
    kutu_img = cv2.imread(str(kutu))
    sentetik = Path(TEST[0])
    sentetik_img = cv2.imread(str(sentetik))
    sonuc = {
        "urun_config_boyut": urun["size"],
        "urun_min_conf": urun["min_conf"],
        "kutu_320": zincir_bir(
            MODELLER["v20_aday"], kutu, urun_ayar, kutu_img.shape[1], kutu_img.shape[0]
        ),
    }
    try:
        zincir_bir(
            MODELLER["v20_aday"],
            sentetik,
            urun_ayar,
            sentetik_img.shape[1],
            sentetik_img.shape[0],
        )
        sonuc["sentetik_urun_config"] = {"uyumlu": True}
    except Exception as exc:
        sonuc["sentetik_urun_config"] = {
            "uyumlu": False,
            "neden": type(exc).__name__ + ": " + str(exc),
            "not": "Urun vision.json boyutu 320. 600 kare 640. Config yazilmadi.",
        }
    bellek = copy.deepcopy(urun)
    bellek["size"] = [sentetik_img.shape[1], sentetik_img.shape[0]]
    bellek["slots"] = {
        yuva: {"name": slot["name"], "roi": [0, 0, sentetik_img.shape[1], sentetik_img.shape[0]]}
        for yuva, slot in urun["slots"].items()
    }
    sonuc["sentetik_bellek_config"] = zincir_bir(
        MODELLER["v20_aday"],
        sentetik,
        bellek,
        sentetik_img.shape[1],
        sentetik_img.shape[0],
    )
    gecici = CIKTI / "_zincir_ayar.json"
    if gecici.exists():
        gecici.unlink()
    return sonuc


def main():
    if sha256(KOK / "model" / "v19_best.pt") != V19_PT:
        raise SystemExit("v19 pt degisti")
    if sha256(KOK / "model" / "v19_best.onnx") != V19_ONNX:
        raise SystemExit("v19 onnx degisti")
    rapor = {
        "sentetik": True,
        "fiziksel_test": False,
        "urun_modeli": False,
        "v19_pt_sha256": sha256(KOK / "model" / "v19_best.pt"),
        "v19_onnx_sha256": sha256(KOK / "model" / "v19_best.onnx"),
        "aday_pt_bayt": (CIKTI / "v20_aday_best.pt").stat().st_size,
        "aday_pt_sha256": sha256(CIKTI / "v20_aday_best.pt"),
        "onnx": {ad: onnx_bilgi(yol) for ad, yol in MODELLER.items()},
        "cpu": cpu_olc(),
        "zincir": zincir(),
    }
    for ad, bilgi in rapor["onnx"].items():
        if bilgi["girdi"]["sekil"] != [1, 3, 320, 320] or bilgi["cikti"]["sekil"] != [1, 9, 2100]:
            raise SystemExit("onnx sekil " + ad)
        session(str(MODELLER[ad]))
    (CIKTI / "aktarim.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("aktarim", CIKTI / "aktarim.json")


if __name__ == "__main__":
    main()
