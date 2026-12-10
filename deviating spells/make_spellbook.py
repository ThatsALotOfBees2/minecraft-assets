"""Graphite + neon purple cybersigil spellbook (Minecraft item) and two matching VFX sprite sheets.

Outputs (in ./spellbook_pack/):
  spellbook.png + .mcmeta        32x32 animated item texture (8 frames, glowing sigil pulse)
  spellbook.json                 item model (flat 'generated' item, like vanilla books)
  vfx_sigil_circle.png + .mcmeta 64x64 x 12 frames: thorn ring draws in, eye opens, bursts
  vfx_thorn_burst.png + .mcmeta  32x32 x 8 frames: needle thorns shoot out and fade
  previews/*.gif                 enlarged looping previews on a dark background
"""
import json, math, os
from PIL import Image, ImageFilter, ImageChops

OUT = "spellbook_pack"
os.makedirs(f"{OUT}/previews", exist_ok=True)

NEON = [(130, 40, 230), (176, 77, 255), (214, 150, 255)]   # dim -> bright
WHITE = (250, 240, 255)


def save_anim(frames, name, frametime, preview_scale, bg=(10, 8, 16)):
    w, h = frames[0].size
    strip = Image.new("RGBA", (w, h * len(frames)))
    for i, f in enumerate(frames):
        strip.paste(f, (0, h * i))
    strip.save(f"{OUT}/{name}.png")
    with open(f"{OUT}/{name}.png.mcmeta", "w") as fh:
        json.dump({"animation": {"frametime": frametime}}, fh, indent=2)
    big = [Image.alpha_composite(Image.new("RGBA", (w, h), bg + (255,)), f)
           .resize((w * preview_scale, h * preview_scale), Image.NEAREST).convert("RGB") for f in frames]
    big[0].save(f"{OUT}/previews/{name}.gif", save_all=True, append_images=big[1:],
                duration=frametime * 50, loop=0)
    return big


# ============================== SPELLBOOK (32x32) ==============================
G = {'out': (13, 12, 18), 'spine': (30, 31, 37), 'cov': (52, 54, 62), 'cov_hi': (71, 74, 84),
     'cov_lo': (40, 42, 48), 'page': (207, 200, 220), 'page2': (169, 159, 187), 'back': (36, 37, 44),
     'metal': (122, 60, 196), 'metal_hi': (216, 168, 255), 'glow': (74, 53, 96), 'pupil': (20, 6, 30)}

CX = 16
SIGIL = set()
SIGIL |= {(CX, y) for y in list(range(4, 12)) + list(range(18, 27))}        # spine of the sigil
SIGIL |= {(CX - 1, 5), (CX + 1, 5), (CX - 1, 25), (CX + 1, 25)}             # diamond nodes
for k in range(1, 5):                                                       # thorn branches
    SIGIL |= {(CX + k, 9 - k), (CX - k, 9 - k), (CX + k, 21 + k), (CX - k, 21 + k)}
SIGIL |= {(CX + 3, 8), (CX - 3, 8), (CX + 3, 22), (CX - 3, 22)}             # barbs
SIGIL |= {(x, 13) for x in range(14, 19)} | {(x, 17) for x in range(14, 19)}  # eye lids
SIGIL |= {(13, 14), (19, 14), (13, 16), (19, 16), (12, 15), (20, 15)}
SIGIL |= {(11, 15), (10, 14), (21, 15), (22, 14)}                            # corner tails
SIGIL |= {(14, 12), (CX, 12), (18, 12)}                                      # lashes
IRIS = {(x, y) for x in range(15, 18) for y in range(14, 17)}
PUPIL = {(CX, 14), (CX, 15), (CX, 16)}


