"""The end card (navy and warm gold, 1080x1920).  frame(t, W, H): t = seconds since the card began. Still for the whole hold."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
FONTS = os.path.join(REPO, "town-story-engine", "assets", "fonts")
NAVY, NAVY2, GOLD, CREAM = (10, 20, 48), (26, 46, 96), (246, 190, 74), (255, 226, 170)
# text, weight, size, y (of 1920 high), color, appears at
LINES = [("EVEN IF.", 900, 208, 650, GOLD, .0), ("“But even if", 800, 88, 900, CREAM, .7), ("he doesn’t...", 800, 88, 1012, CREAM, .7), ("we will not worship", 800, 88, 1124, CREAM, .7), ("your god.”", 800, 88, 1236, CREAM, .7),
         ("Daniel 3:18 (GNT)", 800, 60, 1392, GOLD, 1.3)]
_c = {}


def _back(W, H):
    if "bg" not in _c:
        s = Image.new("L", (90, 160), 0)
        ImageDraw.Draw(s).ellipse((2, 18, 88, 128), fill=255)
        s = s.filter(ImageFilter.GaussianBlur(24)).resize((W, H), Image.BICUBIC)
        _c["bg"] = Image.composite(Image.new("RGB", (W, H), NAVY2), Image.new("RGB", (W, H), NAVY), s)
        logo = Image.open(os.path.join(REPO, "logo.png")).convert("RGBA")
        _c["logo"] = logo.resize((int(H * .15), int(H * .15 * logo.height / logo.width)), Image.LANCZOS)
    return _c["bg"].copy()


def frame(t, W=1080, H=1920):
    k, im = H / 1920, _back(W, H).convert("RGBA")
    L = _c["logo"]
    im.alpha_composite(L, (int(W - L.width - 48 * k), int(H - L.height - 56 * k)))
    for text, wt, size, y, col, t0 in LINES:
        u = min(1.0, max(0.0, (t - t0) / .35))
        if u <= 0:
            continue
        f = ImageFont.truetype(os.path.join(FONTS, "Montserrat-%d.ttf" % wt), int(size * k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2, (y + 26 * (1 - u) ** 2) * k), text, font=f, fill=col + (int(255 * u),), anchor="mm")
        im.alpha_composite(lay)
    return im.convert("RGB")


if __name__ == "__main__":
    frame(4.0).save(os.path.join(HERE, "out", "end_card.png"))
