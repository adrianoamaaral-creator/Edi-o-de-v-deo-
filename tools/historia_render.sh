#!/usr/bin/env bash
# Vídeo de história "Regras do Posto 24h" (narração Piper pt-BR offline + trilha sintetizada).
# Uso: tools/historia_render.sh FONTS_DIR PIPER_MODEL.onnx   (precisa: pip install piper-tts)
set -euo pipefail
FD="$1"; MODEL="$2"; R="$(cd "$(dirname "$0")/.." && pwd)"; AW="$(mktemp -d)"
python3 "$R/tools/historia_tts.py" "$R/assets/historia_posto/roteiro.json" "$MODEL" "$AW"
cp "$AW/timeline.json" "$R/assets/historia_posto/timeline.json"
python3 -I "$R/tools/historia_audio.py" "$AW/timeline.json" "$AW/bed.wav"
DUR=$(python3 -c "import json;print(json.load(open('$AW/timeline.json'))['dur'])")
# voz mais grave e "de rádio": pitch -7% (duração preservada), EQ, compressão, eco curto
VCH="asetrate=22050*0.93,aresample=44100,atempo=1/0.93,highpass=f=70,equalizer=f=180:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=160:makeup=2,aecho=0.8:0.5:60:0.12"
ffmpeg -v error -y -i "$AW/voz.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9" -ar 44100 -ac 2 "$AW/voice.wav"
ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/bed.wav" -filter_complex "[1:a]volume=-8dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=2:attack=30:release=500[md];[v][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89" -t "$DUR" "$AW/mix.wav"
python3 -I "$R/tools/historia_regras.py" "$FD" "$AW/timeline.json" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 9M -bufsize 18M -profile:v high -pix_fmt yuv420p -tune animation -c:a aac -b:a 192k -movflags +faststart -t "$DUR" "$R/output/Historia_Regras_do_Posto_Noite1.mp4"
rm -rf "$AW"; echo "ok: output/Historia_Regras_do_Posto_Noite1.mp4"
