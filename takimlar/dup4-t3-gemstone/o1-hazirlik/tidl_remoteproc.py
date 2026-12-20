from pathlib import Path
import json

kayit = {"libtivision": {}, "remoteproc": []}
for yol in (Path("/usr/lib/libtivision_apps.so"), Path("/lib/libtivision_apps.so")):
    kayit["libtivision"][str(yol)] = {
        "exists": yol.exists(),
        "is_file": yol.is_file(),
        "is_dir": yol.is_dir(),
        "is_symlink": yol.is_symlink(),
        "hedef": str(yol.resolve()) if yol.exists() else None,
        "boyut": yol.stat().st_size if yol.exists() and yol.is_file() else None,
        "icerik": sorted(p.name for p in yol.iterdir()) if yol.is_dir() else None,
    }
for rp in sorted(Path("/sys/class/remoteproc").glob("remoteproc*")):
    satir = {"ad": rp.name}
    for alan in ("name", "state", "firmware"):
        p = rp / alan
        satir[alan] = p.read_text(encoding="utf-8", errors="replace").strip() if p.is_file() else None
    kayit["remoteproc"].append(satir)
hedef = Path.home() / "o1-aktarim" / "sonuclar" / "tidl_ortam" / "tidl_remoteproc.json"
hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(kayit, ensure_ascii=False, indent=2))
