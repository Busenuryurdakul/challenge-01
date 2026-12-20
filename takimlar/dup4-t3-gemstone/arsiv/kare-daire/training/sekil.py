"""Eğitim ve test görüntüleri için ortak sentetik kare ve daire üretici."""

from __future__ import annotations

import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from goruntu import png_yaz  # noqa: E402

BOYUT = 16
SINIFLAR = ("kare", "daire")


def kare(rng: random.Random) -> list[list[int]]:
    goruntu = _zemin(rng)
    x0 = rng.randint(2, 5)
    y0 = rng.randint(2, 5)
    kenar = rng.randint(7, 10)
    _boya(goruntu, rng, lambda x, y: x0 <= x < x0 + kenar and y0 <= y < y0 + kenar)
    return goruntu


def daire(rng: random.Random) -> list[list[int]]:
    goruntu = _zemin(rng)
    merkez_x = rng.uniform(6.5, 9.5)
    merkez_y = rng.uniform(6.5, 9.5)
    yaricap = rng.uniform(3.6, 5.4)
    yaricap2 = yaricap * yaricap
    _boya(goruntu, rng, lambda x, y: (x + 0.5 - merkez_x) ** 2 + (y + 0.5 - merkez_y) ** 2 <= yaricap2)
    return goruntu


def uret(sinif: str, rng: random.Random) -> list[list[int]]:
    return kare(rng) if sinif == "kare" else daire(rng)


def yaz(yol: Path, pikseller: list[list[int]]) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    png_yaz(yol, pikseller)


def _zemin(rng: random.Random) -> list[list[int]]:
    return [[rng.randint(0, 40) for _ in range(BOYUT)] for _ in range(BOYUT)]


def _boya(goruntu: list[list[int]], rng: random.Random, icinde) -> None:
    renk = rng.randint(190, 255)
    for y in range(BOYUT):
        for x in range(BOYUT):
            if icinde(x, y):
                goruntu[y][x] = min(255, max(0, renk + rng.randint(-20, 20)))
