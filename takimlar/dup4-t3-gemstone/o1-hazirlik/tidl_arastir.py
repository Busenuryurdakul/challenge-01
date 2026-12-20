"""O1 TIDL ortam taramasi. Sistem paketini degistirmez, kurulum yapmaz."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

CIKTI = Path.home() / "o1-aktarim" / "sonuclar" / "tidl_ortam"
ARAMA_KOKLERI = [
    Path("/usr"),
    Path("/lib"),
    Path("/opt"),
    Path("/home"),
    Path("/usr/local"),
]
ANAHTARLAR = (
    "tidl",
    "TIDL",
    "edgeai",
    "edge-ai",
    "onnxruntime",
    "libvx",
    "openvx",
    "tivision",
)


def komut(args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=30)
        return {"kod": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}
    except Exception as exc:
        return {"kod": None, "stdout": "", "stderr": str(exc)}


def oku(yol, limit=4000):
    yol = Path(yol)
    if not yol.is_file():
        return None
    try:
        return yol.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError as exc:
        return str(exc)


def cihaz_agaci():
    kok = Path("/proc/device-tree")
    kayit = {}
    for ad in ("model", "compatible"):
        yol = kok / ad
        if yol.is_file():
            kayit[ad] = yol.read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
    return kayit


def paketler():
    p = komut(["dpkg-query", "-W", "-f", "${Package}\t${Version}\t${Status}\n"])
    satirlar = []
    for satir in (p.get("stdout") or "").splitlines():
        dusuk = satir.lower()
        if any(a.lower() in dusuk for a in ("tidl", "edgeai", "t3-gem", "t3-edge", "onnx", "openvx", "opencv", "numpy")):
            satirlar.append(satir)
    return satirlar


def pythonlar():
    adaylar = []
    for ad in ("python3", "python3.10", "python3.11", "python3.12", "python"):
        yol = shutil.which(ad)
        if yol:
            adaylar.append({"ad": ad, "yol": yol, "surum": komut([yol, "--version"])})
    venvler = []
    for kok in (Path.home(), Path("/opt"), Path("/usr/local")):
        if not kok.exists():
            continue
        for yol in kok.rglob("pyvenv.cfg"):
            venvler.append(str(yol.parent))
            if len(venvler) >= 40:
                break
    return {"yorumlayicilar": adaylar, "sanal_ortamlar": venvler, "sys_executable": sys.executable, "sys_path": sys.path}


def kutuphaneler():
    bulunan = []
    bakilan = 0
    for kok in ARAMA_KOKLERI:
        if not kok.exists():
            continue
        for yol in kok.rglob("*"):
            bakilan += 1
            if bakilan > 250000:
                break
            ad = yol.name
            if not any(a.lower() in ad.lower() for a in ANAHTARLAR):
                continue
            if yol.is_file() or yol.is_dir() or yol.is_symlink():
                bulunan.append(str(yol))
            if len(bulunan) >= 400:
                return {"bulunan": bulunan, "kesildi": True, "bakilan": bakilan}
    return {"bulunan": bulunan, "kesildi": False, "bakilan": bakilan}


def saglayicilar():
    rapor = {"sistem": None, "dup4_lib": None}
    try:
        import onnxruntime as ort

        rapor["sistem"] = {
            "surum": getattr(ort, "__version__", None),
            "dosya": getattr(ort, "__file__", None),
            "providers": list(ort.get_available_providers()),
        }
    except Exception as exc:
        rapor["sistem"] = {"hata": str(exc)}
    return rapor


def main():
    CIKTI.mkdir(parents=True, exist_ok=True)
    rapor = {
        "kurulum_yapilmadi": True,
        "sistem_paketi_degismedi": True,
        "kimlik": {
            "hostname": platform.node(),
            "makine": platform.machine(),
            "islemci": platform.processor(),
            "sistem": platform.system(),
            "surum": platform.version(),
            "python": sys.version,
            "device_tree": cihaz_agaci(),
            "cpuinfo": oku("/proc/cpuinfo"),
            "os_release": oku("/etc/os-release"),
            "nproc": komut(["nproc"]),
            "lscpu": komut(["lscpu"]),
            "free": komut(["free", "-h"]),
        },
        "hizlandirici_izleri": {
            "dev": sorted(str(p) for p in Path("/dev").glob("*") if any(a in p.name.lower() for a in ("tidl", "c7", "dma", "dri", "video"))),
            "sys_class": {
                "misc": sorted(p.name for p in Path("/sys/class/misc").glob("*")) if Path("/sys/class/misc").is_dir() else [],
            },
        },
        "ortam_dosyalari": {
            "/opt": sorted(str(p) for p in Path("/opt").iterdir()) if Path("/opt").is_dir() else None,
            "/opt/t3-edgeai-env": Path("/opt/t3-edgeai-env").is_file(),
            "TIDL_TOOLS_PATH": os.environ.get("TIDL_TOOLS_PATH"),
            "LD_LIBRARY_PATH": os.environ.get("LD_LIBRARY_PATH"),
            "PYTHONPATH": os.environ.get("PYTHONPATH"),
            "uEnv": oku("/boot/uEnv.txt"),
        },
        "paketler": paketler(),
        "python": pythonlar(),
        "kutuphaneler": kutuphaneler(),
        "onnxruntime": saglayicilar(),
        "gereksinim": {
            "tidl_icin": [
                "t3-gem-o1-edgeai / TI ONNX Runtime",
                "TIDLExecutionProvider ve TIDLCompilationProvider",
                "TIDL_TOOLS_PATH",
                "TIDL derleme artifact klasoru",
                "kalibrasyon goruntuleri",
                "root veya TIDL aygit erisimi",
            ]
        },
    }
    (CIKTI / "tidl_ortam.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "hostname": rapor["kimlik"]["hostname"],
        "model": rapor["kimlik"]["device_tree"].get("model"),
        "opt": rapor["ortam_dosyalari"]["/opt"],
        "env": rapor["ortam_dosyalari"]["/opt/t3-edgeai-env"],
        "paket_sayisi": len(rapor["paketler"]),
        "kutuphane_sayisi": len(rapor["kutuphaneler"]["bulunan"]),
        "providers": rapor["onnxruntime"],
        "venv": rapor["python"]["sanal_ortamlar"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
