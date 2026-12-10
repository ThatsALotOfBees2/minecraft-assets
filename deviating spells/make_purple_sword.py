"""Animated 32x32 Terraria-style sword: a mythical purple blade.

The sword lies on the diagonal, handle bottom-left, tip top-right (Terraria's item pose).
Coordinates along the sword:  t = x - y  (along the blade),  d = x + y - 35  (across it).

Outputs:
  purple_sword.png          static 32x32 sprite (frame 0)
  purple_sword_sheet.png    vertical strip of all frames, 32 x 32*FRAMES (e.g. for tModLoader DrawAnimationVertical)
  purple_sword_preview.gif  16x upscaled looping preview
"""
from PIL import Image

FRAMES = 10
FRAME_MS = 90
S = 32

C = {
    'outline':  (26, 6, 40, 255),
    'edge_hi':  (246, 222, 255, 255),
    'blade1':   (206, 140, 255, 255),
    'blade2':   (157, 78, 221, 255),
    'blade3':   (123, 44, 191, 255),
    'blade4':   (90, 24, 154, 255),
    'rune':     (255, 120, 255, 255),
    'gold':     (255, 209, 102, 255),
    'gold_dk':  (196, 140, 40, 255),
    'grip1':    (58, 29, 79, 255),
    'grip2':    (36, 17, 58, 255),
    'gem_dim':  (200, 40, 220, 255),
    'gem_hi':   (255, 150, 255, 255),
    'white':    (255, 255, 255, 255),
    'spark':    (222, 170, 255, 255),
}

BLADE_T = (-1, 26)    # blade runs from the guard to the tip
GUARD_T = -3          # crossguard centre
HANDLE_T = (-13, -5)
POMMEL_T = (-17, -14)
BLADE_ACROSS = {-3: 'edge_hi', -2: 'blade1', -1: 'blade1', 0: 'blade2', 1: 'blade3', 2: 'blade3', 3: 'blade4'}

SPARKLES = [  # (x, y, first frame)
    (9, 8, 0), (25, 19, 3), (17, 3, 6), (29, 11, 2), (6, 16, 8), (21, 27, 5),
]


def base_sword(f):
    px = {}
    gem_on = f % 4 < 2
    for y in range(S):
        for x in range(S):
            t, d = x - y, x + y - 35
            if BLADE_T[0] <= t <= BLADE_T[1]:
                width = min(3, (BLADE_T[1] - t) // 2)      # taper to a point
                if abs(d) <= width:
                    px[(x, y)] = BLADE_ACROSS[d]
                    if d == 0 and 2 <= t <= 22 and t % 4 in (1, 3) and (t // 4 + f) % 3 == 0:
                        px[(x, y)] = 'rune'                # runes crawling up the fuller
            gt = GUARD_T + (abs(d) >= 5) + (abs(d) >= 7)      # guard ends curve up like wings
            if abs(t - gt) <= 1 and abs(d) <= 8:
                px[(x, y)] = 'gold' if t - gt <= 0 else 'gold_dk'
                if abs(d) <= 1 and abs(t - GUARD_T) <= 1:
                    px[(x, y)] = 'gem_hi' if gem_on else 'gem_dim'
            if HANDLE_T[0] <= t <= HANDLE_T[1] and abs(d) <= 1:
                px[(x, y)] = 'grip1' if t % 2 else 'grip2'
            if POMMEL_T[0] <= t <= POMMEL_T[1] and abs(d) <= (2 if t in (-16, -15) else 1):
                px[(x, y)] = ('gem_dim' if gem_on else 'gem_hi') if abs(d) <= 1 and t in (-16, -15) else 'gold'
    return px


def add_outline(px):
    out = dict(px)
    for (x, y) in px:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < S and 0 <= n[1] < S and n not in px:
                out[n] = 'outline'
    return out


def add_shine(px, f):
    """A white glint sweeps from the guard up to the tip."""
    s = -1 + f * 3
    for (x, y), c in list(px.items()):
        t, d = x - y, x + y - 35
        if c in BLADE_ACROSS.values() or c == 'rune':
            if s <= t <= s + 1 and d <= 0:
                px[(x, y)] = 'white'
            elif s - 2 <= t < s and d <= 0:
                px[(x, y)] = 'edge_hi'


def add_sparkles(px, f):
    for sx, sy, start in SPARKLES:
        age = (f - start) % FRAMES
        if age == 0 or age == 2:
            cells = {(sx, sy): 'spark'}
        elif age == 1:
            cells = {(sx, sy): 'white', (sx + 1, sy): 'spark', (sx - 1, sy): 'spark',
                     (sx, sy + 1): 'spark', (sx, sy - 1): 'spark'}
        else:
            continue
        for p, c in cells.items():
            if 0 <= p[0] < S and 0 <= p[1] < S and p not in px:
                px[p] = c


def frame(f):
    px = add_outline(base_sword(f))
    add_shine(px, f)
    add_sparkles(px, f)
    img = Image.new("RGBA", (S, S))
    for (x, y), c in px.items():
        img.putpixel((x, y), C[c])
    return img


frames = [frame(f) for f in range(FRAMES)]
frames[0].save("purple_sword.png")

sheet = Image.new("RGBA", (S, S * FRAMES))
for i, fr in enumerate(frames):
    sheet.paste(fr, (0, S * i))
sheet.save("purple_sword_sheet.png")

bg = (40, 44, 60, 255)  # dark slate, like a Terraria inventory slot
big = [Image.alpha_composite(Image.new("RGBA", (512, 512), bg),
                             fr.resize((512, 512), Image.NEAREST)).convert("RGB") for fr in frames]
big[0].save("purple_sword_preview.gif", save_all=True, append_images=big[1:],
            duration=FRAME_MS, loop=0)
print("done")
