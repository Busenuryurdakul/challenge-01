#!/usr/bin/env python3
"""O1 devam testleri. Uretim kapisini acmaz. Kamera testi degildir."""

from __future__ import annotations

import copy
import hashlib
import importlib
import json
import os
import sys
import traceback
from pathlib import Path

KOK = Path.home() / "dup4"
SRC = KOK / "src"
CIKTI = Path.home() / "o1-deneme-2026-12-20/devam"
GORUNTU_KOK = Path.home() / "o1-aktarim" / "test-seti" / "goruntuler"
V19 = KOK / "model" / "v19_best.onnx"
V21 = Path.home() / "v21-aday" / "v21_best.onnx"
V19_SHA = "a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d"
V21_SHA = "b7e9901313a286e540539eb8ac3c16bbdcb5f52245c40d3f5cf38cb034d527ca"
SECILEN = (
    "p00_s16_0.jpg",
    "p09_h00.png",
    "v1_kare_0003.jpg",
    "s59_v4_kare_0013.jpg",
    "yesil.png",
    "p10_s16_1.jpg",
)
PARCALAR = (
    ("shaft_1", 0, "shaft", "shaft_seat"),
    ("bearing_1", 1, "bearing", "bearing_seat"),
    ("washer_1", 2, "washer", "washer_seat"),
    ("circlip_1", 3, "circlip", "circlip_seat"),
    ("cover_1", 4, "cover", "cover_seat"),
)

sys.path.insert(0, str(SRC))


def yaz(yol, veri):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def temsil_recete():
    recete = copy.deepcopy(oku(KOK / "tests" / "fixtures" / "assembly_recipe_mock.json"))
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


def parca(kimlik, sinif, ad, bolge, kutu, guven, gorunur="VISIBLE", bosluk=None):
    return {
        "part_id": kimlik,
        "region_id": bolge,
        "class_id": sinif,
        "class_name": ad,
        "bbox": kutu,
        "confidence": guven,
        "visibility": gorunur,
        "gap_mm": bosluk,
        "evidence_id": "ev_{0}".format(kimlik),
    }


def gozlem_yaz(nokta, zaman, parcalar, olay="OBSERVE"):
    return {
        "schema_version": "1.3.0",
        "session_id": "session_temsil_yazilim",
        "decision_point_id": nokta,
        "frame_id": "kare_{0}".format(nokta),
        "timestamp_ms": zaman,
        "source": "representative",
        "event_type": olay,
        "image": {"width": 320, "height": 320},
        "parts": parcalar,
    }


def hepsi(eksik=None, gorunur=None, bosluk=0.4):
    eksik = set(eksik or [])
    gorunur = gorunur or {}
    parcalar = []
    for kayit in PARCALAR:
        kimlik = kayit[0]
        if kimlik in eksik:
            parcalar.append(parca(*kayit, None, None, "VISIBLE", None))
        else:
            vis = gorunur.get(kimlik, "VISIBLE")
            kutu = None if vis != "VISIBLE" else [10, 10, 20, 20]
            guven = None if vis != "VISIBLE" else 0.9
            gap = bosluk if kimlik == "bearing_1" and vis == "VISIBLE" else None
            parcalar.append(parca(*kayit, kutu, guven, vis, gap))
    return parcalar


