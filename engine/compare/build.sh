#!/bin/bash
set -e
cd "$(dirname "$0")"; CFG=${CFG:-videos4.py}; mkdir -p out
v=$1; seed=$2; D=${DUR:-45}; H=$(python3 -c "print($D/2)")
python3 "$CFG" $v audio
python3 "$CFG" $v video 0 $H ${v}_a_tmp.mp4 & P1=$!
python3 "$CFG" $v video $H $D ${v}_b_tmp.mp4 & P2=$!
wait $P1; wait $P2
printf "file ${v}_a_tmp.mp4\nfile ${v}_b_tmp.mp4\n" > ${v}_list.txt
ffmpeg -v error -y -f concat -i ${v}_list.txt -c copy ${v}_v.mp4
python3 music.py $D ${v}_m.wav $seed
ffmpeg -v error -y -i ${v}_v.mp4 -i ${v}.wav -i ${v}_m.wav -filter_complex "[1:a]volume=0.9[e];[2:a]volume=0.33[m];[e][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/${v}.mp4
echo done $v
