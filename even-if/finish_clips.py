"""Join the drawn pictures of the animation test into 1080x1920 clips with the trial voices -> out/clips/even-if-test-<n>-<name>.mp4"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import clips  # noqa: E402

NAMES = {1: "shadrach-walks-and-talks", 2: "abednego-shaking-knees", 3: "crowd-bows", 4: "walking-in-the-fire"}
VO = {1: ("t_shadrach", clips.V1), 2: ("t_abednego", clips.V2)}
for n in NAMES:
    N = int(round(clips.DUR[n] * 24))
    out = "%s/out/clips/even-if-test-%d-%s.mp4" % (HERE, n, NAMES[n])
    a = ["-i", "%s/raw/%s.mp3" % (HERE, VO[n][0])] if n in VO else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    af = ("adelay=%d:all=1," % (VO[n][1] * 1000) if n in VO else "") + "aresample=48000,aformat=channel_layouts=stereo,apad"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", "%s/out/clips/final%d/frames/%%04d.png" % (HERE, n), *a, "-filter_complex",
                    "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:.35,format=yuv420p[v];[1:a]%s[a]" % af, "-map", "[v]", "-map", "[a]", "-t", "%.4f" % (N / 24), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "256k", "-aac_tns", "0", "-aac_pns", "0", "-movflags", "+faststart", out], check=True)
    print(out)
