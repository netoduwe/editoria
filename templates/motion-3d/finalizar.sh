#!/usr/bin/env bash
# Render final de um exemplo: 90 fps → motion blur de 3 quadros + grão → áudio em −14 LUFS / ≤ −1,5 dBTP.
# Uso (dentro de templates/motion-3d/):  bash finalizar.sh <projeto> <nome-do-arquivo> <segundo-da-capa> [--sfx]
#   --sfx  também gera a versão só com SFX (anúncio: música licenciada entra no Gerenciador de Anúncios)
set -euo pipefail
P="$1"; NAME="$2"; COVER="$3"; SFX="${4:-}"
O="$P/out"
node render.mjs "$P" --cues
python audio.py "$P"
node render.mjs "$P" "$O/raw90.mp4" 90 > "$O/render.log" 2>&1
I=$(ffmpeg -nostats -i "$O/trilha.wav" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
GAIN=$(python -c "print(round(-14-($I),2))")
V="tmix=frames=3,fps=30,noise=alls=3:allf=t"
A="volume=${GAIN}dB,alimiter=limit=0.84:level=false"
ENC=(-c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart)
ffmpeg -v error -y -i "$O/raw90.mp4" -i "$O/trilha.wav" -vf "$V" -af "$A" "${ENC[@]}" -c:a aac -b:a 192k -ar 48000 -shortest "$O/$NAME.mp4"
ffmpeg -v error -y -i "$O/raw90.mp4" -vf "$V" "${ENC[@]}" -an "$O/$NAME-sem-audio.mp4"
if [ "$SFX" = "--sfx" ]; then
  ffmpeg -v error -y -i "$O/raw90.mp4" -i "$O/sfx.wav" -vf "$V" -af "$A" "${ENC[@]}" -c:a aac -b:a 192k -ar 48000 -shortest "$O/$NAME-so-sfx.mp4"
fi
ffmpeg -v error -y -ss "$COVER" -i "$O/$NAME.mp4" -frames:v 1 -q:v 2 "$O/capa.jpg"
echo "trilha I=$I LUFS → ganho $GAIN dB"
ffmpeg -nostats -i "$O/$NAME.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):'
ffprobe -v error -show_entries stream=width,height,r_frame_rate:format=duration -of compact=p=0 "$O/$NAME.mp4"
echo "FIM $NAME"
