"""Nope: builds the whole soundtrack.   python build_audio.py
raw/*.mp3 + raw/words.json -> lines/line_NN_<who>.wav, audio/vo_raw.mp3, audio/final_audio.wav, audio/timings.json
Only the Worm is sped up (1.3x, pitch rises too). A real person's recording can go in swap/ named line_NN.wav."""
import glob, json, os, re, subprocess
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(4); SR = 48000; LIB = "../town-story-engine/assets/sfx/"; WORM = 1.30
for d in ("lines", "audio", "out"): os.makedirs(d, exist_ok=True)
db = lambda g: 10 ** (g / 20)
# line, who, recording, which time it is said in that recording, wait before it (s), waits between its sentences, words (exactly the script)
L = [
 (1,"worm","wA_a",0,.05,[],"In this world, when God says go, everything says \"On it!\""),
 (2,"storm","st_a",0,.20,[],"On it!"),
 (3,"fish","fi_b",0,.62,[],"On it!"),
 (4,"plant","pl_a",0,.95,[],"On it!"),
 (5,"worm","wA_a",0,.38,[.22],"Everything obeys God. Except one guy."),
 (6,"jonah","jA_a",0,.42,[],"Nope."),
 (7,"worm","wA_a",0,0.6,[.12],"That's Jonah. His whole job is telling people what God says."),
 (8,"worm","wA_a",0,.40,[],"He had one job."),
 (9,"worm","wA_a",0,0.95,[.25,.25,.15],"I'm the worm. I'm in this story too. My part's at the end. It's a really big part."),
 (10,"worm","wA_a",0,0.8,[.15],"God said, \"Jonah, go to Nineveh. Tell them to stop being so mean.\""),
 (11,"worm","wA_a",0,.40,[.12],"And Nineveh was mean. Even the babies were mean."),
 (12,"jonah","jA_a",1,2.75,[],"Nope."),
 (13,"worm","wA_a",0,.60,[.15],"Nineveh was that way. So Jonah went that way."),
 (14,"jonah","jA_a",0,1.0,[],"One ticket to the farthest place you've got!"),
 (15,"captain","ca_a",0,.45,[],"That's Spain."),
 (16,"jonah","jA_a",0,.45,[],"Is that close to Nineveh?"),
 (17,"captain","ca_a",0,.35,[],"Not even a little."),
 (18,"jonah","jA_a",0,.45,[],"Perfect."),
 (19,"worm","wA_a",0,0.8,[],"So God talked to the wind."),
 (20,"storm","st_a",1,0.45,[],"On it!"),
 (21,"worm","wA_a",0,1.75,[],"The sailors threw everything off the boat."),
 (22,"sailor","sa_a",0,1.2,[],"Not my lunch!"),
 (23,"worm","wA_a",0,0.85,[],"And where was Jonah?"),
 (24,"captain","ca_a",0,1.65,[],"How are you SLEEPING?"),
 (25,"jonah","jA_a",0,0.45,[.25,.15],"Okay. This one's my fault. I'm running from God."),
 (26,"captain","ca_a",0,.40,[],"The God who made the ocean?"),
 (27,"jonah","jA_a",0,.30,[],"Yes."),
 (28,"captain","ca_a",0,.35,[.45],"You ran away from him... on the OCEAN?"),
 (29,"jonah","jA_a",0,1.0,[],"I didn't think it through."),
 (30,"jonah","jA_a",0,1.6,[.2],"Just throw me in. The storm will stop."),
 (31,"captain","ca_a",0,.40,[],"That seems rude."),
 (32,"worm","wA_a",0,2.25,[],"They felt really bad about it."),
 (33,"storm","st_a",0,1.75,[],"All done!"),
 (34,"worm","wB_a",0,0.85,[.35,.30,.15],"Is it my part yet? Oh. No. It's the fish."),
 (35,"fish","fi_b",1,0.5,[],"On it!"),
 (36,"worm","wB_a",0,1.2,[.15],"Everybody says it was a whale. The Bible says a big fish."),
 (37,"fish","fi_b",0,.45,[],"Thank you."),
 (71,"worm","xW_b",0,.95,[.18],"And down they went. Way, way down."),
 (72,"jonah","xJ_a",0,1.15,[],"It smells like fish in here!"),
 (73,"fish","xF_a",0,.55,[.15],"Well... that's rude."),
 (38,"worm","wB_a",0,1.0,[.12,.15],"Three days. Three nights. No snacks."),
 (39,"fish","fi_b",0,1.05,[],"Are you okay in there?"),
 (40,"jonah","jA_a",2,.40,[],"NOPE."),
 (41,"worm","wC_a",0,1.3,[],"And that's where Jonah finally stopped running."),
 (42,"jonah","jB_a",0,1.5,[.75,1.0],"God, I ran away from you. And you saved me anyway. I'll go."),
 (43,"worm","wC_a",0,1.4,[],"So God told the fish to let him out."),
 (44,"fish","fi_b",0,.35,[.25],"Oh, thank goodness. On it."),
 (45,"worm","wB_a",0,2.45,[.2],"God said it again. \"Go to Nineveh.\""),
 (46,"jonah","jA_a",0,.80,[],"On it."),
 (74,"worm","xW_b",0,.95,[],"Nineveh was a long, long walk away."),
 (75,"worm","xW_b",0,.45,[],"And the city was so big, it took three days just to walk through it."),
 (76,"worm","xW_b",0,.45,[.70,.70],"So Jonah walked. And walked. And walked."),
 (77,"jonah","xJ_a",0,1.0,[.15],"Is this... still Nineveh?"),
 (78,"worm","xW_b",0,.35,[],"Yep."),
 (47,"jonah","jB_a",0,0.95,[],"In forty days, Nineveh will be destroyed!"),
 (48,"worm","wB_a",0,0.65,[.3,.35],"Seven words. That was the whole sermon. Your pastor could learn a thing or two."),
 (49,"worm","wB_a",0,1.15,[],"And it worked!"),
 (50,"king","ki_a",0,2.35,[],"God, we're so sorry."),
 (51,"worm","wB_a",0,1.0,[.2],"They were so sorry, they even dressed up the cows in sorry clothes. That's really in the Bible."),
 (52,"cow","fx_moo_a",0,.45,[],"Moo."),
 (53,"worm","wC_a",0,.55,[.3],"And God forgave them. All of them."),
 (54,"worm","wB_a",0,1.05,[.35],"Everybody was happy! Except one guy."),
 (55,"jonah","jB_a",0,.45,[.2,.25],"Nope. I knew it! I KNEW you'd be nice to them!"),
 (56,"worm","wB_a",0,1.05,[.2],"It was hot. So God grew him a plant."),
 (57,"plant","pl_a",1,.30,[],"On it!"),
 (58,"jonah","jB_a",0,0.85,[.25],"Finally. I love you, plant."),
 (59,"worm","wB_a",0,0.95,[.15,.15,.15,.25],"Wait. Plant. Hill. Pouting. IT'S MY PART!"),
 (60,"worm","wB_a",0,.40,[],"ON IT!"),
 (62,"worm","wB_a",0,5.3,[],"I've been training my whole life."),
 (63,"jonah","jB_a",0,1.0,[],"MY PLANT!"),
 (64,"worm","wC_a",0,1.5,[],"Then God asked him something."),
 (65,"worm","wC_a",0,1.0,[.4,.45],"\"Jonah... you're this sad about a plant. Shouldn't I care about all those people?\""),
 (66,"worm","wC_a",0,1.0,[.35],"God gave Jonah a second chance. He wanted to give them one too."),
 (67,"worm","wC_a",0,2.7,[.2,.15],"So what did Jonah say? The Bible doesn't tell us. The story just stops."),
 (68,"worm","wC_a",0,.65,[.3],"So... I guess it's your turn."),
 (69,"cow","fx_moo_b",0,0.9,[],"Moo."),
 (70,"worm","xW_b",0,.45,[.30],"So when God says go... what are you gonna say?"),
 (79,"storm","st_a",0,.55,[],"On it!"),
 (80,"fish","xF_a",0,0,[],"On it!"),
 (81,"plant","pl_a",0,0,[],"On it!"),
 (82,"worm","wB_a",0,0,[],"ON IT!"),
 (83,"jonah","xJ_a",0,1.15,[.24],"Okay. On it."),
]
# what the captions show where the script has other punctuation than the recording needed
SHOW = {46: "...On it.", 65: "\"Jonah, you're this sad about a plant. Shouldn't I care about all those people?\"", 68: "So I guess it's your turn."}
def ld(p, ch=1):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(float); return x.reshape(-1, 2) if ch == 2 else x
_c = {}
def raw(k):
    if k not in _c:
        p = [q for q in (f"raw/{k}.mp3", f"../even-if/raw/{k}.mp3", f"../first-spot/raw/{k}.mp3") if os.path.exists(q)]; _c[k] = ld(p[0])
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
def up(x, r):                                   # asetrate then aresample: faster and higher together
    if r == 1: return x
    pre = np.r_[np.zeros(SR // 4), x, np.zeros(SR // 4)]
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"asetrate={round(SR * r)},aresample={SR}:filter_size=64", "-f", "f32le", "-"], input=pre.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(b, np.float32).astype(float); k = int(SR // 4 / r); n = int(round(len(x) / r)); y = y[k:k + n]; return np.r_[y, np.zeros(n - len(y))]
def fade(x, a=.004, b=.012):
    x = x.copy(); a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def spoken(ws):                                 # drop the [directions]; the word after one starts where its sound really starts
    out, inside = [], False
    for w in ws:
        inside |= "[" in w[0]
        if not inside: out.append([w[0], w[1], w[2]])
        if "]" in w[0]: inside = False
    return out
WORDS = {k: spoken(v) for k, v in json.load(open("raw/words.json")).items()}
clean = lambda s: re.sub(r"[^a-z' -]", "", s.lower())
for w in WORDS["xJ_a"]:                         # the word times that came with this recording are wrong at the end: these were measured
    if w[1] > 10: w[1:] = {"okay": (9.02, 9.44), "on": (11.20, 11.34), "it": (11.36, 11.55)}[clean(w[0])] if w[1] < 13 else (12.95 + w[1] - 13, 13.4)
def find(rec, text, nth):
    t = [clean(w) for w in text.split()]; ws = [clean(w[0]) for w in WORDS[rec]]
    hits = [i for i in range(len(ws) - len(t) + 1) if ws[i:i + len(t)] == t]
    if len(hits) <= nth: raise SystemExit(f"words not found in {rec}: {text} / {ws}")
    return hits[nth], len(t)
def cut(x, a, b, lo, hi):                       # trim to the actual sound, never into the neighbour
    a, b = max(lo, a - .10), min(hi, b + .20); s = x[int(a * SR):int(b * SR)]; k = 240; e = np.sqrt(np.convolve(s ** 2, np.ones(k) / k, "same")); e = e > e.max() * .025
    i, j = np.argmax(e), len(s) - np.argmax(e[::-1]); i = max(0, i - int(.02 * SR)); j = min(len(s), j + int(.04 * SR)); return i / SR + a, j / SR + a
PAD = .3; lines, t = [], 0.
TOGETHER = {80: .05, 81: .02, 82: .0}                                                      # these start with line 79
ADDED = {71: 38, 74: 47}; t0_ = {}                                                         # parts added later: each takes a whole number of pictures, so the pictures after it can stay
for n, who, rec, nth, wait, gaps, text in L:
    if n in ADDED: t0_[ADDED[n]] = t
    if n in t0_: t = t0_[n] + int(np.ceil((t - t0_[n]) * 24 - 1e-6)) / 24
    if n in TOGETHER: t = next(l for l in lines if l["n"] == 79)["start"] + TOGETHER[n]
    if n == 83: t = max(l["end"] for l in lines)
    r = WORM if who == "worm" else 1.0; x = raw(rec); t += wait; show = SHOW.get(n, text)
    if who == "cow":
        a, b = cut(x, 0, len(x) / SR, 0, len(x) / SR); y = fade(x[int(a * SR):int(b * SR)], .01, .08)[:int(1.5 * SR)]; y = fade(y, .01, .25); y = np.r_[np.zeros(int(PAD * SR)), y, np.zeros(int(PAD * SR))]; ln = len(y) - int(2 * PAD * SR); words = [["Moo.", t, t + ln / SR]]
    else:
        i0, k = find(rec, text, nth); allw = WORDS[rec]; ws = [[tok, w[1], w[2], w] for tok, w in zip(text.split(), allw[i0:i0 + k])]; groups = [[]]
        for w in ws:
            groups[-1].append(w)
            if re.search(r"[.!?][\"]?$", w[0]) and w is not ws[-1]: groups.append([])
        assert len(gaps) == len(groups) - 1, (n, len(groups))
        segs, times, at = [], [], 0.
        for g, grp in enumerate(groups):
            i = next(q for q, w in enumerate(allw) if w is grp[0][3]); j = i + len(grp) - 1
            a, b = cut(x, grp[0][1], grp[-1][2], allw[i - 1][2] - .01 if i else 0, allw[j + 1][1] - .01 if j + 1 < len(allw) else len(x) / SR)
            segs.append((at, up(fade(x[int(a * SR):int(b * SR)], .006, .02), r))) if n != 83 or g else segs.append((at, fade(np.tanh(x[int(a * SR):int(b * SR)] * db(level(x[int(11.18 * SR):int(11.57 * SR)]) - level(x[int(a * SR):int(b * SR)])) / .5) * .5, .006, .02))); times += [[w[0], at + max(0, w[1] - a) / r, at + max(.05, min(b, w[2]) - a) / r] for w in grp]; at += (b - a) / r
            if g < len(gaps): at += gaps[g]
        ln = int(at * SR); y = np.zeros(ln + int(2 * PAD * SR))
        for t0, q in segs: i = int((t0 + PAD) * SR); q = q[:len(y) - i]; y[i:i + len(q)] += q
        sw = glob.glob(f"swap/line_{n:02d}[._]*")
        if sw: z = ld(sw[0]); times = [[a, b * len(z) / ln, c * len(z) / ln] for a, b, c in times]; ln = len(z); y = np.r_[np.zeros(int(PAD * SR)), z, np.zeros(int(PAD * SR))]
        words = [[s, t + a, t + b] for s, (_, a, b) in zip(show.split(), times)]
    y = soften(y * db(-20 - level(y))); y = y * db(-20 - level(y)); y = np.tanh(y / .6) * .6
    if n in (41, 42, 64, 65, 66): y *= db(-1)
    if who == "cow": y *= db(-1.5)
    if n in (39, 40):                           # an echo inside the fish
        d = int(.21 * SR); z = np.r_[y, np.zeros(5 * d)]
        for q in range(1, 5): lp = np.convolve(y, np.ones(9 + 10 * q) / (9 + 10 * q), "same"); z[q * d:q * d + len(y)] += lp * .42 ** q
        y = z
    if n == 72:                                 # through the side of a fish
        F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(F / (1 + (f / 900) ** 4), len(y)); y *= db(-19 - level(y))
    if n in (79, 80, 81): y *= db(-3)
    name = f"line_{n:02d}_{who}"; sf.write(f"lines/{name}.wav", y, SR)
    lines.append(dict(n=n, who=who, name=name, start=t, end=t + ln / SR, text=show, words=[[w, round(a, 3), round(b, 3)] for w, a, b in words], x=y)); t += ln / SR
S = {l["n"]: l["start"] for l in lines}; E = {l["n"]: l["end"] for l in lines}; WD = {l["n"]: l["words"] for l in lines}
TOTAL = round((E[83] + 1.45) * 24) / 24; N = int(round(TOTAL * SR))
vo = np.zeros(N + SR)
for l in lines: i = int((l["start"] - PAD) * SR); a = max(0, -i); q = l["x"][a:]; i = max(0, i); q = q[:len(vo) - i]; vo[i:i + len(q)] += q
vo = vo[:N]
# ---- the two sounds of the video, always the same
def ding(big=False, soggy=False):
    d = 1.6 if big else 1.0; t_ = np.arange(int(d * SR)) / SR; y = np.zeros(len(t_)); base = (1046.5, 1318.5, 1568.0, 2093.0) if big else (1568.0,)
    for q, f in enumerate(base):
        w = f * (1 + (.045 * np.sin(2 * np.pi * 7 * t_) - .10 * t_ if soggy else 0)); ph = 2 * np.pi * np.cumsum(w * np.ones(len(t_))) / SR; g = np.where(t_ >= .045 * q, 1, 0)
        for h, a, dk in ((1, 1, 3.6), (2.0, .45, 5.5), (2.76, .28, 8), (5.4, .12, 14)): y += g * a * np.sin(h * ph) * np.exp(-dk * np.maximum(0, t_ - .045 * q) * (2.2 if soggy else 1))
    if soggy:
        k = 60; y = np.convolve(y, np.ones(k) / k, "same")
        for q in range(7): u = np.maximum(0, t_ - .16 - .085 * q); y += .10 * np.abs(y).max() * 6 * np.sin(2 * np.pi * (330 + 90 * (q % 3) + 1500 * u) * u) * np.exp(-45 * u) * (u > 0)
    return fade(y, .001, .1)
def bonk():
    t_ = np.arange(int(.45 * SR)) / SR; f = 150 + 130 * np.exp(-t_ * 26); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-9 * t_) + .5 * np.sin(2 * ph) * np.exp(-16 * t_) + .3 * np.sin(5.1 * ph) * np.exp(-45 * t_); return fade(np.tanh(1.8 * y), .001, .1)
DING, BIG, SOGGY, BONK = ding(), ding(True), ding(soggy=True), bonk()
fx = np.zeros(N)
def put(x, at, peak, r=1., dur=None, skip=0.):
    x = x[int(skip * SR):]; x = speed(x, r) if r != 1 else x
    if dur: x = fade(x[:int(dur * SR)], .002, min(.15, dur / 2))
    x = x / np.abs(x).max() * db(peak); i = int(at * SR)
    if i < 0: x, i = x[-i:], 0
    m = min(len(x), N - i); fx[i:i + max(0, m)] += x[:max(0, m)]
onset = lambda k, th=.12: float(np.argmax(np.abs(raw(k)) > np.abs(raw(k)).max() * th)) / SR
def at_hit(k, at, peak, **kw): o = onset(k); put(raw(k), at, peak, skip=max(0, o - .02), **kw)        # its loud part lands exactly at `at`
C = {}                                                                                    # moments the pictures need
LEAD = .10
for n in (2, 3, 4, 20, 35, 57): put(DING, S[n] - LEAD, -12)
put(DING, WD[44][3][1] - LEAD, -13); put(SOGGY, S[46] - LEAD, -13); put(BIG, S[60] - LEAD, -8)
for n in (6, 12, 40, 55): put(BONK, S[n] - LEAD, -9)
y = np.zeros(int(1.2 * SR)); y[:len(BONK)] = BONK
for q in range(1, 4): i = int(.21 * q * SR); y[i:i + len(BONK)] += BONK * .4 ** q
put(y, S[40] - LEAD, -9)
wh = [f"whoosh_{i}" for i in range(3)]
C["hat"] = E[2] + .08; put(lib(wh[1]), C["hat"] - .05, -13, .8)
C["leap"] = S[3] - .35; at_hit("fx_splash_b", C["leap"], -17, r=1.2); C["flop"] = E[3] + .50; at_hit("fx_splash_a", C["flop"], -9)
C["pop"] = S[4] - .22; at_hit("pop_a", C["pop"], -13)
C["stop1"] = WD[5][3][1] - .05; put(lib("ui_scratch_1"), C["stop1"] - .03, -20)
z = [WD[9][3][1], WD[9][8][1], WD[9][13][1]]; C["zoom"] = z
for q, a in enumerate(z): put(lib(wh[q]), a - .12, -20, 1.2)
C["flex"] = E[9] + .15; at_hit("boing_a", C["flex"], -17)
C["sandal"] = E[11] + .35; put(lib(wh[2]), C["sandal"], -20, 1.4); C["drop"] = C["sandal"] + 1.0; at_hit("fx_splash_b", C["drop"] + .32, -20, r=1.5); C["giggle"] = C["drop"] + .38; at_hit("fx_baby_a", C["giggle"], -11, dur=1.15)
C["sprint"] = WD[13][7][1] - .02; put(lib(wh[1]), C["sprint"], -13, 1.1)
for q in range(8): put(lib(f"step_grass_{q % 5}"), C["sprint"] + .08 + q * .075, -20 - q, 1.4)
put(lib("hit_soft_0"), C["sprint"] + .62, -19); put(lib("hit_soft_light_1"), C["sprint"] + .74, -20)
C["bag"] = S[14] - .28; put(lib("metal_3"), C["bag"], -16, 1.2); put(lib("hit_soft_2"), C["bag"], -14)
C["crack"] = E[19] + .12
for q in range(3): put(lib(f"wood_knock_{q}"), C["crack"] + q * .07, -17, 1.6)
C["boom"] = E[20] + .10; at_hit("fx_thunder_a", C["boom"], -6); C["wave"] = C["boom"] + .15; put(lib(wh[0]), C["wave"] + .1, -14, .5)
C["toss"] = [E[21] - .30, E[21] + .28, E[21] + .82]
for q, a in enumerate(C["toss"]): at_hit("fx_splash_a" if q % 2 == 0 else "fx_splash_b", a + .22, -11 - q, r=(.9, 1., 1.35)[q])
C["lunch"] = E[22]; at_hit("fx_splash_b", E[22] + .62, -14, r=1.4)
C["slide"] = E[23] + .1; put(raw("fx_snore"), E[23] + .15, -13)
for q in range(3): put(lib(f"hit_soft_{q}"), C["slide"] + .55 + q * .62, -18)
C["look"] = E[28] + .05; put(lib(wh[0]), C["look"], -22, .7)
C["thunder"] = E[29] + .85; at_hit("fx_thunder_b", C["thunder"], -10)
C["row"] = E[31] + .2
for q in range(4): put(lib(f"step_wood_{q}"), C["row"] + q * .52, -18, .8); at_hit("fx_splash_b", C["row"] + .2 + q * .52, -24, r=1.3)
C["overboard"] = E[32] + .25; put(lib(wh[1]), C["overboard"], -18, .8); C["splash"] = C["overboard"] + .55; at_hit("fx_splash_a", C["splash"], -8)
C["sun"] = C["splash"] + .35
for q in range(3): put(lib(f"bird_{q}"), C["sun"] + .1 + q * .35, -17)
C["scroll"] = S[34] - .45; at_hit("fx_scroll", C["scroll"], -21)
C["gulp"] = E[35] + .35; at_hit("fx_gulp_a", C["gulp"], -7)
C["slap"] = E[38] + .45; at_hit("fx_slap_a", C["slap"], -11)
C["spit"] = E[44] + .22; at_hit("fx_spit_a", C["spit"], -6); C["land"] = C["spit"] + 1.55; put(lib("bodyfall_1"), C["land"], -9)
C["baby2"] = E[49] + .25; C["king"] = S[50] - 1.9
for q in range(3): put(lib(f"step_tile_{q}"), C["king"] + q * .28, -20, .8)
C["robe"] = S[50] - .95; put(lib("cloth_1"), C["robe"], -17, .8); C["kneel"] = S[50] - .35; put(lib("cloth_4"), C["kneel"], -19, .8)
C["stop2"] = WD[54][3][1] - .05; put(lib("ui_scratch_1"), C["stop2"] - .03, -20)
C["stomp"] = E[55] + .1
for q in range(5): put(lib(f"step_grass_{q}"), WD[55][1][1] + q * .42, -17, .75)
C["sit"] = E[55] + .35; put(lib("hit_soft_3"), C["sit"], -17)
C["fwoop"] = S[57] - .06; at_hit("fx_fwoop_a", C["fwoop"], -11)
C["hat2"] = E[58] + .30; at_hit("pop_b", C["hat2"], -19)
C["drop2"] = WD[59][3][2]; at_hit("fx_scroll", C["drop2"], -20, r=1.2)
C["train"] = E[60] + .25
for q in range(4): put(lib(f"ui_pop_{q}"), C["train"] + .1 + q * .09, -21)
put(lib("ui_toggle_2"), C["train"] + .95, -14)
a = np.abs(raw("fx_chomp_a")); C["chomp"] = [C["train"] + 1.25 + .5 * q for q in range(3)]
o = onset("fx_chomp_a")
for q, a in enumerate(C["chomp"]): put(raw("fx_chomp_a"), a, -7, skip=max(0, o - .01), dur=.42, r=1 + .04 * q)
C["tip"] = C["chomp"][2] + .55; put(lib(wh[0]), C["tip"] + .5, -20, .45); C["down"] = C["tip"] + 1.75; put(lib("bodyfall_3"), C["down"], -15, .9); put(lib("step_grass_2"), C["down"], -15, .7)
def burp(): t_ = np.arange(int(.2 * SR)) / SR; f = 210 + 60 * np.sin(2 * np.pi * 27 * t_) + 160 * t_; return fade(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t_ / .2) ** .6, .01, .04)
C["burp"] = E[62] + .22; put(burp(), C["burp"], -20, 1.5)
C["kneel2"] = S[63] - .1; put(lib("hit_soft_1"), S[63] + .02, -16)
C["eyebrow"] = WD[70][5][1]
# ---- under the sea
def bub(f0, d=.09): t_ = np.arange(int(d * SR)) / SR; return fade(np.sin(2 * np.pi * (f0 * t_ + f0 * 4 * t_ ** 2)) * np.exp(-22 * t_), .003, .02)
C["dive"] = S[71] - .30; at_hit("fx_splash_a", C["dive"] + .05, -12, r=.8); rb = np.random.default_rng(3)
for q in np.arange(C["dive"] + .3, S[38] - .5, .17): put(bub(rb.uniform(260, 780), rb.uniform(.06, .13)), q + rb.uniform(-.06, .06), rb.uniform(-33, -25))
for q in range(9): put(bub(300 + 60 * q), C["dive"] + .15 + .05 * q, -21)
C["knock"] = S[72] - .55
for q in range(3): put(lib("hit_soft_0"), C["knock"] + .15 * q, -18, .6)
# ---- the long walk
C["walk0"] = S[74] - .35; C["gate"] = S[75] - .16; C["days"] = [WD[76][0][1] - .14, WD[76][3][1] - .14, WD[76][5][1] - .14]; C["stopwalk"] = S[77] - .62
for q in range(int((C["gate"] - C["walk0"]) / .34)): put(lib(f"step_grass_{q % 5}"), C["walk0"] + .34 * q + .1, -25, 1.1)
for d_, (a, b, k, v) in enumerate(((C["days"][0], C["days"][1], .26, -21), (C["days"][1], C["days"][2], .36, -20), (C["days"][2], C["stopwalk"], .52, -18))):
    for q in np.arange(a + .06, b - .05, k): put(lib(f"step_tile_{int(q * 7) % 3}"), q, v, 1. - .12 * d_)
    put(lib(wh[d_]), a - .08, -23, 1.3)
