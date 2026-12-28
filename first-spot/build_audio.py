"""The First Spot: builds the whole soundtrack.   python build_audio.py
raw/*.mp3 + raw/words.json -> lines/line_NN_<who>.wav (one file per line), audio/vo.wav, audio/timings.json, out/first-spot-audio.*
To use a real person's voice for a line, put their recording in swap/ named line_NN (example: swap/line_34.wav) and run this again."""
import json, glob, os, re, subprocess
import numpy as np, soundfile as sf
SR = 48000; LIB = "../town-story-engine/assets/sfx/"
os.makedirs("lines", exist_ok=True); os.makedirs("audio", exist_ok=True); os.makedirs("out", exist_ok=True)
db = lambda g: 10 ** (g / 20)
def ld(p, ch=1, af="anull"):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", af, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(float); return x.reshape(-1, 2) if ch == 2 else x
_c = {}
def raw(k):
    if k not in _c: _c[k] = ld(f"raw/{k}.mp3")
    return _c[k]
def lib(n): return ld(LIB + n + ".wav")
def level(x):                                   # loudness of the talking parts only
    e = np.array([np.sqrt((x[i:i + 960] ** 2).mean()) for i in range(0, max(1, len(x) - 959), 960)]); return 20 * np.log10(np.sqrt((e[e > e.max() * .12] ** 2).mean()) + 1e-9)
def speed(x, r): return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)     # r > 1 = faster and higher
def fade(x, a=.004, b=.012):
    x = x.copy(); a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