def karar_arastir():
    from app import KararBaglanti
    from core.init import UygulamaHatasi
    from core.pipeline import Hatti

    recete = oku(KOK / "configs" / "assembly_recipe.json")
    bagimlilik = {}
    for ad in (
        "jsonschema",
        "numpy",
        "cv2",
        "onnxruntime",
        "decision.karar",
        "decision.tespit",
        "decision.dama",
        "decision.adg",
        "recovery.recover",
        "recovery.verify",
        "vision.adapter",
        "vision.v19_gozlem",
        "core.zincir",
        "core.contracts",
    ):
        try:
            modul = importlib.import_module(ad)
            bagimlilik[ad] = {"ok": True, "dosya": getattr(modul, "__file__", None)}
        except Exception as exc:
            bagimlilik[ad] = {"ok": False, "hata": "{0}: {1}".format(type(exc).__name__, exc)}

    motor_dosyalari = [str(yol) for yol in KOK.rglob("decision_engine.py")]
    hazir_kaynak = (SRC / "core" / "pipeline.py").read_text(encoding="utf-8")
    bos = KararBaglanti()
    receteli = KararBaglanti(recete)
    temsil = KararBaglanti(temsil_recete())
    bos_hata = None
    try:
        bos.karar(None)
    except UygulamaHatasi as exc:
        bos_hata = str(exc)
    except Exception as exc:
        bos_hata = "{0}: {1}".format(type(exc).__name__, exc)

    uretim_neden = Hatti("production", recete, CIKTI / "uretim_hatti").isle(None, None)
    gozlem = gozlem_yaz("YAZILIM", 1000, hepsi())
    receteli_karar = None
    receteli_hata = None
    try:
        receteli_karar = receteli.karar(gozlem)
    except Exception as exc:
        receteli_hata = "{0}: {1}".format(type(exc).__name__, type(exc).__name__ and exc)

    return {
        "hazir_sabit_false": "return False" in hazir_kaynak.split("def hazir")[1].split("def ")[0],
        "hazir_yorum": "decision_engine.py olmadığı için üretim motoru hazır değildir.",
        "decision_engine_py": motor_dosyalari,
        "bos_hazir": bos.hazir(),
        "bos_recete": bos.recete is None,
        "bos_karar_hatasi": bos_hata,
        "receteli_hazir": receteli.hazir(),
        "temsil_hazir": temsil.hazir(),
        "receteli_karar_uretildi": receteli_karar is not None,
        "receteli_karar_hata": receteli_hata,
        "receteli_error_codes": None if receteli_karar is None else receteli_karar.get("error_codes"),
        "receteli_risk": None if receteli_karar is None else receteli_karar.get("risk"),
        "uretim_recete": {
            "status": recete["verification"]["status"],
            "production_plan_allowed": recete.get("production_plan_allowed"),
            "role": recete.get("role"),
            "tolerance_mm": (recete.get("geometry_requirements") or [{}])[0].get("tolerance_mm"),
        },
        "uretim_hatti_nedenler": uretim_neden.get("nedenler"),
        "jsonschema_kullanici": str(Path.home() / ".local/lib/python3.10/site-packages/jsonschema"),
        "sys_path_bas": sys.path[:5],
        "bagimlilik": bagimlilik,
        "python": sys.version,
        "kok_neden": {
            "hazir_false": "KararBaglanti.hazir() sabit False doner; import hatasi degildir.",
            "karar_motoru_yok": "Kart kapisi KararBaglanti() recetesiz kuruldu; karar() recete yokken karar_motoru_yok firlatir. Recete verilince mevcut decision.karar.karar_uret calisir.",
            "uretim_hatti": "Hatti production yolunda karar_motoru None oldugu icin nedenlere karar_motoru_yok eklenir. Bu, decision.karar modulunun yoklugu degildir.",
        },
    }


def cerceve_yap(yol, nokta, zaman, oturum):
    import cv2 as cv

    goruntu = cv.imread(str(yol))
    if goruntu is None:
        raise RuntimeError("goruntu_okunamadi:{0}".format(yol.name))
    yukseklik, genislik = goruntu.shape[:2]
    return {
        "image_path": str(yol),
        "decision_point_id": nokta,
        "source": "representative",
        "image": {"width": int(genislik), "height": int(yukseklik), "path": yol.name},
        "session_id": oturum,
        "event_type": "OBSERVE",
        "timestamp_ms": zaman,
        "frame_id": nokta,
    }


