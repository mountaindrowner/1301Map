"""python tile.py out.jpg cols width files...  -> one labelled contact sheet"""
import sys
from PIL import Image, ImageDraw
o, n, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
h = w * 9 // 16
im = Image.new("RGB", (w * n, h * -(-len(fs) // n)))
for i, f in enumerate(fs):
    im.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (w * (i % n), h * (i // n)))
    ImageDraw.Draw(im).text((w * (i % n) + 6, h * (i // n) + 4), f.rsplit(".", 1)[0][-22:], fill="yellow", stroke_width=2, stroke_fill="black")
im.save(o, quality=90)
