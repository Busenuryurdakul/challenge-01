#!/usr/bin/env bash
set -uo pipefail
IS=/is
AD=${1:-artifacts_v19_8bit_bas16}
MOD=${2:-16bit_cikis}
LOG=$IS/cikti/derleme_4_${AD}.log
exec > >(tee -a "$LOG") 2>&1
export TIDL_TOOLS_PATH=$IS/tools/tidl_tools
export LD_LIBRARY_PATH=$TIDL_TOOLS_PATH
date -Iseconds
M=$IS/model_tidl/v19_best_sekilli.onnx
EK=$(python3 $IS/ret_listesi.py $M $MOD)
echo "ek=$EK"
timeout 2400 python3 $IS/derle_v19.py --model $M --artifacts $IS/cikti/$AD --ek "$EK"
echo "cikis=$?"
find $IS/cikti/$AD -maxdepth 1 -type f -printf "%s %p\n" | sort -k2
date -Iseconds
