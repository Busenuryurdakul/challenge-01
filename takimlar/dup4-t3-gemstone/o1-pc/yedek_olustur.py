"""O1 sonuc klasorunu dondurur: ZIP + SHA256 manifest. Mevcut sonuclarin uzerine yazmaz."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

TAKIM = Path(__file__).resolve().parents[1]
KAYNAK = TAKIM / "o1-sonuclar"
ARSIV_KOK = TAKIM / "o1-pc" / "arsiv"
IKINCI = Path.home() / "Documents" / "dup4-o1-yedek"


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with yol.open("rb") as tutamac:
        for parca in iter(lambda: tutamac.read(1024 * 1024), b""):
            h.update(parca)
    return h.hexdigest()


def main():
    if not KAYNAK.is_dir():
        raise SystemExit("o1-sonuclar yok")
    damga = datetime.now().strftime("%Y-%m-%d-%H%M")
    hedef = ARSIV_KOK / damga
    if hedef.exists():
        raise SystemExit("arsiv zaten var: " + str(hedef))
    hedef.mkdir(parents=True)

    dosyalar = sorted(p for p in KAYNAK.rglob("*") if p.is_file())
    manifest = {
        "olusturma": datetime.now().isoformat(timespec="seconds"),
        "kaynak": str(KAYNAK),
        "dosya_sayisi": len(dosyalar),
        "dosyalar": [],
    }
    zip_yol = hedef / "o1-sonuclar.zip"
    with zipfile.ZipFile(zip_yol, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for yol in dosyalar:
            goreli = yol.relative_to(KAYNAK).as_posix()
            zf.write(yol, arcname="o1-sonuclar/" + goreli)
            manifest["dosyalar"].append({
                "yol": goreli,
                "bayt": yol.stat().st_size,
                "sha256": sha256(yol),
            })
    manifest["zip"] = zip_yol.name
    manifest["zip_sha256"] = sha256(zip_yol)
    manifest["zip_bayt"] = zip_yol.stat().st_size
    (hedef / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ikinci = IKINCI / damga
    ikinci.mkdir(parents=True, exist_ok=False)
    shutil.copy2(zip_yol, ikinci / zip_yol.name)
    shutil.copy2(hedef / "manifest.json", ikinci / "manifest.json")
    print(json.dumps({
        "arsiv": str(hedef),
        "ikinci_kopya": str(ikinci),
        "dosya_sayisi": len(dosyalar),
        "zip_sha256": manifest["zip_sha256"],
        "zip_bayt": manifest["zip_bayt"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
