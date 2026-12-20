#!/usr/bin/env bash
# Teslim dalı, yalnız CPU. TIDL, remoteproc, IPC, reboot yok. Önceki klasörlere yazmaz.
# Kullanım: bash kart_teslim.sh <klasor> <paket.tar.gz>
set -u
K="$1"
PAKET="$2"
S="$K/sonuc"
if [ -e "$S" ]; then echo "sonuc_zaten_var"; exit 2; fi
mkdir -p "$S"
cd "$K" && tar xzf "$PAKET"
T="$K/repo/takimlar/dup4-t3-gemstone"
M="$HOME/o1-aktarim/model/v19_best.onnx"
source /opt/t3-edgeai-env >/dev/null 2>&1
{
  echo "tarih=$(date -Is)"; echo "paket=$PAKET $(sha256sum "$PAKET" | cut -c1-16)"; hostname; uptime
  sha256sum "$M"
  python3 -c "import onnxruntime as o, cv2, numpy; print('ort', o.__version__, 'cv2', cv2.__version__, 'numpy', numpy.__version__)"
  ls "$T/test-seti/goruntuler" | wc -l
} > "$S/ortam.txt" 2>&1

cd "$T"
cp "$M" "$T/model/v19_best.onnx"

echo "== testler =="
timeout 1200 python3 "$K/kart_testler.py" --tests tests --cikti "$S/testler.json" > "$S/testler.log" 2>&1
echo "testler=$?" | tee -a "$S/cikis.txt"
grep OZET "$S/testler.log"

echo "== juri girisi (degerlendir.sh, 301 goruntu, CPU) =="
mkdir -p "$S/juri"
env TAKIM_DIZINI="$T" TEST_SETI="$T/test-seti" CIKTI_DIZINI="$S/juri" timeout 1800 bash degerlendir.sh > "$S/juri.log" 2> "$S/juri.err"
echo "juri=$?" | tee -a "$S/cikis.txt"
tail -n 5 "$S/juri.log"
ls "$S/juri"

rm -f "$T/model/v19_best.onnx"
uptime >> "$S/ortam.txt"
cd "$K" && tar czf "$K.sonuc.tar.gz" sonuc kart_testler.py kart_teslim.sh && sha256sum "$K.sonuc.tar.gz"
