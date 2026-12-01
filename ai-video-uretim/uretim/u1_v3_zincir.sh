#!/bin/bash
# U1 tam video v3: fren metni düzeltmesi + ay tutulması etiketi. EN baştan (Kokoro hızlı), TR yalnızca değişen cümle
# yeniden seslendirilir, sonra mevcut TTS ile yeniden zamanlama + render. Ağır adımlar kayit/.agir.lock ile sıralanır.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) v3 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u1_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.87 --render > kayit/log_tam_en_v3.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u1_tam_en --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_en.txt 2>&1
adim python3 uretim/paket.py u1_tam en > kayit/log_paket_en.txt 2>&1
adim python3 uretim/cumle_yenile.py --senaryo senaryo/u1_tam.json --dil tr --ses klon_lewis --referans $R fren:10 > kayit/log_cumle_yenile_tr.txt 2>&1 && \
adim python3 uretim/pilot_uret.py --senaryo senaryo/u1_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --mevcut-tts --render > kayit/log_tam_tr_v3.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u1_tam_tr --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_tr.txt 2>&1
adim python3 uretim/paket.py u1_tam tr > kayit/log_paket_tr.txt 2>&1
echo "$(date +%H:%M) v3 zincir bitti" >> kayit/log_tam_zincir.txt
