#!/bin/bash
# U2 tam EN v2: mevcut TTS ile yeniden render (yerleşim düzeltmeleri) + denetim
cd "$(dirname "$0")/.."
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) en_v2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_u2_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u2_tam_en_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_tam_en --senaryo senaryo/u2_tam.json > kayit/log_denetim_u2_tam_en.txt 2>&1
