#!/bin/bash
# U5 tam EN v2: söz ipuçları düzeltildi (rakamlı altyazı, Türkçe ı); mevcut sesle yeniden render + denetim. Tam zincir bitince çalışır.
cd "$(dirname "$0")/.."
while pgrep -f u5_tam_zincir.sh >/dev/null; do sleep 60; done
L=kayit/log_tam_zincir.txt
cp kayit/log_denetim_u5_tam_en.txt kayit/log_denetim_u5_tam_en_v1.txt 2>/dev/null
python3 uretim/pilot_uret.py --senaryo senaryo/u5_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u5_tam_en_v2.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u5_tam_en --senaryo senaryo/u5_tam.json > kayit/log_denetim_u5_tam_en.txt 2>&1
echo "$(date +%H:%M) u5t en2 zincir bitti" >> $L
