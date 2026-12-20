"""V19, V20 ve V21 ayni sirali sentetik oturumlarda olculur.

Yeni egitim yoktur. Urun modeli, recete, esik ve arayuz degismez.
Gercek montaj oturumu yoktur. Sonuc yarisma skoru ve fiziksel dogrulama degildir.
"""

from __future__ import annotations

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

from core.zincir import goruntu_tespit, zincir_isle
from decision.karar import karar_uret
from vision.runtime import detect, session

SECIM = Path(__file__).resolve().parent
CIKTI = SECIM / "cikti"
VERI = Path(
    r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri"
)
ADLAR = ["shaft", "bearing", "washer", "circlip", "cover"]
YUVA = {"shaft": "S1", "bearing": "B1", "washer": "W1", "circlip": "C1", "cover": "K1"}
PARCA = {
    "shaft": "shaft_1",
    "bearing": "bearing_1",
    "washer": "washer_1",
    "circlip": "circlip_1",
    "cover": "cover_1",
}
MODELLER = {
    "v19": {
        "onnx": KOK / "model" / "v19_best.onnx",
        "ayar": SECIM / "ayar" / "v19.json",
    },
    "v20": {
        "onnx": KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx",
        "ayar": SECIM / "ayar" / "v20.json",
    },
    "v21": {
        "onnx": KOK / "training" / "v21" / "cikti" / "v21_best.onnx",
        "ayar": SECIM / "ayar" / "v21.json",
    },
}
HASH = {
    "v19_pt": "54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013",
    "v19_onnx": "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d",
    "v20_pt": "74084221cd3f0ed2496fa77dae6ca01dce7a28e0f091a63720bf9ebd2d3b1ae9",
    "v20_onnx": "97137f40772eba10a0dff8def306157e2f6db0f6ef2bfb2404e3110e76d8d275",
    "v21_onnx": "b7e9901313a286e540539eb8ac3c16bbdcb5f52245c40d3f5cf38cb034d527ca",
}


