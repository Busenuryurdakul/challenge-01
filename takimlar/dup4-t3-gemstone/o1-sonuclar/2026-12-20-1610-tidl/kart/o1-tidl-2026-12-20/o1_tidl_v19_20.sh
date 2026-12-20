#!/usr/bin/env bash
# root ile calisir: sudo -n env HOME=/home/busenuryurdakul bash o1_tidl_v19_20.sh
set -u
H=/home/busenuryurdakul
D=$H/o1-tidl-2026-12-20
M=$D/model/v19_best_sekilli.onnx
A=$D/artifacts_v19_8bit_bas16
S=$D/sonuc
LOG=$D/kart_tidl.log
mkdir -p $S
exec > >(tee -a "$LOG") 2>&1
source /opt/t3-edgeai-env >/dev/null
cd $H/o1-aktarim
echo "=== kimlik ==="
date -Iseconds; hostname; id -un; uname -r
echo "=== butunluk ==="
sha256sum $H/o1-aktarim/model/v19_best.onnx $M
cat $A/sha256.txt
(cd $D && sha256sum -c aktarim_sha256.txt | tail -n 3)
echo "=== tidl_dogrula ==="
python3 olcum/tidl_dogrula.py --model $M --artifacts $A --cikti $S/dogrula; echo "cikis=$?"
echo "=== test_tidl 40 ==="
python3 olcum/test_tidl.py --model $M --test-seti $H/o1-aktarim/test-seti --artifacts $A --cikti $S/tidl_40 --kart-zorunlu; echo "cikis=$?"
echo "=== test_tidl 301 ==="
python3 olcum/test_tidl.py --model $M --test-seti $H/test-seti-301 --artifacts $A --cikti $S/tidl_301 --kart-zorunlu; echo "cikis=$?"
echo "=== CPU-TIDL karsilastirma 40 ==="
python3 $D/o1_tidl_karsilastir_20.py --cpu-model $H/o1-aktarim/model/v19_best.onnx --tidl-model $M --artifacts $A --test-seti $H/o1-aktarim/test-seti --cikti $S/karsilastir_40; echo "cikis=$?"
echo "=== CPU-TIDL karsilastirma 301 ==="
python3 $D/o1_tidl_karsilastir_20.py --cpu-model $H/o1-aktarim/model/v19_best.onnx --tidl-model $M --artifacts $A --test-seti $H/test-seti-301 --cikti $S/karsilastir_301; echo "cikis=$?"
mkdir -p $S/profil && mv -f $H/o1-aktarim/onnxruntime_profile_*.json $S/profil/ 2>/dev/null
echo "=== urun modeli degismedi ==="
sha256sum $H/o1-aktarim/model/v19_best.onnx $H/dup4/model/v19_best.onnx
date -Iseconds
chown -R busenuryurdakul:busenuryurdakul $D