C["giggle2"] = C["days"][1] + .35; at_hit("fx_baby_a", C["giggle2"], -20, dur=.8)
# ---- everybody
for n in (79,): put(BIG, S[n] - LEAD, -8)
put(DING, WD[83][1][1] - LEAD, -11); C["turn"] = E[79] + .45
# ---- music
bed = np.zeros((N, 2)); M = {k: ld(f"raw/music_{k}.mp3", 2) for k in ("fun", "storm", "soft") if os.path.exists(f"raw/music_{k}.mp3")}
if "fun" not in M: print("NOTE: main song not here yet, using the old one"); M["fun"] = ld("../even-if/raw/music_fun.mp3", 2)
def lay(k, t0, t1, target, fi, fo, off=0.):
    x = M[k]; g = db(target - 20 * np.log10(np.sqrt((x ** 2).mean()))); n = int((t1 - t0) * SR); s = x[int(off * SR):int(off * SR) + n].copy(); assert len(s) >= n - 2, (k, t0, t1, len(s) / SR); n = len(s)
    e = np.ones(n); a, b = max(1, int(fi * SR)), max(1, int(fo * SR)); e[:a] = np.linspace(0, 1, a) ** 1.5; e[n - b:] *= np.linspace(1, 0, b) ** 1.5; i = int(t0 * SR); m = min(n, N - i); bed[i:i + m] += (s * e[:, None] * g)[:m]
