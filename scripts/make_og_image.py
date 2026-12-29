"""Regenerate static/img/og-image.png (the LinkedIn / social share preview).

Only needed if your name or title changes:
    pip install pillow
    python scripts/make_og_image.py
"""
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
data = yaml.safe_load((ROOT / "content" / "profile.yaml").read_text())
p = data["person"]

W, H = 1200, 630
BG, ACCENT, BLUE, TEXT, MUTED = (10, 17, 32), (34, 211, 238), (96, 165, 250), (230, 237, 247), (163, 179, 204)


def font(size, bold=False):
    for path in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

for x in range(0, W, 40):
    d.line([(x, 0), (x, H)], fill=(16, 25, 44))
for y in range(0, H, 40):
    d.line([(0, y), (W, y)], fill=(16, 25, 44))

# pipeline graph on the right
nodes = [(960, 190), (960, 330), (960, 470), (1055, 260), (1055, 400), (1140, 330)]
edges = [(0, 3), (1, 3), (1, 4), (2, 4), (3, 5), (4, 5)]
for a, b in edges:
    d.line([nodes[a], nodes[b]], fill=(30, 90, 110), width=3)
for i, (x, y) in enumerate(nodes):
    r = 14 if i == 5 else 10
    d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=ACCENT, width=3)

d.rectangle([80, 120, 86, 160], fill=ACCENT)
d.text((104, 122), f"{p['title'].upper()}  ·  {p['location'].upper()}", font=font(26, True), fill=ACCENT)
d.text((80, 200), p["name"], font=font(64, True), fill=TEXT)
d.text((80, 290), p["tagline"], font=font(28), fill=MUTED)
y = 380
for chip in p["expertise"][:4]:
    d.rectangle([82, y + 12, 92, y + 22], fill=ACCENT)
    d.text((110, y), chip, font=font(28), fill=TEXT)
    y += 46
d.rectangle([0, H - 8, W, H], fill=BLUE)

out = ROOT / "static" / "img" / "og-image.png"
img.save(out, optimize=True)
print("Wrote", out.relative_to(ROOT))
