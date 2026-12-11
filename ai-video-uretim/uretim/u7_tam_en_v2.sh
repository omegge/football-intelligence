#!/bin/bash
# U7 tam EN v2: hız 0,83 (süre ≥ 14 dk), sahne düzeltmeleri. Tam zincir ve pilot düzeltme turundan sonra çalışır. Yükleme YOK.
cd "$(dirname "$0")/.."
while pgrep -f "u7_tam_zincir.sh|u7_pilot_duzelt.sh" > /dev/null; do sleep 60; done
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u7e2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.83 --render > kayit/log_u7_tam_en_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_tam_en --senaryo senaryo/u7_tam.json > kayit/log_denetim_u7_tam_en.txt 2>&1
echo "$(date +%H:%M) u7e2 bitti" >> kayit/log_tam_zincir.txt