F0 = 24.0; lead = TOTAL - (E[68] + .3); FUN = -31                                                  # the song at the end runs straight into the song at the start
lay("fun", 0, C["stop1"], FUN, .001, .03, F0)
a = S[7] - .15; b = E[18] + .35; o = F0 + a; lay("fun", a, b, FUN - 1, .06, .35, o); print("fun runs to", round(o + b - a, 1), "of", round(len(M["fun"]) / SR, 1))
lay("storm", C["boom"] - .02, C["look"] + .02, FUN - 1, .02, .05, .15)
lay("storm", S[30] - .2, C["splash"], FUN - 5, .4, .04, 30 - 12)
lay("fun", C["sun"], S[40] - LEAD, FUN - 1, .05, .03, 4)
lay("soft", S[41] - .6, S[43] - .1, FUN + .5, 1.0, 1.6, .5)
lay("fun", S[45] - .4, S[50] - 2.3, FUN - 2, .3, .5, 60)
lay("soft", S[50] - .4, E[50] + .7, FUN - 1, .4, .6, 30)
lay("fun", S[51] - .1, C["stop2"], FUN - 1, .1, .03, 40)
lay("fun", S[56] - .1, S[60] + .3, FUN - 1, .1, .08, 78)
lay("storm", C["train"] - .1, C["chomp"][0] - .05, FUN, .02, .05, 6)
lay("soft", S[64] - .5, S[67] - .15, FUN + .5, 1.0, 1.4, 12)
lay("fun", TOTAL - lead, TOTAL, FUN, .3, 1.3, F0 - lead)
a, b = int((S[71] - .2) * SR), int((S[38] - .16) * SR); p_ = SR // 2; q = bed[a - p_:b + p_]; F = np.fft.rfft(q, axis=0); f = np.fft.rfftfreq(len(q), 1 / SR)[:, None]; q = np.fft.irfft(F / (1 + (f / 700) ** 2), len(q), axis=0) * 1.25; e = np.clip(np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / (.12 * SR), 0, 1)[:, None]; bed[a:b] = bed[a:b] * (1 - e) + q[p_:p_ + b - a] * e      # the song sounds under water too
k = int(.15 * SR); e = np.convolve(np.abs(vo), np.ones(k) / k, "same"); bed *= (1 - .40 * np.clip(e / .035, 0, 1))[:, None]
amb = np.zeros(N)
def air(x, t0, t1, lev, f=.25):
    n = int((t1 - t0) * SR); s = np.tile(x, 1 + n // len(x))[:n]; s = fade(s / np.sqrt((s ** 2).mean()) * db(lev), f, f); i = int(t0 * SR); amb[i:i + n] += s[:N - i]
air(raw("fx_calm"), S[14] - 1.0, C["boom"], -43); air(raw("fx_storm"), C["boom"], C["splash"] + .15, -37, .06); air(raw("fx_calm"), C["sun"], S[36], -41)
air(raw("fx_belly"), S[71] - .1, S[38] - .2, -38); air(raw("fx_belly"), S[38] - .2, S[43] - .1, -40); air(raw("fx_calm"), C["spit"] + .4, S[75] - .1, -42); air(raw("fx_crowd"), S[75] - .2, S[50] - 1.2, -46); air(raw("fx_crowd"), S[53], S[55] - .3, -45)
mix = (vo + fx + amb)[:, None] + bed
for nm, x in (("vo", vo), ("bed", bed), ("fx", fx), ("amb", amb)): sf.write(f"audio/{nm}.wav", x, SR)
sf.write("audio/mix_raw.wav", mix, SR, subtype="FLOAT")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/vo.wav", "-b:a", "192k", "-map_metadata", "-1", "audio/vo_raw.mp3"], check=True)
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
g = -12.7 - lufs("audio/mix_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/mix_raw.wav", "-af", f"acompressor=threshold=-20dB:ratio=2:attack=8:release=150,volume={g + 1.5:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60", "-ar", "48000", "audio/final_audio.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/final_audio.wav", "-b:a", "256k", "-map_metadata", "-1", "out/nope-audio.mp3"], check=True)
json.dump(dict(cues=C, total=TOTAL, lines=[{k: v for k, v in l.items() if k != "x"} for l in lines]), open("audio/timings.json", "w"), indent=0)
print(f"total {TOTAL:.2f}s = {int(TOTAL // 60)}:{TOTAL % 60:04.1f}  first Nope at {S[6]:.2f}  loudness {lufs('audio/final_audio.wav')}")
print({k: (round(v, 1) if not isinstance(v, list) else [round(q, 1) for q in v]) for k, v in C.items()})
sc = {1: 1, 2: 10, 3: 19, 4: 35, 5: 45, 6: 54, 7: 67}
for a in sc: print(f"scene {a}: starts {S[sc[a]]:.1f}  length {(S[sc[a + 1]] if a < 7 else TOTAL) - S[sc[a]]:.1f}")
