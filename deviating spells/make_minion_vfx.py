"""VFX sprite sheets for the Cybersigil Minion's attacks (vertical strips + .mcmeta, pixel-art bloom).

Outputs (in ./minion_pack/vfx/):
  slash_m1.png        64x64 x 6  horizontal claw crescent (M1)
  slash_m2.png        64x64 x 6  rising backhand crescent (M2)
  slash_m3.png        96x96 x 7  huge downward crescent + ground shards (M3 finisher)
  laser_charge.png    32x32 x 8  sparks spiralling into the eye
  laser_impact.png    64x64 x 6  looping burst where the beam hits
  previews/*.gif
"""
import json, math, os, random
from PIL import Image, ImageFilter, ImageChops

OUT = "minion_pack/vfx"
os.makedirs(f"{OUT}/previews", exist_ok=True)
WHITE, PALE, LIGHT, MID = (255, 255, 255), (214, 186, 255), (156, 104, 240), (104, 62, 186)
BANDS = [(16, (60, 24, 120, 80)), (45, (104, 62, 186, 150)), (100, (156, 104, 240, 215))]


def bloom(core):
    glow = ImageChops.lighter(core.filter(ImageFilter.GaussianBlur(1.0)), core.filter(ImageFilter.GaussianBlur(2.6)))
    img = Image.new("RGBA", core.size)
    p, g, c = img.load(), glow.load(), core.load()
    for y in range(core.size[1]):
        for x in range(core.size[0]):
            v = c[x, y]
            if v > 200:
                p[x, y] = WHITE + (255,)
            elif v > 150:
                p[x, y] = PALE + (255,)
            elif v > 90:
                p[x, y] = LIGHT + (255,)
            elif v > 25:
                p[x, y] = MID + (255,)
            else:
                for cut, col in BANDS:
                    if g[x, y] >= cut:
                        p[x, y] = col
    return img


def crescent(S, R, T, rot, span, s0, s1, thick_k, fade=1.0, sparks=0, seed=0, ghost=True):
    """Textured crescent arc: white cutting edge, pale/lavender body with streaks, dithered inner tail,
    thorn barbs on the outer rim, plus a faint afterimage arc lagging behind."""
    core = Image.new("L", (S, S), 0)
    p = core.load()
    c = (S - 1) / 2
    rng = random.Random(seed)
    barbs = [rng.uniform(0.15, 0.9) for _ in range(5)]

    def arc(R_, T_, lag, strength):
        for y in range(S):
            for x in range(S):
                dx, dy = x - c, y - c
                r = math.hypot(dx, dy)
                a = (math.degrees(math.atan2(dy, dx)) - rot + lag) % 360
                sa = a / span
                if not (s0 <= sa <= s1) or sa > 1:
                    continue
                th = T_ * thick_k * math.sin(math.pi * sa) ** 0.7
                if th < 0.6:
                    continue
                q = (R_ - r) / th                               # 0 = outer cutting edge, 1 = inner edge
                if 0 <= q <= 1:
                    if q < 0.16:
                        v = 255                                 # white-hot edge
                    elif q < 0.42:
                        v = 185 if (int(sa * 40) % 5) else 240  # pale body with bright flecks
                    elif q < 0.7:
                        v = 120 if (int(sa * 26 + q * 6) % 3) else 175   # lavender streaks
                    else:
                        v = 60 if (x + y) % 2 == 0 else 0       # dithered, frayed inner tail
                    p[x, y] = max(p[x, y], int(v * fade * strength))
                for b in barbs:                                 # thorn barbs riding the outer rim
                    if abs(sa - b) < 0.035 and R_ < r <= R_ + 2.5 * thick_k * (1 - abs(sa - b) / 0.035):
                        p[x, y] = max(p[x, y], int(220 * fade * strength))

    if ghost and s1 < 1.01:
        arc(R - 3, T * 0.55, 16, 0.45)                          # afterimage lagging behind the swing
    arc(R, T, 0, 1.0)
    for _ in range(sparks):                                     # shards thrown off the arc
        sa = rng.uniform(s0, min(s1, 1))
        a = math.radians(rot + sa * span)
        rr = R + rng.uniform(2, 8)
        x, y = int(c + math.cos(a) * rr), int(c + math.sin(a) * rr)
        if 0 <= x < S and 0 <= y < S:
            p[x, y] = int(235 * fade)
            if x + 1 < S and rng.random() < 0.5:
                p[x + 1, y] = int(160 * fade)
    return bloom(core)


