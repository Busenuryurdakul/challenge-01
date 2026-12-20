"""E01–E04. Kanıt yoksa kod yazılmaz. Örtülü parça eksik sayılmaz."""

from decision.adg import beklenen_parcalar, fiziksel_kenarlar
from decision.kural import bulgu_ekle, kodlari_sirala


KARSILASTIR = {
    "lte": lambda olcu, limit: olcu <= limit,
    "gte": lambda olcu, limit: olcu >= limit,
    "eq": lambda olcu, limit: olcu == limit,
}


def parca_kaniti(parca):
    """Görünürlük, görsel tespit ve montaj durumu ayrı kalır.

    UNKNOWN veya OCCLUDED görünürlük FULL ya da MISSING olmaz.
    VISIBLE bölgede geçerli kutu görsel varlıktır. Boş VISIBLE bölge görsel yokluktur.
    Kutu tek başına fiziksel oturma ölçümü değildir.
    """
    belirsiz = {"assembly_state": "UNKNOWN", "var": False, "yok": False}
    if not isinstance(parca, dict):
        return belirsiz
    if parca.get("visibility") != "VISIBLE":
        return belirsiz
    if _kutu_var(parca):
        return {"assembly_state": "FULL", "var": True, "yok": False}
    return {"assembly_state": "MISSING", "var": False, "yok": True}


def _kutu_var(parca):
    kutu = parca.get("bbox")
    guven = parca.get("confidence")
    if not isinstance(kutu, (list, tuple)) or len(kutu) != 4:
        return False
    if any(type(deger) not in (int, float) or isinstance(deger, bool) for deger in kutu):
        return False
    if kutu[2] <= 0 or kutu[3] <= 0:
        return False
    return type(guven) in (int, float) and not isinstance(guven, bool) and 0 <= guven <= 1


def olcu_uyuyor(karsilastirici, olcu, limit):
    fonksiyon = KARSILASTIR.get(karsilastirici)
    if fonksiyon is None or not _sayi(olcu) or not _sayi(limit):
        return None
    return fonksiyon(olcu, limit)


def risk_belirle(bulgular, engeller, kanit_eksik):
    """VALID üretim planı izni değildir. Kanıt eksikse VALID yazılmaz."""
    if bulgular:
        return "FAULTY"
    if engeller:
        return "RISKY"
    if kanit_eksik:
        return "UNVERIFIED"
    return "VALID"


def gorsel_kodlar(recete, gozlem, olcum=False):
    """A ve B deneyleri. ADG ve DAMA yoktur; E01 doğrulanmış sıraya bakmaz.

    olcum=True kalibre boşluktan E02 ekler (B). Kanıt kuralı C ve D ile aynıdır.
    """
    kanitlar = {parca["part_id"]: parca_kaniti(parca) for parca in gozlem.get("parts") or []}
    kodlar = {"E01"} if any(kanit["yok"] for kanit in kanitlar.values()) else set()
    if olcum:
        bulgular = []
        _e02(recete, gozlem, kanitlar, bulgular)
        kodlar.update(bulgu["error_code"] for bulgu in bulgular)
    return sorted(kodlar)


def karar_govdesi(recete, gozlem):
    kanitlar = {}
    parcalar = []
    belirsiz = False
    for parca in gozlem.get("parts") or []:
        kanit = parca_kaniti(parca)
        kanit["evidence_id"] = parca.get("evidence_id")
        kanitlar[parca["part_id"]] = kanit
        if kanit["assembly_state"] == "UNKNOWN":
            belirsiz = True
        kayit = {
            "part_id": parca["part_id"],
            "class_id": parca["class_id"],
            "class_name": parca["class_name"],
            "assembly_state": kanit["assembly_state"],
            "visibility": parca["visibility"],
            "evidence_ids": [parca["evidence_id"]],
        }
        kanit["kayit"] = kayit
        if parca.get("region_id"):
            kayit["region_id"] = parca["region_id"]
        parcalar.append(kayit)
    bulgular = []
    _e01(recete, gozlem, kanitlar, bulgular)
    olcu_eksik = _e02(recete, gozlem, kanitlar, bulgular)
    _e03(recete, kanitlar, bulgular)
    kapatma, engeller = _e04(recete, gozlem, kanitlar, bulgular)
    if olcu_eksik or kapatma == "eksik":
        belirsiz = True
    if (recete.get("verification") or {}).get("status") != "VERIFIED":
        belirsiz = True
    for bulgu in bulgular:
        if bulgu.get("error_code") != "E02":
            continue
        kanit = kanitlar.get(bulgu.get("part_id")) or {}
        kayit = kanit.get("kayit")
        if isinstance(kayit, dict) and kayit.get("visibility") == "VISIBLE":
            kayit["assembly_state"] = "PARTIAL"
            kanit["assembly_state"] = "PARTIAL"
    return {
        "schema_version": "1.3.0",
        "session_id": gozlem["session_id"],
        "decision_point_id": gozlem["decision_point_id"],
        "frame_id": gozlem["frame_id"],
        "timestamp_ms": gozlem["timestamp_ms"],
        "producer": "decision_engine",
        "experiment": None,
        "parts": parcalar,
        "error_codes": kodlari_sirala(bulgular),
        "findings": _sirali(bulgular),
        "risk": risk_belirle(bulgular, engeller, belirsiz),
        "blocked_actions": engeller,
    }


