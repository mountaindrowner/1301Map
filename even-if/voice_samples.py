"""One voice sample per character: session log -> raw/s_<who>.mp3 + raw/samples.json -> out/voices/<n>-<who>.mp3 (even loudness, the Kid sped up)."""
import glob, json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
P = "/root/.claude/projects/-home-user-1301Map/2ce942ab-2647-5382-8da7-8709bcac8da5"
KID = 1.17                                                         # the "In This Town" narrator, asked for at 1.15 to 1.2
G = {"LShRCZAdXCftnvjDy6Ci": "trumpet-kid", "tzXMSfoQNbgrOVRFSEwi": "shadrach", "SAtBEisvHtlXjkbvxHJy": "meshach", "024xYAVAKr0F71VKlffH": "abednego", "pNUUWuVSV9O0vwyLQbEZ": "king", "z2d4WIgCoEJx37r6JFds": "herald", "tTaHFJ8mWf212yuRDJae": "official"}
MORE = {"ieRSPZd3bxdxmDNsGzz7": "shadrach-2", "Ysx3uZZw4xTKbdpDrHvC": "shadrach-3", "n6UnxJ3nkii5uQVpLSDu": "abednego-2", "7WbtUVudsoQyOUK2iPSd": "abednego-3"}  # "bow" spelled by its sound
G.update(MORE)
got = {}


def eat(t):
    try:
        for m in json.loads(t).get("media", []):
            if m["generation_id"] in G:
                got[G[m["generation_id"]]] = m
    except (ValueError, AttributeError):
        pass


for l in open(P + ".jsonl"):
    if "master_url" in l:
        c = json.loads(l).get("message", {}).get("content")
        for b in c if isinstance(c, list) else []:
            x = b.get("content") if b.get("type") == "tool_result" else None
            for y in [{"text": x}] if isinstance(x, str) else x or []:
                eat(y.get("text", ""))
for f in glob.glob(P + "/tool-results/*.txt"):
    eat(open(f).read())


def make(k):
    n, who = k
    raw = "raw/s_%s.mp3" % who
    if not os.path.exists(raw):
        subprocess.run(["curl", "-sSf", "-o", raw, got[who]["master_url"]], check=True)
    af = ("aresample=48000,asetrate=%d,aresample=48000," % (48000 * KID) if who == "trumpet-kid" else "") + "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ac", "1", "-b:a", "192k", "out/voices/%d-%s.mp3" % (n, who)], check=True)


assert set(got) == set(G.values()), set(G.values()) - set(got)
with ThreadPoolExecutor(4) as e:
    list(e.map(make, enumerate(G.values(), 1)))
json.dump({k: [(w["text"], w["start"], w["end"]) for w in m["words"] if not re.search(r"[\[\]]", w["text"]) ] for k, m in got.items()}, open("raw/samples.json", "w"))
