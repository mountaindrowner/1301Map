# Samson story (1080x1920, 38.4s, 150 BPM)

- `src/shots.js`: every line of text and every cut, timed in beats (1 beat = 0.4s)
- `src/audio.py`: beat edit, voice timing, megaphone effect
- `img/`: cropped public domain artwork (The Met Open Access, Wikimedia Commons)
- `dl/`: generated beat and voice take

Build from this folder: `bash src/mix.sh`, then `bash src/final.sh` (needs ffmpeg, Playwright, numpy, scipy, soundfile). Output: `out.mp4`.
`src/treat.py` made the crops from the full-size originals, which are not stored here.
