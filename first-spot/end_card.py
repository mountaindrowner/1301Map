"""The end card (navy and gold, 1920x1080): still for the whole hold.  frame(t, W, H): t = seconds since the card began."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
FONTS = os.path.join(REPO, "town-story-engine", "assets", "fonts")
NAVY, NAVY2, GOLD, CREAM = (10, 20, 48), (26, 46, 96), (246, 190, 74), (255, 240, 208)
# text, weight, size (of 1080 high), y, colour, appears at
LINES = [("PUT GOD FIRST", 900, 208, 250, GOLD, .0), ("“Be concerned above", 800, 82, 492, CREAM, .7), ("everything else with", 800, 82, 596, CREAM, .7),
         ("the Kingdom of God.”", 800, 82, 700, CREAM, .7), ("Matthew 6:33 (GNT)", 800, 54, 836, GOLD, 1.3)]
_c = {}


def _back(W, H):
    if "bg" not in _c:
        s = Image.new("L", (160, 90), 0)
        ImageDraw.Draw(s).ellipse((20, 0, 140, 86), fill=255)
        s = s.filter(ImageFilter.GaussianBlur(24)).resize((W, H), Image.BICUBIC)
        _c["bg"] = Image.composite(Image.new("RGB", (W, H), NAVY2), Image.new("RGB", (W, H), NAVY), s)
        logo = Image.open(os.path.join(REPO, "logo.png")).convert("RGBA")
        _c["logo"] = logo.resize((int(H * .235), int(H * .235 * logo.height / logo.width)), Image.LANCZOS)
    return _c["bg"].copy()


def frame(t, W=1920, H=1080):
    k, im = H / 1080, _back(W, H).convert("RGBA")
    L = _c["logo"]
    im.alpha_composite(L, (int(W - L.width - 44 * k), int(H - L.height - 40 * k)))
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
