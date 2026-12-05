#!/bin/bash
# U3 tam video: pilot zinciri bitince EN (kokoro, hız 0,85) → denetim → TR (chatterbox klon, tempo 1,12) → denetim.
# Günlük: kayit/log_tam_zincir.txt ("u3t" etiketi). Yükleme/yayın YOK.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u3t $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
while pgrep -f "u3_pilot_zincir.sh" >/dev/null; do sleep 30; done
python3 hesap/test_u3_modeller.py > kayit/log_u3_testler.txt 2>&1 || { echo "$(date +%H:%M) u3t testler HATA" >> kayit/log_tam_zincir.txt; exit 1; }
if [ "$1" != "tr" ]; then
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --render > kayit/log_u3_tam_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_tam_en --senaryo senaryo/u3_tam.json > kayit/log_denetim_u3_tam_en.txt 2>&1
fi
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.12 --render > kayit/log_u3_tam_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_tam_tr --senaryo senaryo/u3_tam.json > kayit/log_denetim_u3_tam_tr.txt 2>&1
echo "$(date +%H:%M) u3t zincir bitti" >> kayit/log_tam_zincir.txt
