"""Sekiz temsilî senaryo. Etiket çıkarım girdisi değildir. Fiziksel başarı değildir."""

import base64
import json
import sys
import urllib.request
from pathlib import Path

VERI = Path(r"C:\Users\MOSTER\Documents\GitHub\challenge-01-vision-final\takimlar\dup4-t3-gemstone\gelistirme\v20\veri")
CIKTI = Path(__file__).resolve().parent / "senaryo_t104.json"
URL = "http://127.0.0.1:8768/api/kare"
TABAN = False


def gonder(dosya, olay="OBSERVE", yeni=False):
    ham = (VERI / dosya).read_bytes()
    doluluk = {}
    if TABAN:
        doluluk = {yuva: "UNKNOWN" for yuva in ("W1", "C1")}
    govde = {
        "goruntu_b64": base64.b64encode(ham).decode("ascii"),
        "mod": "representative",
        "visibility": {yuva: "VISIBLE" for yuva in ("S1", "B1", "W1", "C1", "K1")},
        "occupancy": doluluk,
        "olay": olay,
        "yeni_oturum": yeni,
    }
    istek = urllib.request.Request(URL, data=json.dumps(govde).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(istek, timeout=120) as yanit:
        return json.loads(yanit.read().decode("utf-8"))


def ozet(paket):
    karar = paket.get("karar") or {}
    dogrulama = paket.get("dogrulama") or {}
    mesaj = dogrulama.get("mesaj") if isinstance(dogrulama, dict) else None
    parcalar = []
    for parca in karar.get("parts") or []:
        parcalar.append({
            "part_id": parca.get("part_id"),
            "visibility": parca.get("visibility"),
            "assembly_state": parca.get("assembly_state"),
        })
    gozlem_parca = []
    for parca in (paket.get("gozlem") or {}).get("parts") or []:
        gozlem_parca.append({
            "part_id": parca.get("part_id"),
            "visibility": parca.get("visibility"),
            "bbox": parca.get("bbox"),
            "event_type": parca.get("event_type"),
        })
    return {
        "risk": karar.get("risk"),
        "error_codes": karar.get("error_codes"),
        "parts": parcalar,
        "gozlem": gozlem_parca,
        "plan": (paket.get("kurtarma") or {}).get("mesaj"),
        "plan_neden": (paket.get("kurtarma") or {}).get("neden"),
        "verify": None if not isinstance(mesaj, dict) else mesaj.get("result"),
        "verify_neden": dogrulama.get("neden") if isinstance(dogrulama, dict) else None,
        "yuva": paket.get("yuva"),
        "olay": paket.get("olay"),
        "dama": ((paket.get("dama") or {}).get("history")),
        "fiziksel_basari": paket.get("fiziksel_basari"),
    }


def kos(ad, kareler):
    kayitlar = []
    for sira, (dosya, olay) in enumerate(kareler):
        try:
            paket = gonder(dosya, olay, yeni=(sira == 0))
            kayitlar.append({"dosya": dosya, "olay": olay, "ozet": ozet(paket)})
        except Exception as exc:
            kayitlar.append({"dosya": dosya, "olay": olay, "hata": str(exc)})
            break
    return {"senaryo": ad, "kareler": kayitlar}


def main():
    global TABAN, CIKTI, URL
    if "--taban" in sys.argv:
        TABAN = True
        CIKTI = Path(__file__).resolve().parent / "senaryo_t104_taban.json"
    if "--port" in sys.argv:
        URL = "http://127.0.0.1:{0}/api/kare".format(int(sys.argv[sys.argv.index("--port") + 1]))
    if "--cikti" in sys.argv:
        CIKTI = Path(sys.argv[sys.argv.index("--cikti") + 1])
        if CIKTI.exists():
            raise SystemExit("cikti_zaten_var")
    senaryolar = [
        kos("dogru_montaj", [
            ("images/test/dogru_montaj_o20_T01.jpg", "OBSERVE"),
            ("images/test/dogru_montaj_o20_T02.jpg", "OBSERVE"),
        ]),
        kos("eksik_pul", [
            ("images/test/eksik_pul_o20_T01.jpg", "OBSERVE"),
            ("images/test/eksik_pul_o20_T02.jpg", "OBSERVE"),
        ]),
        kos("eksik_segman", [
            ("images/test/eksik_segman_o20_T01.jpg", "OBSERVE"),
            ("images/test/eksik_segman_o20_T02.jpg", "OBSERVE"),
        ]),
        kos("yanlis_sira", [
            ("images/test/eksik_pul_o20_T01.jpg", "OBSERVE"),
            ("images/test/eksik_pul_o20_T02.jpg", "OBSERVE"),
        ]),
        kos("erken_kapatma", [
            ("images/test/erken_kapatma_o20_T01.jpg", "OBSERVE"),
            ("images/test/erken_kapatma_o20_T02.jpg", "CLOSE"),
        ]),
        kos("basarili_duzeltme", [
            ("images/test/eksik_segman_o20_T01.jpg", "OBSERVE"),
            ("images/test/eksik_segman_o20_T02.jpg", "OBSERVE"),
            ("images/test/eksik_segman_o20_T02.jpg", "REMOVE"),
            ("images/test/dogru_montaj_o20_T02.jpg", "INSTALL"),
            ("images/test/dogru_montaj_o20_T03.jpg", "RECHECK"),
            ("images/test/dogru_montaj_o20_T04.jpg", "CLOSE"),
        ]),
        kos("basarisiz_duzeltme", [
            ("images/test/eksik_segman_o24_T01.jpg", "OBSERVE"),
            ("images/test/eksik_segman_o24_T02.jpg", "OBSERVE"),
            ("images/test/eksik_segman_o24_T02.jpg", "REMOVE"),
            ("images/test/eksik_segman_o24_T02.jpg", "INSTALL"),
            ("images/test/eksik_segman_o24_T02.jpg", "RECHECK"),
            ("images/test/eksik_segman_o24_T02.jpg", "CLOSE"),
        ]),
        kos("yetersiz_kanit", [
            ("images/val/dogru_montaj_o18_T03.jpg", "OBSERVE"),
            ("images/val/dogru_montaj_o18_T04.jpg", "OBSERVE"),
        ]),
    ]
    CIKTI.write_text(json.dumps(senaryolar, ensure_ascii=False, indent=2), encoding="utf-8")
    for senaryo in senaryolar:
        son = senaryo["kareler"][-1]
        if "hata" in son:
            print(senaryo["senaryo"], "hata", son["hata"], son.get("dosya"), son.get("olay"))
            continue
        ozet_son = son["ozet"]
        print(senaryo["senaryo"], "risk", ozet_son["risk"], "kod", ozet_son["error_codes"], "plan", None if not ozet_son["plan"] else ozet_son["plan"].get("status"), ozet_son["plan_neden"], "verify", ozet_son["verify"], ozet_son["verify_neden"])


if __name__ == "__main__":
    main()