def zincir_kayit(model, etiket, kayit_koku):
    from core.zincir import goruntu_tespit, zincir_isle

    uretim = oku(KOK / "configs" / "assembly_recipe.json")
    temsil = temsil_recete()
    kayitlar = []
    for sira, ad in enumerate(SECILEN, start=1):
        yol = GORUNTU_KOK / ad
        if not yol.is_file():
            kayitlar.append({"goruntu": ad, "durum": "goruntu_yok"})
            continue
        cerceve = cerceve_yap(yol, "K{0:02d}".format(sira), 1000 * sira, "session_{0}_kayitli".format(etiket))
        satirlar, gozlem = goruntu_tespit(str(model), str(KOK / "configs" / "vision.json"), cerceve)
        uretim_paket = zincir_isle(
            uretim,
            gozlem,
            ortam="production",
            kayit_koku=kayit_koku / etiket / "uretim",
            tespit=satirlar,
        )
        temsil_paket = zincir_isle(
            temsil,
            gozlem,
            ortam="test",
            kayit_koku=kayit_koku / etiket / "temsil",
            tespit=satirlar,
        )
        kayitlar.append({
            "goruntu": ad,
            "kaynak": gozlem.get("source"),
            "canli_kamera": False,
            "tespit_sayisi": len(satirlar or []),
            "tespit_siniflari": sorted({satir.get("part_id") for satir in satirlar or []}),
            "gorunurluk": sorted({parca.get("visibility") for parca in gozlem.get("parts") or []}),
            "uretim": {
                "error_codes": uretim_paket["karar"]["error_codes"],
                "risk": uretim_paket["karar"]["risk"],
                "kurtarma": uretim_paket["kurtarma"]["neden"],
                "dogrulama": uretim_paket["dogrulama"]["neden"],
                "hazir": uretim_paket["hazir"],
                "fiziksel_basari": uretim_paket["fiziksel_basari"],
                "assembly_state": [parca["assembly_state"] for parca in uretim_paket["karar"]["parts"]],
            },
            "temsil": {
                "error_codes": temsil_paket["karar"]["error_codes"],
                "risk": temsil_paket["karar"]["risk"],
                "kurtarma": temsil_paket["kurtarma"]["neden"],
                "dogrulama": temsil_paket["dogrulama"]["neden"],
                "hazir": temsil_paket["hazir"],
                "fiziksel_basari": temsil_paket["fiziksel_basari"],
                "assembly_state": [parca["assembly_state"] for parca in temsil_paket["karar"]["parts"]],
            },
        })
    return {
        "model": str(model),
        "model_sha256": sha256(model),
        "kaynak": "kayitli_gercek_goruntu",
        "canli_kamera_testi": False,
        "source_alani": "representative",
        "kareler": kayitlar,
    }


def yazilim_senaryolari():
    from core.zincir import zincir_isle

    recete = temsil_recete()
    senaryolar = {
        "dogru": gozlem_yaz("S1", 1000, hepsi()),
        "eksik_pul_E01": gozlem_yaz("S2", 2000, hepsi(eksik=["washer_1"])),
        "kismi_rulman_E02": gozlem_yaz("S3", 3000, hepsi(bosluk=1.8)),
        "yanlis_sira_E03": gozlem_yaz("S4", 4000, hepsi(eksik=["bearing_1"])),
        "erken_kapatma_E04": gozlem_yaz("S5", 5000, hepsi(eksik=["shaft_1"]), "CLOSE"),
        "ortulu_UNKNOWN": gozlem_yaz("S6", 6000, hepsi(gorunur={"washer_1": "OCCLUDED"})),
    }
    sonuc = {}
    for ad, gozlem in senaryolar.items():
        paket = zincir_isle(recete, gozlem, ortam="test", kayit_koku=CIKTI / "yazilim_senaryo")
        sonuc[ad] = {
            "error_codes": paket["karar"]["error_codes"],
            "risk": paket["karar"]["risk"],
            "kurtarma": paket["kurtarma"]["neden"],
            "plan": None if paket["kurtarma"]["mesaj"] is None else paket["kurtarma"]["mesaj"].get("status"),
            "dogrulama": paket["dogrulama"]["neden"],
            "hazir": paket["hazir"],
            "fiziksel_basari": paket["fiziksel_basari"],
            "bagimsiz_veri": False,
        }
    return sonuc