WORDS = {k: [w for w in v if not re.search(r"[\[\]]", w[0]) and w[0] not in ("hard", "while", "of")or (w[0] == "of" and k[0] != "r")] for k, v in json.load(open("raw/words.json")).items()}
RATE = dict(milo=1.17, giant=.74, ruby=1.0, trophy=.9, controller=1.0, sandwich=.84)
TRIM = dict(milo=0, giant=0, ruby=0, trophy=.5, controller=-.5, sandwich=.5)    # dB against the narrator
# line, who, recording, wait before it (s), waits between its sentences, words (must match the script)
L = [
 (1,"milo","m1",2.4,[],"In this town, whatever you put first becomes the boss of you."),
 (2,"milo","m1",.7,[.35],"Every porch has a little stand. It's called the First Spot."),
 (3,"milo","m1",.7,[.45,.45],"You put one thing on it. The sun comes up. And it grows."),
 (4,"milo","m1",1.9,[.3],"Then you have to do what it says. All day."),
 (5,"sandwich","s_a",.7,[],"Eat lunch."),
 (6,"milo","m1",.8,[],"It was seven in the morning."),
 (7,"sandwich","s_a",.45,[],"LUNCH."),
 (8,"milo","m1",1.5,[.35],"My dog put a squirrel first. We haven't seen him since Tuesday."),
 (9,"milo","m2",2.0,[.4,1.7],"I'm Milo. On Monday, I put my video game first. Best idea of my life."),
 (10,"controller","c_a",1.2,[],"One more level."),
 (11,"milo","m5b",.4,[],"Yes, boss!"),
 (12,"milo","m2",1.0,[.5,.5],"I played through breakfast. I played through dinner. I played through my own birthday party."),
 (13,"milo","m5a",1.7,[],"Can I go to bed now?"),
 (14,"controller","c_b",.6,[.35,.35],"One. More. Level."),
 (15,"milo","m2",1.5,[.35],"I like video games. But that was a terrible boss."),
 (16,"milo","m2",1.6,[],"So Tuesday, I put my soccer trophy first."),
 (17,"trophy","t_a",2.9,[.2,.2],"WIN! Win at soccer! Win at BRUSHING YOUR TEETH!"),
 (17.5,"milo","h_c",.35,[.05,.05],"HUSS! HUSS! HUSS!"),
 (18,"milo","m2",.9,[],"I raced my grandma to the mailbox."),
 (18.5,"milo","h_c",.35,[.04,.04,.04],"HUSS! HUSS! HUSS! HUSS!"),
 (19,"milo","m2",.8,[.6],"I lost. She's been training."),
 (20,"trophy","t_a",.6,[],"Disappointing."),
 (21,"milo","m2",1.1,[],"Pretty soon, nobody wanted to play with me."),
 (22,"milo","m2",.9,[.35],"Winning is fun. But it was a terrible boss."),
 (23,"milo","m3",2.6,[.4],"So Wednesday, I figured it out. I'd be my own boss."),
 (24,"giant","m5a",1.8,[],"Me first."),
 (25,"milo","m5a",.6,[.2],"Finally. Somebody smart."),
 (26,"milo","m3",1.7,[.45,.65],"He cut the lunch line. He took the best seat. Then he took my little sister's last cookie."),
 (27,"milo","m5a",.8,[],"I said, \"GIVE IT BACK!\""),
 (28,"giant","m5a",.5,[],"Make me."),
 (29,"milo","m5b",.4,[],"I AM YOU!"),
 (30,"giant","m5b",.5,[],"Exactly."),
 (31,"milo","m3",2.6,[],"And I was the worst boss of all."),
 (32,"milo","m3",2.4,[.4,.4,.45],"Then I saw Ruby, next door. She had a soccer ball. She had a video game. And they were all normal size."),
 (33,"milo","m6b",.9,[.35],"Where's your boss? Your First Spot is empty."),
 (34,"ruby","r_a",.5,[.35],"It's not empty. I put God first."),
 (35,"milo","m6b",.7,[],"I don't see him."),
 (36,"ruby","r_b",.6,[.45],"You can't fit God on a stand. He made the sun."),
 (37,"ruby","r_a",2.4,[.5,.6],"I talk to him. I listen to what he says in the Bible. And when I have to choose, I ask, \"God, what do you want?\""),
 (38,"milo","m6b",1.2,[],"So nothing bad ever happens to you?"),
 (39,"ruby","r_a",.6,[],"I got a forty-two on my spelling test."),
 (40,"milo","m6b",.5,[],"Ouch."),
 (41,"ruby","r_a",.8,[.45,.9],"But God was with me. And he loved me first, before I ever put him first. Did your trophy ever love you?"),
 (42,"trophy","t_a",1.0,[],"No."),
 (43,"milo","m6b",2.8,[],"Do I have to wait till tomorrow to start over?"),
 (44,"ruby","r_a",.8,[.4],"Nope. You can start right now."),
 (45,"milo","m7b",2.0,[.45,1.4,1.4,1.4],"God... I put everything else first. I'm sorry. I want you to be first. Help me follow you."),
 (46,"milo","m3",2.8,[],"And one by one, the bosses got small."),
 (47,"giant","m5a",2.2,[],"Me first?"),
 (48,"milo","m6b",.5,[],"Not today, little buddy."),
 (49,"milo","m3",2.0,[.45,.7],"I still had my game. I still had my trophy. They finally fit."),
 (50,"milo","m1",2.6,[],"In this town, whatever you put first becomes the boss of you."),
 (51,"milo","m4",.8,[],"And I think it works like that in your town too."),
 (52,"milo","m4",.9,[],"So what's on YOUR First Spot?"),
 (53,"milo","m4",2.3,[.35,.4],"Don't ask me. Ask Pastor Mark. He's standing right there."),
]

clean = lambda s: re.sub(r"[^a-z' -]", "", s.lower())
def find(rec, text, nth=0):
    t = [clean(w) for w in text.split()]; ws = [clean(w[0]) for w in WORDS[rec]]
    hits = [i for i in range(len(ws) - len(t) + 1) if ws[i:i + len(t)] == t]
    if not hits: raise SystemExit(f"words not found in {rec}: {text} / {ws}")
    return hits[min(nth, len(hits) - 1)], len(t)
