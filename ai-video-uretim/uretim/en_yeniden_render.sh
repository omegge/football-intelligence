#!/bin/bash
# EN tam videoyu (ses/zamanlama aynı) görsel düzeltmelerle yeniden render eder; TR zinciri bitince çalışır.
cd "$(dirname "$0")/.."
while pgrep -f "tr_zincir.sh|ses_yama.py" >/dev/null; do sleep 60; done
S=$(date +%s); B=$(find /opt/pw-browsers/chromium_headless_shell-1243 -name chrome-headless-shell -type f | head -1)
d=out/u1_tam_en
flock kayit/.agir.lock npx remotion render U1PilotEN $d/video_sessiz.mp4 --props=$d/props.json --browser-executable="$B" --gl=swangle --concurrency=4 --timeout=180000 --log=error > kayit/log_en_yeniden.txt 2>&1 && \
ffmpeg -y -loglevel error -i $d/video_sessiz.mp4 -i $d/final_ses.wav -c:v copy -c:a aac -b:a 192k -shortest $d/u1_tam_en_gercekci.mp4 && \
/root/venvs/tts311/bin/python uretim/denetim.py u1_tam_en --senaryo senaryo/u1_tam.json > kayit/log_denetim_tam_en.txt 2>&1 && \
python3 uretim/paket.py u1_tam en > kayit/log_paket_en.txt 2>&1
D=$?; echo "EN yeniden render $( [ $D = 0 ] && echo bitti || echo HATA\ $D ): $(( $(date +%s)-S )) sn" >> kayit/log_tam_zincir.txt
