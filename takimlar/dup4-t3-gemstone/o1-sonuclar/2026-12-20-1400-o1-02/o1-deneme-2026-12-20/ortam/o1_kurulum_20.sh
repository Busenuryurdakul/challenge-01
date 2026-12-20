#!/usr/bin/env bash
set -euo pipefail
S="$HOME/o1-deneme-2026-12-20"
mkdir -p "$S/ortam"
{
  echo "hostname=$(hostname)"
  echo "date=$(date -Iseconds)"
  echo "--- once env ---"
  ls -l /opt/t3-edgeai-env 2>&1 || true
  python3 -c "import jsonschema" 2>&1 || true
} > "$S/ortam/kurulum_oncesi.txt"

sudo -n apt-get update
sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y t3-gem-o1-edgeai git
python3 -m pip install --user --disable-pip-version-check 'jsonschema>=4.17,<5'

python3 - <<'PY'
import zipfile
from pathlib import Path
ev = Path.home()
for ad in ("dup4-o1-takim.zip", "o1-aktarim-2026-12-20.zip", "test-seti-301.zip"):
    with zipfile.ZipFile(ev / ad) as z:
        z.extractall(ev)
    print("acildi", ad)
PY

{
  echo "--- sonra ---"
  dpkg -l t3-gem-o1-edgeai arm-tidl-j722s t3-onnxruntime t3-edgeai-firmware | tail -n 4
  ls -l /opt/t3-edgeai-env
  python3 -m pip list --user 2>/dev/null
  ls "$HOME"
} > "$S/ortam/kurulum_sonrasi.txt"
cat "$S/ortam/kurulum_sonrasi.txt"
