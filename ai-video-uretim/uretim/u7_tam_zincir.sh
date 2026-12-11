#!/bin/bash
# U7 tam video: (pilot zinciri bitene kadar bekle) → senaryo → EN (kokoro, hız 0,85) render + denetim → TR (chatterbox klon, tempo 1,06) render + denetim. Yükleme/yayın YOK.
cd "$(dirname "$0")/.."
while pgrep -f u7_pilot_zincir.sh > /dev/null; do sleep 30; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u7t $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
python3 hesap/u7_model.py > kayit/log_u7_testler.txt 2>&1 || { echo "$(date +%H:%M) u7t testler HATA" >> kayit/log_tam_zincir.txt; exit 1; }
python3 hesap/u7_video_veri.py >> kayit/log_u7_testler.txt 2>&1 && python3 uretim/u7_tam_senaryo_yap.py >> kayit/log_u7_testler.txt 2>&1 || exit 1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --render > kayit/log_u7_tam_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_tam_en --senaryo senaryo/u7_tam.json > kayit/log_denetim_u7_tam_en.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.06 --render > kayit/log_u7_tam_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_tam_tr --senaryo senaryo/u7_tam.json > kayit/log_denetim_u7_tam_tr.txt 2>&1
echo "$(date +%H:%M) u7t zincir bitti" >> kayit/log_tam_zincir.txt
