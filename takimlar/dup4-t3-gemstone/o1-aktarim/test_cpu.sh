#!/usr/bin/env bash
# CPU çıkarım testi. TIDL kullanmaz.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
cd "$KOK"
if [[ -f /opt/t3-edgeai-env ]]; then
  # shellcheck disable=SC1091
  source /opt/t3-edgeai-env
fi
python3 olcum/test_cpu.py --kart-zorunlu --cikti "$KOK/sonuclar/cpu"
