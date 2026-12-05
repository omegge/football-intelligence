#!/bin/bash
# U5 tam video zinciri: EN (kokoro bm_lewis, hız 0.85) → denetim → TR (chatterbox klon_lewis, tempo 1.10) → denetim.
cd "$(dirname "$0")/.."
while pgrep -f "u5_pilot_zincir.sh|u5_pilot_en_v2.sh" >/dev/null; do sleep 30; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav; L=kayit/log_tam_zincir.txt
echo "$(date +%H:%M) u5t başladı" >> $L
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u5_tam_en.txt 2>&1
echo "$(date +%H:%M) u5t en üretim çıkış $?" >> $L
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_en --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_en.txt 2>&1
echo "$(date +%H:%M) u5t en bitti" >> $L
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.10 --render > kayit/log_u5_tam_tr.txt 2>&1
echo "$(date +%H:%M) u5t tr üretim çıkış $?" >> $L
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_tr --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_tr.txt 2>&1
echo "$(date +%H:%M) u5t zincir bitti" >> $L
