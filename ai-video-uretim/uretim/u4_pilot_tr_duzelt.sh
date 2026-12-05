#!/bin/bash
# U4 TR pilot: "sekiz" 0. cümlesini yeni tohumlarla yenile → mevcut TTS ile yeniden render → denetim.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
python3 uretim/cumle_yenile.py --senaryo senaryo/u4_pilot.json --dil tr --ses klon_lewis --referans $R --tohumlar 4,5,6,7 sekiz:0 > kayit/log_u4_pilot_tr_yenile.txt 2>&1
python3 uretim/pilot_uret.py --senaryo senaryo/u4_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.15 --mevcut-tts --render > kayit/log_u4_pilot_tr_v2.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u4_pilot_tr --senaryo senaryo/u4_pilot.json > kayit/log_denetim_u4_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u4p2 zincir bitti" >> kayit/log_tam_zincir.txt
