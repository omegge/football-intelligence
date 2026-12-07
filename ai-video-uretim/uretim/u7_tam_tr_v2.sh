#!/bin/bash
# U7 tam TR v2: mevcut ses + telaffuz düzeltmesi için silinen 7 cümle yeniden üretilir (kalite kapısıyla), tempo 1,02 (süre ≥ 14 dk). Diğer U7 zincirlerinden sonra. Yükleme YOK.
cd "$(dirname "$0")/.."
while pgrep -f "u7_tam_zincir.sh|u7_pilot_duzelt.sh|u7_tam_en_v2.sh" > /dev/null; do sleep 60; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u7r2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u7_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.02 --mevcut-tts --render > kayit/log_u7_tam_tr_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u7_tam_tr --senaryo senaryo/u7_tam.json > kayit/log_denetim_u7_tam_tr.txt 2>&1
echo "$(date +%H:%M) u7r2 bitti" >> kayit/log_tam_zincir.txt