def cut(x, a, b, lo, hi):                       # trim to the actual sound, never into the neighbour
    a, b = max(lo, a - .10), min(hi, b + .14); s = x[int(a * SR):int(b * SR)]; e = np.abs(s) > np.abs(s).max() * .012
    i, j = np.argmax(e), len(s) - np.argmax(e[::-1]); i = max(0, i - int(.012 * SR)); j = min(len(s), j + int(.03 * SR)); return s[i:j], a + i / SR
def pause(x, a, b, near):                        # the real silence between two sentences: raw seconds (from, to)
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
PAD = .3                                        # room for the ends of words that used to be cut off
def shrink(x):                                  # line 47: the voice gets smaller as he does
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "rubberband=tempo=.48", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
    p, pos = 0., []
    while p < len(y) - 1: pos.append(p); p += .72 * (2.3 / .72) ** ((p / len(y)) ** 1.25)
    out = np.interp(pos, np.arange(len(y)), y); return out * np.linspace(1, .6, len(out))
lines, t, EDGE = [], 0., []
for n, who, rec, wait, gaps, text in L:
    i0, k = find(rec, text, 1 if n in (7, 14, 18.5, 47) else 0); ws = WORDS[rec][i0:i0 + k]; allw = WORDS[rec]; x = raw(rec); r = RATE[who]
    groups = [[]]
    for w in ws:
        groups[-1].append(w)
        if re.search(r"[.!?][\"']?$", w[0]) and w is not ws[-1]: groups.append([])
    assert len(gaps) == len(groups) - 1, (n, len(groups))
    segs, times, at = [], [], 0.
    for g, grp in enumerate(groups):
        i = allw.index(grp[0]); j = i + len(grp) - 1
        s, s0 = cut(x, grp[0][1], grp[-1][2], allw[i - 1][2] - .01 if i else 0, allw[j + 1][1] + .01 if j + 1 < len(allw) else len(x) / SR)
        if n == 47: y = shrink(fade(s)); f = len(y) / len(s); segs.append((at, y))
        else:                                   # `cut` sets the timing; the sound itself runs from silence to silence, so no word is clipped or repeated
            f = len(speed(s, r)) / len(s) if r != 1 else 1.; b0, b1 = max(0, s0 - .15), min(len(x) / SR, s0 + len(s) / SR + .15)
            if i: u, v = pause(x, (allw[i - 1][1] + allw[i - 1][2]) / 2, (grp[0][1] + grp[0][2]) / 2, grp[0][1]); b0 = max(u, v - .02, s0 - PAD * r + .01)
            if j + 1 < len(allw): u, v = pause(x, (grp[-1][1] + grp[-1][2]) / 2, (allw[j + 1][1] + allw[j + 1][2]) / 2, grp[-1][2]); b1 = min(v, u + .07)
            if n % 1:                           # the HUSS chant keeps its breathing: cut in the dip just before each new HUSS
                dip = lambda w: min(np.arange(w[1] - .15, w[1] + .03, .005), key=lambda c: (x[int((c - .015) * SR):int((c + .015) * SR)] ** 2).mean())
                b0 = dip(grp[0]) if i else b0; b1 = min(dip(allw[j + 1]) if j + 1 < len(allw) else 99, s0 + len(s) / SR + .03)
            q = fade(x[int(b0 * SR):int(b1 * SR)], .008, .03); segs.append((at + (b0 - s0) * f, speed(q, r) if r != 1 else q)); EDGE.append((n, grp[0][0], grp[-1][0], rec, s0, s0 + len(s) / SR, b0, b1))
        times += [[w[0], at + max(0, w[1] - s0) * f, at + (w[2] - s0) * f] for w in grp]
        at += int(len(s) * f) / SR
        if g < len(gaps): at += gaps[g]
    ln = int(at * SR); y = np.zeros(ln + int(2 * PAD * SR))
    for t0, q in segs: i = int((t0 + PAD) * SR); assert i >= 0 and i + len(q) <= len(y) + int(.1 * SR), (n, t0); q = q[:len(y) - i]; y[i:i + len(q)] += q; name = f"line_{int(n):02d}{'b' if n % 1 else ''}_{who}{'_huss' if n % 1 else ''}"
    sw = glob.glob(f"swap/line_{int(n):02d}{'b' if n % 1 else ''}[._]*")
    if sw: z = ld(sw[0]); times = [[a, b * len(z) / ln, c * len(z) / ln] for a, b, c in times]; ln = len(z); y = np.r_[np.zeros(int(PAD * SR)), z, np.zeros(int(PAD * SR))]
    y = y * db(-20 + TRIM[who] - level(y)); y = np.tanh(y / .6) * .6
    if n == 45: y *= db(-1.5)
    if n in (17.5, 18.5): y *= db(-1)
    if who in ("giant", "sandwich") and n != 47:             # big bodies get a little chest and room
        lo = np.convolve(y, np.hanning(300) / np.hanning(300).sum(), "same"); y = y + .5 * lo
        for d, g in ((.031, .22), (.057, .14)): y[int(d * SR):] += g * y[:-int(d * SR)]
        y *= db(-19.5 - level(y))
    sf.write(f"lines/{name}.wav", y, SR); t += wait
    lines.append(dict(n=n, who=who, name=name, start=t, end=t + ln / SR, text=text, words=[[w, round(t + a, 3), round(t + b, 3)] for w, a, b in times], x=y)); t += ln / SR
