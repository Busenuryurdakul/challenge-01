"""Bağımlılık grafı. Düğüm part_id'dir. Doğrulanmamış kenar kural olmaz."""

from collections import deque

from core.init import UygulamaHatasi


def _parca_kimlikleri(recete):
    kimlikler = []
    for parca in recete.get("parts") or []:
        kimlik = parca.get("part_id")
        if isinstance(kimlik, str) and kimlik and kimlik not in kimlikler:
            kimlikler.append(kimlik)
    return kimlikler


def _dogrulandi(recete, bayrak):
    dogrulama = recete.get("verification") or {}
    return dogrulama.get("status") == "VERIFIED" and dogrulama.get(bayrak) is True


def fiziksel_kenarlar(recete):
    """Yalnız VERIFIED reçete bayrağı ve VERIFIED kayıt kenar üretir."""
    if not isinstance(recete, dict):
        raise UygulamaHatasi("recete_yok")
    kimlikler = set(_parca_kimlikleri(recete))
    kenarlar = []

    def ekle(once, sonra):
        if once not in kimlikler or sonra not in kimlikler:
            raise UygulamaHatasi("tanimsiz_parca")
        if once == sonra or (once, sonra) in kenarlar:
            return
        kenarlar.append((once, sonra))

    if _dogrulandi(recete, "dependencies_verified"):
        for kayit in recete.get("dependencies") or []:
            if kayit.get("status") != "VERIFIED":
                continue
            sonra = kayit.get("part_id")
            for once in kayit.get("depends_on") or []:
                ekle(once, sonra)
    if _dogrulandi(recete, "sequence_verified"):
        sira = recete.get("sequence") or {}
        if sira.get("status") == "VERIFIED":
            sirali = sira.get("part_ids") or []
            for once, sonra in zip(sirali, sirali[1:]):
                ekle(once, sonra)
    if dongu_mu(kenarlar):
        raise UygulamaHatasi("bagimlilik_dongusu")
    return kenarlar


def beklenen_parcalar(recete):
    """Doğrulanmış sıradaki parçalar. Boş veya doğrulanmamış sıra kimseyi beklemez."""
    if not _dogrulandi(recete, "sequence_verified"):
        return []
    sira = recete.get("sequence") or {}
    if sira.get("status") != "VERIFIED":
        return []
    kimlikler = set(_parca_kimlikleri(recete))
    sonuc = []
    for kimlik in sira.get("part_ids") or []:
        if kimlik not in kimlikler:
            raise UygulamaHatasi("tanimsiz_parca")
        if kimlik not in sonuc:
            sonuc.append(kimlik)
    return sonuc


def dongu_mu(kenarlar):
    dugumler = set()
    komsu = {}
    for once, sonra in kenarlar:
        dugumler.add(once)
        dugumler.add(sonra)
        komsu.setdefault(once, [])
        komsu.setdefault(sonra, [])
        if sonra not in komsu[once]:
            komsu[once].append(sonra)
    giren = {dugum: 0 for dugum in dugumler}
    for once in komsu:
        for sonra in komsu[once]:
            giren[sonra] += 1
    kuyruk = deque(dugum for dugum, sayi in giren.items() if sayi == 0)
    sayilan = 0
    while kuyruk:
        dugum = kuyruk.popleft()
        sayilan += 1
        for sonra in komsu.get(dugum, []):
            giren[sonra] -= 1
            if giren[sonra] == 0:
                kuyruk.append(sonra)
    return sayilan != len(dugumler)
