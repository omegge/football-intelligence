cd "$(dirname "$0")/.."
adim() { S=$(date +%s); "$@"; D=$?; echo "$(date +%H:%M) u2v3en $(basename "$2" .py) $( [ $D = 0 ] && echo tamam || echo HATA\ $D ) $(( $(date +%s)-S )) sn" >> kayit/log_u2_zincir.txt; return $D; }
adim python3 uretim/pilot_uret.py --senaryo senaryo/u2_pilot.json --dil en --motor kokoro --ses bm_lewis --mevcut-tts --render > kayit/log_u2_pilot_en.txt 2>&1
adim /root/venvs/tts311/bin/python uretim/denetim.py u2_pilot_en --senaryo senaryo/u2_pilot.json > kayit/log_denetim_u2_pilot_en.txt 2>&1
echo "$(date +%H:%M) u2v3en zincir bitti" >> kayit/log_u2_zincir.txt
