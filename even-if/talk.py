"""Mouth shapes from recorded words."""
SHAPES = {"we": "oe", "only": "oe", "bow": "ao", "to": "o", "god": "a", "my": "ae", "knees": "e", "are": "a", "shaking": "ee", "but": "a", "they're": "e", "not": "a", "bending": "ee"}


def mouth(words, t):
    for w, a, b in words:
        if a - .02 <= t < b:
            k = w.lower().strip(".,!?")
            s = SHAPES.get(k) or "".join("a" if c in "a" else "e" if c in "eiy" else "o" for c in k if c in "aeiouy") or "e"
            u = (t - a) / (b - a)
            if k[0] in "bpm" and u < .14:
                return ""
            if len(s) > 1 and k in ("shaking", "bending") and .46 < u < .58:
                return ""
            if u > .90:
                return ""
            return s[min(len(s) - 1, int(max(0, u) * len(s)))]
    return ""


def beat(words, t, w=.10):
    """0..1 swell on each word, for small head and hand accents."""
    import math
    v = 0.
    for _, a, b in words:
        c = a + .3 * (b - a)
        v = max(v, math.exp(-((t - c) / (w if t < c else 2 * w)) ** 2))
    return v
