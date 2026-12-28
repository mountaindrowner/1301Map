"""Even If: builds the whole soundtrack.   python build_audio.py
raw/*.mp3 + raw/words.json -> lines/line_NN_<who>.wav, audio/vo.wav + bed.wav + fx.wav, audio/timings.json, out/even-if-audio.mp3
To make a voice higher or lower, change its number in PITCH. A real person's recording can go in swap/ named line_NN.wav."""
import glob, json, os, re, subprocess
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(4)
SR = 48000; LIB = "../town-story-engine/assets/sfx/"
for d in ("lines", "audio", "out"): os.makedirs(d, exist_ok=True)
db = lambda g: 10 ** (g / 20)
# how much higher than recorded, and how much faster than recorded
PITCH = dict(kid=1.32, shadrach=1.30, meshach=1.18, abednego=1.30, king=1.12, herald=1.12, official=1.13)
SPEED = dict(kid=1.32, shadrach=1.08, meshach=1.10, abednego=1.10, king=1.12, herald=1.12, official=1.13)   # same number as PITCH = the cleanest sound
BY_REC = {"kD_a": (1.16, 1.10), "kD_b": (1.16, 1.10), "abed_a": (1.12, 1.06), "abed_b": (1.12, 1.06), "kB_b": (1.38, 1.24)}            # already recorded high
# line, who, recording, wait before it (s), waits between its sentences, words (exactly the script)
L = [
 (1,"kid","kA_a",2.0,[],"In this kingdom, when the music plays, everybody bows to a giant gold statue."),
 (2,"kid","kA_a",1.2,[],"I'm the music."),
 (3,"kid","kA_a",1.1,[.45,.4],"King Nebuchadnezzar built it. Ninety feet tall. Very shiny."),
 (4,"herald","s_herald",1.4,[],"When you hear the trumpets, the oboes, the lyres, the zithers, the harps, and all the other instruments, bow down!"),
 (5,"herald","s_herald",.6,[],"And anybody who doesn't goes in the furnace!"),
 (6,"kid","kA_a",1.5,[],"He could've started with that part."),
 (7,"kid","kA_a",1.4,[],"So I played."),
 (8,"kid","kA_a",4.5,[],"Then I sneezed."),
 (9,"kid","kA_a",3.2,[],"Sorry!"),
 (10,"kid","kA_a",1.9,[.5],"That's when I saw them. Three guys, still standing."),
 (11,"kid","kA_a",2.2,[.75,.75],"Shadrach. Meshach. And Abednego."),
 (12,"kid","kD_a",1.3,[.2],"Psst! That was the song!"),
 (13,"meshach","s_meshach",.7,[.3],"We heard it. You're really good at trumpet."),
 (14,"kid","kD_b",.8,[],"Then bow!"),
 (15,"shadrach","s_shadrach",1.0,[],"We only bow to God."),
 (16,"abednego","s_abednego2",1.4,[.7],"My knees are shaking. But they're not bending."),
 (17,"official","s_official",2.2,[.2,.3],"Your Majesty! Your Majesty! Three men aren't bowing!"),
 (18,"king","king_a",1.1,[],"Is this true?"),
 (19,"king","king_a",1.3,[.5],"I'll give you one more chance. When you hear the trumpets, the oboes, the lyres, the zithers..."),
 (20,"kid","kA_a",.8,[],"He did the whole list again."),
 (21,"king","s_king",2.4,[.5],"...or it's the furnace! And what god can save you from me?"),
 (22,"shadrach","s_shadrach",1.3,[],"Our God can."),
 (23,"abednego","s_abednego2",1.5,[],"And even if he doesn't, we still won't bow."),
 (24,"kid","kB_b",2.2,[.8],"Even if he doesn't. I'd never heard anybody say that."),
 (25,"king","s_king",1.8,[.4],"Make it hotter! Seven times hotter!"),
 (26,"kid","kB_b",1.3,[],"It was already a furnace."),
 (27,"kid","kB_b",1.2,[],"The king's grapes turned into raisins."),
 (28,"kid","kB_b",2.4,[.5],"They tied them up. Robes, caps, and all."),
 (29,"kid","kB_b",1.9,[],"And in they went."),
 (30,"kid","kB_b",2.2,[],"I put my trumpet down."),
 (31,"king","s_king",3.4,[.7],"Wait. Didn't we put three men in there?"),
 (32,"official","off2_a",.8,[.7],"Yes, Your Majesty. Three."),
 (33,"king","king_a",1.2,[],"Then why do I see four?"),
 (34,"kid","kB_b",2.8,[.7,.6],"The ropes were gone. They weren't hurt. They were walking around in there."),
 (35,"kid","kB_b",1.4,[],"And somebody was in there with them."),
 (37,"kid","kB_b",5.0,[],"God didn't leave them alone in the fire."),
 (38,"king","king_a",2.6,[.2,.2,.3],"Shadrach! Meshach! Abednego! Servants of the Supreme God, come out!"),
 (40,"official","s_official",5.1,[],"They don't even smell like smoke."),
 (41,"meshach","s_meshach",1.3,[.5],"I was cold this morning. I feel great."),
 (42,"abednego","abed_a",1.6,[1.1],"Hey. My knees stopped shaking."),
 (43,"king","king_a",1.5,[.4],"Praise their God! Nobody else can save like that!"),
 (44,"king","king_a",1.8,[],"Music!"),
 (45,"kid","kC_a",1.5,[.3,.6],"No, no. Stay up. This one's not for the statue."),
 (46,"kid","kC_a",1.1,[],"This one's for God."),
 (47,"kid","kC_a",7.1,[],"In this kingdom, when the music plays, everybody bows to a giant gold statue."),
 (48,"kid","kC_a",1.2,[.7],"Well. Not everybody."),
 (49,"kid","kC_a",1.7,[],"So what do you do when everybody else is bowing?"),
 (50,"kid","kC_a",2.2,[.4],"Ask Pastor Mark. He's standing right there."),
 (51,"kid","kD_a",1.5,[.2,1.7],"Ah... ah... sorry!"),
]
def ld(p, ch=1):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(float); return x.reshape(-1, 2) if ch == 2 else x
_c = {}
def raw(k):
    if k not in _c: _c[k] = ld(f"raw/{k}.mp3")
    return _c[k]
