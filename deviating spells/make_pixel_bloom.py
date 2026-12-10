"""Pixel-art + bloom version of the cybersigilism-with-eyes artwork.

Takes cybersigilism_eyes.png (run `python make_cybersigilism.py --eyes` first), snaps it onto a
coarse pixel grid with hard edges, then adds a stepped glow that is also pixelated.

Outputs:
  cybersigilism_pixel_bloom.png        upscaled for viewing (each art pixel = SCALE x SCALE)
  cybersigilism_pixel_bloom_native.png the true-size pixel art
"""
from PIL import Image, ImageFilter, ImageChops

SCALE = 5                    # 1000x1400 art -> 200x280 pixel grid
THRESHOLD = 60               # how much ink a cell needs to become a pixel (keeps thin lines)

BG = (8, 5, 14)
GLOW = [                     # glow bands, outermost to innermost
    (30, 12, 58),
    (62, 20, 120),
    (118, 40, 210),
    (182, 110, 255),
]
CORE = (248, 240, 255)

src = Image.open("cybersigilism_eyes.png").getchannel("A")
w, h = src.size[0] // SCALE, src.size[1] // SCALE

core = src.resize((w, h), Image.BOX).point(lambda v: 255 if v > THRESHOLD else 0)

# Bloom: a tight glow plus a wide soft one, computed on the pixel grid so it stays blocky.
tight = core.filter(ImageFilter.GaussianBlur(1.0))
wide = core.filter(ImageFilter.GaussianBlur(3.0)).point(lambda v: min(255, int(v * 1.3)))
glow = ImageChops.lighter(tight, wide)

# Posterize the glow into hard bands, like hand-placed pixel shading.
cuts = [22, 60, 120, 190]
out = Image.new("RGB", (w, h), BG)
px, g, c = out.load(), glow.load(), core.load()
for y in range(h):
    for x in range(w):
        if c[x, y]:
            px[x, y] = CORE
            continue
        band = sum(g[x, y] >= cut for cut in cuts)
        if band:
            px[x, y] = GLOW[band - 1]

out.save("cybersigilism_pixel_bloom_native.png")
out.resize((w * SCALE, h * SCALE), Image.NEAREST).save("cybersigilism_pixel_bloom.png")
print(f"done: {w}x{h} pixel grid")
