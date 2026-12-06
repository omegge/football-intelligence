#!/bin/bash
# U2 tam TR v2: sorunlu cümleleri yeniden seslendir (düzlem 3,4,8; gece 3,5,6,10), yeniden zamanla + render, denetim, paket
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) tr_v2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_u2_tam_zincir.txt; return $D; }
adim python3 uretim/cumle_yenile.py --senaryo senaryo/u2_tam.json --dil tr --ses klon_lewis --referans $R duzlem:3 duzlem:4 duzlem:8 gece:3 gece:5 gece:6 gece:10 > kayit/log_u2_tam_tr_yenile.txt 2>&1 || exit 1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.05 --mevcut-tts --render > kayit/log_u2_tam_tr_v2.txt 2>&1 || exit 1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_tam_tr --senaryo senaryo/u2_tam.json > kayit/log_denetim_u2_tam_tr.txt 2>&1
adim python3 uretim/paket.py u2_tam tr > kayit/log_paket_u2_tam_tr.txt 2>&1
echo "$(date +%H:%M) tr_v2 zincir bitti" >> kayit/log_u2_tam_zincir.txt
