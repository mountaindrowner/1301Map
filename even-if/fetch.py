"""Full script recordings, sounds and music: session log -> raw/<name>.mp3 + raw/words.json (word times)."""
import glob, json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
P = "/root/.claude/projects/-home-user-1301Map/2ce942ab-2647-5382-8da7-8709bcac8da5"
G = dict(kA_a="wttFkQQP9Chj6fIJrNyW", kA_b="QGpEuukJGBijb3SVEbMK", kB_a="9BPrvb6wIEGbVbvyv41v", kB_b="ovQkfM5scJe7U9YrlGc2", kC_a="e6IJVbTzEWzQBWlTmMHH", kC_b="npbgd6twWEYv9So5oG5d",
         kD_a="WC25cb0zqeeIwGzeHHf3", kD_b="K33Q3SpCg7wDb3jvT6BW", king_a="8lZkCqrQAF6UBbCfhCMH", king_b="cPa39CRR682z1IJV9bZL", off_a="dCwxBOws7eLFBoaEWJD1", off_b="BSAYqmvwBtd4wJeJPHu1",
         abed_a="AlfzbzXtEw8mHYkPvwx1", abed_b="Bg9udyfy1NiV572aMArB",
         s_shadrach="tzXMSfoQNbgrOVRFSEwi", s_meshach="SAtBEisvHtlXjkbvxHJy", s_abednego2="n6UnxJ3nkii5uQVpLSDu", s_king="pNUUWuVSV9O0vwyLQbEZ", s_herald="z2d4WIgCoEJx37r6JFds", s_official="tTaHFJ8mWf212yuRDJae",
         off2_a="RmcWPalYMuHcHpLtqjB7", off2_b="eImSjiM4I3vRRR4mfn4u", off2_c="0SKgjF451Ui84gFoI50G", fx_sniff="qShx5Ve7D6jArQY8t7ie",
         fx_note_a="L6PhdGeXaDWeA144gIv9", fx_note_b="644XcO5qtZhFnAIck6Ku", fx_honk_a="4cwxrwPrwqUgfOFx2Zwu", fx_honk_b="yaieQm0kDCrBKFc9sEHD", fx_bow_a="suyO7KsSEgUMPctd35Kl", fx_bow_b="k2jKgQWKAi5uSDZ0MBJ6",
         fx_gasp_a="GorxbGIq3xCYVb4QE81N", fx_gasp_b="uvOEgDB6i7hQSfHHml5I", fx_fire="LWEPxkoVjLX0IVXUs17G", fx_soup_a="micMb6kfI3cFJWmteGcC", fx_soup_b="mgt4LFVbVoVzXeJ0g3G0", fx_scroll="WaQJfTtQ6i3AYywNH1br",
         fx_snore="cC6bDDwd7l7tTzpzPW05", fx_crowd="2jdec9ck9uiHZwLmRm98", music_fun="yumiu6v7Jh8rFgbGB2Ts", music_soft="JkMorPNJ73lTvU6z4tac", music_warm="vZRSywIDxay6NIVznq4B", music_joy="tuGnbIFzljzkQlxfLC8h")
N, got = {v: k for k, v in G.items()}, {}


def eat(t):
    try:
        for m in json.loads(t).get("media", []):
            if m["generation_id"] in N: got[N[m["generation_id"]]] = m
    except (ValueError, AttributeError): pass


for l in open(P + ".jsonl"):
    if "master_url" in l:
        c = json.loads(l).get("message", {}).get("content")
        for b in c if isinstance(c, list) else []:
            x = b.get("content") if b.get("type") == "tool_result" else None
            for y in [{"text": x}] if isinstance(x, str) else x or []: eat(y.get("text", ""))
for f in glob.glob(P + "/tool-results/*.txt"): eat(open(f).read())


def get(k):
    if not os.path.exists(f"raw/{k}.mp3"): subprocess.run(["curl", "-sSf", "-o", f"raw/{k}.mp3", got[k]["master_url"]], check=True)


with ThreadPoolExecutor(8) as e: list(e.map(get, got))
json.dump({k: [(w["text"], w["start"], w["end"]) for w in m["words"]] for k, m in got.items() if m.get("words")}, open("raw/words.json", "w"))
print(len(got), "of", len(G), "missing:", sorted(set(G) - set(got)))
