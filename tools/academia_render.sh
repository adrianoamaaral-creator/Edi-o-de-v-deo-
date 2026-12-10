#!/usr/bin/env bash
# Reel de inauguração da academia (fachada -> letreiro -> academia lotada -> salão -> personal -> bike -> neon -> foto do personal -> fogos na fachada), estilo criador de conteúdo.
# Uso: tools/academia_render.sh PASTA_COM_OS_MOV SAIDA.mp4
# Espera IMG_8259/8531/8252/8250/8257/8524/8526/8533/8556/8530.MOV, IMG_2379.MOV (fogos, SDR) (+ IMG_8249 só para recortar a logo) e a foto assets/academia/vitor_logo.jpg (iPhone HDR/HLG). Converte para SDR (tonemap), monta e sincroniza com faixa eletrônica original.
set -euo pipefail
SRC="$1"; OUT="$2"; R="$(cd "$(dirname "$0")/.." && pwd)"; AW="$(mktemp -d)"; mkdir -p "$AW/sdr"
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv"
for n in IMG_8259 IMG_8531 IMG_8252 IMG_8250 IMG_8257 IMG_8524 IMG_8526 IMG_8533 IMG_8556 IMG_8530 IMG_2379; do
  VF="$TM,"; [ "$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$SRC/$n.MOV")" = "arib-std-b67" ] || VF=""
  ffmpeg -v error -y -i "$SRC/$n.MOV" -vf "${VF}format=yuv420p,scale=1080:1920:flags=lanczos,fps=30" -an -c:v libx264 -crf 10 -preset fast "$AW/sdr/$n.mp4"
done
# logomarca recortada da porta de vidro
[ -f "$R/assets/academia/logo_mask.png" ] || { ffmpeg -v error -y -ss 3.6 -i "$SRC/IMG_8249.MOV" -vf "$TM,format=rgb24" -frames:v 1 "$AW/door.png"; mkdir -p "$R/assets/academia"; python3 -I "$R/tools/academia_logo.py" "$AW/door.png" "$R/assets/academia/logo_mask.png"; }
read DUR DROP OUTRO FW_AT FW_SRC < <(DUR_ONLY=1 CUTS_OUT="$AW/cuts.json" python3 -I "$R/tools/academia_reel.py" "$AW/sdr" -)
python3 -I "$R/tools/edm_track.py" "$DUR" "$DROP" "$AW/cuts.json" "$AW/music.wav" "$OUTRO"
# som real dos fogos por cima da música no final
FW_MS=$(python3 -c "print(int($FW_AT*1000))"); FW_LEN=$(python3 -c "print($DUR-$FW_AT)")
ffmpeg -v error -y -i "$AW/music.wav" -ss "$FW_SRC" -t "$FW_LEN" -i "$SRC/IMG_2379.MOV" -filter_complex "[0:a]volume='if(gte(t,$FW_AT),0.55,1)':eval=frame[m];[1:a]highpass=f=60,acompressor=threshold=-20dB:ratio=3:makeup=2,volume=1.8,afade=t=in:d=0.3,afade=t=out:st=$(python3 -c "print($FW_LEN-1.2)"):d=1.2,adelay=${FW_MS}|${FW_MS},aformat=channel_layouts=stereo[f];[m][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9" "$AW/mix.wav"
mv "$AW/mix.wav" "$AW/music.wav"
python3 -I "$R/tools/academia_reel.py" "$AW/sdr" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/music.wav" -map 0:v -map 1:a \
  -vf "eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.5" -af "loudnorm=I=-12:TP=-1.2:LRA=7" -ar 44100 \
  -c:v libx264 -preset slow -crf 18 -maxrate 18M -bufsize 36M -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR" "$OUT"
rm -rf "$AW"
