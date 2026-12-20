#!/usr/bin/env bash
# Yalnız edge.healthcheck.denetle; çıkarım, TIDL, remoteproc yok.
set -u
K="$1"
H="$K/healthcheck-$2"
if [ -e "$H" ]; then echo "healthcheck_zaten_var"; exit 2; fi
mkdir -p "$H"
T="$K/repo/takimlar/dup4-t3-gemstone"
cd "$T" || exit 3
source /opt/t3-edgeai-env >/dev/null 2>&1
cp "$HOME/o1-aktarim/model/v19_best.onnx" model/v19_best.onnx
timeout 120 python3 -c 'import json, sys; sys.path.insert(0, "src"); from edge.healthcheck import denetle; print(json.dumps(denetle(), ensure_ascii=False, indent=1, default=str))' > "$H/healthcheck.json" 2>&1
echo "healthcheck=$?" > "$H/cikis.txt"
rm -f model/v19_best.onnx
cat "$H/cikis.txt" "$H/healthcheck.json"
