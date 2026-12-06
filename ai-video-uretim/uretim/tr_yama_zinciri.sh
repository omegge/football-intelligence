#!/bin/bash
# TR tam video ses yaması → denetim → paket; ardından TR pilot v2 (düzeltilmiş sözlükle) → denetim.
cd "$(dirname "$0")/.."
S=$(date +%s)
python3 uretim/ses_yama.py --senaryo senaryo/u1_tam.json --dil tr --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav --eski-sozluk kayit/telaffuz_eski.json > kayit/log_ses_yama_tr.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u1_tam_tr --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_tr.txt 2>&1
python3 uretim/paket.py u1_tam tr > kayit/log_paket_tr.txt 2>&1
echo "TR yama+denetim+paket bitti: $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
python3 uretim/pilot_uret.py --dil tr --motor chatterbox --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav --render > kayit/log_pilot_tr_v2.txt 2>&1
/root/venvs/tts311/bin/python uretim/denetim.py u1_pilot_tr > kayit/log_denetim_tr_v2.txt 2>&1
echo "TR pilot v2 bitti: $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
