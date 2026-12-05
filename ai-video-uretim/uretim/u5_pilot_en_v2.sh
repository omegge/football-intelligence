#!/bin/bash
# U5 pilot EN v2: Çelyabinsk daire çakışması, dipnot konumu, Apophis başlığı/çizgisi düzeltildi; mevcut sesle yeniden render + denetim.
cd "$(dirname "$0")/.."
while pgrep -f u5_pilot_zincir.sh >/dev/null; do sleep 30; done
L=kayit/log_tam_zincir.txt
python3 uretim/pilot_uret.py --senaryo senaryo/u5_pilot.json --dil en --motor kokoro --ses bm_lewis --hiz 1.05 --mevcut-tts --render > kayit/log_u5_pilot_en_v2.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u5_pilot_en --senaryo senaryo/u5_pilot.json > kayit/log_denetim_u5_pilot_en.txt 2>&1
echo "$(date +%H:%M) u5e2 zincir bitti" >> $L
