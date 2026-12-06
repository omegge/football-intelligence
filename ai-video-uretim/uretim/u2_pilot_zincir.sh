# U2 pilotu: EN (Kokoro) ve TR (Chatterbox, Kokoro bm_lewis referanslı klon) — üretim + render + denetim.
cd "$(dirname "$0")/.."
R=out/tts_karsilastirma/kokoro_bm_lewis.wav
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u2 $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_u2_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_pilot.json --dil en --motor kokoro --ses bm_lewis --render > kayit/log_u2_pilot_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_pilot_en --senaryo senaryo/u2_pilot.json > kayit/log_denetim_u2_pilot_en.txt 2>&1
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_pilot.json --dil tr --motor chatterbox --ses klon_lewis --referans $R --render > kayit/log_u2_pilot_tr.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_pilot_tr --senaryo senaryo/u2_pilot.json > kayit/log_denetim_u2_pilot_tr.txt 2>&1
echo "$(date +%H:%M) u2 zincir bitti" >> kayit/log_u2_zincir.txt
