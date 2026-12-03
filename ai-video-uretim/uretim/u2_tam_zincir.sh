#!/bin/bash
# U2 tam video: EN ve TR — TTS, render, denetim. Günlük kayit/log_u2_tam_zincir.txt
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_u2_tam_zincir.txt; return $D; }
if [ "$1" != "tr" ]; then
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --render > kayit/log_u2_tam_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_tam_en --senaryo senaryo/u2_tam.json > kayit/log_denetim_u2_tam_en.txt 2>&1
fi
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.05 --render > kayit/log_u2_tam_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_tam_tr --senaryo senaryo/u2_tam.json > kayit/log_denetim_u2_tam_tr.txt 2>&1
echo "$(date +%H:%M) u2 tam zincir bitti" >> kayit/log_u2_tam_zincir.txt