def e_kod_bagimsiz():
    manifest = oku(KOK / "test-seti" / "manifest.json")
    expected = list((KOK / "test-seti").rglob("expected.json"))
    ev_kutu = Path.home() / "test-seti-301"
    return {
        "bagimsiz_test_yok": True,
        "physical_data_collected": manifest.get("physical_data_collected"),
        "sessions": manifest.get("sessions"),
        "expected_json_sayisi": len(expected),
        "kutu_301": ev_kutu.is_dir(),
        "kutu_301_not": "301 goruntu kutu F1 icindir; karar noktasi E01-E04 etiketi yoktur.",
        "sentetik_bu_depoda_yok": True,
        "mikro_f1": None,
        "sonuc_json": False,
        "neden": "bagimsiz_test_yok",
        "sahte_basari": False,
    }


def degerlendir():
    from evaluation.runner import calistir

    cikti = CIKTI / "degerlendirme"
    kod = calistir(KOK / "test-seti", cikti, KOK / "model", oku(KOK / "configs" / "assembly_recipe.json"))
    durum = cikti / "sonuc.durum.json"
    return {
        "cikis": kod,
        "sonuc_json": (cikti / "sonuc.json").is_file(),
        "durum": oku(durum) if durum.is_file() else None,
    }


def v21_kimlik():
    import onnxruntime as ort

    if not V21.is_file():
        return {"var": False, "neden": "v21_kopyalanmadi"}
    oturum = ort.InferenceSession(str(V21), providers=["CPUExecutionProvider"])
    return {
        "var": True,
        "yol": str(V21),
        "sha256": sha256(V21),
        "sha256_beklenen": V21_SHA,
        "sha256_eslesme": sha256(V21) == V21_SHA,
        "v19_sha256": sha256(V19),
        "v19_korundu": sha256(V19) == V19_SHA,
        "urun_modeli": "v19",
        "girdiler": [{"ad": g.name, "sekil": g.shape} for g in oturum.get_inputs()],
        "ciktilar": [{"ad": g.name, "sekil": g.shape} for g in oturum.get_outputs()],
        "saglayicilar": list(oturum.get_providers()),
    }


def main():
    CIKTI.mkdir(parents=True, exist_ok=True)
    rapor = {
        "hostname": os.uname().nodename,
        "v19_sha256": sha256(V19) if V19.is_file() else None,
        "v19_korundu": V19.is_file() and sha256(V19) == V19_SHA,
    }
    adimlar = (
        ("karar", karar_arastir, CIKTI / "karar_arastirma.json"),
        ("e_kod", e_kod_bagimsiz, CIKTI / "e01_e04_bagimsiz.json"),
        ("degerlendirme", degerlendir, CIKTI / "degerlendirme.json"),
        ("yazilim", yazilim_senaryolari, CIKTI / "yazilim_senaryolari.json"),
        ("v19_zincir", lambda: zincir_kayit(V19, "v19", CIKTI / "zincir"), CIKTI / "v19_zincir.json"),
        ("v21", v21_kimlik, CIKTI / "v21_kimlik.json"),
    )
    for ad, fn, yol in adimlar:
        try:
            rapor[ad] = fn()
            yaz(yol, rapor[ad])
            print(ad, "ok")
        except Exception:
            rapor[ad] = {"hata": traceback.format_exc()}
            yaz(yol, rapor[ad])
            print(ad, "hata")
            print(rapor[ad]["hata"])
    if V21.is_file():
        try:
            rapor["v21_zincir"] = zincir_kayit(V21, "v21", CIKTI / "zincir")
            yaz(CIKTI / "v21_zincir.json", rapor["v21_zincir"])
            print("v21_zincir", "ok")
        except Exception:
            rapor["v21_zincir"] = {"hata": traceback.format_exc()}
            yaz(CIKTI / "v21_zincir.json", rapor["v21_zincir"])
            print("v21_zincir", "hata")
            print(rapor["v21_zincir"]["hata"])
    rapor["v19_sha256_son"] = sha256(V19)
    rapor["v19_korundu_son"] = rapor["v19_sha256_son"] == V19_SHA
    yaz(CIKTI / "ozet.json", rapor)
    print("bitti", CIKTI)


if __name__ == "__main__":
    main()
