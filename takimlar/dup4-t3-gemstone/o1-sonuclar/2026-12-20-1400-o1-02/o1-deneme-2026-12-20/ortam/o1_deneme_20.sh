#!/usr/bin/env bash
set -u
S="$HOME/o1-deneme-2026-12-20"
D="$HOME/dup4"
A="$HOME/o1-aktarim"
mkdir -p "$S/ortam" "$S/aktarim"
source /opt/t3-edgeai-env
V19_SHA=a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d

adim() { echo; echo "=== $1 ==="; }

{
adim "kimlik"
hostname; date -Iseconds; uname -a; nproc; free -h
grep overlays= /boot/uEnv.txt
v4l2-ctl --list-devices 2>&1 || true
ls /dev/video* 2>&1 || true

adim "ortam izi"
cd "$D"
python3 -c "import json,sys; sys.path.insert(0,'src'); from edge.init import sistemi_hazirla; print(json.dumps(sistemi_hazirla(), ensure_ascii=False))"

adim "saglayicilar kullanici"
python3 -c "import onnxruntime as ort; print(ort.__version__, ort.get_available_providers())"
echo "TIDL_TOOLS_PATH=${TIDL_TOOLS_PATH:-yok}"
adim "saglayicilar root"
sudo -n -E bash -lc 'source /opt/t3-edgeai-env >/dev/null; python3 -c "import onnxruntime as ort; print(ort.get_available_providers())"'

adim "paket dogrulama uctan-uca"
python3 "$D/o1-uctan-uca/dogrula.py"; echo "cikis=$?"
adim "paket dogrulama v20-aday"
python3 "$D/o1-v20-aday/dogrula.py"; echo "cikis=$?"

adim "model yok kapisi"
ls "$D/model"
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "dup4" / "src"))
from edge.init import ayar_yukle, ErisimHatasi
from edge.inference import model_denetimi, cikarim_iste
ayar = ayar_yukle()
print(json.dumps(model_denetimi(ayar), ensure_ascii=False))
try:
    print("CIKARIM", cikarim_iste(ayar["model"].get("path"), True))
except ErisimHatasi as exc:
    print("CIKARIM", exc.kod)
PY

adim "V19 kopyasi"
cp "$A/model/v19_best.onnx" "$D/model/v19_best.onnx"
sha256sum "$A/model/v19_best.onnx" "$D/model/v19_best.onnx"
echo "$V19_SHA beklenen"

adim "model var kapisi"
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "dup4" / "src"))
from edge.init import ayar_yukle, ErisimHatasi
from edge.inference import model_denetimi, cikarim_iste
ayar = ayar_yukle()
print(json.dumps(model_denetimi(ayar), ensure_ascii=False))
try:
    print("CIKARIM", cikarim_iste(ayar["model"].get("path"), True))
except ErisimHatasi as exc:
    print("CIKARIM", exc.kod)
PY

adim "kamera kapisi"
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "dup4" / "src"))
from edge.init import ayar_yukle, ErisimHatasi
from edge.camera import kamera_durumu, akis_ac
print(json.dumps(kamera_durumu(ayar_yukle()), ensure_ascii=False))
try:
    akis_ac(ayar_yukle())
except ErisimHatasi as exc:
    print("AKIS", exc.kod)
PY

adim "karar kapisi"
python3 - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "dup4" / "src"))
from core.pipeline import KararBaglanti
from core.init import UygulamaHatasi
bag = KararBaglanti()
print("hazir", bag.hazir())
try:
    bag.karar(None)
except UygulamaHatasi as exc:
    print("karar", exc.kod)
PY

adim "degerlendirme kapisi"
python3 "$D/src/evaluation/calistir_v13.py" --test-seti "$D/test-seti" --cikti "$S/cikti-o1"; echo "cikis=$?"
ls "$S/cikti-o1"
if [ -f "$S/cikti-o1/sonuc.json" ]; then echo SONUC_VAR; else echo SONUC_YOK; fi

adim "V19 CPU 40"
python3 "$A/olcum/test_cpu.py" --kart-zorunlu --model "$D/model/v19_best.onnx" --test-seti "$A/test-seti" --cikti "$S/aktarim/cpu"; echo "cikis=$?"

adim "V19 CPU 301"
cp "$HOME/tam_test.py" "$A/tam_test.py"
python3 "$A/tam_test.py" --test-seti "$HOME/test-seti-301" --model "$D/model/v19_best.onnx" --cikti "$S/aktarim/tam_301" --etiket kart_301; echo "cikis=$?"

adim "TIDL derleme kapisi"
python3 "$A/olcum/tidl_derle.py" --model "$D/model/v19_best.onnx" --cikti "$S/aktarim/tidl"; echo "cikis=$?"
find /usr /opt "$HOME" -iname '*tidl_model_import*' 2>/dev/null || true
ls /opt/tidl_tools 2>/dev/null || echo tidl_tools_yok
} 2>&1 | tee "$S/kart_test.log"

bash "$HOME/o1_devam_20.sh" 2>&1 | tee "$S/devam.log"

{
adim "son durum"
hostname; date -Iseconds
sha256sum "$D/model/v19_best.onnx" "$HOME/v21-aday/v21_best.onnx"
} 2>&1 | tee -a "$S/kart_test.log"
