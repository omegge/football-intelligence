#!/bin/bash
# U3 TR pilot v2: mevcut TTS + durak kırpma + tempo 1,12 → render → denetim
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u3ptr2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.12 --mevcut-tts --render > kayit/log_u3_pilot_tr_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_pilot_tr --senaryo senaryo/u3_pilot.json > kayit/log_denetim_u3_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u3ptr2 zincir bitti" >> kayit/log_tam_zincir.txt
