"""How open each speaker's mouth is, 48 times a second, taken from the finished voice lines -> audio/env.json"""
import json, numpy as np, soundfile as sf
J = json.load(open("audio/timings.json")); out = {}
for l in J["lines"]:
    x, sr = sf.read(f"lines/{l['name']}.wav"); x = x[int(.3 * sr):int((.3 + l["end"] - l["start"]) * sr)]; k = sr // 48; e = np.array([np.sqrt((x[i:i + k] ** 2).mean()) for i in range(0, len(x), k)]); e = np.clip(e / np.percentile(e, 92), 0, 1.15) ** .7; e = np.convolve(np.pad(e, 1, "edge"), [.25, .5, .25], "valid"); out[l["n"]] = [round(float(v), 2) for v in e]
json.dump(out, open("audio/env.json", "w")); print(len(out), "lines")
