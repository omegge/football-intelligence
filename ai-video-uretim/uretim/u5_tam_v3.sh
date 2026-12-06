#!/bin/bash
# U5 tam v3 (EN+TR): boyut sahnesindeki ~11 sn boş ekran düzeltmesi (daireler sahne başında). Mevcut TTS ile yeniden render + denetim.
cd "$(dirname "$0")/.."
L=kayit/log_tam_zincir.txt
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u5_tam_en_v3.txt 2>&1
echo "$(date +%H:%M) u5t en3 üretim çıkış $?" >> $L
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_en --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_en.txt 2>&1
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.06 --mevcut-tts --render > kayit/log_u5_tam_tr_v3.txt 2>&1
echo "$(date +%H:%M) u5t tr3 üretim çıkış $?" >> $L
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_tr --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_tr.txt 2>&1
echo "$(date +%H:%M) u5t v3 zincir bitti" >> $L
