#!/bin/bash
# U3 pilot: EN TTS (zaten çalışıyorsa bekler) → EN render + denetim → TR TTS + render + denetim
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u3p $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt; return $D; }
while pgrep -f "u3_pilot.json --dil en" >/dev/null; do sleep 20; done
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_pilot.json --dil en --motor kokoro --ses bm_lewis --hiz 1.03 --mevcut-tts --render > kayit/log_u3_pilot_en_render.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_pilot_en --senaryo senaryo/u3_pilot.json > kayit/log_denetim_u3_pilot_en.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u3_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --tempo 1.08 --render > kayit/log_u3_pilot_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u3_pilot_tr --senaryo senaryo/u3_pilot.json > kayit/log_denetim_u3_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u3p zincir bitti" >> kayit/log_tam_zincir.txt
