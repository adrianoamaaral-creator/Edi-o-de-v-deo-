#!/bin/bash
# Mistura do Reel de Natal (natal_vozes): sua voz em 0 s, a da Bruna (opcional) depois, música natalina baixa sob as vozes.
# Uso: tools/natal_vozes_audio.sh VIDEO_SEM_AUDIO.mp4 SAIDA.mp4 [AUDIO_BRUNA] [INICIO_BRUNA_S]
set -e
V=$1; OUT=$2; B=$3; TB=${4:-22.6}
VOZ=assets/flor_de_lotus/vozes/natal_rua_2.m4a; MUS=assets/musicas/Kevin_MacLeod_Jingle_Bells_Calm.mp3
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
VEND=22.4; [ -n "$B" ] && VEND=$(python3 -c "print($TB+$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B"))")
FO=$(python3 -c "print($D-2.5)")
# música: 0.22 enquanto há voz, sobe para 0.85 depois
MV="volume='if(lt(t,$VEND),0.22,0.85)':eval=frame"
if [ -n "$B" ]; then
  ffmpeg -v error -y -i "$V" -i "$VOZ" -i "$MUS" -i "$B" -filter_complex \
  "[1:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-16:TP=-1.5,aresample=48000[v1];\
   [3:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=$(python3 -c "print(int($TB*1000))"):all=1[v2];\
   [2:a]atrim=0:$D,$MV,afade=t=in:d=0.8,afade=t=out:st=$FO:d=2.5,aresample=48000[m];\
   [v1][v2][m]amix=inputs=3:normalize=0:duration=longest,atrim=0:$D[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$V" -i "$VOZ" -i "$MUS" -filter_complex \
  "[1:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-16:TP=-1.5,aresample=48000[v1];\
   [2:a]atrim=0:$D,$MV,afade=t=in:d=0.8,afade=t=out:st=$FO:d=2.5,aresample=48000[m];\
   [v1][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:$D[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
fi
