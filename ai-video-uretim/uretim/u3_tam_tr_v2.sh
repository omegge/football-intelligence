#!/bin/bash
# U3 tam TR v2: bozuk okunan 4 cümleyi yenile (püf, eğik, doğrulayamadık, okyanusun), altyazı sıfır süre düzeltmesiyle
# mevcut seslendirmeden yeniden render + denetim. EN v2 bitince çalışır. Yükleme/yayın YOK.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u3tr2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
while pgrep -f "u3_tam_en_v2.sh" >/dev/null; do sleep 30; done
cp out/u3_tam_tr/u3_tam_tr_gercekci.mp4 out/u3_tam_tr_v1.mp4; cp kayit/log_denetim_u3_tam_tr.txt kayit/log_denetim_u3_tam_tr_v1.txt
adim python3 uretim/cumle_yenile.py --senaryo senaryo/u3_tam.json --dil tr --ses klon_lewis --referans $R donen:0 donen:4 donen:9 yuzey:2 > kayit/log_u3_tam_tr_yenile.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.12 --mevcut-tts --render > kayit/log_u3_tam_tr_v2.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_tam_tr --senaryo senaryo/u3_tam.json > kayit/log_denetim_u3_tam_tr.txt 2>&1
echo "$(date +%H:%M) u3tr2 zincir bitti" >> kayit/log_tam_zincir.txt
