#!/usr/bin/env bash
# O1 ortamını açar ve paket doğrulamasını çalıştırır. Kart sonucu üretmez.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
cd "$KOK"
if [[ -f /opt/t3-edgeai-env ]]; then
  # shellcheck disable=SC1091
  source /opt/t3-edgeai-env
fi
python3 olcum/dogrula.py
python3 olcum/kart_kontrol.py
