#!/bin/bash
# U1 tam video: EN ve TR — üretim, denetim, paket. Her adımın çıktısı kayit/log_tam_*.txt
cd "$(dirname "$0")/.."
S=$(date +%s)
python3 uretim/pilot_uret.py --senaryo senaryo/u1_tam.json --dil en --motor kokoro --ses bm_lewis --hiz 0.87 --render > kayit/log_tam_en.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u1_tam_en --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_en.txt 2>&1
python3 uretim/paket.py u1_tam en > kayit/log_paket_en.txt 2>&1
echo "EN bitti: $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
python3 uretim/pilot_uret.py --senaryo senaryo/u1_tam.json --dil tr --motor chatterbox --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav --render > kayit/log_tam_tr.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u1_tam_tr --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_tr.txt 2>&1
python3 uretim/paket.py u1_tam tr > kayit/log_paket_tr.txt 2>&1
echo "TÜMÜ bitti: $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
