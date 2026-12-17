#!/usr/bin/env bash
# Rebuilds the PickUpPro portal guide from source.
# Needs: ffmpeg, python3 (playwright, numpy, scipy, soundfile, librosa, pyloudnorm, sherpa-onnx), Google Chrome.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
RAW_VO=assets/vo_raw.m4a          # your original recording (used for timing)
VO=assets/vo_enhanced.mp3         # final voice on the video timeline (Adobe Podcast output)
MUSIC=assets/music.mp3
STINGER=assets/stinger.mp4

if [[ "${1:-}" == "--retime" ]]; then
  # Only needed for a new recording: transcribe, cut stumbles, re-lay the timeline.
  ffmpeg -y -loglevel error -i "$RAW_VO" -ac 1 -ar 16000 build/v16.wav
  ffmpeg -y -loglevel error -i "$RAW_VO" -ac 1 -ar 48000 build/v48.wav
  ffmpeg -hide_banner -i build/v48.wav -af silencedetect=n=-38dB:d=0.35 -f null - 2>&1 \
    | grep -oE "silence_(start|end): [0-9.]+" | awk '{print $2}' | paste - - > build/sil.txt
  python3 scripts/transcribe.py
  python3 scripts/segments.py     # edit the word ranges in this file to choose takes
  python3 scripts/layout.py
fi

# 1. Picture (two halves in parallel)
END=$(python3 -c "import json;print(json.load(open('timeline/layout.json'))['main_end'])")
HALF=$(python3 -c "print(round($END/2*30)/30)")
python3 scripts/render.py 0 "$HALF" m1 & python3 scripts/render.py "$HALF" "$END" m2 & wait
printf "file m1.mp4\nfile m2.mp4\n" > build/parts.txt
ffmpeg -y -loglevel error -f concat -i build/parts.txt -c copy build/main.mp4

# 2. Sound
ffmpeg -y -loglevel error -i "$VO" -ac 1 -ar 48000 build/vo.wav
ffmpeg -y -loglevel error -i "$MUSIC" -vn -ar 48000 -ac 2 \
  -af "highpass=f=35,lowshelf=f=90:g=-2,equalizer=f=2600:t=q:w=1.3:g=-3.5,equalizer=f=4500:t=q:w=1.5:g=-1.5" build/music_eq.wav
ffmpeg -y -loglevel error -i "$STINGER" -vn -ar 48000 -ac 2 build/sting.wav
python3 scripts/mix.py
I=$(ffmpeg -hide_banner -nostats -i build/mix_pre.wav -af "highpass=f=40,ebur128" -f null - 2>&1 | grep -E "^\s+I:" | awk '{print $2}')
G=$(python3 -c "print(-14-($I)+0.15)")
ffmpeg -y -loglevel error -i build/mix_pre.wav \
  -af "highpass=f=40,volume=${G}dB,alimiter=limit=0.83:attack=4:release=60:level=false,aresample=48000" -c:a pcm_s16le build/master.wav

# 3. Dissolve into the stinger and mux
OFF=$(python3 -c "print($END-0.6)")
ffmpeg -y -loglevel error -i build/main.mp4 -i "$STINGER" -i build/master.wav -filter_complex \
  "[1:v]fps=30,format=yuv420p,settb=1/30,setpts=PTS-STARTPTS[s];[0:v]fps=30,format=yuv420p,settb=1/30[m];[m][s]xfade=transition=fade:duration=0.6:offset=$OFF[v]" \
  -map "[v]" -map 2:a -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart \
  "build/PickUpPro portal guide.mp4"
echo "Done: build/PickUpPro portal guide.mp4"
