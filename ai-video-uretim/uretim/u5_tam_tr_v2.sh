#!/bin/bash
# U5 tam TR v2: v1 826,9 sn (hedef ≥ 840). Mevcut cümle wav'larıyla tempo 1.10 → 1.06, yeniden render + denetim. EN v2 bitince çalışır.
cd "$(dirname "$0")/.."
while pgrep -f u5_tam_en_v2.sh >/dev/null; do sleep 60; done
L=kayit/log_tam_zincir.txt
cp kayit/log_denetim_u5_tam_tr.txt kayit/log_denetim_u5_tam_tr_v1.txt 2>/dev/null
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.06 --mevcut-tts --render > kayit/log_u5_tam_tr_v2.txt 2>&1
echo "$(date +%H:%M) u5t tr2 üretim çıkış $?" >> $L
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_tr --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_tr.txt 2>&1
echo "$(date +%H:%M) u5t tr2 zincir bitti" >> $L
