#!/usr/bin/env bash
set -euo pipefail
IS=/is
LOG=$IS/cikti/derleme_2_sekilli.log
exec > >(tee -a "$LOG") 2>&1
export TIDL_TOOLS_PATH=$IS/tools/tidl_tools
export LD_LIBRARY_PATH=$TIDL_TOOLS_PATH
date -Iseconds

echo "=== sekil bilgisi ==="
python3 $IS/sekil.py

echo "=== V19 sekilli derleme 8 bit ==="
cd $IS/o1-aktarim
rm -rf $IS/cikti/artifacts_v19
python3 olcum/tidl_derle.py \
  --model $IS/model_tidl/v19_best_sekilli.onnx \
  --kalibrasyon kalibrasyon \
  --artifacts $IS/cikti/artifacts_v19 \
  --cikti $IS/cikti/rapor_v19
ls -la $IS/cikti/artifacts_v19 $IS/cikti/artifacts_v19/tempDir 2>/dev/null || true
date -Iseconds
