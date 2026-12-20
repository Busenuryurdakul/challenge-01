"""Sentetik kare ve daire görüntüleriyle lojistik regresyon eğitir.

Eğitim görüntüleri diske yazılmaz. Test seti ayrı tohumla training/test_seti_olustur.py tarafından üretilir.
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from sekil import BOYUT, SINIFLAR, uret

KOK = Path(__file__).resolve().parents[1]
MODEL_YOLU = KOK / "model" / "agirliklar.json"
TOHUM = 2026
SINIF_BASINA = 240
DEVIR = 50
OGRENME = 0.15
CEZA = 1e-4


def main() -> None:
    rng = random.Random(TOHUM)
    ornekler = []
    for etiket, sinif in enumerate(SINIFLAR):
        for _ in range(SINIF_BASINA):
            pikseller = uret(sinif, rng)
            ornekler.append(([deger / 255.0 for satir in pikseller for deger in satir], etiket))

    agirlik = [0.0] * (BOYUT * BOYUT)
    yanli = 0.0
    for _ in range(DEVIR):
        rng.shuffle(ornekler)
        for ozellik, etiket in ornekler:
            z = yanli + sum(w * x for w, x in zip(agirlik, ozellik))
            olasilik = 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))
            hata = olasilik - etiket
            for i, deger in enumerate(ozellik):
                agirlik[i] -= OGRENME * (hata * deger + CEZA * agirlik[i])
            yanli -= OGRENME * hata

    MODEL_YOLU.parent.mkdir(parents=True, exist_ok=True)
    MODEL_YOLU.write_text(
        json.dumps(
            {
                "genislik": BOYUT,
                "yukseklik": BOYUT,
                "siniflar": list(SINIFLAR),
                "agirlik": agirlik,
                "yanli": yanli,
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"model yazıldı: {MODEL_YOLU}")


if __name__ == "__main__":
    main()
