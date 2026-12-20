#!/usr/bin/env bash
# TIDL çıkarım testi. TIDL aktif değilse ölçüm yazılmaz.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
cd "$KOK"
if [[ -f /opt/t3-edgeai-env ]]; then
  # shellcheck disable=SC1091
  source /opt/t3-edgeai-env
fi
python3 olcum/tidl_dogrula.py --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar"
python3 olcum/test_tidl.py --kart-zorunlu --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar/tidl"
