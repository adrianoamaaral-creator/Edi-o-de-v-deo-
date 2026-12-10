#!/usr/bin/env bash
# Reel de inauguração da academia (letreiro/fachada -> porta -> musculação -> bike -> logo neon), estilo criador de conteúdo.
# Uso: tools/academia_render.sh PASTA_COM_OS_MOV SAIDA.mp4
# Espera IMG_8531/8249/8250/8526/8528.MOV (iPhone HDR/HLG). Converte para SDR (tonemap), monta e sincroniza com faixa eletrônica original.
set -euo pipefail
SRC="$1"; OUT="$2"; R="$(cd "$(dirname "$0")/.." && pwd)"; AW="$(mktemp -d)"; mkdir -p "$AW/sdr"
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv"
for n in IMG_8531 IMG_8249 IMG_8250 IMG_8526 IMG_8528; do
  ffmpeg -v error -y -i "$SRC/$n.MOV" -vf "$TM,format=yuv420p,scale=1080:1920:flags=lanczos,fps=30" -an -c:v libx264 -crf 10 -preset fast "$AW/sdr/$n.mp4"
done
# letreiro em câmera lenta suave (interpolação de quadros)
ffmpeg -v error -y -i "$AW/sdr/IMG_8531.mp4" -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v libx264 -crf 10 -preset fast "$AW/sdr/IMG_8531_60.mp4"
# logomarca recortada da porta de vidro
[ -f "$R/assets/academia/logo_mask.png" ] || { ffmpeg -v error -y -ss 3.6 -i "$SRC/IMG_8249.MOV" -vf "$TM,format=rgb24" -frames:v 1 "$AW/door.png"; mkdir -p "$R/assets/academia"; python3 -I "$R/tools/academia_logo.py" "$AW/door.png" "$R/assets/academia/logo_mask.png"; }
read DUR DROP < <(DUR_ONLY=1 CUTS_OUT="$AW/cuts.json" python3 -I "$R/tools/academia_reel.py" "$AW/sdr" -)
python3 -I "$R/tools/edm_track.py" "$DUR" "$DROP" "$AW/cuts.json" "$AW/music.wav"
python3 -I "$R/tools/academia_reel.py" "$AW/sdr" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/music.wav" -map 0:v -map 1:a \
  -vf "eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.5" -af "loudnorm=I=-12:TP=-1.2:LRA=7" -ar 44100 \
  -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR" "$OUT"
rm -rf "$AW"
