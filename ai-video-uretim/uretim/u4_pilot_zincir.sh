#!/bin/bash
# U4 pilot: testler → EN (kokoro, hız 1,05) render + denetim → TR (chatterbox klon, tempo 1,15) render + denetim. Yükleme/yayın YOK.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u4p $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
python3 hesap/test_u4_modeller.py > kayit/log_u4_testler.txt 2>&1 || { echo "$(date +%H:%M) u4p testler HATA" >> kayit/log_tam_zincir.txt; exit 1; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u4_pilot.json --dil en --motor kokoro --ses bm_lewis --hiz 1.05 --render > kayit/log_u4_pilot_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u4_pilot_en --senaryo senaryo/u4_pilot.json > kayit/log_denetim_u4_pilot_en.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u4_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.15 --render > kayit/log_u4_pilot_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u4_pilot_tr --senaryo senaryo/u4_pilot.json > kayit/log_denetim_u4_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u4p zincir bitti" >> kayit/log_tam_zincir.txt
