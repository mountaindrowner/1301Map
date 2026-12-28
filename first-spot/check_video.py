"""Check a finished file: size, length, loudness, black pictures, and that its sound lines up with the finished audio
all the way through.  python check_video.py out/first-spot-final.mp4  -> also out/looks/<name>.jpg, a picture every 5 s"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.realpath(__file__)); F = sys.argv[1]
run = lambda *a: subprocess.run(a, capture_output=True, text=True)
j = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", F).stdout)
for s in j["streams"]:
    print(s["codec_type"], s["codec_name"], s.get("width", ""), s.get("height", ""), s.get("avg_frame_rate"), s.get("pix_fmt", ""), "start", s["start_time"], "length", s["duration"], s.get("nb_frames"))
print("file %.1f MB" % (int(j["format"]["size"]) / 1e6))


def pcm(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def sync():
    a, b, out = pcm(F), pcm(HERE + ("/audio/nocard/final_audio.wav" if "nocard" in F else "/audio/final_audio.wav")), []
    for t in (3, 40, 80, 120, 160, 200, len(b) // 8000 - 5):                     # best shift within +-0.25 s, in milliseconds
        i, n, m = t * 8000, 32000, 2000
        x = b[i:i + n]; y = a[i - m:i + n + m]
        c = np.fft.irfft(np.fft.rfft(y, 1 << 17) * np.conj(np.fft.rfft(x, 1 << 17)), 1 << 17)[:2 * m + 1]
        out.append("%ds: %+.1f ms" % (t, (int(np.argmax(c)) - m) / 8))
    return "sound against the finished audio  " + ", ".join(out)


def loud():
    r = run("ffmpeg", "-hide_banner", "-i", F, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.split("Summary:")[-1]
    return "loudness " + ", ".join(re.findall(r"(?:I|LRA|Peak): +\S+ \S+", r))


def black():
    r = run("ffmpeg", "-hide_banner", "-i", F, "-an", "-vf", "scale=320:-2,blackdetect=d=0.03:pic_th=.97:pix_th=.08", "-f", "null", "-").stderr
    return "black pictures: %s" % (re.findall(r"black_start\S+ black_end\S+", r) or "none")


def sheet():
    o = HERE + "/out/looks/" + os.path.basename(F)[:-4] + ".jpg"
    run("ffmpeg", "-v", "error", "-y", "-i", F, "-vf", "fps=1/5:start_time=2.5,scale=384:-2,tile=5x10", "-frames:v", "1", "-q:v", "3", o)
    return o


with ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda f: f(), (sync, loud, black, sheet)):
        print(r)
