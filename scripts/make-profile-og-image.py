#!/usr/bin/env python3
"""Generate the personal 1200x630 Open Graph / social preview image.

Writes images/og-profile.png (referenced by `og_image` in _config.yml), using the
profile photo images/profile.jpg and the same palette as scripts/make-og-image.py.

Usage:
    python3 scripts/make-profile-og-image.py

Requires Pillow and a TrueType font (default DejaVu Sans; override with FONT_DIR).
The output is committed, so the site build itself does not need Pillow.
"""
import os
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAME = "Andrea Matteo Giunta"
LINES = ["PhD Student in Economics and Finance", "Università Cattolica del Sacro Cuore"]
DOMAIN = "andreamatteogiunta.github.io"

W, H = 1200, 630
BG = (255, 255, 255)
BLUE = (51, 102, 204)
DARK = (51, 51, 51)
GREY = (110, 110, 110)
RULE = (225, 225, 225)

FONT_DIR = os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/dejavu")


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    p = os.path.join(FONT_DIR, name)
    if not os.path.exists(p):
        p = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")
    return ImageFont.truetype(p, size)


def circular(photo_path, diameter):
    scale = 4  # supersample for a smooth edge
    big = diameter * scale
    img = Image.open(photo_path).convert("RGB")
    side = min(img.size)
    left, top = (img.width - side) // 2, (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((diameter, diameter), Image.LANCZOS)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, big - 1, big - 1), fill=255)
    mask = mask.resize((diameter, diameter), Image.LANCZOS)
    return img, mask


def main():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # Accent bar
    d.rectangle((0, 0, W, 12), fill=BLUE)

    # Photo (right)
    dia = 360
    px, py = W - 70 - dia, (H - dia) // 2 + 6
    d.ellipse((px - 6, py - 6, px + dia + 6, py + dia + 6), fill=RULE)
    photo, mask = circular(os.path.join(REPO_ROOT, "images", "profile.jpg"), dia)
    im.paste(photo, (px, py), mask)

    # Text (left)
    x = 70
    max_w = px - x - 50
    size = 64
    while d.textlength(NAME, font=font(size, True)) > max_w and size > 36:
        size -= 2
    # Name may wrap to two lines if it is long
    words = NAME.split()
    name_lines = [NAME]
    if d.textlength(NAME, font=font(size, True)) > max_w:
        name_lines = [" ".join(words[:-1]), words[-1]]
    y = 150
    for ln in name_lines:
        d.text((x, y), ln, font=font(size, True), fill=DARK)
        y += int(size * 1.18)
    y += 24
    d.line((x, y, x + max_w, y), fill=RULE, width=2)
    y += 34
    for i, ln in enumerate(LINES):
        f = font(27, bold=(i == 0))
        d.text((x, y), ln, font=f, fill=DARK if i == 0 else GREY)
        y += 44

    # Domain
    d.text((x, H - 90), DOMAIN, font=font(26, True), fill=BLUE)

    out = os.path.join(REPO_ROOT, "images", "og-profile.png")
    im.save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
