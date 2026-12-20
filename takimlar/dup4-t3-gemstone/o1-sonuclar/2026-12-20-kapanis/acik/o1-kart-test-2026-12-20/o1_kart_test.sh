#!/bin/bash
set -u
source /opt/t3-edgeai-env
T=~/challenge-01/takimlar/dup4-t3-gemstone
S=~/o1-kart-test-2026-12-20
mkdir -p "$S"
cd "$T"

adim() { echo; echo "=== $1 ==="; }

{
adim "2 kimlik"
uname -m; nproc; free -h; hostname; date -Iseconds

adim "2 ortam izi"
python3 -c "import json,sys; sys.path.insert(0,'src'); from edge.init import sistemi_hazirla; print(json.dumps(sistemi_hazirla(), ensure_ascii=False))"

adim "3 paket dogrulama uctan-uca"
python3 o1-uctan-uca/dogrula.py; echo "cikis=$?"
adim "3 paket dogrulama v20-aday"
python3 o1-v20-aday/dogrula.py; echo "cikis=$?"

adim "4 model yok kapisi"
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.inference import model_denetimi, cikarim_iste; print(model_denetimi(ayar_yukle()));
try:
    print(cikarim_iste(ayar_yukle()['model'].get('path'), True))
except ErisimHatasi as exc:
    print(exc.kod)"

adim "6 kamera kapisi"
ls /dev/video* 2>&1
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.camera import kamera_durumu, akis_ac; print(kamera_durumu(ayar_yukle()));
try:
    akis_ac(ayar_yukle())
except ErisimHatasi as exc:
    print(exc.kod)"

adim "7 karar kapisi"
python3 -c "import sys; sys.path.insert(0,'src'); from core.pipeline import KararBaglanti; from core.init import UygulamaHatasi
print('hazir', KararBaglanti().hazir())
try:
    KararBaglanti().karar(None)
except UygulamaHatasi as exc:
    print(exc.kod)"

adim "8 saglayici listesi"
python3 -c "import onnxruntime as ort; print(ort.__version__, ort.get_available_providers())"
echo "TIDL_TOOLS_PATH=${TIDL_TOOLS_PATH:-yok}"

adim "11 degerlendirme kapisi"
python3 src/evaluation/calistir_v13.py --test-seti test-seti --cikti "$S/cikti-o1"; echo "cikis=$?"
ls -la "$S/cikti-o1" 2>&1
} 2>&1 | tee "$S/kart_test.log"
