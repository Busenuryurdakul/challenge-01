"""Kart CPU uçtan uca denemesi için güncel kod paketi. Ağırlık dosyası girmez."""

import hashlib
import io
import sys
import tarfile
from pathlib import Path

TAKIM = Path(__file__).resolve().parents[2]
REPO = TAKIM.parents[1]
HEDEF = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "kart_cpu_e2e_kod.tar.gz")
TAM = "--tam" in sys.argv
TAKIM_ICERIK = ("src", "configs", "schemas", "tests", "examples", "test-seti", "degerlendir.sh", "requirements.txt")
TAKIM_DISI = {"training", "o1-aktarim", "o1-sonuclar", "o1-v20-aday", "o1-uctan-uca", "kayitlar-v20-aday", "arsiv", ".git"}
ATLA = {"__pycache__", ".pytest_cache"}
YASAK = {".onnx", ".pt", ".bin", ".zip"}


def ekle(tar, yol, ad):
    if yol.is_dir():
        for alt in sorted(yol.iterdir()):
            if alt.name in ATLA:
                continue
            ekle(tar, alt, ad + "/" + alt.name)
        return
    if yol.suffix.lower() in YASAK:
        return
    veri = yol.read_bytes()
    if yol.suffix in (".sh", ".py"):
        veri = veri.replace(b"\r\n", b"\n")
    bilgi = tarfile.TarInfo(ad)
    bilgi.size = len(veri)
    bilgi.mode = 0o755 if yol.suffix == ".sh" else 0o644
    tar.addfile(bilgi, io.BytesIO(veri))


def main():
    if HEDEF.exists():
        raise SystemExit("paket_zaten_var")
    with tarfile.open(HEDEF, "w:gz") as tar:
        ekle(tar, REPO / "olcum", "repo/olcum")
        icerik = TAKIM_ICERIK
        if TAM:
            icerik = sorted(yol.name for yol in TAKIM.iterdir() if yol.name not in TAKIM_DISI and yol.name not in ATLA)
        for ad in icerik:
            ekle(tar, TAKIM / ad, "repo/takimlar/dup4-t3-gemstone/" + ad)
    with tarfile.open(HEDEF) as tar:
        adlar = tar.getnames()
    print(HEDEF.name, hashlib.sha256(HEDEF.read_bytes()).hexdigest(), len(adlar))
    if any(Path(ad).suffix.lower() in YASAK for ad in adlar):
        sys.exit("agirlik_pakette")


if __name__ == "__main__":
    main()