def slash(S, R, T, rot, span, n, seed):
    frames = []
    for f in range(n):
        if f < n // 2:                                        # arc sweeps in
            k = (f + 1) / (n // 2)
            frames.append(crescent(S, R, T, rot, span, 0, k, 0.6 + 0.4 * k, sparks=f * 3, seed=seed + f))
        else:                                                 # tail eats the arc, it thins and fades
            k = (f - n // 2 + 1) / (n - n // 2)
            frames.append(crescent(S, R, T, rot, span, k * 0.9, 1, 1 - 0.6 * k, fade=1 - 0.5 * k,
                                   sparks=10, seed=seed + f))
    return frames


def burst(S, n, rings, seed, loop=False):
    frames = []
    rng = random.Random(seed)
    angles = [rng.uniform(0, 2 * math.pi) for _ in range(14)]
    for f in range(n):
        core = Image.new("L", (S, S), 0)
        p = core.load()
        c = (S - 1) / 2
        ph = (f / n) if loop else f / (n - 1)
        for y in range(S):
            for x in range(S):
                d = math.hypot(x - c, y - c)
                for k in range(rings):
                    rad = ((ph + k / rings) % 1) * S * 0.45 if loop else ph * S * 0.42 * (1 + k * 0.3)
                    if abs(d - rad) < 0.9:
                        p[x, y] = max(p[x, y], int(220 * (1 - rad / (S * 0.5))))
                if d < (S * 0.12 if loop else S * 0.15 * (1 - ph)):
                    p[x, y] = 255
        for a in angles:                                      # radiating streaks
            r0 = (ph * S * 0.2 + 3) if not loop else ((ph * 2 + angles.index(a) / 14) % 1) * S * 0.4
            for t in range(4):
                x, y = int(c + math.cos(a) * (r0 + t)), int(c + math.sin(a) * (r0 + t))
                if 0 <= x < S and 0 <= y < S:
                    p[x, y] = max(p[x, y], 200 - t * 30)
        frames.append(bloom(core))
    return frames


def charge(S, n):
    frames = []
    c = (S - 1) / 2
    for f in range(n):
        core = Image.new("L", (S, S), 0)
        p = core.load()
        k = f / (n - 1)
        for i in range(10):                                   # sparks spiral inward
            a = i * 2 * math.pi / 10 + k * 3
            r = (1 - k) * S * 0.45 + 1
            x, y = int(c + math.cos(a) * r), int(c + math.sin(a) * r)
            if 0 <= x < S and 0 <= y < S:
                p[x, y] = 230
        rad = 1 + k * 3.5                                     # growing star at the eye
        for y in range(S):
            for x in range(S):
                dx, dy = abs(x - c), abs(y - c)
                if (dx < 0.8 and dy < rad * 1.8) or (dy < 0.8 and dx < rad * 1.8) or dx + dy < rad:
                    p[x, y] = 255
        frames.append(bloom(core))
    return frames


def save(frames, name, frametime=1):
    w, h = frames[0].size
    strip = Image.new("RGBA", (w, h * len(frames)))
    for i, fr in enumerate(frames):
        strip.paste(fr, (0, h * i))
    strip.save(f"{OUT}/{name}.png")
    json.dump({"animation": {"frametime": frametime}}, open(f"{OUT}/{name}.png.mcmeta", "w"), indent=2)
    scale = 384 // w
    big = [Image.alpha_composite(Image.new("RGBA", (w, h), (20, 18, 26, 255)), fr)
           .resize((w * scale, h * scale), Image.NEAREST).convert("RGB") for fr in frames]
    big[0].save(f"{OUT}/previews/{name}.gif", save_all=True, append_images=big[1:], duration=frametime * 50 + 30, loop=0)
    return big


sheets = {
    "slash_m1": save(slash(64, 28, 14, rot=200, span=150, n=6, seed=1), "slash_m1"),
    "slash_m2": save(slash(64, 27, 13, rot=110, span=140, n=6, seed=2), "slash_m2"),
    "slash_m3": save(slash(96, 43, 22, rot=250, span=170, n=7, seed=3), "slash_m3"),
    "laser_charge": save(charge(32, 8), "laser_charge", 2),
    "laser_impact": save(burst(64, 6, 3, 4, loop=True), "laser_impact"),
}
# one contact sheet for checking
cols = max(len(v) for v in sheets.values())
sheet = Image.new("RGB", (cols * 130, len(sheets) * 130), (20, 18, 26))
for r, (k, fr) in enumerate(sheets.items()):
    for i, f in enumerate(fr):
        sheet.paste(f.resize((128, 128), Image.NEAREST), (i * 130, r * 130))
sheet.save(f"{OUT}/previews/vfx_contact_sheet.png")
print("vfx done")