def sha256(yol):
    ozet = hashlib.sha256()
    with Path(yol).open("rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            ozet.update(parca)
    return ozet.hexdigest()


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    kesisim = max(0, x2 - x1) * max(0, y2 - y1)
    alan = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - kesisim
    return kesisim / alan if alan else 0.0


def etiket_kutulari(yol, w, h):
    kutular = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            continue
        sinif, cx, cy, bw, bh = satir.split()
        sinif, cx, cy, bw, bh = int(sinif), float(cx), float(cy), float(bw), float(bh)
        kutular.append({
            "sinif": sinif,
            "kutu": ((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h),
        })
    return kutular


def esle(dogru, tahmin):
    aday = []
    for i, g in enumerate(dogru):
        for j, p in enumerate(tahmin):
            if g["sinif"] == p["sinif"] and iou(g["kutu"], p["kutu"]) >= 0.5:
                aday.append((-iou(g["kutu"], p["kutu"]), i, j))
    aday.sort()
    kg, kp = set(), set()
    for _, i, j in aday:
        if i not in kg and j not in kp:
            kg.add(i)
            kp.add(j)
    return kg, kp


def temsil_recete():
    recete = json.loads((KOK / "tests" / "fixtures" / "assembly_recipe_mock.json").read_text(encoding="utf-8"))
    recete["recipe_id"] = "model-secim-temsil"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["description"] = "Model secimi icin temsilî recete. Fiziksel olcum ve uretim izni degildir."
    recete["verification"] = {
        "status": "VERIFIED",
        "sequence_verified": True,
        "dependencies_verified": True,
        "access_verified": True,
        "install_remove_verified": True,
        "tolerances_measured": False,
        "close_preconditions_verified": True,
    }
    recete["sequence"] = {
        "status": "VERIFIED",
        "part_ids": ["shaft_1", "bearing_1", "washer_1", "circlip_1", "cover_1"],
    }
    for kayit in recete["dependencies"]:
        kayit["status"] = "VERIFIED"
    for kayit in recete["close_preconditions"]:
        kayit["status"] = "VERIFIED"
    recete["geometry_requirements"][0]["status"] = "UNMEASURED"
    recete["geometry_requirements"][0]["tolerance_mm"] = None
    recete["geometry_requirements"][0]["comparator"] = None
    if not any(islem.get("part_id") == "circlip_1" and islem.get("action") == "INSTALL" for islem in recete["operations"]):
        recete["operations"].append({
            "action": "INSTALL",
            "part_id": "circlip_1",
            "region_id": "circlip_seat",
            "preconditions": [{"part_id": "washer_1", "assembly_state": "FULL"}],
            "transition": {"from_state": "MISSING", "to_state": "FULL"},
            "status": "REPRESENTATIVE",
        })
    recete["operations"].append({
        "action": "REMOVE",
        "part_id": "cover_1",
        "region_id": "cover_seat",
        "preconditions": [],
        "transition": {"from_state": "FULL", "to_state": "MISSING"},
        "status": "REPRESENTATIVE",
    })
    return recete


def beklenen_kodlar(kayit, olay):
    beklenen = set(kayit["beklenen_sinif"])
    kodlar = set()
    for sinif, ad in enumerate(ADLAR):
        if sinif not in beklenen:
            kodlar.add(("E01", PARCA[ad]))
    sira = [0, 1, 2, 3, 4]
    for i, sonra in enumerate(sira):
        if sonra not in beklenen:
            continue
        for once in sira[:i]:
            if once not in beklenen:
                kodlar.add(("E03", PARCA[ADLAR[sonra]]))
                break
    if olay == "CLOSE" and 4 in beklenen and any(sinif not in beklenen for sinif in (0, 1, 2, 3)):
        kodlar.add(("E04", "cover_1"))
    return kodlar


def micro(ciftler):
    tp = fp = fn = 0
    for gercek, tahmin in ciftler:
        tp += len(gercek & tahmin)
        fp += len(tahmin - gercek)
        fn += len(gercek - tahmin)
    payda = 2 * tp + fp + fn
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "micro_f1": 0.0 if payda == 0 else 2 * tp / payda,
        "nokta": len(ciftler),
    }


def onnx_bilgi(yol):
    oturum = ort.InferenceSession(str(yol), providers=["CPUExecutionProvider"])
    girdi = oturum.get_inputs()[0]
    cikti = oturum.get_outputs()[0]
    return {
        "bayt": Path(yol).stat().st_size,
        "sha256": sha256(yol),
        "girdi": list(girdi.shape),
        "cikti": list(cikti.shape),
        "uyumlu": list(girdi.shape) == [1, 3, 320, 320] and list(cikti.shape) == [1, 9, 2100],
    }


def kareler():
    kayitlar = json.loads((VERI / "manifest.json").read_text(encoding="utf-8"))["kare"]
    test = [k for k in kayitlar if k["bolum"] == "test"]
    oturumlar = {}
    for kayit in test:
        oturumlar.setdefault(kayit["oturum"], []).append(kayit)
    for oturum in oturumlar:
        oturumlar[oturum].sort(key=lambda k: k["zaman"])
    if len(test) != 120 or len(oturumlar) != 30:
        raise SystemExit("oturum sayisi")
    return oturumlar


def cerceve(kayit, model, oturum, zaman, gorunur, olay):
    yol = VERI / kayit["dosya"]
    img = cv2.imread(str(yol))
    govde = {
        "image_path": str(yol),
        "decision_point_id": kayit["zaman"],
        "source": "representative",
        "image": {"width": int(img.shape[1]), "height": int(img.shape[0]), "path": str(yol)},
        "session_id": oturum,
        "event_type": olay,
        "timestamp_ms": zaman,
        "frame_id": kayit["zaman"],
        "model": str(model),
    }
    if gorunur is not None:
        govde["visibility"] = gorunur
    return govde, img


def tespit_olc(model_yol, oturumlar):
    oturum = session(str(model_yol))
    tp = fp = fn = 0
    sinif = {ad: {"tp": 0, "fp": 0, "fn": 0} for ad in ADLAR}
    eksik = {"washer": {"dogru": 0, "toplam": 0}, "circlip": {"dogru": 0, "toplam": 0}}
    dogru_alarm = {"yanlis": 0, "toplam": 0}
    for kayitlar in oturumlar.values():
        for kayit in kayitlar:
            yol = VERI / kayit["dosya"]
            img = cv2.imread(str(yol))
            h, w = img.shape[:2]
            dogru = etiket_kutulari(VERI / kayit["etiket"], w, h)
            tahmin = [{"sinif": ADLAR.index(d["name"]), "kutu": tuple(d["bbox"])} for d in detect(oturum, img, 0.5)]
            kg, kp = esle(dogru, tahmin)
            tp += len(kg)
            fn += len(dogru) - len(kg)
            fp += len(tahmin) - len(kp)
            for i in kg:
                sinif[ADLAR[dogru[i]["sinif"]]]["tp"] += 1
            for i, g in enumerate(dogru):
                if i not in kg:
                    sinif[ADLAR[g["sinif"]]]["fn"] += 1
            for j, p in enumerate(tahmin):
                if j not in kp:
                    sinif[ADLAR[p["sinif"]]]["fp"] += 1
            gorulen = {p["sinif"] for p in tahmin}
            beklenen = set(kayit["beklenen_sinif"])
            if 2 not in beklenen:
                eksik["washer"]["toplam"] += 1
                if 2 not in gorulen:
                    eksik["washer"]["dogru"] += 1
            if 3 not in beklenen:
                eksik["circlip"]["toplam"] += 1
                if 3 not in gorulen:
                    eksik["circlip"]["dogru"] += 1
            if kayit["aile"] == "dogru_montaj":
                dogru_alarm["toplam"] += 1
                if gorulen != {0, 1, 2, 3, 4} or len(tahmin) != 5:
                    dogru_alarm["yanlis"] += 1
    for ad in ADLAR:
        s = sinif[ad]
        p = s["tp"] / (s["tp"] + s["fp"]) if s["tp"] + s["fp"] else 0.0
        r = s["tp"] / (s["tp"] + s["fn"]) if s["tp"] + s["fn"] else 0.0
        s["precision"] = p
        s["recall"] = r
        s["f1"] = 0.0 if p + r == 0 else 2 * p * r / (p + r)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {
        "precision": p,
        "recall": r,
        "f1": 0.0 if p + r == 0 else 2 * p * r / (p + r),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "sinif": sinif,
        "eksik_pul": eksik["washer"],
        "eksik_segman": eksik["circlip"],
        "dogru_montaj_yanlis_alarm": dogru_alarm,
    }


def zincir_olc(model_ad, model, ayar, oturumlar, recete, ortam, gorunur_mu):
    gorunur = {yuva: "VISIBLE" for yuva in YUVA.values()} if gorunur_mu else None
    unknown = 0
    parca_n = 0
    unverified = 0
    karar_n = 0
    plan_gerek = 0
    plan_var = 0
    verify_gerek = 0
    verify_ok = 0
    ciftler = []
    sureler = []
    zincir_alarm = {"yanlis": 0, "toplam": 0}
    for oturum_id, kayitlar in oturumlar.items():
        hafiza = None
        kayit_kare = []
        for sira, kayit in enumerate(kayitlar):
            olay = "OBSERVE"
            zaman = (sira + 1) * 1000
            govde, _img = cerceve(kayit, model, model_ad + "-" + oturum_id, zaman, gorunur, olay)
            bas = time.perf_counter()
            _satir, gozlem = goruntu_tespit(str(model), str(ayar), govde)
            paket = zincir_isle(recete, gozlem, ortam=ortam, hafiza=hafiza)
            sureler.append((time.perf_counter() - bas) * 1000)
            hafiza, _karar = karar_uret(recete, gozlem, hafiza)
            karar = paket["karar"]
            for parca in gozlem["parts"]:
                parca_n += 1
                if parca["visibility"] == "UNKNOWN":
                    unknown += 1
            karar_n += 1
            if karar["risk"] == "UNVERIFIED":
                unverified += 1
            tahmin = {(kod, bulgu["part_id"]) for bulgu in karar["findings"] for kod in [bulgu["error_code"]]}
            gercek = beklenen_kodlar(kayit, olay)
            ciftler.append((gercek, tahmin))
            if gercek:
                plan_gerek += 1
                if (paket["kurtarma"]["mesaj"] or {}).get("status") == "PLAN_FOUND":
                    plan_var += 1
            if kayit["aile"] == "dogru_montaj":
                zincir_alarm["toplam"] += 1
                if karar["error_codes"]:
                    zincir_alarm["yanlis"] += 1
            kayit_kare.append({"kayit": kayit, "gozlem": gozlem, "paket": paket, "zaman": zaman, "olay": olay})
        t02 = next(k for k in kayit_kare if k["kayit"]["zaman"] == "T02")
        t04 = next(k for k in kayit_kare if k["kayit"]["zaman"] == "T04")
        if (t02["paket"]["kurtarma"]["mesaj"] or {}).get("status") == "PLAN_FOUND":
            verify_gerek += 1
            dogrulama = zincir_isle(
                recete,
                t02["gozlem"],
                ortam=ortam,
                yeni_gozlemler=[t04["gozlem"]],
                yeni_karar=t04["paket"]["karar"],
            )
            mesaj = (dogrulama.get("dogrulama") or {}).get("mesaj") or {}
            if mesaj.get("result") == "SUCCESS":
                verify_ok += 1
    sureler.sort()
    return {
        "unknown_oran": unknown / parca_n if parca_n else 0.0,
        "unverified_oran": unverified / karar_n if karar_n else 0.0,
        "micro": micro(ciftler),
        "plan": {"gerek": plan_gerek, "plan_found": plan_var, "oran": plan_var / plan_gerek if plan_gerek else 0.0},
        "verify": {"gerek": verify_gerek, "success": verify_ok, "oran": verify_ok / verify_gerek if verify_gerek else 0.0},
        "dogru_montaj_karar_alarm": zincir_alarm,
        "cpu_zincir_ortalama_ms": sum(sureler) / len(sureler),
        "cpu_zincir_p95_ms": sureler[max(0, int(len(sureler) * 0.95) - 1)],
        "kare": karar_n,
    }


def e04_olc(model_ad, model, ayar, oturumlar, recete):
    gorunur = {yuva: "VISIBLE" for yuva in YUVA.values()}
    dogru = 0
    toplam = 0
    for oturum_id, kayitlar in oturumlar.items():
        for kayit in kayitlar:
            if kayit["aile"] != "erken_kapatma" or kayit["zaman"] not in ("T01", "T02"):
                continue
            toplam += 1
            govde, _img = cerceve(
                kayit,
                model,
                model_ad + "-e04-" + oturum_id + "-" + kayit["zaman"],
                1000,
                gorunur,
                "CLOSE",
            )
            _satir, gozlem = goruntu_tespit(str(model), str(ayar), govde)
            paket = zincir_isle(recete, gozlem, ortam="test")
            if "E04" in paket["karar"]["error_codes"]:
                dogru += 1
    return {"nokta": toplam, "e04": dogru, "oran": dogru / toplam if toplam else 0.0}


def cpu_tespit(model_yol, oturumlar):
    oturum = session(str(model_yol))
    yollar = [VERI / kayit["dosya"] for kayitlar in oturumlar.values() for kayit in kayitlar]
    for yol in yollar[:4]:
        detect(oturum, cv2.imread(str(yol)), 0.5)
    sureler = []
    for yol in yollar:
        img = cv2.imread(str(yol))
        bas = time.perf_counter()
        detect(oturum, img, 0.5)
        sureler.append((time.perf_counter() - bas) * 1000)
    sureler.sort()
    return {
        "ortalama_ms": sum(sureler) / len(sureler),
        "p95_ms": sureler[max(0, int(len(sureler) * 0.95) - 1)],
        "kare": len(sureler),
        "o1_olcumu": False,
        "tidl": False,
    }


def main():
    if sha256(KOK / "model" / "v19_best.pt") != HASH["v19_pt"]:
        raise SystemExit("v19 pt")
    if sha256(KOK / "model" / "v19_best.onnx") != HASH["v19_onnx"]:
        raise SystemExit("v19 onnx")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.pt") != HASH["v20_pt"]:
        raise SystemExit("v20 pt")
    if sha256(KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx") != HASH["v20_onnx"]:
        raise SystemExit("v20 onnx")
    if sha256(KOK / "training" / "v21" / "cikti" / "v21_best.onnx") != HASH["v21_onnx"]:
        raise SystemExit("v21 onnx")
    urun = json.loads((KOK / "configs" / "assembly_recipe.json").read_text(encoding="utf-8"))
    temsil = temsil_recete()
    oturumlar = kareler()
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "temsil_recete.json").write_text(json.dumps(temsil, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rapor = {
        "fiziksel_veri": False,
        "physical_data_collected": False,
        "sentetik": True,
        "resmi_micro_f1": False,
        "model_seciminde_kullanilmadi": True,
        "oturum": 30,
        "kare": 120,
        "esik": 0.5,
        "uretim_recetesi_degisti": False,
        "urun_modeli_degisti": False,
        "modeller": {},
    }
    for ad, bilgi in MODELLER.items():
        print("olcum", ad)
        onnx = onnx_bilgi(bilgi["onnx"])
        if not onnx["uyumlu"]:
            raise SystemExit("onnx " + ad)
        tespit = tespit_olc(bilgi["onnx"], oturumlar)
        uretim = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, urun, "production", False)
        temsil_urun_gorunum = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil, "test", False)
        temsil_visible = zincir_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil, "test", True)
        cpu = cpu_tespit(bilgi["onnx"], oturumlar)
        e04 = e04_olc(ad, bilgi["onnx"], bilgi["ayar"], oturumlar, temsil)
        rapor["modeller"][ad] = {
            "onnx": onnx,
            "tespit": tespit,
            "uretim_zinciri": uretim,
            "temsil_varsayilan_gorunurluk": temsil_urun_gorunum,
            "temsil_visible_test": temsil_visible,
            "e04_close": e04,
            "cpu_tespit": cpu,
        }
        print(
            ad,
            "f1",
            round(tespit["f1"], 3),
            "micro",
            round(temsil_visible["micro"]["micro_f1"], 3),
            "unknown",
            round(temsil_visible["unknown_oran"], 3),
        )
    if sha256(KOK / "model" / "v19_best.onnx") != HASH["v19_onnx"]:
        raise SystemExit("v19 sonra")
    (CIKTI / "sonuc.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("yazildi", CIKTI / "sonuc.json")


if __name__ == "__main__":
    main()
