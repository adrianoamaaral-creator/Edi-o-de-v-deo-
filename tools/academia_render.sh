#!/usr/bin/env bash
# Reel de inauguração da academia (fachada -> letreiro -> academia lotada -> salão -> personal -> bike -> neon -> foto do personal), estilo criador de conteúdo.
# Uso: tools/academia_render.sh PASTA_COM_OS_MOV SAIDA.mp4
# Espera IMG_8259/8531/8252/8250/8257/8524/8526/8533/8556/8530.MOV (+ IMG_8249 só para recortar a logo) e a foto assets/academia/vitor_logo.jpg (iPhone HDR/HLG). Converte para SDR (tonemap), monta e sincroniza com faixa eletrônica original.
set -euo pipefail
SRC="$1"; OUT="$2"; R="$(cd "$(dirname "$0")/.." && pwd)"; AW="$(mktemp -d)"; mkdir -p "$AW/sdr"
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv"
for n in IMG_8259 IMG_8531 IMG_8252 IMG_8250 IMG_8257 IMG_8524 IMG_8526 IMG_8533 IMG_8556 IMG_8530; do
  ffmpeg -v error -y -i "$SRC/$n.MOV" -vf "$TM,format=yuv420p,scale=1080:1920:flags=lanczos,fps=30" -an -c:v libx264 -crf 10 -preset fast "$AW/sdr/$n.mp4"
done
# logomarca recortada da porta de vidro
[ -f "$R/assets/academia/logo_mask.png" ] || { ffmpeg -v error -y -ss 3.6 -i "$SRC/IMG_8249.MOV" -vf "$TM,format=rgb24" -frames:v 1 "$AW/door.png"; mkdir -p "$R/assets/academia"; python3 -I "$R/tools/academia_logo.py" "$AW/door.png" "$R/assets/academia/logo_mask.png"; }
read DUR DROP OUTRO < <(DUR_ONLY=1 CUTS_OUT="$AW/cuts.json" python3 -I "$R/tools/academia_reel.py" "$AW/sdr" -)
python3 -I "$R/tools/edm_track.py" "$DUR" "$DROP" "$AW/cuts.json" "$AW/music.wav" "$OUTRO"
python3 -I "$R/tools/academia_reel.py" "$AW/sdr" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/music.wav" -map 0:v -map 1:a \
  -vf "eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.5" -af "loudnorm=I=-12:TP=-1.2:LRA=7" -ar 44100 \
  -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR" "$OUT"
rm -rf "$AW"
