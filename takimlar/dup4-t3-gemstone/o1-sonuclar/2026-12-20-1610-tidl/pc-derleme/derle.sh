#!/usr/bin/env bash
set -euo pipefail
REL=11_00_06_00
URL=https://software-dl.ti.com/jacinto7/esd/tidl-tools/$REL
IS=/is
LOG=$IS/cikti/derleme.log
mkdir -p $IS/cikti
exec > >(tee -a "$LOG") 2>&1

echo "=== ortam ==="
date -Iseconds
cat /etc/os-release | head -n 2
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 python3-pip wget ca-certificates libyaml-cpp-dev libglib2.0-dev libgl1 libglib2.0-0 >/dev/null
python3 --version
pip3 install -q numpy==1.23.0 pyyaml protobuf==3.20.3 onnx==1.14.0 opencv-python-headless==4.8.1.78
pip3 install -q $URL/OSRT_TOOLS/X86_64_LINUX/UBUNTU_22_04/onnxruntime_tidl-1.15.0-cp310-cp310-linux_x86_64.whl

mkdir -p $IS/tools
cd $IS/tools
if [ ! -d tidl_tools ]; then
  wget -q $URL/TIDL_TOOLS/AM67A/tidl_tools.tar.gz
  sha256sum tidl_tools.tar.gz | tee $IS/cikti/tidl_tools_sha256.txt
  tar -xzf tidl_tools.tar.gz
  rm tidl_tools.tar.gz
fi
cd tidl_tools
[ -e libvx_tidl_rt.so.1.0 ] || ln -s libvx_tidl_rt.so libvx_tidl_rt.so.1.0
export TIDL_TOOLS_PATH=$(pwd)
export LD_LIBRARY_PATH=${LD_LIBRARY_PATH:-}:$TIDL_TOOLS_PATH
ls $TIDL_TOOLS_PATH | head -n 40
cat $TIDL_TOOLS_PATH/version.txt 2>/dev/null || true

python3 - <<'PY'
import onnxruntime as ort, numpy, cv2
print("ort", ort.__version__, ort.get_available_providers())
print("numpy", numpy.__version__, "cv2", cv2.__version__)
PY

echo "=== V19 derleme 8 bit ==="
cd $IS/o1-aktarim
sha256sum model/v19_best.onnx
rm -rf $IS/cikti/artifacts_v19
python3 olcum/tidl_derle.py \
  --model model/v19_best.onnx \
  --kalibrasyon kalibrasyon \
  --artifacts $IS/cikti/artifacts_v19 \
  --cikti $IS/cikti/rapor_v19
echo "derleme_cikis=$?"
ls -la $IS/cikti/artifacts_v19
grep -h -E "Offloaded Nodes|subgraphs" $LOG | tail -n 5 || true
date -Iseconds
