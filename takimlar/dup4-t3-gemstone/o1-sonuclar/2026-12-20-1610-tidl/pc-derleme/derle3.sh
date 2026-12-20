#!/usr/bin/env bash
set -uo pipefail
IS=/is
LOG=$IS/cikti/derleme_3_sarmalayici.log
exec > >(tee -a "$LOG") 2>&1
export TIDL_TOOLS_PATH=$IS/tools/tidl_tools
export LD_LIBRARY_PATH=$TIDL_TOOLS_PATH
date -Iseconds
python3 $IS/derle_v19.py --model $IS/model_tidl/v19_best_sekilli.onnx --artifacts $IS/cikti/artifacts_v19_8bit
echo "cikis=$?"
find $IS/cikti/artifacts_v19_8bit -maxdepth 2 -type f -printf "%s %p\n" | sort -k2
date -Iseconds