def book_frame(f):
    img = Image.new("RGBA", (32, 32))
    p = img.load()
    for y in range(3, 30):
        for x in range(4, 29):
            p[x, y] = G['out'] + (255,)
    for y in range(4, 29):
        for x in range(5, 8):
            p[x, y] = G['spine'] + (255,)
        p[27, y] = G['back'] + (255,)
        for x in (25, 26):
            p[x, y] = (G['page'] if (y + x) % 3 else G['page2']) + (255,)
    for y in range(4, 28):
        for x in range(8, 25):
            c = G['cov']
            if x == 8 or y == 4:
                c = G['cov_hi']
            elif x == 24 or y == 27 or (x * 7 + y * 3) % 11 == 0:
                c = G['cov_lo']                                   # graphite grain
            p[x, y] = c + (255,)
    for x in range(8, 28):
        p[x, 28] = G['back'] + (255,)
    level = [0, 1, 2, 2, 1, 0, 0, 1][f]                           # neon pulse
    for y in (7, 8, 23, 24):                                      # glowing spine bands
        for x in range(5, 8):
            p[x, y] = NEON[level] + (255,)
    for (x, y) in SIGIL:                                          # glow halo on the graphite
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if 9 <= q[0] <= 23 and 5 <= q[1] <= 26 and q not in SIGIL and q not in IRIS:
                    p[q] = (G['glow'] if level else G['cov']) + (255,)
    for q in SIGIL:
        p[q] = NEON[level] + (255,)
    for q in IRIS:
        p[q] = NEON[2] + (255,)
    for q in PUPIL:
        p[q] = G['pupil'] + (255,)
    spark_y = 4 + f * 3                                           # spark running down the sigil
    if (CX, spark_y) in SIGIL:
        p[CX, spark_y] = WHITE + (255,)
    for (cx, cy, sx, sy) in ((8, 4, 1, 1), (24, 4, -1, 1), (8, 27, 1, -1), (24, 27, -1, -1)):
        p[cx, cy] = G['metal_hi'] + (255,)                        # corner guards
        p[cx + sx, cy] = G['metal'] + (255,)
        p[cx, cy + sy] = G['metal'] + (255,)
    return img


book = [book_frame(f) for f in range(8)]
book_big = save_anim(book, "spellbook", 3, 12)
with open(f"{OUT}/spellbook.json", "w") as fh:
    json.dump({"parent": "minecraft:item/generated",
               "textures": {"layer0": "yourmod:item/spellbook"}}, fh, indent=2)


# ============================== VFX helpers ==============================
def bloom(core):
    """Pixel-art bloom: white core, stepped purple glow with alpha bands."""
    glow = ImageChops.lighter(core.filter(ImageFilter.GaussianBlur(0.9)),
                              core.filter(ImageFilter.GaussianBlur(2.2)))
    bands = [(18, (70, 20, 140, 90)), (50, (120, 40, 220, 150)), (110, (180, 100, 255, 210))]
    img = Image.new("RGBA", core.size)
    p, g, c = img.load(), glow.load(), core.load()
    for y in range(core.size[1]):
        for x in range(core.size[0]):
            if c[x, y]:
                p[x, y] = WHITE + (255,) if c[x, y] > 200 else NEON[1] + (255,)
                continue
            for cut, col in bands:
                if g[x, y] >= cut:
                    p[x, y] = col
    return img


def spike(core, x0, y0, ang, length, width, val=255):
    p = core.load()
    n = max(2, int(length * 3))
    for i in range(n + 1):
        t = i / n
        r = width * (1 - t)
        cx, cy = x0 + math.cos(ang) * length * t, y0 + math.sin(ang) * length * t
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                x, y = int(round(cx + dx)), int(round(cy + dy))
                if 0 <= x < core.size[0] and 0 <= y < core.size[1] and math.hypot(dx, dy) <= max(r, 0.5):
                    p[x, y] = max(p[x, y], val)


