"""Eğitimde kullanılmayan tohumla sınıflandırma test seti üretir.

Biçim: docs.t3gemstone.org test seti biçimleri, sınıflandırma.
"""

from __future__ import annotations

import random
from pathlib import Path

from sekil import SINIFLAR, uret, yaz

KOK = Path(__file__).resolve().parents[1]
TEST = KOK / "test-seti"
TOHUM = 2027
SINIF_BASINA = 12


def main() -> None:
    rng = random.Random(TOHUM)
    (TEST / "siniflar.txt").write_text("\n".join(SINIFLAR) + "\n", encoding="utf-8")
    for sinif in SINIFLAR:
        for indeks in range(1, SINIF_BASINA + 1):
            yaz(TEST / "goruntuler" / sinif / f"ornek_{indeks:03d}.png", uret(sinif, rng))
    print(f"{len(SINIFLAR) * SINIF_BASINA} test görüntüsü yazıldı: {TEST}")


if __name__ == "__main__":
    main()
