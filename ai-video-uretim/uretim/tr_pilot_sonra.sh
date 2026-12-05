#!/bin/bash
cd "$(dirname "$0")/.."
while pgrep -f u1_tam_uret.sh >/dev/null; do sleep 60; done
python3 uretim/pilot_uret.py --dil tr --motor chatterbox --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav --render > kayit/log_pilot_tr_v2.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u1_pilot_tr > kayit/log_denetim_tr_v2.txt 2>&1
echo "TR pilot v2 bitti" >> kayit/log_tam_zincir.txt
