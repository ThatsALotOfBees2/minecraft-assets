"""Trace a rifle photo (on a white background) into a Minecraft / Techguns-style pixel item sprite.

Usage: python make_rifle_sprite.py <photo.png>
Outputs: rifle.png (64x64, transparent), rifle_preview.png (8x upscale on a light background)
"""
import sys
from PIL import Image

SIZE = 64
SRC = sys.argv[1]

GREY = [(18, 18, 22), (32, 33, 38), (48, 50, 56), (68, 71, 78), (96, 100, 108), (130, 134, 142)]
TAN = [(78, 62, 42), (110, 90, 62), (146, 121, 86), (178, 152, 112), (204, 180, 138)]
OUTLINE = (10, 10, 13)

img = Image.open(SRC).convert("RGB")
w, h = img.size
px = img.load()


def is_gun(c):
    r, g, b = c
    return min(r, g, b) < 200 or (max(r, g, b) - min(r, g, b) > 30 and max(r, g, b) < 235)


xs, ys = [], []
for y in range(0, h, 2):
    for x in range(0, w, 2):
        if is_gun(px[x, y]):
            xs.append(x); ys.append(y)
box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
img = img.crop(box)
w, h = img.size

mask_full = Image.new("L", img.size)
mp, ip = mask_full.load(), img.load()
for y in range(h):
    for x in range(w):
        mp[x, y] = 255 if is_gun(ip[x, y]) else 0

tw = SIZE - 2
th = max(1, round(h * tw / w))
mask = mask_full.resize((tw, th), Image.BOX).point(lambda v: 255 if v > 105 else 0)
col = img.resize((tw, th), Image.BOX)


def palette(c):
    r, g, b = c
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    if r - b > 14 and lum > 45:                         # flat dark earth parts
        ramp, lo, hi = TAN, 60, 190
    else:
        ramp, lo, hi = GREY, 15, 150
    t = (min(max(lum, lo), hi) - lo) / (hi - lo)
    return ramp[min(len(ramp) - 1, int(t * len(ramp)))], ramp


sprite = Image.new("RGBA", (SIZE, SIZE))
sp = sprite.load()
oy = (SIZE - th) // 2
m, c = mask.load(), col.load()
inside = lambda x, y: 0 <= x < tw and 0 <= y < th and m[x, y]
for y in range(th):
    for x in range(tw):
        if not m[x, y]:
            continue
        color, ramp = palette(c[x, y])
        i = ramp.index(color)
        if not inside(x, y - 1):                        # light catches the top edges
            i = min(len(ramp) - 1, i + 1)
        elif not inside(x, y + 1):                      # bottoms sit in shadow
            i = max(0, i - 1)
        sp[x + 1, y + oy] = ramp[i] + (255,)
for y in range(SIZE):                                   # 1px dark outline, Minecraft item style
    for x in range(SIZE):
        if sp[x, y][3] == 0 and any(0 <= x + dx < SIZE and 0 <= y + dy < SIZE and sp[x + dx, y + dy][3] == 255
                                    and sp[x + dx, y + dy][:3] != OUTLINE
                                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            sp[x, y] = OUTLINE + (254,)
for y in range(SIZE):
    for x in range(SIZE):
        if sp[x, y][3] == 254:
            sp[x, y] = OUTLINE + (255,)

sprite.save("rifle.png")
bg = Image.new("RGBA", (SIZE, SIZE), (198, 198, 198, 255))
Image.alpha_composite(bg, sprite).resize((SIZE * 8, SIZE * 8), Image.NEAREST).save("rifle_preview.png")
print("grid", tw, "x", th)