S = {l["n"]: l["start"] for l in lines}; E = {l["n"]: l["end"] for l in lines}
def after(n, k): return [w for w in next(l for l in lines if l["n"] == n)["words"] if re.search(r"[.!?][\"']?$", w[0])][k][2]
BARK = E[53] + 1.0; CARD = BARK + 1.3; TOTAL = CARD + 11.5
# NOCARD=1: no ending screen. The video stops on the celebration and the song's last note lands just before the end (files in audio/nocard/)
NOCARD = bool(os.environ.get("NOCARD")); OUTD = "audio/nocard/" if NOCARD else "audio/"; os.makedirs(OUTD, exist_ok=True)
if NOCARD: TOTAL = int(round(CARD * 24)) / 24
N = int(TOTAL * SR)
vo = np.zeros(N)
for l in lines: i = int((l["start"] - PAD) * SR); vo[i:i + len(l["x"])] += l["x"]
# ---- sounds. peak level in dB against full scale (voices peak around -8)
fx = np.zeros(N)
def put(x, at, peak, r=1., dur=None):
    x = speed(x, r) if r != 1 else x
    if dur: x = fade(x[:int(dur * SR)], .002, min(.15, dur / 2))
    x = x / np.abs(x).max() * db(peak); i = int(at * SR); m = min(len(x), N - i); fx[i:i + m] += x[:m]
rs = np.random.RandomState(4); T = lambda d: np.arange(int(d * SR)) / SR
BOING, POP, WH, BR, BRUSH = raw("boing_a"), raw("pop_b"), raw("whistle"), raw("bark_b"), raw("brush")
whoosh = [lib(f"whoosh_{i}") for i in range(3)]; bird = [lib(f"bird_{i}") for i in range(4)]; body = [lib(f"bodyfall_{i}") for i in range(5)]
boing = lambda t: (put(BOING, t, -9), put(body[1], t + .05, -15, .7))
def bell(f, d=1.6): return sum(h * np.sin(2 * np.pi * f * m * T(d)) * np.exp(-T(d) * (2.5 + 2 * k)) for k, (m, h) in enumerate(((1, 1), (2.0, .35), (3.01, .15))))
def shimmer(at, peak):
    for i, f in enumerate((523, 659, 784, 1047, 1319, 1568)): put(bell(f), at + .11 * i, peak + .5 * i)
