#!/bin/bash
# TR pilot v3: v2'nin TTS'i yeniden kullanılır, %8 tempo (perde korunur) → zamanlama, hizalama, miks, render, denetim.
cd "$(dirname "$0")/.."
S=$(date +%s)
python3 uretim/pilot_uret.py --dil tr --motor chatterbox --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav --render --mevcut-tts --tempo 1.08 > kayit/log_pilot_tr_v3.txt 2>&1
D1=$?
/root/venvs/tts311/bin/python uretim/denetim.py u1_pilot_tr > kayit/log_denetim_tr_v3.txt 2>&1
echo "TR pilot v3 $( [ $D1 = 0 ] && echo bitti || echo HATA\ $D1 ): $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
