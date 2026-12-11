#!/bin/bash
# U7 pilot düzeltme turu (tam zincirden sonra): EN mevcut sesle yeniden render (uyarı sahnesi), TR yeniden seslendirme (telaffuz + kısaltma). Yükleme YOK.
cd "$(dirname "$0")/.."
while pgrep -f u7_tam_zincir.sh > /dev/null; do sleep 60; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u7d $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_pilot.json --dil en --motor kokoro --ses bm_lewis --hiz 1.05 --mevcut-tts --render > kayit/log_u7_pilot_en_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_pilot_en --senaryo senaryo/u7_pilot.json > kayit/log_denetim_u7_pilot_en.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.15 --render > kayit/log_u7_pilot_tr_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_pilot_tr --senaryo senaryo/u7_pilot.json > kayit/log_denetim_u7_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u7d düzeltme turu bitti" >> kayit/log_tam_zincir.txt
