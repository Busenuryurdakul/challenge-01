"""YOLO kutu yokluğunu boş yuva kanıtından ayırır.

VISIBLE ve geçerli ROI, parçanın kaçırılmadığını göstermez.
Boş yuva ancak ayrı doluluk kanıtı EMPTY ise VISIBLE kalır.
Işık, örtülme ve geçersiz ROI UNKNOWN üretir. gap_mm yazılmaz.
Bu denetim fiziksel kalibrasyon ve üretim toleransı değildir.
"""

from vision.runtime import roi_kaynak

YUVA = {
    "shaft": "S1",
    "bearing": "B1",
    "washer": "W1",
    "circlip": "C1",
    "cover": "K1",
    "shaft_1": "S1",
    "bearing_1": "B1",
    "washer_1": "W1",
    "circlip_1": "C1",
    "cover_1": "K1",
    "S1": "S1",
    "B1": "B1",
    "W1": "W1",
    "C1": "C1",
    "K1": "K1",
}
ISIK_ORTALAMA = 18.0
ISIK_SAPMA = 4.0


def roi_gecerli(roi, cfg_size, img):
    if img is None or not hasattr(img, "shape") or len(img.shape) < 2:
        return False
    if not isinstance(roi, (list, tuple)) or len(roi) != 4:
        return False
    if any(type(deger) not in (int, float) or isinstance(deger, bool) for deger in roi):
        return False
    try:
        x, y, r, b = roi_kaynak(roi, cfg_size, img)
    except (TypeError, ValueError):
        return False
    h, w = img.shape[:2]
    if r <= x or b <= y:
        return False
    if r <= 0 or b <= 0 or x >= w or y >= h:
        return False
    if x < 0 or y < 0 or r > w or b > h:
        return False
    return True


def isik_yeterli(img):
    if img is None or not hasattr(img, "shape"):
        return False
    import cv2 as cv

    gri = cv.cvtColor(img, cv.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
    return float(gri.mean()) >= ISIK_ORTALAMA and float(gri.std()) >= ISIK_SAPMA


def doluluk_oku(harita, yuva):
    if not isinstance(harita, dict):
        return None
    for anahtar, deger in harita.items():
        if YUVA.get(anahtar) == yuva and deger in ("EMPTY", "OCCUPIED", "UNKNOWN"):
            return deger
    return None


def satirlari_ayir(img, satirlar, ayar, gorunur=None, doluluk=None):
    """Kutu yoksa VISIBLE yalnız EMPTY doluluk kanıtıyla kalır."""
    if not isinstance(satirlar, list):
        return satirlar
    yuvalar = (ayar or {}).get("slots") or {}
    boyut = (ayar or {}).get("size")
    aydinlik = isik_yeterli(img)
    cikti = []
    for satir in satirlar:
        kayit = dict(satir)
        yuva = YUVA.get(kayit.get("part_id"), kayit.get("part_id"))
        slot = yuvalar.get(yuva) or yuvalar.get(kayit.get("part_id")) or {}
        roi = slot.get("roi")
        gecerli = roi_gecerli(roi, boyut, img)
        vis = kayit.get("visibility")
        if vis not in ("VISIBLE", "OCCLUDED", "UNKNOWN"):
            vis = "UNKNOWN"
        if not gecerli or not aydinlik:
            vis = "UNKNOWN"
            kayit["bbox"] = None
            kayit["confidence"] = 0.0
        elif vis == "OCCLUDED":
            vis = "OCCLUDED"
        elif kayit.get("bbox") is None and vis == "VISIBLE":
            kanit = doluluk_oku(doluluk, yuva)
            if kanit != "EMPTY":
                vis = "UNKNOWN"
        kayit["visibility"] = vis
        if vis != "VISIBLE":
            kayit["gap_mm"] = None
        cikti.append(kayit)
    return cikti
