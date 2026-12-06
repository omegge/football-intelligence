#!/bin/bash
# U4 tam EN v2: gezegenler/çekim sahne düzeltmeleriyle mevcut seslendirmeden yeniden render + denetim. TR zinciri bitince çalışır.
cd "$(dirname "$0")/.."
while pgrep -f "u4_tam_zincir.sh" >/dev/null; do sleep 30; done
S=$(date +%s); python3 uretim/pilot_uret.py --senaryo senaryo/u4_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.85 --mevcut-tts --render > kayit/log_u4_tam_en_v2.txt 2>&1; D=$?
echo "$(date +%H:%M) u4e2 pilot_uret $([ $D = 0 ] && echo tamam || echo HATA $D) $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
/root/venvs/tts311/bin/python uretim/denetim.py u4_tam_en --senaryo senaryo/u4_tam.json > kayit/log_denetim_u4_tam_en.txt 2>&1
echo "$(date +%H:%M) u4e2 zincir bitti" >> kayit/log_tam_zincir.txt
