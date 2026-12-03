#!/bin/bash
set -e
n=$1; seed=${2:-1}; mkdir -p out_vo tmp
D=$(python3 render_vo.py $n -1 2 x)
python3 render_vo.py $n 0 2 tmp/${n}_va.mp4 & python3 render_vo.py $n 1 2 tmp/${n}_vb.mp4 & wait
printf "file %s_va.mp4\nfile %s_vb.mp4\n" $n $n > tmp/${n}_v.txt
ffmpeg -y -v error -f concat -safe 0 -i tmp/${n}_v.txt -c copy tmp/${n}_vv.mp4
python3 ../music.py $D tmp/${n}_vm.wav $seed
ffmpeg -y -v error -i tmp/${n}_vv.mp4 -i vo/${n}.mp3 -i tmp/${n}_vm.wav -filter_complex "[1:a]volume=1.0[v];[2:a]afade=t=out:st=$(python3 -c "print($D-2)"):d=2,volume=0.16[m];[v][m]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t $D out_vo/${n}_voice.mp4
echo done $n $D
