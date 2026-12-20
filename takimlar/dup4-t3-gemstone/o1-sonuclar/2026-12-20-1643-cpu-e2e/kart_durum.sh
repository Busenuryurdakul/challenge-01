#!/usr/bin/env bash
# Salt okunur kart durumu. TIDL, remoteproc, IPC işlemi yapmaz.
hostname; uptime
echo "--- D surec"
ps -eo pid,stat,cmd | awk '$2 ~ /^D/' || true
echo "--- dmesg (rproc/mbox/rpmsg hata)"
dmesg 2>/dev/null | grep -iE 'rproc|mbox|rpmsg' | grep -iE 'fail|error|timeout|-105' | tail -n 5
echo "--- python"
source /opt/t3-edgeai-env >/dev/null 2>&1
python3 - <<'EOF'
import importlib
for ad in ("onnxruntime", "cv2", "numpy", "jsonschema"):
    try:
        m = importlib.import_module(ad)
        print(ad, getattr(m, "__version__", "?"))
    except Exception as exc:
        print(ad, "YOK", type(exc).__name__)
EOF
dpkg -l t3-gem-o1-edgeai 2>/dev/null | tail -n 1
ls ~
df -h ~ | tail -n 1
