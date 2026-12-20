"""V20 adayını ayrı yapılandırmada bütünleşik operatör uygulaması olarak açar.

Ürün modeli V19 ve 8765 ürün sunucusu değişmez. Üretim kapıları kapanmaz.
expected.json bu sürece girmez.

    py -3 aday/butunlesik_sunucu.py --port 8768
"""

from __future__ import annotations

import base64
import copy
import json
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from core.init import UygulamaHatasi
from core.storage import yaz
from core.zincir import goruntu_tespit, zincir_isle
from decision.karar import karar_uret
from ui_feed import anlik
from ui_server import YerelArayuz

MODEL = KOK / "training" / "v20-aday" / "cikti" / "v20_aday_best.onnx"
AYAR = KOK / "configs" / "v20_aday.json"
URUN_RECETE = KOK / "configs" / "assembly_recipe.json"
YUVALAR = ("S1", "B1", "W1", "C1", "K1")
GORUNUR_VARSAYILAN = {yuva: "VISIBLE" for yuva in YUVALAR}


def temsil_recete():
    recete = json.loads((KOK / "tests" / "fixtures" / "assembly_recipe_mock.json").read_text(encoding="utf-8"))
    recete["recipe_id"] = "v20-aday-temsil"
    recete["role"] = "representative"
    recete["production_plan_allowed"] = False
    recete["description"] = "V20 aday bütünleşik temsilî reçete. Fiziksel ölçüm ve üretim izni değildir."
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


