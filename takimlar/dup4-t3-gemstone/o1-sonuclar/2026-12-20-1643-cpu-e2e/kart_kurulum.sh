#!/usr/bin/env bash
# CPU yolu kurulumu: TI paketi + kullanıcı jsonschema. onnxruntime pip ile kurulmaz.
# TIDL, remoteproc, IPC, reboot yok.
set -euo pipefail
S="$1"
if [ -e "$S" ]; then echo "kurulum_klasoru_zaten_var"; exit 2; fi
mkdir -p "$S"
{
  echo "tarih=$(date -Is)"; hostname; uptime
  dpkg -l t3-gem-o1-edgeai 2>&1 | tail -n 1 || true
  ls -l /opt/t3-edgeai-env 2>&1 || true
  python3 -c "import jsonschema" 2>&1 || true
} > "$S/kurulum_oncesi.txt"

sudo -n apt-get update > "$S/apt_update.log" 2>&1
sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y t3-gem-o1-edgeai > "$S/apt_install.log" 2>&1
python3 -m pip install --user --disable-pip-version-check 'jsonschema>=4.17,<5' > "$S/pip.log" 2>&1

if [ ! -e "$HOME/o1-aktarim" ]; then
  python3 -c "import zipfile, pathlib; zipfile.ZipFile(pathlib.Path.home() / 'o1-aktarim.zip').extractall(pathlib.Path.home())"
fi

{
  echo "tarih=$(date -Is)"
  dpkg -l t3-gem-o1-edgeai arm-tidl-j722s t3-onnxruntime t3-edgeai-firmware 2>&1 | tail -n 4
  ls -l /opt/t3-edgeai-env
  source /opt/t3-edgeai-env >/dev/null 2>&1
  python3 -c "import onnxruntime as o, cv2, numpy, jsonschema; print('ort', o.__version__, o.get_available_providers(), 'cv2', cv2.__version__, 'numpy', numpy.__version__, 'jsonschema', jsonschema.__version__)"
  sha256sum "$HOME/o1-aktarim/model/v19_best.onnx"
  ls "$HOME/o1-aktarim/test-seti/goruntuler" | wc -l
} > "$S/kurulum_sonrasi.txt" 2>&1
cat "$S/kurulum_sonrasi.txt"
