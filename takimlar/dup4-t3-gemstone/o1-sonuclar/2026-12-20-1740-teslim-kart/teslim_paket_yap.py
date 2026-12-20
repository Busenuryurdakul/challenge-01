"""Teslim dalından kart paketi. Ağırlık dosyası girmez.

py -3 teslim_paket_yap.py temiz  -> HEAD (commit) içeriği
py -3 teslim_paket_yap.py agac   -> çalışma ağacı (izlenen + izlenmeyen, .gitignore hariç)
"""

import hashlib
import io
import subprocess
import sys
import tarfile
from pathlib import Path

AGAC = Path(r"C:\Users\MOSTER\Documents\GitHub\challenge-01-teslim-e01")
KAPSAM = ("takimlar/dup4-t3-gemstone/", "olcum/")
YASAK = {".onnx", ".pt", ".bin", ".zip"}
BURASI = Path(__file__).resolve().parent


def git(*arg, metin=True):
    return subprocess.run(["git", "-C", str(AGAC), *arg], check=True, capture_output=True, text=metin).stdout


def dosyalar(kip):
    if kip == "temiz":
        adlar = git("ls-tree", "-r", "--name-only", "HEAD").splitlines()
        return [(ad, lambda ad=ad: git("show", "HEAD:" + ad, metin=False)) for ad in adlar]
    adlar = git("ls-files").splitlines() + git("ls-files", "--others", "--exclude-standard").splitlines()
    return [(ad, lambda ad=ad: (AGAC / ad).read_bytes()) for ad in sorted(set(adlar)) if (AGAC / ad).is_file()]


def main():
    kip = sys.argv[1]
    hedef = BURASI / f"teslim_{kip}.tar.gz"
    if hedef.exists():
        raise SystemExit("paket_zaten_var")
    sayi = 0
    with tarfile.open(hedef, "w:gz") as tar:
        for ad, oku in dosyalar(kip):
            if not ad.startswith(KAPSAM) or Path(ad).suffix.lower() in YASAK or "__pycache__" in ad:
                continue
            veri = oku()
            if ad.endswith((".sh", ".py")):
                veri = veri.replace(b"\r\n", b"\n")
            bilgi = tarfile.TarInfo("repo/" + ad)
            bilgi.size = len(veri)
            bilgi.mode = 0o755 if ad.endswith(".sh") else 0o644
            tar.addfile(bilgi, io.BytesIO(veri))
            sayi += 1
    print(hedef.name, git("rev-parse", "--short", "HEAD").strip(), sayi, hedef.stat().st_size, hashlib.sha256(hedef.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
