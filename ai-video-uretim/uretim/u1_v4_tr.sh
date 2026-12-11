#!/bin/bash
# U1 tam TR v4: yüzde biçimi düzeltmesi (Sahneler2.tsx, "%a → %b") ile mevcut sesle yeniden render + denetim + paket
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u1v4tr $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u1_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --mevcut-tts --render > kayit/log_tam_tr_v4.txt 2>&1 || exit 1
adim /root/venvs/tts311/bin/python uretim/denetim.py u1_tam_tr --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_tr.txt 2>&1
echo "$(date +%H:%M) u1v4tr zincir bitti" >> kayit/log_tam_zincir.txt
