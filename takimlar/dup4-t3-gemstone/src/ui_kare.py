"""Tek karenin CPU tespiti. Montaj kararı ve hata kodu üretmez."""

from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
_oturum = None


def coz(govde):
    import cv2 as cv
    import numpy as np
    from vision.runtime import detect, session

    global _oturum
    img = cv.imdecode(np.frombuffer(govde, np.uint8), cv.IMREAD_COLOR)
    if img is None:
        return {"hata": "goruntu_okunamadi"}
    if _oturum is None:
        _oturum = session(str(KOK / "model" / "v19_best.onnx"))
    yukseklik, genislik = img.shape[:2]
    parcalar = []
    for tespit in detect(_oturum, img, threshold=0.12):
        sol, ust, sag, alt = tespit["bbox"]
        parcalar.append({
            "name": tespit["name"],
            "bbox": [int(sol), int(ust), int(sag - sol), int(alt - ust)],
            "confidence": round(float(tespit["confidence"]), 3),
        })
    return {
        "cikarim": True,
        "montaj_karari": False,
        "model": "v19_best.onnx",
        "width": int(genislik),
        "height": int(yukseklik),
        "parcalar": parcalar,
        "en_iyi": _en_iyi(_oturum, img),
    }


def _en_iyi(oturum, img):
    from vision.runtime import NAMES, prep

    data, _yer = prep(img)
    raw = oturum.run(None, {oturum.get_inputs()[0].name: data})[0][0].T
    sinif = raw[:, 4:]
    secim = sinif.argmax(1)
    guven = sinif.max(1)
    ozet = []
    for sira, ad in enumerate(NAMES):
        degerler = guven[secim == sira]
        ozet.append({
            "name": ad,
            "confidence": round(float(degerler.max()) if len(degerler) else 0.0, 3),
        })
    return ozet
