#!/usr/bin/env bash
# Uso: tools/render.sh VIDEO_ORIGINAL.mp4 FONTS_DIR
# FONTS_DIR precisa de: PlayfairDisplay*.ttf, Montserrat*.ttf, NotoSerif.ttf, NotoSerif-Italic.ttf, NotoSans.ttf (Google Fonts)
set -euo pipefail
V="$1"; FD="$2"; R="$(cd "$(dirname "$0")/.." && pwd)"; OV="$(mktemp -d)"
export LOGO="$R/assets/logo_bblips_mask.png"
[ -f "$LOGO" ] || python3 -I "$R/tools/logo_mask.py" "$R/assets/logo_bblips_original.jpg" "$LOGO"
python3 -I "$R/tools/overlays.py" "$FD" "$OV"
M=$(ffmpeg -hide_banner -i "$V" -af highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
fo(){ echo "format=rgba,fade=t=in:st=$1:d=0.35:alpha=1,fade=t=out:st=$(echo "$2-0.35"|bc):d=0.35:alpha=1"; }
Z="if(between(t,9.6,14),1.07,if(between(t,18.3,23),1.10,if(between(t,26,29.3),1.06,1)))"
FC="[0:v]scale=w='trunc(720*$Z/2)*2':h='trunc(1280*$Z/2)*2':eval=frame:flags=bicubic,crop=720:1280:(iw-720)/2:(ih-1280)*0.35,eq=contrast=1.05:saturation=1.08:brightness=0.01,colorbalance=rs=0.03:bs=-0.02:rm=0.02,unsharp=5:5:0.5,setsar=1[base];
[1:v]$(fo 3.6 34.4)[b];[2:v]$(fo 3.8 9.8)[h];[3:v]$(fo 18.4 23.0)[p];[4:v]$(fo 23.3 26.8)[n];[5:v]$(fo 29.3 34.4)[c];[6:v]format=rgba,fade=t=in:st=34.5:d=0.4:alpha=1[e];
[base][b]overlay=enable='between(t,3.6,34.4)'[v1];[v1][h]overlay=enable='between(t,3.8,9.8)'[v2];[v2][p]overlay=enable='between(t,18.4,23)'[v3];[v3][n]overlay=enable='between(t,23.3,26.8)'[v4];[v4][c]overlay=enable='between(t,29.3,34.4)'[v5];[v5][e]overlay=enable='gte(t,34.5)',format=yuv420p[vout];
[0:a]highpass=f=70,$LN,alimiter=limit=0.8,afade=t=out:st=37.4:d=1,apad[aout]"
mkdir -p "$R/output"
ffmpeg -v error -y -i "$V" $(for n in brand hook product benefit cta end; do echo "-loop 1 -t 40.17 -i $OV/$n.png"; done) -filter_complex "$FC" -map "[vout]" -map "[aout]" -c:v libx264 -preset slow -crf 19 -profile:v high -r 30 -c:a aac -b:a 192k -ar 44100 -movflags +faststart -t 40.17 "$R/output/BB_Estetica_Avanzada_Hyaluron_Pen.mp4"
python3 -I "$R/tools/illustrated.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$V" -map 0:v -map 1:a -af "highpass=f=70,$LN,alimiter=limit=0.8,afade=t=out:st=37.4:d=1,apad" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -tune animation -c:a aac -b:a 192k -movflags +faststart -t 40.17 "$R/output/BB_Estetica_Avanzada_Hyaluron_Pen_Ilustrado.mp4"
rm -rf "$OV"

# ---- Versão curta (25 s, só pontos principais, sem o efeito sonoro da abertura) ----
AW="$(mktemp -d)"; ffmpeg -v error -y -i "$V" -vn -ac 2 -ar 44100 "$AW/orig.wav"; python3 -I "$R/tools/cut_audio.py" "$AW/orig.wav" "$AW/curto.wav"
M2=$(ffmpeg -hide_banner -i "$AW/curto.wav" -af highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
h(){ echo "$M2" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN2="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(h input_i):measured_TP=$(h input_tp):measured_LRA=$(h input_lra):measured_thresh=$(h input_thresh):offset=$(h target_offset):linear=true"
CURTO=1 python3 -I "$R/tools/illustrated.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/curto.wav" -map 0:v -map 1:a -af "highpass=f=70,$LN2,alimiter=limit=0.8" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -tune animation -c:a aac -b:a 192k -movflags +faststart -t 25 "$R/output/BB_Hyaluron_Pen_Curto.mp4"
rm -rf "$AW"

# ---- Versão curta em estética editorial "estilo Claude" (mesmo áudio curto) ----
AW="$(mktemp -d)"; ffmpeg -v error -y -i "$V" -vn -ac 2 -ar 44100 "$AW/orig.wav"; python3 -I "$R/tools/cut_audio.py" "$AW/orig.wav" "$AW/curto.wav" >/dev/null
M3=$(ffmpeg -hide_banner -i "$AW/curto.wav" -af highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
k(){ echo "$M3" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN3="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(k input_i):measured_TP=$(k input_tp):measured_LRA=$(k input_lra):measured_thresh=$(k input_thresh):offset=$(k target_offset):linear=true"
python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/curto.wav" -map 0:v -map 1:a -af "highpass=f=70,$LN3,alimiter=limit=0.8" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -tune animation -c:a aac -b:a 160k -movflags +faststart -t 25 "$R/output/BB_Hyaluron_Pen_Estilo_Claude_Labios.mp4"
rm -rf "$AW"

# ---- Vídeo 2 (antes y después) em estilo Claude ----
# Uso: V2=video2.mp4 tools/render.sh VIDEO_ORIGINAL.mp4 FONTS_DIR
if [ -n "${V2:-}" ]; then
AW="$(mktemp -d)"; ffmpeg -v error -y -i "$V2" -vn -ac 2 -ar 44100 "$AW/orig.wav"; STORY=v2 python3 -I "$R/tools/cut_audio.py" "$AW/orig.wav" "$AW/curto.wav" >/dev/null
M4=$(ffmpeg -hide_banner -i "$AW/curto.wav" -af highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
q(){ echo "$M4" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN4="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(q input_i):measured_TP=$(q input_tp):measured_LRA=$(q input_lra):measured_thresh=$(q input_thresh):offset=$(q target_offset):linear=true"
STORY=v2 python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/curto.wav" -map 0:v -map 1:a -af "highpass=f=70,$LN4,alimiter=limit=0.8" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -tune animation -c:a aac -b:a 160k -movflags +faststart -t 24 "$R/output/BB_Hyaluron_Pen_Antes_Despues_Estilo_Claude.mp4"
rm -rf "$AW"
fi

# ---- Versão SEM VOZ (lábios + surco nasogeniano) para regravar o áudio ----
STORY=v3 python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -f lavfi -i anullsrc=r=44100:cl=stereo -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -tune animation -c:a aac -b:a 128k -movflags +faststart -t 24 "$R/output/BB_Labios_Surco_SIN_AUDIO.mp4"

# ---- Versão com a narração gravada (assets/narracion_labios_surco.m4a) ----
NAR="$R/assets/narracion_labios_surco.m4a"
PRE="highpass=f=80,afftdn=nf=-45,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200"
M5=$(ffmpeg -hide_banner -i "$NAR" -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
z(){ echo "$M5" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN5="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(z input_i):measured_TP=$(z input_tp):measured_LRA=$(z input_lra):measured_thresh=$(z input_thresh):offset=$(z target_offset):linear=true"
STORY=v4 python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$NAR" -map 0:v -map 1:a -af "$PRE,$LN5,alimiter=limit=0.8,apad" -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -tune animation -c:a aac -b:a 128k -ar 44100 -movflags +faststart -t 47.3 "$R/output/BB_Labios_Surco_Narracion.mp4"

# ---- Narração sem pausas longas + voz realçada + trilha suave original ----
AW="$(mktemp -d)"
ffmpeg -v error -y -i "$R/assets/narracion_labios_surco.m4a" -ac 1 -ar 44100 "$AW/nar.wav"
python3 -I "$R/tools/tighten_audio.py" "$AW/nar.wav" "$AW/tight.wav" "$AW/map.json" >/dev/null
VCH="highpass=f=80,afftdn=nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=h:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2"
M6=$(ffmpeg -hide_banner -i "$AW/tight.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
y6(){ echo "$M6" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$AW/tight.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(y6 input_i):measured_TP=$(y6 input_tp):measured_LRA=$(y6 input_lra):measured_thresh=$(y6 input_thresh):offset=$(y6 target_offset):linear=true" -ar 44100 -ac 2 "$AW/voice.wav"
DUR6=$(DUR_ONLY=1 STORY=v4 TIMEMAP="$AW/map.json" python3 -I "$R/tools/claude_style.py" "$FD" -)
python3 -I "$R/tools/make_music.py" "$DUR6" "$AW/music.wav" >/dev/null
# música suave (~-24 LUFS), abaixando levemente quando há voz
ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/music.wav" -filter_complex "[1:a]volume=-11dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=700[md];[v][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89" -t "$DUR6" "$AW/mix.wav"
STORY=v4 TIMEMAP="$AW/map.json" python3 -I "$R/tools/claude_style.py" "$FD" - 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -tune animation -c:a aac -b:a 160k -movflags +faststart -t "$DUR6" "$R/output/BB_Labios_Surco_Narracion_Musica.mp4"

rm -rf "$AW"

# ---- Vídeo: Micropigmentación labial (ilustrado + trilha suave, sem voz) ----
AW="$(mktemp -d)"
python3 -I "$R/tools/make_music.py" 32 "$AW/music.wav" >/dev/null
M7=$(ffmpeg -hide_banner -i "$AW/music.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w7(){ echo "$M7" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
STORY=micro python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/music.wav" -map 0:v -map 1:a -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w7 input_i):measured_TP=$(w7 input_tp):measured_LRA=$(w7 input_lra):measured_thresh=$(w7 input_thresh):offset=$(w7 target_offset):linear=true" -c:v libx264 -preset slow -crf 14 -profile:v high -pix_fmt yuv420p -tune animation -c:a aac -b:a 256k -movflags +faststart -t 32 "$R/output/BB_Micropigmentacion_Labial_HQ.mp4"
rm -rf "$AW"

# ---- Vídeo: Hidragloss (a partir do post; ilustrado + trilha suave, sem voz) ----
[ -f "$R/assets/hidragloss/labios_limpio.png" ] || python3 -I "$R/tools/clean_hidragloss.py" "$R/assets/hidragloss/post_original.jpg" "$R/assets/hidragloss/labios_limpio.png"
AW="$(mktemp -d)"
python3 -I "$R/tools/make_music.py" 30 "$AW/music.wav" >/dev/null
M8=$(ffmpeg -hide_banner -i "$AW/music.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w8(){ echo "$M8" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
STORY=hidragloss python3 -I "$R/tools/claude_style.py" "$FD" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/music.wav" -map 0:v -map 1:a -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w8 input_i):measured_TP=$(w8 input_tp):measured_LRA=$(w8 input_lra):measured_thresh=$(w8 input_thresh):offset=$(w8 target_offset):linear=true" -c:v libx264 -preset slow -crf 14 -profile:v high -pix_fmt yuv420p -tune animation -c:a aac -b:a 256k -movflags +faststart -t 30 "$R/output/BB_Hidragloss_HQ.mp4"
rm -rf "$AW"

# ---- Hidragloss em estilo "motion neon" (modelo enviado), sem pessoa em cena ----
AW="$(mktemp -d)"
SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/neon_style.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" 35.5 "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" 35.5
M9=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w9(){ echo "$M9" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
python3 -I "$R/tools/neon_style.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=$(w9 input_i):measured_TP=$(w9 input_tp):measured_LRA=$(w9 input_lra):measured_thresh=$(w9 input_thresh):offset=$(w9 target_offset):linear=true" -c:v libx264 -preset slow -crf 15 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 35.5 "$R/output/BB_Hidragloss_Neon_HQ.mp4"
rm -rf "$AW"
# ---- Hidragloss nas cores da marca, sem marca d'água (mesma dinâmica do modelo) ----
AW="$(mktemp -d)"
SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/brand_style.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" 35.5 "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" 35.5
M9=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w9(){ echo "$M9" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
python3 -I "$R/tools/brand_style.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=$(w9 input_i):measured_TP=$(w9 input_tp):measured_LRA=$(w9 input_lra):measured_thresh=$(w9 input_thresh):offset=$(w9 target_offset):linear=true" -c:v libx264 -preset slow -crf 15 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 35.5 "$R/output/BB_Hidragloss_Marca_HQ.mp4"
rm -rf "$AW"

# ---- Hidragloss (cores da marca) com a narração gravada (assets/narracion_hidragloss.m4a) ----
AW="$(mktemp -d)"; TM="$R/assets/hidragloss/timing_narracion.json"
DUR10=$(python3 -c "import json;print(json.load(open('$TM'))['dur'])")
TIMING="$TM" SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/brand_style.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" "$DUR10" "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/bed.wav" "$DUR10"
VCH="highpass=f=80,afftdn=nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=h:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2"
ffmpeg -v error -y -i "$R/assets/narracion_hidragloss.m4a" -ac 1 -ar 44100 "$AW/nar.wav"
M10=$(ffmpeg -hide_banner -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
v10(){ echo "$M10" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(v10 input_i):measured_TP=$(v10 input_tp):measured_LRA=$(v10 input_lra):measured_thresh=$(v10 input_thresh):offset=$(v10 target_offset):linear=true" -ar 44100 -ac 2 "$AW/voice.wav"
ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/bed.wav" -filter_complex "[1:a]volume=-9dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=700[md];[v][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89" -t "$DUR10" "$AW/mix.wav"
TIMING="$TM" python3 -I "$R/tools/brand_style.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR10" "$R/output/BB_Hidragloss_Narracion_HQ.mp4"
rm -rf "$AW"

# ---- Reel "Buenos días desde BBLips" (abertura da clínica) ----
AW="$(mktemp -d)"; python3 -I "$R/tools/make_music.py" 22 "$AW/music.wav" >/dev/null
python3 -I "$R/tools/opening_reel.py" "$FD" "$R" "$R/output/BB_Apertura_Clinica_HQ.mp4" "$AW/music.wav"; rm -rf "$AW" "$R/output/_reel_tmp"

# ---- "5 curiosidades sobre tus labios" com a narração (assets/narracion_curiosidades.m4a) ----
AW="$(mktemp -d)"; DUR11=66.6
SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/curiosidades.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" "$DUR11" "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/bed.wav" "$DUR11"
VCH="highpass=f=80,afftdn=nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=h:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2"
ffmpeg -v error -y -i "$R/assets/narracion_curiosidades.m4a" -ac 1 -ar 44100 "$AW/nar.wav"
M11=$(ffmpeg -hide_banner -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
v11(){ echo "$M11" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(v11 input_i):measured_TP=$(v11 input_tp):measured_LRA=$(v11 input_lra):measured_thresh=$(v11 input_thresh):offset=$(v11 target_offset):linear=true" -ar 44100 -ac 2 "$AW/voice.wav"
ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/bed.wav" -filter_complex "[1:a]volume=-9dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=700[md];[v][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89" -t "$DUR11" "$AW/mix.wav"
python3 -I "$R/tools/curiosidades.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR11" "$R/output/BB_5_Curiosidades_Labios_HQ.mp4"
rm -rf "$AW"

# ---- "Mitos y verdades del Hyaluron Pen" (sem narração: textos + trilha + efeitos) ----
AW="$(mktemp -d)"; DUR12=46.5
SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/mitos_hyaluron.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" "$DUR12" "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" "$DUR12"
M12=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w12(){ echo "$M12" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
python3 -I "$R/tools/mitos_hyaluron.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "afade=t=out:st=$(python3 -c "print($DUR12-1.5)"):d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w12 input_i):measured_TP=$(w12 input_tp):measured_LRA=$(w12 input_lra):measured_thresh=$(w12 input_thresh):offset=$(w12 target_offset):linear=true" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR12" "$R/output/BB_Hyaluron_Pen_Mitos_Verdades_HQ.mp4"
rm -rf "$AW"

# ---- "Mitos y verdades" com a narração gravada (assets/narracion_mitos.m4a) ----
AW="$(mktemp -d)"; TM13="$R/assets/timing_mitos.json"; DUR13=$(python3 -c "import json;print(json.load(open('$TM13'))['dur'])")
TIMING="$TM13" SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/mitos_hyaluron.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" "$DUR13" "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/bed.wav" "$DUR13"
VCH="highpass=f=80,afftdn=nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=h:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2"
ffmpeg -v error -y -i "$R/assets/narracion_mitos.m4a" -ac 1 -ar 44100 "$AW/nar.wav"
M13=$(ffmpeg -hide_banner -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
v13(){ echo "$M13" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(v13 input_i):measured_TP=$(v13 input_tp):measured_LRA=$(v13 input_lra):measured_thresh=$(v13 input_thresh):offset=$(v13 target_offset):linear=true" -ar 44100 -ac 2 "$AW/voice.wav"
ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/bed.wav" -filter_complex "[1:a]volume=-9dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=700[md];[v][md]amix=inputs=2:duration=longest:normalize=0,afade=t=out:st=$(python3 -c "print($DUR13-1.2)"):d=1.2,alimiter=limit=0.89" -t "$DUR13" "$AW/mix.wav"
TIMING="$TM13" python3 -I "$R/tools/mitos_hyaluron.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR13" "$R/output/BB_Hyaluron_Pen_Mitos_Narracion_HQ.mp4"
rm -rf "$AW"

# ---- "Cuidados después del Hyaluron Pen" (sem narração) ----
AW="$(mktemp -d)"; DUR14=40
SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/cuidados_hyaluron.py" "$FD" "$R/assets" - "$AW" >/dev/null
python3 -I "$R/tools/make_music.py" "$DUR14" "$AW/music.wav" >/dev/null
python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" "$DUR14"
M14=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
w14(){ echo "$M14" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
python3 -I "$R/tools/cuidados_hyaluron.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "afade=t=out:st=38.5:d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w14 input_i):measured_TP=$(w14 input_tp):measured_LRA=$(w14 input_lra):measured_thresh=$(w14 input_thresh):offset=$(w14 target_offset):linear=true" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$DUR14" "$R/output/BB_Cuidados_Hyaluron_Pen_HQ.mp4"
rm -rf "$AW"

# ---- Série (sem narração): vs_aguja, vs_hidragloss, glosario ----
for ST in vs_aguja vs_hidragloss glosario; do
  AW="$(mktemp -d)"; D=$(STORY=$ST DUR_ONLY=1 python3 -I "$R/tools/serie_hyaluron.py" "$FD" "$R/assets" -)
  STORY=$ST SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/serie_hyaluron.py" "$FD" "$R/assets" - "$AW" >/dev/null
  python3 -I "$R/tools/make_music.py" "$D" "$AW/music.wav" >/dev/null
  python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" "$D"
  M=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  w(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
  STORY=$ST python3 -I "$R/tools/serie_hyaluron.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "afade=t=out:st=$(python3 -c "print($D-1.5)"):d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w input_i):measured_TP=$(w input_tp):measured_LRA=$(w input_lra):measured_thresh=$(w input_thresh):offset=$(w target_offset):linear=true" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$D" "$R/output/BB_Serie_${ST}_HQ.mp4"
  rm -rf "$AW"
done

# ---- Série com as narrações gravadas (assets/serie/narracion_*.m4a + timing_*.json) ----
VCH="highpass=f=80,afftdn=nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=h:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2"
for ST in vs_aguja glosario vs_hidragloss; do
  AW="$(mktemp -d)"; TMJ="$R/assets/serie/timing_$ST.json"; D=$(python3 -c "import json;print(json.load(open('$TMJ'))['dur'])")
  STORY=$ST TIMING="$TMJ" SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/serie_hyaluron.py" "$FD" "$R/assets" - "$AW" >/dev/null
  python3 -I "$R/tools/make_music.py" "$D" "$AW/music.wav" >/dev/null
  python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/bed.wav" "$D"
  ffmpeg -v error -y -i "$R/assets/serie/narracion_$ST.m4a" -ac 1 -ar 44100 "$AW/nar.wav"
  M=$(ffmpeg -hide_banner -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  v(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -v error -y -i "$AW/nar.wav" -af "$VCH,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true" -ar 44100 -ac 2 "$AW/voice.wav"
  ffmpeg -v error -y -i "$AW/voice.wav" -i "$AW/bed.wav" -filter_complex "[1:a]volume=-9dB[m];[0:a]apad,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=700[md];[v][md]amix=inputs=2:duration=longest:normalize=0,afade=t=out:st=$(python3 -c "print($D-1.2)"):d=1.2,alimiter=limit=0.89" -t "$D" "$AW/mix.wav"
  STORY=$ST TIMING="$TMJ" python3 -I "$R/tools/serie_hyaluron.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$D" "$R/output/BB_Serie_${ST}_Narracion_HQ.mp4"
  rm -rf "$AW"
done

# ---- Reels com material real do Drive da clínica (mídias ficam fora do git: assets/drive_*/) ----
AW="$(mktemp -d)"; python3 -I "$R/tools/make_music.py" 26 "$AW/music.wav" >/dev/null
python3 -I "$R/tools/photo_reel.py" hyaluronpen "$FD" "$R" "$R/output/BB_HyaluronPen_Sesion_HQ.mp4" "$AW/music.wav"
python3 -I "$R/tools/photo_reel.py" hidragloss "$FD" "$R" "$R/output/BB_Hidragloss_Resultados_HQ.mp4" "$AW/music.wav"
rm -rf "$AW" "$R/output/_reel_hyaluronpen" "$R/output/_reel_hidragloss"

# ---- Listas animadas (sem narração): errores, rutina, cita — tools/dicas_labios.py ----
for ST in errores rutina cita; do
  AW="$(mktemp -d)"; D=$(STORY=$ST DUR_ONLY=1 python3 -I "$R/tools/dicas_labios.py" "$FD" "$R/assets" -)
  STORY=$ST SFX_OUT="$AW/sfx.json" PREV_TS=999 python3 -I "$R/tools/dicas_labios.py" "$FD" "$R/assets" - "$AW" >/dev/null
  python3 -I "$R/tools/make_music.py" "$D" "$AW/music.wav" >/dev/null
  python3 -I "$R/tools/neon_audio.py" "$AW/sfx.json" "$AW/music.wav" "$AW/mix.wav" "$D"
  M=$(ffmpeg -hide_banner -i "$AW/mix.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  w(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
  STORY=$ST python3 -I "$R/tools/dicas_labios.py" "$FD" "$R/assets" - | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$AW/mix.wav" -map 0:v -map 1:a -af "afade=t=out:st=$(python3 -c "print($D-1.5)"):d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(w input_i):measured_TP=$(w input_tp):measured_LRA=$(w input_lra):measured_thresh=$(w input_thresh):offset=$(w target_offset):linear=true" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t "$D" "$R/output/BB_Dicas_${ST}_HQ.mp4"
  STORY=$ST COVER="$R/output/Capa_Dicas_${ST}.jpg" python3 -I "$R/tools/dicas_labios.py" "$FD" "$R/assets" -
  rm -rf "$AW"
done

# ---- Reels do Drive (2ª leva): processo do Hidragloss e resultados do Hyaluron Pen (recortes: tools/lip_crops.py) ----
python3 -I "$R/tools/lip_crops.py" "$R"
AW="$(mktemp -d)"; python3 -I "$R/tools/make_music.py" 26 "$AW/music.wav" >/dev/null
python3 -I "$R/tools/photo_reel.py" hidragloss_proceso "$FD" "$R" "$R/output/BB_Hidragloss_Proceso_HQ.mp4" "$AW/music.wav"
python3 -I "$R/tools/photo_reel.py" hyaluronpen_resultados "$FD" "$R" "$R/output/BB_HyaluronPen_Resultados_HQ.mp4" "$AW/music.wav"
rm -rf "$AW" "$R/output/_reel_hidragloss_proceso" "$R/output/_reel_hyaluronpen_resultados"
