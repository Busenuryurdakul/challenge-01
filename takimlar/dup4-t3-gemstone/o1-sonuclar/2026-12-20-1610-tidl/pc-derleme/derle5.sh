#!/usr/bin/env bash
set -uo pipefail
REL=11_00_00_00
URL=https://software-dl.ti.com/jacinto7/esd/tidl-tools/$REL
IS=/is
AD=artifacts_v19_8bit_t110000
LOG=$IS/cikti/derleme_5_${AD}.log
exec > >(tee -a "$LOG") 2>&1
date -Iseconds
pip3 install -q --force-reinstall --no-deps $URL/OSRT_TOOLS/X86_64_LINUX/UBUNTU_22_04/onnxruntime_tidl-1.15.0-cp310-cp310-linux_x86_64.whl
mkdir -p $IS/tools_$REL && cd $IS/tools_$REL
if [ ! -d tidl_tools ]; then
  wget -q $URL/TIDL_TOOLS/AM67A/tidl_tools.tar.gz
  sha256sum tidl_tools.tar.gz | tee $IS/cikti/tidl_tools_${REL}_sha256.txt
  tar -xzf tidl_tools.tar.gz && rm tidl_tools.tar.gz
fi
cd tidl_tools
[ -e libvx_tidl_rt.so.1.0 ] || ln -s libvx_tidl_rt.so libvx_tidl_rt.so.1.0
export TIDL_TOOLS_PATH=$(pwd)
export LD_LIBRARY_PATH=$TIDL_TOOLS_PATH
cat version.txt
M=$IS/model_tidl/v19_best_sekilli.onnx
EK=$(python3 $IS/ret_listesi.py $M 8bit)
echo "ek=$EK"
timeout 2400 python3 $IS/derle_v19.py --model $M --artifacts $IS/cikti/$AD --ek "$EK"
echo "cikis=$?"
find $IS/cikti/$AD -maxdepth 1 -type f -printf "%s %p\n" | sort -k2
date -Iseconds
