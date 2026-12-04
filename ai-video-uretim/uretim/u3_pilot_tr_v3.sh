#!/bin/bash
# U3 TR pilot v3: telaffuz düzeltmeleri (TNT, Io) + sorunlu cümleleri yeniden seslendir → render → denetim
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u3ptr3 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/cumle_yenile.py --senaryo senaryo/u3_pilot.json --dil tr --ses klon_lewis --referans $R kurallar:0 enerji:0 galileo:0 kapanis:1 > kayit/log_u3_pilot_tr_yenile.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.12 --mevcut-tts --render > kayit/log_u3_pilot_tr_v3.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_pilot_tr --senaryo senaryo/u3_pilot.json > kayit/log_denetim_u3_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u3ptr3 zincir bitti" >> kayit/log_tam_zincir.txt