_l = {}
def lib(n):
    if n not in _l: _l[n] = ld(LIB + n + ".wav")
    return _l[n]
list(POOL.map(raw, sorted({l[2] for l in L})))
def soften(x):                                  # sharp "s" and "sh" sounds get piercing when a voice is raised: turn only those down
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); hi = np.fft.irfft(F * np.clip((f - 4500) / 1500, 0, 1), len(x)); k = int(.006 * SR)
    e = np.sqrt(np.convolve(hi ** 2, np.ones(k) / k, "same") + 1e-12); g = np.minimum(1, (.045 / e) ** .75); return x - hi * (1 - np.convolve(g, np.ones(k) / k, "same"))
def level(x):                                   # loudness of the talking parts only
    e = np.array([np.sqrt((x[i:i + 960] ** 2).mean()) for i in range(0, max(1, len(x) - 959), 960)]); return 20 * np.log10(np.sqrt((e[e > e.max() * .12] ** 2).mean()) + 1e-9)
def speed(x, r): return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)     # r > 1 = faster and higher
def up(x, p, s):                                # p times higher, s times faster
    pre = np.r_[np.zeros(SR // 4), x, np.zeros(SR // 4)]; f = "" if abs(p / s - 1) < .005 else f",rubberband=tempo={s / p:.5f}:transients=smooth:detector=soft:pitchq=quality:window=standard"
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"asetrate={round(SR * p)},aresample={SR}:filter_size=64{f}", "-f", "f32le", "-"], input=pre.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(b, np.float32).astype(float); k = int(SR // 4 / s); n = int(round(len(x) / s)); y = y[k:k + n]; return np.r_[y, np.zeros(n - len(y))]
def fade(x, a=.004, b=.012):
    x = x.copy(); a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def spoken(ws):                                 # drop the [directions], which can be several words long
    out, inside = [], False
    for w in ws:
        inside |= "[" in w[0]
        if not inside: out.append([w[0].replace("/baʊ/", "bow"), w[1], w[2]])
        if "]" in w[0]: inside = False
    return out
WORDS = {k: spoken(v) for k, v in json.load(open("raw/words.json")).items()}
WORDS["king_a"][-1][1:] = 21.38, 22.1                # "Music!" really starts half a second before the listed time
WORDS["kD_a"][-1][1:] = 6.7, 7.4                      # same for the last "sorry!"
clean = lambda s: re.sub(r"[^a-z' -]", "", s.lower())
def find(rec, text):
    t = [clean(w) for w in text.split()]; ws = [clean(w[0]) for w in WORDS[rec]]
    hits = [i for i in range(len(ws) - len(t) + 1) if ws[i:i + len(t)] == t]
    if not hits: raise SystemExit(f"words not found in {rec}: {text} / {ws}")
    return hits[-1] if rec == "off2_a" else hits[0], len(t)
def cut(x, a, b, lo, hi):                       # trim to the actual sound, never into the neighbour
    a, b = max(lo, a - .10), min(hi, b + .14); s = x[int(a * SR):int(b * SR)]; e = np.abs(s) > np.abs(s).max() * .012
    i, j = np.argmax(e), len(s) - np.argmax(e[::-1]); i = max(0, i - int(.012 * SR)); j = min(len(s), j + int(.03 * SR)); return s[i:j], a + i / SR
def pause(x, a, b, near):                       # the real silence between two sentences: raw seconds (from, to)
    h = int(.005 * SR); i0 = int(a * SR); n = max(8, int((b - a) * SR) // h)
    e = np.array([np.sqrt((x[i0 + max(0, q - 1) * h:i0 + (q + 2) * h] ** 2).mean() + 1e-12) for q in range(n)]); e = 20 * np.log10(e) - level(x)
    for lim in (-40, -34, -28, e.min() + 6):
        low, runs, q = np.r_[e < lim, False], [], 0
        while q < n:
            if low[q]:
                k = q
                while low[k]: k += 1
                runs.append((k - q, q, k)); q = k
            q += 1
        runs = [u for u in runs if u[0] >= 5] or (runs if lim > -28 or lim == e.min() + 6 else [])
        if runs: break
    _, q, k = max(runs, key=lambda u: u[0] - .15 * min(abs(a + u[1] * .005 - near), abs(a + u[2] * .005 - near)) / .005)
    return a + q * .005, a + k * .005
PAD = .3; lines, t, EDGE = [], 0., []
for n, who, rec, wait, gaps, text in L:
    i0, k = find(rec, text); allw = WORDS[rec]; x = raw(rec); P, V = BY_REC.get(rec, (PITCH[who], SPEED[who])); toks = text.split()
    ws = [[tok, w[1], w[2], w] for tok, w in zip(toks, allw[i0:i0 + k])]; groups = [[]]
    for w in ws:
        groups[-1].append(w)
        if re.search(r"[.!?]$", w[0]) and w is not ws[-1]: groups.append([])
    assert len(gaps) == len(groups) - 1, (n, len(groups))
    segs, times, at = [], [], 0.
    if n in (33,): P, V = 1.18, 1.08              # said very quietly and low
    for g, grp in enumerate(groups):
        i = allw.index(grp[0][3]); j = i + len(grp) - 1
        s, s0 = cut(x, grp[0][1], grp[-1][2], allw[i - 1][2] - .01 if i else 0, allw[j + 1][1] + .01 if j + 1 < len(allw) else len(x) / SR)
        b0, b1 = max(0, s0 - .15), min(len(x) / SR, s0 + len(s) / SR + .15)       # the sound itself runs from silence to silence, so no word is clipped
        if i: u, v = pause(x, (allw[i - 1][1] + allw[i - 1][2]) / 2, (grp[0][1] + grp[0][2]) / 2, grp[0][1]); b0 = max(u, v - .02, s0 - PAD * V + .01)
        if j + 1 < len(allw): u, v = pause(x, (grp[-1][1] + grp[-1][2]) / 2, (allw[j + 1][1] + allw[j + 1][2]) / 2, grp[-1][2]); b1 = min(v, u + .07)
        segs.append((at + (b0 - s0) / V, POOL.submit(up, fade(x[int(b0 * SR):int(b1 * SR)], .008, .03), P, V))); EDGE.append((n, grp[0][0], grp[-1][0], rec, s0, s0 + len(s) / SR, b0, b1))
        times += [[w[0], at + max(0, w[1] - s0) / V, at + (w[2] - s0) / V] for w in grp]
        at += len(s) / SR / V
        if g < len(gaps): at += gaps[g]
    ln = int(at * SR); y = np.zeros(ln + int(2 * PAD * SR)); name = f"line_{n:02d}_{who}"
    for t0, q in [(a, b.result()) for a, b in segs]: i = int((t0 + PAD) * SR); assert i >= 0 and i + len(q) <= len(y) + int(.1 * SR), (n, t0); q = q[:len(y) - i]; y[i:i + len(q)] += q
    sw = glob.glob(f"swap/line_{n:02d}[._]*")
    if sw: z = ld(sw[0]); times = [[a, b * len(z) / ln, c * len(z) / ln] for a, b, c in times]; ln = len(z); y = np.r_[np.zeros(int(PAD * SR)), z, np.zeros(int(PAD * SR))]
    y = soften(y * db(-20 - level(y))); y = y * db(-20 - level(y)); y = np.tanh(y / .6) * .6
    if n in (22, 23, 24, 28, 29, 30, 34, 35, 37): y *= db(-1)                      # the quiet part is a touch softer
    sf.write(f"lines/{name}.wav", y, SR); t += wait
    lines.append(dict(n=n, who=who, name=name, rec=rec, start=t, end=t + ln / SR, text=text, words=[[w, round(t + a, 3), round(t + b, 3)] for w, a, b in times], x=y)); t += ln / SR
S = {l["n"]: l["start"] for l in lines}; E = {l["n"]: l["end"] for l in lines}; WD = {l["n"]: l["words"] for l in lines}
NOTE = E[7] + .45; BOW1 = NOTE + 1.35; HONK = E[8] + .35; BOW2 = HONK + .35; SOUP = HONK + 1.55; TRUMPET = E[46] + .45
HONK2 = WD[51][1][2] + .12; BOW3 = HONK2 + .3; SOUP2 = E[51] + .35; CARD = SOUP2 + 1.1; TOTAL = CARD + 10.4; N = int(TOTAL * SR)
vo = np.zeros(N)
for l in lines: i = int((l["start"] - PAD) * SR); vo[i:i + len(l["x"])] += l["x"]
# ---- sounds. peak level in dB against full scale (voices peak around -8)
fx = np.zeros(N)
def put(x, at, peak, r=1., dur=None, skip=0.):
    x = x[int(skip * SR):]; x = speed(x, r) if r != 1 else x
    if dur: x = fade(x[:int(dur * SR)], .002, min(.15, dur / 2))
    x = x / np.abs(x).max() * db(peak); i = int(at * SR); m = min(len(x), N - i); fx[i:i + m] += x[:m]
body = [lib(f"bodyfall_{i}") for i in range(5)]; cloth = [lib(f"cloth_{i}") for i in range(6)]; whoosh = [lib(f"whoosh_{i}") for i in range(3)]; bird = [lib(f"bird_{i}") for i in range(4)]
def whump(at, take, peak):                      # `at` = when the wave starts; the big thump lands about 1.3 s later
    put(raw(f"fx_bow_{take}"), at, peak)
    for i in range(5): put(body[i], at + .35 + i * .19, peak - 9 + i * 1.2, .8 - .04 * i)
for i, b in enumerate((.3, 1.3, S[2] - .5, S[3] - .7)): put(bird[i], b, -26)
for i in range(3): put(cloth[i], S[3] + 1.2 + i * .34, -27, 1.3)                           # polishing the toe
put(raw("fx_scroll"), S[4] - .9, -20); put(raw("fx_scroll"), S[4] + 2.0, -25, .9)
put(whoosh[0], E[5] + .1, -22, .7)                                                          # every head turns
put(raw("fx_note_b"), NOTE, -9); whump(BOW1, "a", -7)
put(raw("fx_honk_a"), HONK, -8); whump(BOW2, "b", -7); put(raw("fx_soup_a"), SOUP, -10)
put(lib("plate_1"), SOUP + .55, -20)
for i in range(3): put(whoosh[2], WD[11][i if i < 2 else 2][1] - .22, -25, 1.3)             # three quick close-ups
for i in range(9): put(lib(f"step_tile_{i % 6}"), S[17] - 2.0 + i * .17, -19 + i * .4, 1.1)  # the Official runs up the steps
put(cloth[3], S[19] - .5, -26, .8); put(raw("fx_snore"), E[20] + .3, -17)
put(cloth[4], S[21] + .3, -22, .8); put(whoosh[0], S[21] + .5, -25, .7)                     # he stands, the shawl settles
put(whoosh[1], E[25] + .15, -14, .6); put(whoosh[0], E[25] + .45, -17, .5)                  # the furnace roars up
put(lib("ui_drop_1"), E[27] + .3, -22)                                                     # plink, a raisin
put(cloth[1], S[28] - .7, -22, .7); put(cloth[2], WD[28][3][2] + .1, -22, .7)               # ropes
put(whoosh[0], E[29] + .1, -21, .5)
put(lib("metal_2"), E[30] + .2, -19, .8)                                                   # the trumpet touches the ground
put(cloth[5], S[31] - .35, -20); put(whoosh[1], S[31] - .3, -25, .9)
for i in range(7): put(lib(f"step_concrete_{i % 5}"), E[38] + .7 + i * .33, -23, .85)        # three friends step out
put(raw("fx_gasp_a"), E[38] + 2.5, -11)
for d in (1.35, .75): put(raw("fx_sniff"), S[40] - d, -15, 1.05, .45, 1.1)                   # sniff ... sniff
put(cloth[0], S[45] - 1.0, -19, .8); put(cloth[4], S[45] - .7, -18, .7)                     # half a bow, then stop
put(raw("fx_honk_b"), HONK2, -8); whump(BOW3, "a", -8); put(raw("fx_soup_b"), SOUP2, -10, .95); put(lib("plate_3"), SOUP2 + .5, -20)
# ---- music
bed = np.zeros((N, 2)); M = {k: ld(f"raw/music_{k}.mp3", 2) for k in ("fun", "soft", "warm", "joy")}
def lay(x, t0, t1, target, fi, fo, off=0.):
    g = db(target - 20 * np.log10(np.sqrt((x ** 2).mean()))); n = int((t1 - t0) * SR); s = x[int(off * SR):int(off * SR) + n].copy(); assert len(s) >= n - 2, (t0, t1, len(s) / SR); n = len(s)
    e = np.ones(n); a, b = int(fi * SR), int(fo * SR); e[:a] = np.linspace(0, 1, a) ** 1.5; e[n - b:] *= np.linspace(1, 0, b) ** 1.5; i = int(t0 * SR); m = min(n, N - i); bed[i:i + m] += (s * e[:, None] * g)[:m]
fun = M["fun"]; b1 = E[7] + .25
lay(fun, 0, b1, -33.5, .05, .12)                                                            # stops so the trumpet note is alone
r2 = BOW1 + 2.0; lay(fun, r2, HONK - .02, -33.5, .3, .04, 40)                                # stops dead for the honk
r3 = S[9] - .1; q0 = S[23] - .1; mid = q0 - r3; print("music stretch", round(mid, 1)); lay(fun, r3, q0, -34, .3, 1.2, 46)   # out at 23
lay(fun, S[25] - .2, E[27] + .55, -34.5, .15, .5, 4)                                         # funny for two more lines
lay(M["soft"], S[28] - 1.0, S[30] + .4, -34.5, 1.0, 1.6, 2)                                  # then soft, and out: two seconds of silence after 30
g0 = E[33] + .5; lay(M["warm"], g0, S[42] - .3, -33.5, 1.2, 3.0)                              # golden light
lay(fun, S[43] - .6, E[44] + .15, -36, .8, .1, 20)
lay(M["joy"], TRUMPET, S[49] + .2, -31.5, .02, 1.8)                                          # his song for God; out before "So what do you do"
lay(M["joy"], CARD - .2, TOTAL, -29.5, .3, .6, 60 - 1.2 - (TOTAL - CARD + .2))               # the ending card gets the end of the song
def ramp(t0, t1, g, r=1.):                                                                  # change the music level for a stretch
    q = np.interp(np.arange(N) / SR, [t0 - r, t0, t1, t1 + r], [0, g, g, 0]); bed[:] *= (10 ** (q / 20))[:, None]
ramp(E[35] + .6, S[37] - .7, 8, .7); ramp(TRUMPET, S[47] - .6, 7, .4)                        # four seconds of just music, and his song
k = int(.18 * SR); e = np.convolve(np.abs(vo), np.ones(k) / k, "same"); bed *= (1 - .42 * np.clip(e / .035, 0, 1))[:, None]
amb = np.zeros(N)
def air(x, t0, t1, lev):
    n = int((t1 - t0) * SR); s = np.tile(x, 1 + n // len(x))[:n]; s = fade(s / np.sqrt((s ** 2).mean()) * db(lev), .4, .4); i = int(t0 * SR); amb[i:i + n] += s[:N - i]
crowd, fire = raw("fx_crowd"), raw("fx_fire")
air(crowd, 0, BOW1 + .6, -43); air(crowd, BOW1 + 3.0, BOW2 + .6, -45); air(fire, S[25] - 1, E[29] + .3, -42); air(fire, E[25], S[28] - .5, -40)
air(fire, S[31] - .5, E[38] + 1, -42); air(crowd, E[38] + 1.2, S[46], -44); air(crowd, S[48], S[49], -48)
mix = (vo + fx + amb)[:, None] + bed; q = int(.4 * SR); mix[-q:] *= np.linspace(1, 0, q)[:, None]
for nm, x in (("vo", vo), ("bed", bed), ("fx", fx), ("amb", amb)): sf.write(f"audio/{nm}.wav", x, SR)
sf.write("audio/mix_raw.wav", mix, SR, subtype="FLOAT")
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
g = -12.7 - lufs("audio/mix_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/mix_raw.wav", "-af", f"acompressor=threshold=-20dB:ratio=2:attack=8:release=150,volume={g + 1.5:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60", "-ar", "48000", "audio/final_audio.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/final_audio.wav", "-b:a", "256k", "out/even-if-audio.mp3"], check=True)
cues = dict(note=NOTE, bow1=BOW1, honk=HONK, bow2=BOW2, soup=SOUP, trumpet=TRUMPET, honk2=HONK2, bow3=BOW3, soup2=SOUP2, card=CARD, total=TOTAL)
json.dump(dict(cues, lines=[{k: v for k, v in l.items() if k != "x"} for l in lines]), open("audio/timings.json", "w"), indent=0); json.dump(EDGE, open("audio/edges.json", "w"))
print(f"total {TOTAL:.1f}s = {int(TOTAL // 60)}:{TOTAL % 60:04.1f}  card at {CARD:.1f}  loudness {lufs('audio/final_audio.wav')}")
sc = {1: 1, 2: 10, 3: 17, 4: 25, 5: 31, 6: 38, 7: 44}
for a in sc: print(f"scene {a}: starts {S[sc[a]]:.1f}  length {(S[sc[a + 1]] if a < 7 else TOTAL) - S[sc[a]]:.1f}")
