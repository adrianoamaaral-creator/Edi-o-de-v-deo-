#!/usr/bin/env bash
# Gera um episódio completo: roteiro (JSON) → narração → trilha/efeitos → animação → MP4 + miniatura + legendas.
# Uso: infantil/render.sh infantil/episodios/ep01_lulu_conta_ate_5.json [PASTA_TRABALHO]
# Requer: piper-tts (pip), ffmpeg, Pillow, numpy. Na primeira execução baixa a voz pt-BR e as fontes.
set -euo pipefail
EP="$1"; ID=$(basename "$EP" .json)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${2:-${TMPDIR:-/tmp}/infantil}"; mkdir -p "$WORK/voices" "$WORK/fonts" "$WORK/$ID"
OUT="$ROOT/output/infantil"; mkdir -p "$OUT"
VOZ="$WORK/voices/pt_BR-faber-medium.onnx"

if [ ! -f "$VOZ" ]; then
  echo "baixando voz pt-BR (Piper)…"
  for ext in onnx onnx.json; do
    curl -sfL -o "$VOZ${ext#onnx}" "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.$ext"
  done
fi
if [ ! -f "$WORK/fonts/Baloo2-ExtraBold.ttf" ]; then
  echo "baixando fontes (Google Fonts)…"
  python3 - "$WORK/fonts" <<'PY'
import sys, re, urllib.request, os
from PIL import ImageFont
d = sys.argv[1]
for fam in ("Fredoka:wght@400;600;700", "Baloo+2:wght@700;800"):
    css = urllib.request.urlopen(urllib.request.Request(f"https://fonts.googleapis.com/css2?family={fam}", headers={"User-Agent": "Mozilla/4.0"})).read().decode()
    for u in re.findall(r"https://[^)]+\.ttf", css):
        p = f"{d}/tmp.ttf"; urllib.request.urlretrieve(u, p); n = ImageFont.truetype(p, 20).getname()
        os.rename(p, f"{d}/{(n[0] + '-' + n[1]).replace(' ', '')}.ttf")
PY
fi

if grep -q '"voz": "\(bia\|vovo\)"' "$EP" && [ ! -f "$WORK/kokoro/voices.npz" ]; then
  echo "baixando voz feminina (Kokoro)…"; mkdir -p "$WORK/kokoro"; pip install -q kokoro-onnx soundfile
  HF=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
  curl -sfL -o "$WORK/kokoro/model.onnx" "$HF/onnx/model_quantized.onnx"
  curl -sfL -o "$WORK/kokoro/pf_dora.bin" "$HF/voices/pf_dora.bin"
  python3 -c "import numpy as np,sys; d=sys.argv[1]; np.savez(d+'/voices.npz', pf_dora=np.fromfile(d+'/pf_dora.bin', dtype=np.float32).reshape(-1,1,256))" "$WORK/kokoro"
fi
export KOKORO_DIR="${KOKORO_DIR:-$WORK/kokoro}"
python3 "$ROOT/infantil/voz.py" "$EP" "$VOZ" "$WORK/$ID"
python3 "$ROOT/infantil/musica.py" "$WORK/$ID/linha_tempo.json" "$WORK/$ID/trilha.wav" "$WORK/$ID/efeitos.wav"
ANIM=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1], encoding='utf-8')).get('animador', 'animar.py'))" "$EP")
THUMB="$OUT/${ID}_miniatura.jpg" python3 "$ROOT/infantil/$ANIM" "$WORK/$ID/linha_tempo.json" "$WORK/fonts" - \
 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
     -i "$WORK/$ID/voz.wav" -i "$WORK/$ID/trilha.wav" -i "$WORK/$ID/efeitos.wav" \
     -filter_complex "[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][sc];\
[2:a]aresample=48000,volume=0.30[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];\
[3:a]aresample=48000,volume=0.55[fx];[v][md][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-15:TP=-1.5:LRA=11[a]" \
     -map 0:v -map "[a]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest \
     "$OUT/${ID}.mp4"
cp "$WORK/$ID/legendas.srt" "$OUT/${ID}_legendas.srt"
python3 - "$EP" "$OUT/${ID}_youtube.txt" <<'PY'
import json, sys
y = json.load(open(sys.argv[1], encoding="utf-8"))["youtube"]
open(sys.argv[2], "w", encoding="utf-8").write(
    f"TÍTULO:\n{y['titulo']}\n\nDESCRIÇÃO:\n{y['descricao']}\n\nTAGS:\n{', '.join(y['tags'])}\n\n"
    f"PÚBLICO: {'Conteúdo para crianças (marcar “Sim, é para crianças”)' if y.get('feito_para_criancas') else 'Não é para crianças'}\n")
PY
echo "pronto: $OUT/${ID}.mp4"