class OturumDurumu:
    def __init__(self):
        self.kilit = threading.Lock()
        self.sira = 0
        self.oturum = "session_v20_butunlesik"
        self.hafiza = None
        self.son_plan = None
        self.sonraki = []
        self.onceki_yuva = None
        self.model_oturum = None
        self.mod = "representative"

    def sifirla(self, mod):
        self.sira = 0
        self.oturum = "session_v20_butunlesik_{0}".format(time.time_ns() // 1000000)
        self.hafiza = None
        self.son_plan = None
        self.sonraki = []
        self.onceki_yuva = None
        self.mod = mod


DURUM = OturumDurumu()


def _yasak(veri):
    if isinstance(veri, dict):
        for anahtar, deger in veri.items():
            if anahtar in {"expected", "expected.json", "expected_error_codes", "ground_truth"}:
                return True
            if _yasak(deger):
                return True
        return False
    if isinstance(veri, list):
        return any(_yasak(oge) for oge in veri)
    return False


def _harita(ham, izinli):
    if ham is None:
        return None
    if not isinstance(ham, dict):
        raise UygulamaHatasi("gorunurluk_yok")
    cikti = {}
    for yuva in YUVALAR:
        deger = ham.get(yuva)
        if deger in izinli:
            cikti[yuva] = deger
    return cikti


def _kare_yaz(govde, klasor):
    import cv2 as cv
    import numpy as np

    img = cv.imdecode(np.frombuffer(govde, np.uint8), cv.IMREAD_COLOR)
    if img is None:
        raise UygulamaHatasi("goruntu_okunamadi")
    klasor.mkdir(parents=True, exist_ok=True)
    yol = klasor / "kare.jpg"
    if not cv.imwrite(str(yol), img):
        raise UygulamaHatasi("goruntu_okunamadi")
    return yol, img


def kare_isle(govde, meta, kayit_koku):
    if not MODEL.is_file():
        raise UygulamaHatasi("model_yok")
    urun = json.loads(URUN_RECETE.read_text(encoding="utf-8"))
    if urun["verification"]["status"] != "UNVERIFIED" or urun.get("production_plan_allowed") is not False:
        raise UygulamaHatasi("uretim_recetesi_degisti")
    if _yasak(meta):
        raise UygulamaHatasi("gercek_cevap_sizintisi")
    mod = meta.get("mod") if isinstance(meta, dict) else None
    if mod not in ("representative", "production"):
        mod = "representative"
    gorunur = _harita((meta or {}).get("visibility"), {"VISIBLE", "OCCLUDED", "UNKNOWN"}) or dict(GORUNUR_VARSAYILAN)
    doluluk = _harita((meta or {}).get("occupancy"), {"EMPTY", "OCCUPIED", "UNKNOWN"})
    operator_doluluk = dict(doluluk or {})
    olay = (meta or {}).get("olay") or "OBSERVE"
    if olay not in ("OBSERVE", "INSTALL", "REMOVE", "CHANGE", "CLOSE", "RECHECK"):
        olay = "OBSERVE"
    kayit_koku = Path(kayit_koku).resolve()
    with DURUM.kilit:
        if (meta or {}).get("yeni_oturum") is True or DURUM.mod != mod:
            DURUM.sifirla(mod)
        DURUM.sira += 1
        sira = DURUM.sira
        oturum = DURUM.oturum
        hafiza = DURUM.hafiza
        onceki = DURUM.son_plan
        zaman = sira * 1000
        nokta = "K{0:02d}".format(sira)
        kare_klasor = Path(kayit_koku) / "_kareler" / oturum / nokta
        yol, img = _kare_yaz(govde, kare_klasor)
        recete = temsil_recete() if mod == "representative" else urun
        ortam = "test" if mod == "representative" else "production"
        from vision.runtime import detect, session as model_oturumu
        from yuva_otomatik import degerlendir

        if not hasattr(DURUM, "model_oturum") or DURUM.model_oturum is None:
            DURUM.model_oturum = model_oturumu(str(MODEL))
        tespitler = detect(DURUM.model_oturum, img, 0.5)
        yuva = degerlendir(img, tespitler, DURUM.onceki_yuva)
        DURUM.onceki_yuva = yuva.get("yuvalar")
        doluluk = dict(doluluk or {})
        for yuva_id, bilgi in (yuva.get("yuvalar") or {}).items():
            if yuva_id in operator_doluluk:
                continue
            doluluk[yuva_id] = bilgi.get("occupancy") or "UNKNOWN"
            if gorunur.get(yuva_id) == "VISIBLE" and bilgi.get("visibility") in ("UNKNOWN", "OCCLUDED"):
                gorunur[yuva_id] = bilgi.get("visibility")
        cerceve = {
            "image_path": str(yol),
            "decision_point_id": nokta,
            "source": "representative",
            "image": {
                "width": int(img.shape[1]),
                "height": int(img.shape[0]),
                "path": str(yol.resolve().relative_to(KOK)).replace("\\", "/"),
            },
            "session_id": oturum,
            "event_type": olay,
            "timestamp_ms": zaman,
            "frame_id": str(sira),
            "model": str(MODEL),
            "visibility": gorunur,
        }
        if doluluk:
            cerceve["occupancy"] = doluluk
        satirlar, gozlem = goruntu_tespit(str(MODEL), str(AYAR), cerceve)
        # DAMA verilen hafizayi yerinde gunceller. Iki cagri ayri kopya alir.
        yeni_hafiza, _karar = karar_uret(recete, gozlem, copy.deepcopy(hafiza) if hafiza is not None else None)
        paket = zincir_isle(
            recete,
            gozlem,
            ortam=ortam,
            hafiza=copy.deepcopy(hafiza) if hafiza is not None else None,
            kayit_koku=kayit_koku,
            tespit=satirlar,
        )
        yaz(
            kayit_koku,
            gozlem["session_id"],
            gozlem["decision_point_id"],
            "kayit_turu.json",
            {"temsil": mod == "representative", "uretim": mod == "production"},
        )
        DURUM.hafiza = yeni_hafiza
        if onceki is not None:
            DURUM.sonraki.append(gozlem)
            if olay in ("RECHECK", "CLOSE"):
                dogrulama_paket = zincir_isle(
                    recete,
                    onceki["gozlem"],
                    ortam=ortam,
                    hafiza=copy.deepcopy(onceki.get("hafiza")) if onceki.get("hafiza") is not None else None,
                    yeni_gozlemler=list(DURUM.sonraki),
                    yeni_karar=paket["karar"],
                )
                paket["dogrulama"] = dogrulama_paket["dogrulama"]
                paket["dogrulama_kaynak"] = "onceki_plan"
                paket["onceki_karar"] = onceki["karar"]
                yaz(
                    kayit_koku,
                    gozlem["session_id"],
                    gozlem["decision_point_id"],
                    "verification_durum.json",
                    paket["dogrulama"],
                )
                DURUM.son_plan = None
                DURUM.sonraki = []
            else:
                paket["dogrulama"] = {
                    "mesaj": None,
                    "neden": "sira_kaniti_bekleniyor",
                    "uygulandi": False,
                    "gercek_basari": False,
                }
                paket["dogrulama_kaynak"] = "onceki_plan"
        elif (paket["kurtarma"].get("mesaj") or {}).get("status") == "PLAN_FOUND":
            DURUM.son_plan = {
                "gozlem": gozlem,
                "karar": paket["karar"],
                "hafiza": copy.deepcopy(hafiza) if hafiza is not None else None,
                "tespit": satirlar,
            }
            DURUM.sonraki = []
        paket["cikarim_yapildi"] = True
        paket["fiziksel_basari"] = False
        paket["model"] = "v20_aday_best.onnx"
        paket["aday"] = True
        paket["urun_modeli"] = "v19_best.onnx"
        paket["mod"] = mod
        paket["uretim"] = mod == "production"
        paket["temsil"] = mod == "representative"
        paket["hazir"] = False
        paket["parcalar"] = _parca_kutulari(satirlar, gozlem)
        paket["width"] = int(img.shape[1])
        paket["height"] = int(img.shape[0])
        paket["kayit"] = str(Path(kayit_koku) / gozlem["session_id"] / gozlem["decision_point_id"])
        paket["yuva"] = yuva
        paket["olay"] = olay
        return paket


def _parca_kutulari(satirlar, gozlem):
    adlar = {
        "S1": "shaft",
        "B1": "bearing",
        "W1": "washer",
        "C1": "circlip",
        "K1": "cover",
        "shaft_1": "shaft",
        "bearing_1": "bearing",
        "washer_1": "washer",
        "circlip_1": "circlip",
        "cover_1": "cover",
    }
    kutular = []
    for satir in satirlar or []:
        kutu = satir.get("bbox")
        if not isinstance(kutu, (list, tuple)) or len(kutu) != 4:
            continue
        sol, ust, sag, alt = kutu
        kutular.append({
            "name": adlar.get(satir.get("part_id"), satir.get("part_id")),
            "bbox": [int(sol), int(ust), int(sag - sol), int(alt - ust)],
            "confidence": round(float(satir.get("confidence") or 0.0), 3),
        })
    if kutular:
        return kutular
    for parca in (gozlem or {}).get("parts") or []:
        kutu = parca.get("bbox")
        if not isinstance(kutu, (list, tuple)) or len(kutu) != 4:
            continue
        kutular.append({
            "name": parca.get("class_name"),
            "bbox": [int(kutu[0]), int(kutu[1]), int(kutu[2]), int(kutu[3])],
            "confidence": round(float(parca.get("confidence") or 0.0), 3),
        })
    return kutular


class ButunlesikArayuz(YerelArayuz):
    def do_GET(self):
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            self.send_error(403)
            return
        yol = unquote(urlparse(self.path).path)
        if yol == "/api/uygulama":
            urun = json.loads(URUN_RECETE.read_text(encoding="utf-8"))
            self._json(200, {
                "butunlesik": True,
                "aday": "v20",
                "model": "v20_aday_best.onnx",
                "ayar": "configs/v20_aday.json",
                "urun_modeli": "v19_best.onnx",
                "urun_modeli_degisti": False,
                "uretim_kapisi_acik": False,
                "hazir": False,
                "recete_durumu": urun["verification"]["status"],
                "production_plan_allowed": urun.get("production_plan_allowed"),
                "mod_varsayilan": "representative",
            })
            return
        if yol == "/api/durum":
            kayit = anlik(self.server.kayit_koku)
            oturum = kayit.get("oturum")
            nokta = kayit.get("karar_noktasi")
            if oturum and nokta:
                tur_yol = Path(self.server.kayit_koku) / str(oturum) / str(nokta) / "kayit_turu.json"
                if tur_yol.is_file():
                    tur = json.loads(tur_yol.read_text(encoding="utf-8"))
                    kayit["temsil"] = tur.get("temsil") is True
                    kayit["uretim"] = tur.get("uretim") is True
            if kayit.get("gozlem") and kayit.get("karar") and kayit.get("tespit"):
                kayit["cikarim_yapildi"] = True
            govde = json.dumps(kayit, ensure_ascii=False).encode("utf-8")
            self._govde(200, "application/json; charset=utf-8", govde)
            return
        YerelArayuz.do_GET(self)

    def do_POST(self):
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            self.send_error(403)
            return
        yol = unquote(urlparse(self.path).path)
        if yol != "/api/kare":
            self.send_error(404)
            return
        try:
            uzun = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            uzun = 0
        if uzun < 1 or uzun > 8000000:
            self._json(400, {"hata": "boyut"})
            return
        ham = self.rfile.read(uzun)
        meta = {}
        govde = ham
        tur = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if tur == "application/json":
            try:
                meta = json.loads(ham.decode("utf-8"))
            except (UnicodeError, json.JSONDecodeError):
                self._json(400, {"hata": "json"})
                return
            b64 = meta.get("goruntu_b64")
            if not isinstance(b64, str) or not b64:
                self._json(400, {"hata": "goruntu_okunamadi"})
                return
            try:
                govde = base64.b64decode(b64)
            except (ValueError, TypeError):
                self._json(400, {"hata": "goruntu_okunamadi"})
                return
        try:
            sonuc = kare_isle(govde, meta if isinstance(meta, dict) else {}, self.server.kayit_koku)
        except UygulamaHatasi as exc:
            self._json(400, {"hata": getattr(exc, "kod", None) or str(exc)})
            return
        except Exception as exc:
            self._json(500, {"hata": "cikarim_yok", "neden": type(exc).__name__})
            return
        self._json(200, sonuc)


def ac_sunucu(kayit_koku, port=8768):
    sunucu = ThreadingHTTPServer(("127.0.0.1", port), ButunlesikArayuz)
    sunucu.kayit_koku = Path(kayit_koku)
    return sunucu


def main():
    kayit = KOK / "kayitlar-v20-aday"
    port = 8768
    argumanlar = sys.argv[1:]
    if "--kayit" in argumanlar:
        kayit = Path(argumanlar[argumanlar.index("--kayit") + 1])
    if "--port" in argumanlar:
        port = int(argumanlar[argumanlar.index("--port") + 1])
    if not MODEL.is_file():
        raise SystemExit("model_yok")
    kayit.mkdir(parents=True, exist_ok=True)
    sunucu = ac_sunucu(kayit, port)
    print("http://127.0.0.1:{0}/ui/".format(sunucu.server_address[1]))
    sunucu.serve_forever()


if __name__ == "__main__":
    main()