def crunch(at):
    for i in range(5):
        d = .11; x = rs.randn(int(d * SR)); x = np.diff(x, prepend=0) * .4 + x * .6; x *= (rs.rand(len(x)) > .86) * np.exp(-T(d) * 26); put(x, at + i * .2 + rs.rand() * .02, -10 - (i > 2) * 3)
for i, b in enumerate((.2, 1.1, 3.6)): put(bird[i], b, -23)
for i in range(4): put(body[i], .5 + i * .52, -14, .55)                                     # giant things marching by
put(whoosh[0], S[3] - .1, -22, .8)
for i in range(4): put(lib(f"wood_knock_{i}"), E[3] + .15 + i * .09, -22 + i)                # it shakes...
boing(E[3] + .6); put(lib("hit_soft_2"), E[7] + .25, -14); put(lib("metal_1"), E[7] + .3, -24)
put(whoosh[1], E[8] - 2.4, -19, 1.3); put(BR, E[8] - 2.0, -24, 1.05); put(whoosh[2], E[8] - 1.9, -19, 1.1)   # squirrel, then Biscuit
boing(after(9, 1) + .3); put(body[2], E[9] + .55, -13, .8)
put(lib("ui_confirm_1"), E[11] + .25, -21); put(lib("ui_confirm_2"), after(12, 0) + .12, -21); put(lib("ui_confirm_3"), after(12, 1) + .12, -21)
put(lib("ui_error_1"), E[14] + .2, -21); put(lib("hit_soft_3"), E[15] + .35, -15)          # face in the cake
boing(E[16] + .35); put(WH, E[16] + 1.35, -13, 1., 1.3)
put(BRUSH, E[17] + .05, -17, 1.25, S[18] - E[17] - .25)
put(WH, E[18] - .02, -20, 1.15, .35)
for i in range(13): put(lib(f"step_concrete_{i % 5}"), E[18] + .2 + i * .155, -19, 1.1)
put(whoosh[1], E[18.5] - .55, -12, 1.25); put(lib("ui_confirm_0"), after(19, 0) + .12, -20)
put(WH, E[22] + .45, -10, 1.08, 1.0)
boing(S[24] - 1.25); put(lib("hit_soft_0"), E[25] + .3, -12); put(body[3], E[25] + .75, -12)
for k in (0, 1): put(whoosh[k], after(26, k) + .02, -21)
put(lib("step_wood_2"), S[29] - .12, -13, .8); crunch(E[30] + .45)
for i in range(3): put(lib("hit_soft_light_1"), E[31] + .9 + i * .55, -19, 1.25)            # ball on her knee
shimmer(E[36] + .25, -20)
put(lib("ui_question_0"), S[42] - .3, -21); put(lib("ui_drop_1"), E[42] + .25, -21)
put(POP, E[46] + .35, -9); put(POP, E[46] + 1.05, -9, 1.12); put(POP, E[48] + .55, -11, 1.5)
put(lib("ui_drop_0"), after(49, 0) + .1, -23); put(lib("ui_drop_0"), after(49, 1) + .1, -23)
for i in range(2): put(lib("wood_knock_2"), E[52] + .45 + i * .2, -18)                       # taps the empty stand
put(BR, BARK, -8)
if not NOCARD: shimmer(CARD, -17)
# ---- music
fun, warm = ld("raw/music_fun.mp3", 2), ld("raw/music_warm.mp3", 2); bed = np.zeros((N, 2))
def lay(x, t0, t1, g, fi, fo, off=0.):
    n = int((t1 - t0) * SR); s = x[int(off * SR):int(off * SR) + n].copy(); assert len(s) >= n - 2, (t0, t1, len(s) / SR); n = len(s)
    e = np.ones(n); a, b = int(fi * SR), int(fo * SR); e[:a] = np.linspace(0, 1, a) ** 1.5; e[n - b:] *= np.linspace(1, 0, b) ** 1.5; i = int(t0 * SR); m = min(n, N - i); bed[i:i + m] += (s * e[:, None] * g)[:m]
