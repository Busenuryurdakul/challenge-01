#!/usr/bin/env bash
# root: setsid nohup bash o1_c7x_kurtar_20.sh <remoteprocN> &
set -u
R=$1
D=/home/busenuryurdakul/o1-tidl-2026-12-20/kurtarma
mkdir -p $D
LOG=$D/${R}.log
exec >> "$LOG" 2>&1
S=/sys/class/remoteproc/$R
echo "=== $(date -Iseconds) $R $(cat $S/name) $(cat $S/firmware) durum=$(cat $S/state)"
dmesg | tail -n 1
echo stop > $S/state; echo "stop_cikis=$?"
sleep 3
echo "durum=$(cat $S/state)"
echo start > $S/state; echo "start_cikis=$?"
sleep 8
echo "durum=$(cat $S/state)"
dmesg | tail -n 40
cd /opt/vision_apps && timeout -k 5 25 ./vx_app_arm_ipc.out > $D/${R}_ipc.txt 2>&1
for c in c7x_1 c7x_2 mcu2_0; do echo "ipc $c $(grep -c RX:.$c $D/${R}_ipc.txt)"; done
echo "=== bitti $(date -Iseconds)"
chown -R busenuryurdakul:busenuryurdakul $D
