#!/bin/bash
# Edita a 2ª narração do zíper (natal_rua_2_4.m4a): remove a 1ª tentativa de "Zíper invisível",
# as tentativas repetidas de "cintura e costuras" e encurta pausas longas. Saída: WAV tratado.
# Uso: tools/editar_narracao_ziper2.sh SAIDA.wav
OUT="$1"
IN=assets/flor_de_lotus/vozes/natal_rua_2_4.m4a
KEEP=("3.15 22.10" "26.50 29.30" "29.80 41.05" "42.35 49.85" "51.35 66.10")
F=""; L=""; i=0
for k in "${KEEP[@]}"; do
  set -- $k; d=$(python3 -c "print(round($2-$1,3))"); o=$(python3 -c "print(round($2-$1-0.03,3))")
  F+="[0:a]atrim=$1:$2,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=$o:d=0.03[s$i];"; L+="[s$i]"; i=$((i+1))
done
ffmpeg -v error -y -i "$IN" -filter_complex "${F}${L}concat=n=$i:v=0:a=1,highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]" -map "[a]" -ac 1 "$OUT"
