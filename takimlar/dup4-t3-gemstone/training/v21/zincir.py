"""ONNX uyumu, CPU suresi ve algoritma zinciri. Urun dosyasina yazmaz."""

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

V21 = Path(__file__).resolve().parent
CIKTI = V21 / "cikti"
TEST = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test"
)
MODELLER = {
    "v19": KOK / "model" / "v19_best.onnx",
    "v20_aday": KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx",
    "v21": CIKTI / "v21_best.onnx",
}
V19_PT = "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013"
V19_ONNX = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"
V20_PT = "74084221cd3f0ed2496fa77dae6ca01dce7a28e0f091a63720bf9ebd2d3b1ae9"
V20_ONNX = "97137f40772eba10a0dff8def306157e2f6db0f6ef2bfb2404e3110e76d8d275"
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
KARELER = {
    "kutu": KOK / "kutu-test-seti" / "goruntuler" / "p00_s16_0.jpg",
    "sentetik640": Path(
        r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri\images\test\dogru_montaj_o20_T01.jpg"
    ),
    "ornek110": Path(
        r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\ornek110\images\test\duzeltme_08_once.jpg"
    ),
}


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
    }


def cpu_olc():
    yollar = sorted(p for p in TEST.iterdir() if p.suffix.lower() == ".jpg")
    if len(yollar) != 120:
        raise SystemExit("test sayisi")
    kayit = {}
    for ad, yol in MODELLER.items():
        oturum = session(str(yol))
        sureler = []
        for goruntu_yol in yollar:
            goruntu = cv2.imread(str(goruntu_yol))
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
            "o1_olcumu": False,
            "tidl": False,
        }
        print(ad, round(kayit[ad]["ortalama_ms"], 2), round(kayit[ad]["p95_ms"], 2))
    return kayit


def onnx_kutular(model, yol):
    img = cv2.imread(str(yol))
    oturum = session(str(model))
    return [
        {"name": d["name"], "bbox": d["bbox"], "confidence": d["confidence"]}
        for d in detect(oturum, img, 0.5)
    ]


def zincir_bir(model, goruntu_yol):
    img = cv2.imread(str(goruntu_yol))
    gozlem = GorselBaglanti(V19Gozlem(str(model), str(KOK / "configs" / "vision.json"))).gozlem({
        "image_path": str(goruntu_yol),
        "decision_point_id": "dp_v21",
        "source": "representative",
        "image": {"width": img.shape[1], "height": img.shape[0], "path": str(goruntu_yol)},
        "session_id": "demo",
        "event_type": "OBSERVE",
        "timestamp_ms": 0,
        "frame_id": "0",
        "model": str(model),
    })
    recete = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    karar_bag = KararBaglanti(recete)
    karar = karar_bag.karar(gozlem)
    paket = zincir_isle(recete, gozlem, ortam="production")
    return {
        "kaynak": [img.shape[1], img.shape[0]],
        "schema_version": gozlem["schema_version"],
        "parcalar": [
            {
                "part_id": p["part_id"],
                "bbox": p["bbox"],
                "confidence": p["confidence"],
                "visibility": p["visibility"],
                "gap_mm": p["gap_mm"],
            }
            for p in gozlem["parts"]
        ],
        "kutu_sayisi": sum(1 for p in gozlem["parts"] if p["bbox"] is not None),
        "risk": karar.get("risk"),
        "hazir": karar_bag.hazir(),
        "recete": recete["verification"]["status"],
        "production_plan_allowed": recete["production_plan_allowed"],
        "kurtarma_uygulandi": paket["kurtarma"]["uygulandi"],
        "fiziksel_basari": paket["fiziksel_basari"],
    }


def main():
    if sha256(KOK / "model" / "v19_best.pt") != V19_PT or sha256(KOK / "model" / "v19_best.onnx") != V19_ONNX:
        raise SystemExit("v19 degisti")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt") != V20_PT:
        raise SystemExit("v20 pt degisti")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx") != V20_ONNX:
        raise SystemExit("v20 onnx degisti")
    onnx = {ad: onnx_bilgi(yol) for ad, yol in MODELLER.items()}
    for ad, bilgi in onnx.items():
        if bilgi["girdi"]["sekil"] != [1, 3, 320, 320] or bilgi["cikti"]["sekil"] != [1, 9, 2100]:
            raise SystemExit("onnx sekil " + ad)
    onnx_kare = {}
    for ad, yol in KARELER.items():
        onnx_kare[ad] = {model: onnx_kutular(MODELLER[model], yol) for model in MODELLER}
        print(ad, {model: [k["name"] for k in onnx_kare[ad][model]] for model in MODELLER})
    rapor = {
        "urun_modeli": False,
        "fiziksel_test": False,
        "v19_pt_sha256": sha256(KOK / "model" / "v19_best.pt"),
        "v19_onnx_sha256": sha256(KOK / "model" / "v19_best.onnx"),
        "v20_pt_sha256": sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt"),
        "v20_onnx_sha256": sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx"),
        "v21_pt_bayt": (CIKTI / "v21_best.pt").stat().st_size,
        "v21_pt_sha256": sha256(CIKTI / "v21_best.pt"),
        "onnx": onnx,
        "onnx_kare": onnx_kare,
        "cpu": cpu_olc(),
        "zincir": {
            "kutu_320": zincir_bir(MODELLER["v21"], KARELER["kutu"]),
            "sentetik_640": zincir_bir(MODELLER["v21"], KARELER["sentetik640"]),
        },
        "config_size": json.loads((KOK / "configs" / "vision.json").read_text(encoding="utf-8"))["size"],
        "calibration": json.loads((KOK / "configs" / "vision.json").read_text(encoding="utf-8"))["calibration"],
    }
    (CIKTI / "zincir.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("zincir", rapor["zincir"]["sentetik_640"]["kutu_sayisi"], rapor["zincir"]["kutu_320"]["kutu_sayisi"])


if __name__ == "__main__":
    main()