# ============================== VFX: sigil circle (64x64, 12f) ==============================
def sigil_frame(f, n=12):
    S, c = 64, 31.5
    core = Image.new("L", (S, S), 0)
    p = core.load()
    prog = f / (n - 1)
    fade = 255 if f < n - 3 else 150                     # last frames dim to purple
    sweep = min(1.0, prog * 2.6) * 2 * math.pi
    rot = f * math.radians(12)
    for y in range(S):
        for x in range(S):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) - rot) % (2 * math.pi)
            if abs(d - 21) < 0.75 and a <= sweep:
                p[x, y] = fade                           # outer ring drawing itself
            a2 = (math.atan2(dy, dx) + rot * 1.5) % (2 * math.pi)
            if abs(d - 13) < 0.7 and prog > 0.15 and int(a2 / (math.pi / 8)) % 2 == 0:
                p[x, y] = fade                           # dashed inner ring, counter-rotating
    grow = max(0.0, min(1.0, (prog - 0.25) * 2))
    for k in range(8):                                   # thorns pointing outward
        ang = rot + k * math.pi / 4
        start = 22 + (prog > 0.75) * (f - 8) * 2         # they fly off at the end
        spike(core, c + math.cos(ang) * start, c + math.sin(ang) * start, ang, 3 + 7 * grow, 1.6, fade)
        if k % 2 == 0:                                   # barbs on alternate thorns
            spike(core, c + math.cos(ang) * (start + 3), c + math.sin(ang) * (start + 3),
                  ang + 0.9, 2 + 3 * grow, 1.0, fade)
    open_amt = max(0.0, min(1.0, (prog - 0.35) * 3)) * (1 if f < n - 2 else 0.4)
    if open_amt > 0:                                     # eye opens in the middle
        hw, hh = 8, 4.5 * open_amt
        for x in range(S):
            t = (x - (c - hw)) / (2 * hw)
            if 0 <= t <= 1:
                lid = hh * math.sin(math.pi * t) ** 0.85
                for yy in (c - lid, c + lid):
                    yi = int(round(yy))
                    if 0 <= yi < S:
                        p[x, yi] = fade
                if open_amt > 0.5 and abs(x - c) < 2.6:
                    for yi in range(int(c - lid + 1.5), int(c + lid - 0.5) + 1):
                        p[x, yi] = 120 if abs(x - c) < 0.9 else fade   # iris with dark slit
    return bloom(core)


# ============================== VFX: thorn burst (32x32, 8f) ==============================
def burst_frame(f, n=8):
    S, c = 32, 15.5
    core = Image.new("L", (S, S), 0)
    val = [255, 255, 255, 230, 200, 150, 110, 70][f]
    r0 = 1.5 + f * 1.6
    for k in range(10):
        ang = k * math.pi / 5 + (0.25 if k % 2 else 0)
        length = (7 - f * 0.6) * (1 if k % 2 == 0 else 0.6)
        if length > 0.8:
            spike(core, c + math.cos(ang) * r0, c + math.sin(ang) * r0, ang, length, 1.4, val)
    if f < 2:
        core.putpixel((15, 15), 255); core.putpixel((16, 16), 255)
        core.putpixel((15, 16), 255); core.putpixel((16, 15), 255)
    return bloom(core)


sig = [sigil_frame(f) for f in range(12)]
sig_big = save_anim(sig, "vfx_sigil_circle", 2, 6)
bur = [burst_frame(f) for f in range(8)]
bur_big = save_anim(bur, "vfx_thorn_burst", 2, 12)

# one contact sheet for review
sheet = Image.new("RGB", (8 * 130, 3 * 130), (10, 8, 16))
for i, fr in enumerate(book_big):
    sheet.paste(fr.resize((128, 128), Image.NEAREST), (i * 130, 0))
for i, fr in enumerate(sig[::max(1, 12 // 8)][:8]):
    sheet.paste(Image.alpha_composite(Image.new("RGBA", (64, 64), (10, 8, 16, 255)), fr)
                .resize((128, 128), Image.NEAREST).convert("RGB"), (i * 130, 130))
for i, fr in enumerate(bur_big):
    sheet.paste(fr.resize((128, 128), Image.NEAREST), (i * 130, 260))
sheet.save(f"{OUT}/previews/contact_sheet.png")
print("done")
