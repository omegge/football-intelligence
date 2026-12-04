#!/bin/bash
# U4 tam v3: çekim/gezegenler yazı çakışmaları düzeltildi (bölüm künyesi ile soru/grafik başlığı, dipnot/altyazı). Mevcut sesle EN+TR yeniden render + denetim.
cd "$(dirname "$0")/.."
while pgrep -f u4_tam_tr_v2.sh >/dev/null; do sleep 30; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav; L=kayit/log_tam_zincir.txt
echo "$(date +%H:%M) u4v3 başladı" >> $L
python3 uretim/pilot_uret.py --senaryo senaryo/u4_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u4_tam_en_v3.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u4_tam_en --senaryo senaryo/u4_tam.json > kayit/log_denetim_u4_tam_en.txt 2>&1
echo "$(date +%H:%M) u4v3 en bitti" >> $L
cp kayit/log_denetim_u4_tam_tr.txt kayit/log_denetim_u4_tam_tr_v2.txt
python3 uretim/pilot_uret.py --senaryo senaryo/u4_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.09 --mevcut-tts --render > kayit/log_u4_tam_tr_v3.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u4_tam_tr --senaryo senaryo/u4_tam.json > kayit/log_denetim_u4_tam_tr.txt 2>&1
echo "$(date +%H:%M) u4v3 zincir bitti" >> $L
