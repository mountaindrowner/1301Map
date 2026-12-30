python3 -I src/audio.py
I=$(ffmpeg -hide_banner -i mix_raw.wav -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | grep -o '\-[0-9.]*')
G=$(python3 -c "print(-14-($I))"); ffmpeg -v error -y -i mix_raw.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:level=false,aresample=48000" -ar 48000 mix.wav
ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2