def _e01(recete, gozlem, kanitlar, bulgular):
    beklenen = set(beklenen_parcalar(recete))
    for parca in gozlem.get("parts") or []:
        kimlik = parca["part_id"]
        kanit = kanitlar.get(kimlik) or {}
        if kimlik not in beklenen or not kanit.get("yok"):
            continue
        bulgu_ekle(
            bulgular,
            "E01",
            kimlik,
            "Doğrulanmış sıra bu parçayı bekliyor. Bölge görünür ve parça kutusu yok.",
            [parca.get("evidence_id")],
        )


def _e02(recete, gozlem, kanitlar, bulgular):
    if not _bayrak(recete, "tolerances_measured"):
        return False
    eksik = False
    for olcu in recete.get("geometry_requirements") or []:
        if olcu.get("measure") != "gap_mm" or olcu.get("error_code") != "E02":
            continue
        if olcu.get("status") != "MEASURED" or olcu.get("comparator") not in KARSILASTIR:
            continue
        if not _sayi(olcu.get("tolerance_mm")):
            continue
        parca = _parca(gozlem, olcu.get("part_id"))
        if parca is None or parca.get("visibility") != "VISIBLE":
            continue
        if parca.get("region_id") != olcu.get("region_id"):
            eksik = True
            continue
        if not _sayi(parca.get("gap_mm")):
            eksik = True
            continue
        uyar = olcu_uyuyor(olcu.get("comparator"), parca.get("gap_mm"), olcu.get("tolerance_mm"))
        if uyar is False:
            bulgu_ekle(
                bulgular,
                "E02",
                parca["part_id"],
                "Kalibre boşluk, doğrulanmış tolerans karşılaştırmasını sağlamadı.",
                [parca.get("evidence_id")],
            )
    return eksik


def _e03(recete, kanitlar, bulgular):
    for once, sonra in fiziksel_kenarlar(recete):
        onceki = kanitlar.get(once) or {}
        sonraki = kanitlar.get(sonra) or {}
        if not sonraki.get("var") or not onceki.get("yok"):
            continue
        bulgu_ekle(
            bulgular,
            "E03",
            sonra,
            "Doğrulanmış bağımlılıkta sonraki parça görünür, öncül görünür biçimde yok.",
            _kimlik_kaniti(once, sonra, kanitlar),
        )


def _e04(recete, gozlem, kanitlar, bulgular):
    if not _bayrak(recete, "close_preconditions_verified"):
        return None, []
    kayitlar = [
        kayit
        for kayit in recete.get("close_preconditions") or []
        if kayit.get("status") == "VERIFIED"
    ]
    if not kayitlar:
        return None, []
    uyumsuz = []
    eksik = False
    for kayit in kayitlar:
        for istenen in kayit.get("required_states") or []:
            kanit = kanitlar.get(istenen.get("part_id"))
            if kanit is None or (not kanit.get("var") and not kanit.get("yok")):
                eksik = True
                continue
            hedef = istenen.get("assembly_state")
            if hedef == "FULL" and not kanit.get("var"):
                uyumsuz.append(kayit.get("part_id"))
            elif hedef == "MISSING" and not kanit.get("yok"):
                uyumsuz.append(kayit.get("part_id"))
            elif hedef not in ("FULL", "MISSING"):
                eksik = True
    if eksik:
        return "eksik", []
    eylemler = _engeller(uyumsuz)
    if uyumsuz and gozlem.get("event_type") == "CLOSE":
        for kayit in kayitlar:
            if kayit.get("part_id") not in uyumsuz:
                continue
            bulgu_ekle(
                bulgular,
                "E04",
                kayit["part_id"],
                "CLOSE olayında doğrulanmış kapatma koşulu tutmuyor.",
                _durum_kaniti(kayit.get("required_states") or [], kanitlar),
            )
        return "ihlal", eylemler
    if uyumsuz:
        return "engel", eylemler
    return "uygun", []


def _engeller(parca_kimlikleri):
    eylemler = []
    for kimlik in parca_kimlikleri:
        if not isinstance(kimlik, str) or not kimlik:
            continue
        eylem = {"action": "CLOSE", "part_id": kimlik}
        if eylem not in eylemler:
            eylemler.append(eylem)
    return eylemler


def _kimlik_kaniti(once, sonra, kanitlar):
    return [
        kanit.get("evidence_id")
        for kimlik in (once, sonra)
        for kanit in [kanitlar.get(kimlik) or {}]
        if kanit.get("evidence_id")
    ]


def _durum_kaniti(istenenler, kanitlar):
    return [
        (kanitlar.get(istenen.get("part_id")) or {}).get("evidence_id")
        for istenen in istenenler
        if (kanitlar.get(istenen.get("part_id")) or {}).get("evidence_id")
    ]


def _sirali(bulgular):
    return sorted(bulgular, key=lambda kayit: (kayit["error_code"], kayit["part_id"]))


def _parca(gozlem, part_id):
    for parca in gozlem.get("parts") or []:
        if parca.get("part_id") == part_id:
            return parca
    return None


def _bayrak(recete, ad):
    dogrulama = recete.get("verification") or {}
    return dogrulama.get("status") == "VERIFIED" and dogrulama.get(ad) is True


def _sayi(deger):
    return type(deger) in (int, float) and not isinstance(deger, bool)
