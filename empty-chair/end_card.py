"""The end card (navy and gold, logo on top).  frame(t, W, H): t = seconds since the card began."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
FONTS = os.path.join(os.environ.get("TSE", os.path.join(REPO, "town-story-engine")), "assets", "fonts")
NAVY, NAVY2, GOLD, CREAM = (10, 20, 48), (24, 42, 88), (246, 190, 74), (255, 240, 208)
# text, font weight, letter height (of 1080 wide), y (of 1920), colour, appears at
LINES = [("CROSSROADS YOUTH", 900, 80, 905, GOLD, .10), ("There’s a place for you.", 800, 66, 1018, CREAM, 1.10),
         ("Middle school + high school", 800, 50, 1172, CREAM, 1.75), ("Wednesday nights, 7 PM", 900, 68, 1262, GOLD, 1.90),
         ("Laredo Church of the Crossroads", 800, 46, 1372, CREAM, 2.05), ("1301 International Blvd, Laredo, TX", 800, 46, 1436, CREAM, 2.05)]
_c = {}


def _back(W, H):
    if "bg" not in _c:
        s = Image.new("L", (90, 160), 0)
        ImageDraw.Draw(s).ellipse((-10, 20, 100, 120), fill=255)
        s = s.filter(ImageFilter.GaussianBlur(24)).resize((W, H), Image.BICUBIC)
        _c["bg"] = Image.composite(Image.new("RGB", (W, H), NAVY2), Image.new("RGB", (W, H), NAVY), s)
        logo = Image.open(os.path.join(REPO, "logo.png")).convert("RGBA")
        _c["logo"] = logo.resize((int(W * .50),) * 2, Image.LANCZOS)
    return _c["bg"].copy()


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2                      # a small overshoot


def frame(t, W=1080, H=1920):
    k, im = W / 1080, _back(W, H).convert("RGBA")
    s = max(.02, _ease(t / .4 + .15))
    L = _c["logo"].resize((max(2, int(_c["logo"].width * s)),) * 2, Image.LANCZOS)
    im.alpha_composite(L, (int(W / 2 - L.width / 2), int(530 * k - L.height / 2)))
    for text, wt, size, y, col, t0 in LINES:
        u = min(1.0, max(0.0, (t - t0) / .28))
        if u <= 0:
            continue
        f = ImageFont.truetype(os.path.join(FONTS, "Montserrat-%d.ttf" % wt), int(size * k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2, (y + 26 * (1 - u) ** 2) * k), text, font=f, fill=col + (int(255 * u),), anchor="mm")
        im.alpha_composite(lay)
    if u >= 1 or t > .3:
        a = int(255 * min(1, max(0, (t - 1.6) / .3)))
        ImageDraw.Draw(im).line((390 * k, 1098 * k, 690 * k, 1098 * k), fill=GOLD + (a,), width=max(2, int(5 * k))) if a > 250 else None
    return im.convert("RGB")


if __name__ == "__main__":
    frame(4.0).save(os.path.join(HERE, "out", "end_card.png"))
