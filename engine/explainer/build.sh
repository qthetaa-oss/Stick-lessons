#!/bin/bash
# usage: build.sh name seed
set -e
n=$1; seed=${2:-1}; mkdir -p out tmp
D=$(python3 -c "from kx import Video; from videos import V; print(round(Video(V['$n']).dur,2))")
python3 render.py $n 0 2 tmp/${n}_a.mp4 & python3 render.py $n 1 2 tmp/${n}_b.mp4 & wait
printf "file %s_a.mp4\nfile %s_b.mp4\n" $n $n > tmp/${n}.txt
ffmpeg -y -v error -f concat -safe 0 -i tmp/${n}.txt -c copy tmp/${n}_v.mp4
python3 ../music.py $D tmp/${n}_m.wav $seed
ffmpeg -y -v error -i tmp/${n}_v.mp4 -i tmp/${n}_m.wav -filter_complex "[1:a]afade=t=out:st=$(python3 -c "print($D-2)"):d=2,loudnorm=I=-16:TP=-1.5,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/${n}.mp4
echo done $n $D
