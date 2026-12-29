"""Recordings, sounds and music for Nope: session log -> raw/<name>.mp3 + raw/words.json (word times)."""
import glob, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
P = "/root/.claude/projects/-home-user-1301Map/2ce942ab-2647-5382-8da7-8709bcac8da5"
G = dict(wA_a="GHRO7IJ0f8IxMgRqHjKp", wA_b="S3axQEyUuVrDe7gfk4TW", wB_a="VY77GRjQXPtM5fVMjMxA", wB_b="M2q8JQZ7dA5MSB3sG1Vm", wC_a="PnO3wre18T9sZrctW24a", wC_b="E4Njug1FGmcRxQ1F01yS",
         jA_a="FHCMznr4ny67IkrtdA3d", jA_b="La3vLEmRZWeom44Hv2WX", jB_a="cdOdohxCgxWNYX9o70Fs", jB_b="Oe4hj0ISvVvcFZIpNyS0", st_a="OlMT0cr0jByQYyVd0bcG", st_b="zEgTCPg5kBNf4I0gWMKs",
         fi_a="PbaOo8zyrDl9hyfnmoEt", fi_b="hCNZXsYX93tehKALuTvK", pl_a="AZ6Hjp5diW0tE5gHlT5i", pl_b="dD1j8GLfoy7cvr34i9Lw", ca_a="hxwnxLkzRighv4tgAKdQ", ca_b="bVHm1V2iWbhn52IIBTof",
         ki_a="83kcn6v0bZJDgnuyzj66", ki_b="VD6OBKLwkmbG3IL2jU3H", sa_a="Hhm5km4aAPgGrtjoejzx", sa_b="7ExDzB1icEfxP3NpNhKw",
         music_fun="QmtZoIV3nfPlsksUQA2c", music_storm="flIWoG1JJp9wQOaY4ESk", music_soft="o5l9xLHgFybvypHZIEZ5", fx_moo_a="DkWH3pQuX3lYOHgjn1nJ", fx_moo_b="zECdiKvnkuTkxjNqMhrM",
         fx_baby_a="YxcXD0ay3rH5VoBnmvzM", fx_baby_b="GNh6faTuIaZnaJLnldWt", fx_splash_a="nTlgTwN1ra1qBkI2nAg2", fx_splash_b="aUah6Gvl1CnuMxZj7q9w", fx_gulp_a="kseKY3rIv2GbPuuS9Gho", fx_gulp_b="6AkgFUXRKetNf31WmIHU",
         fx_spit_a="cOILm21KpHG6s3yhOVdq", fx_spit_b="jgkspD9Dc4A5A3EuiMyu", fx_chomp_a="0r8oGCQ6qiitpCQDyBbF", fx_chomp_b="Y2RuY0udrekcfgArJH4a", fx_storm="C7yD1B34uYVwheVatY2J",
         fx_thunder_a="qWA17jgM3xsh3tuiIKJr", fx_thunder_b="zDLsxkz14QTLf5znDVL4", fx_calm="erymFsXeHvWFGb1GPLKX", fx_fwoop_a="uIgpyWA7GWM6WLuW0DlX", fx_fwoop_b="dIBqItcMtpgaNRXaOSMm",
         fx_belly="UJm3qMlzC3MzcjWjo8AA", fx_slap_a="fvoDgYK7pI5P6Q4a5NRM", fx_slap_b="6WLauPSfUfykm2YBEQW2")
if os.path.exists("more_ids.json"): G.update(json.load(open("more_ids.json")))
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
