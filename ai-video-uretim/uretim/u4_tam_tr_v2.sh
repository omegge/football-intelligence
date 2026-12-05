#!/bin/bash
# U4 tam TR v2: kaynak[4] ("kırk bir"→"400") ve yolculuk[7] ("Plüton"→"Beputon") yeniden seslendirilir; tempo 1,12→1,09 (süre 831,7 sn < 840).
cd "$(dirname "$0")/.."
while pgrep -f u4_tam_en_v2.sh >/dev/null; do sleep 30; done
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
L=kayit/log_tam_zincir.txt
echo "$(date +%H:%M) u4tr2 başladı" >> $L
python3 uretim/cumle_yenile.py --senaryo senaryo/u4_tam.json --dil tr --ses klon_lewis --referans $R --tohumlar 4,5,6,7 kaynak:4 yolculuk:7 > kayit/log_u4_tam_tr_yenile.txt 2>&1
python3 uretim/pilot_uret.py --senaryo senaryo/u4_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.09 --mevcut-tts --render > kayit/log_u4_tam_tr_v2.txt 2>&1
cp kayit/log_denetim_u4_tam_tr.txt kayit/log_denetim_u4_tam_tr_v1.txt
/root/venvs/tts311/bin/python uretim/denetim.py u4_tam_tr --senaryo senaryo/u4_tam.json > kayit/log_denetim_u4_tam_tr.txt 2>&1
echo "$(date +%H:%M) u4tr2 zincir bitti" >> $L