mu = lambda x, target: db(target - 20 * np.log10(np.sqrt((x ** 2).mean())))
lay(fun, 0, E[30] + .06, mu(fun, -34.5), .05, .08)                                          # stops dead on "Exactly."
lay(warm, S[31] - .7, S[50] - .4, mu(warm, -35), 1.5, 2.5)
endlen = TOTAL - (S[50] - 1.6); lay(fun, S[50] - 1.6, TOTAL, mu(fun, -35), 1.6, .05 if NOCARD else .3, len(fun) / SR - endlen - (3.4 if NOCARD else 0))
def ramp(t0, t1, g, r=1.2):                                                                   # change the music level for a stretch
    q = np.interp(np.arange(N) / SR, [t0 - r, t0, t1, t1 + r], [0, g, g, 0]); bed[:] *= (10 ** (q / 20))[:, None]
ramp(S[45] - .6, E[45] + .8, -4); ramp(E[45] + 2.5, S[50] - 1, 2.5); ramp(E[52], S[53], -5, .4); ramp(CARD, TOTAL + 9, 7, 1.5)
k = int(.18 * SR); e = np.convolve(np.abs(vo), np.ones(k) / k, "same"); bed *= (1 - .42 * np.clip(e / .035, 0, 1))[:, None]
amb = np.zeros(N)
def air(name, t0, t1, lev):
    x = lib(name); n = int((t1 - t0) * SR); s = np.tile(x, 1 + n // len(x))[:n]; s = fade(s / np.sqrt((s ** 2).mean()) * db(lev), .3, .3); i = int(t0 * SR); amb[i:i + n] += s[:N - i]
air("amb_suburb", 0, E[8] + 1, -47); air("amb_night", E[12] + .6, S[15] - .5, -42); air("amb_suburb", S[16], S[24] - .2, -47); air("amb_school_hall", S[26] - .2, after(26, 1), -43); air("amb_suburb", S[31], CARD, -48)
mix = (vo + fx + amb)[:, None] + bed; q = int((.12 if NOCARD else .4) * SR); mix[-q:] *= np.linspace(1, 0, q)[:, None]
sf.write(OUTD + "vo.wav", vo, SR); sf.write(OUTD + "bed.wav", bed, SR); sf.write(OUTD + "fx.wav", fx, SR); sf.write(OUTD + "mix_raw.wav", mix, SR, subtype="FLOAT")
sf.write(OUTD + "voices_only.wav" if NOCARD else "out/voices_only.wav", vo * db(4), SR)
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
g = -13.6 - lufs(OUTD + "mix_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUTD + "mix_raw.wav", "-af", f"acompressor=threshold=-20dB:ratio=2:attack=8:release=150,volume={g + 1.5:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60", "-ar", "48000", OUTD + "final_audio.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUTD + "final_audio.wav", "-b:a", "256k", "out/first-spot-audio%s.mp3" % ("-nocard" * NOCARD)], check=True)
json.dump(dict(total=TOTAL, card=CARD, bark=BARK, lines=[{k: v for k, v in l.items() if k != "x"} for l in lines]), open(OUTD + "timings.json", "w"), indent=0)
print(f"total {TOTAL:.1f}s = {int(TOTAL // 60)}:{TOTAL % 60:04.1f}  card at {CARD:.1f}  loudness {lufs(OUTD + 'final_audio.wav')}")
sc = {1: 1, 2: 9, 3: 16, 4: 23, 5: 32, 6: 43, 7: 50}
for a in sc: print(f"scene {a}: starts {S[sc[a]]:.1f}  length {(S[sc[a + 1]] if a < 7 else TOTAL) - S[sc[a]]:.1f}")
json.dump(EDGE, open(OUTD + "edges.json", "w"))
