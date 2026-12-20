#!/usr/bin/env bash
# root: sudo -n env HOME=/home/busenuryurdakul bash o1_tidl_adim_20.sh <ad> <model> <artifacts> [ek argumanlar]
set -u
H=/home/busenuryurdakul
D=$H/o1-tidl-2026-12-20
AD=$1; M=$2; A=$3; shift 3
mkdir -p $D/adim
source /opt/t3-edgeai-env >/dev/null
cd $D/adim
echo "=== $AD $(date -Iseconds) ==="
timeout -k 20 240 python3 -u $D/o1_tidl_adim_20.py --model $M --artifacts $A --cikti $D/adim/$AD.json "$@" > $D/adim/$AD.log 2>&1
echo "cikis=$?"
grep -E "^\[adim|Error|error|ERROR|fark|_ms" $D/adim/$AD.log | grep -v VX_ZONE_INFO | tail -n 20
chown -R busenuryurdakul:busenuryurdakul $D/adim
