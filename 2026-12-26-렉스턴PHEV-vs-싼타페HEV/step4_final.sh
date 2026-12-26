#!/bin/zsh
cd ~/Downloads/렉스턴_싼타페_더빙
T=554.91
ffmpeg -y -loglevel error -i tmp/base.mp4 -f concat -safe 0 -i tmp/ov_list.txt -i voice_clean.wav -i tmp/bgm_long.wav \
 -filter_complex "[1:v]fps=30,format=rgba[o];[0:v][o]overlay=0:0:format=auto:eof_action=pass[v];[3:a]volume=-27dB,afade=t=in:d=3,afade=t=out:st=$(python3 -c "print($T-5)"):d=5[bg];[2:a][bg]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
 -map "[v]" -map "[a]" -t $T -c:v h264_videotoolbox -b:v 18M -c:a aac -b:a 192k -movflags +faststart 렉스턴PHEV_vs_싼타페HEV_final.mp4
echo done
