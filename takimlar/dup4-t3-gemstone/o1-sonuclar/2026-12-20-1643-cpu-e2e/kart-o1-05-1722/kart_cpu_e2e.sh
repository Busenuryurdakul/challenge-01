#!/usr/bin/env bash
# Yalnız CPU. TIDL, remoteproc, IPC, reboot yok. Önceki klasörlere yazmaz.
set -u
K="$1"
PAKET="${2:-kart_cpu_e2e_kod.tar.gz}"
S="$K/sonuc"
if [ -e "$S" ]; then echo "sonuc_zaten_var"; exit 2; fi
mkdir -p "$S"
cd "$K" && tar xzf "$PAKET"
T="$K/repo/takimlar/dup4-t3-gemstone"
M="$HOME/o1-aktarim/model/v19_best.onnx"
G="$HOME/o1-aktarim/test-seti"
source /opt/t3-edgeai-env >/dev/null 2>&1
{
  echo "tarih=$(date -Is)"; hostname; uptime
  sha256sum "$M"
  python3 -c "import onnxruntime as o, cv2, numpy, jsonschema; print('ort', o.__version__, 'cv2', cv2.__version__, 'numpy', numpy.__version__, 'jsonschema', jsonschema.__version__)"
} > "$S/ortam.txt" 2>&1

cd "$T"
mkdir -p "$T/model" && cp "$M" "$T/model/v19_best.onnx"
timeout 120 python3 -c "import json, sys; sys.path.insert(0, 'src'); from edge.healthcheck import sistemi_hazirla; print(json.dumps(sistemi_hazirla(), ensure_ascii=False, indent=1, default=str))" > "$S/healthcheck.json" 2>&1
echo "healthcheck=$?" | tee -a "$S/cikis.txt"
echo "== testler =="
timeout 900 python3 "$K/kart_testler.py" --tests tests --cikti "$S/testler.json" > "$S/testler.log" 2>&1
echo "testler=$?" | tee -a "$S/cikis.txt"
grep OZET "$S/testler.log"

echo "== juri girisi (degerlendir.sh) =="
TAKIM_DIZINI="$T" TEST_SETI="$T/test-seti" CIKTI_DIZINI="$S/juri" timeout 300 bash degerlendir.sh > "$S/juri.log" 2>&1
echo "juri=$?" | tee -a "$S/cikis.txt"
cat "$S/juri/sonuc.durum.json" 2>/dev/null; ls "$S/juri"

echo "== V19 CPU temsili oturum =="
timeout 600 python3 "$K/kart_v19_oturum.py" --takim "$T" --model "$M" --kareler "$G/goruntuler" --etiketler "$G/etiketler" --cikti "$S/v19_oturum" > "$S/v19_oturum.log" 2>&1
echo "v19_oturum=$?" | tee -a "$S/cikis.txt"
tail -n 3 "$S/v19_oturum.log"

rm -f "$T/model/v19_best.onnx"
uptime >> "$S/ortam.txt"
cd "$K" && tar czf "$K.sonuc.tar.gz" sonuc kart_testler.py kart_v19_oturum.py kart_cpu_e2e.sh && sha256sum "$K.sonuc.tar.gz"
