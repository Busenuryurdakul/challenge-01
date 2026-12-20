#!/usr/bin/env bash
# TIDL derlemesi. Root ve TIDL_TOOLS_PATH ister.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
cd "$KOK"
if [[ -f /opt/t3-edgeai-env ]]; then
  # shellcheck disable=SC1091
  source /opt/t3-edgeai-env
fi
python3 olcum/tidl_derle.py --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar"
