#!/usr/bin/env bash
# Salt okunur: ~/o1-tidl-868b içeriği ve kart durumu. Hiçbir şey çalıştırmaz.
cd ~/o1-tidl-868b || exit 1
echo "--- konsol.txt"; cat konsol.txt
echo "--- dosyalar"
find . -maxdepth 3 -printf '%TY-%Tm-%Td %TH:%TM %s %p\n' | sort -k3 | head -n 80
echo "--- D surec"
ps -eo pid,stat,etime,cmd | awk '$2 ~ /^D/'
echo "--- dmesg"
dmesg 2>/dev/null | grep -iE 'rproc|mbox|rpmsg|c7x' | tail -n 8
