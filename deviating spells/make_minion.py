"""Cybersigil Minion v2: towering sigil golem (~2x player height) that hovers. Bedrock/GeckoLib format.

Faces north (-z). Body is ~59px tall (player = 32px) and floats ~6px off the ground via the root bone.
Every face has its own pixel-exact texture region (1 texel = 1 model pixel, Minecraft style).
Outputs (in ./minion_pack/):
  cybersigil_minion.geo.json        -> assets/yourmod/geo/
  cybersigil_minion.animation.json  -> assets/yourmod/animations/
  cybersigil_minion.png             -> assets/yourmod/textures/entity/   (128x128)
  previews/minion_turnaround.png, previews/minion_animations.gif
"""
import json, math, os, random
from PIL import Image, ImageDraw

OUT = "minion_pack"
os.makedirs(f"{OUT}/previews", exist_ok=True)
HOVER = 6

# ================================ palette ================================
D0, D1, D2, D3 = (17, 13, 24), (26, 20, 38), (37, 28, 55), (50, 38, 74)
MID, LIGHT, PALE = (104, 62, 186), (156, 104, 240), (214, 186, 255)

TEX = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
REGIONS = {}
_cursor = [0, 0, 0]          # x, y, row height (simple shelf packer)


def base_px(rng, w, h, lift=0):
    """Blocky dark-violet stone: 2x2 clusters of slightly different shades."""
    grid = {}
    out = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            key = (x // 2, y // 2)
            if key not in grid:
                r = rng.random()
                grid[key] = D0 if r < 0.55 else (D1 if r < 0.85 else (D2 if r < 0.97 else D3))
            c = grid[key]
            out[y][x] = tuple(min(255, v + lift) for v in c)
    return out


def vein(px, rng, w, h, col=None, branch=False):
    x = col if col is not None else rng.randint(max(1, w // 3), max(1, (2 * w) // 3))
    for y in range(h):
        if rng.random() < 0.2:
            x = min(max(1, x + rng.choice((-1, 1))), max(1, w - 2))
        if rng.random() < 0.05:
            continue                                         # small breaks in the glow
        px[y][x] = LIGHT
        if x + 1 < w and rng.random() < 0.35:
            px[y][x + 1] = MID
        if branch and rng.random() < 0.08:
            for k in range(1, rng.randint(2, 4)):
                if 0 <= x - k < w:
                    px[y][x - k] = MID


def hband(px, w, y, frac=0.75):
    if 0 <= y < len(px):
        for x in range(int(w * (1 - frac) / 2), int(w * (1 + frac) / 2)):
            px[y][x] = LIGHT if x % 3 else MID


def sigil_cross(px, w, h, bar_y, radius, thick=1):
    cx = (w - 1) / 2
    for y in range(h):
        for x in range(w):
            if abs(x - cx) < thick:
                px[y][x] = LIGHT
    for x in range(1, w - 1):
        if abs(x - cx) <= radius + 3:
            px[bar_y][x] = LIGHT
    for y in range(h):                                        # diamond around the crossing
        for x in range(w):
            d = abs(x - cx) + abs(y - bar_y)
            if radius - 0.6 <= d <= radius + 0.4:
                px[y][x] = MID if d > radius else LIGHT
    for dx in (-0.5, 0.5):
        xi = int(cx + dx)
        if 0 <= xi < w:
            px[bar_y][xi] = PALE


def paint(kind, w, h, seed):
    rng = random.Random(f"{kind}-{w}-{h}-{seed}")
    lift = 10 if kind.startswith("top") else 0
    px = base_px(rng, w, h, lift)
    if kind in ("vein", "vein_band", "vein_knee"):
        vein(px, rng, w, h)
        if kind == "vein_band":
            hband(px, w, h // 5); hband(px, w, (3 * h) // 5, 0.5)
        if kind == "vein_knee":
            hband(px, w, 0); hband(px, w, 1, 0.4)
    elif kind in ("vein2", "vein2_band"):
        vein(px, rng, w, h, col=1, branch=True)
        if kind == "vein2_band":
            hband(px, w, h // 4, 0.6)
    elif kind == "face":
        cx = w // 2
        for y in range(1, h - 1):
            px[y][cx] = LIGHT
        for x in range(1, w - 1):
            px[3][x] = LIGHT
        for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px[3 + dy][cx + dx] = MID
        px[3][cx] = PALE
        for x in (1, w - 2):                                  # eye slits
            px[5][x] = MID
    elif kind == "chest":
        sigil_cross(px, w, h, 4, 3, thick=1)
        for k in range(4):                                    # lines sweeping down from the bar ends
            for sx in (-1, 1):
                x = int((w - 1) / 2 + sx * (6 + k * 0.5))
                if 0 <= x < w and 5 + k < h:
                    px[5 + k][x] = MID
    elif kind == "back_sigil":
        sigil_cross(px, w, h, 4, 4, thick=1.1)
    elif kind == "stem":
        for y in range(h):
            px[y][w // 2] = LIGHT
            if w % 2 == 0:
                px[y][w // 2 - 1] = MID
    elif kind == "pauldron":
        for x in range(w):
            px[h - 1][x] = MID
        vein(px, rng, w, h - 1, col=max(1, w - 2))
    elif kind == "top_cross":
        for x in range(w):
            px[h // 2][x] = MID
        for y in range(h):
            px[y][w // 2] = MID
    elif kind == "top_line":
        for y in range(h):
            px[y][1] = MID
    elif kind == "fist":
        for x in range(w):
            px[0][x] = MID
        for x in (1, 3, 5):
            if x < w:
                for y in range(1, h - 1):
                    px[y][x] = D0                             # finger gaps
        vein(px, rng, w, 2, col=w - 2)
    elif kind == "fist_side":
        for x in range(w):
            px[0][x] = MID
    elif kind == "toe":
        for x in range(w):
            px[0][x] = LIGHT if x % 2 else MID
    elif kind in ("beam_outer", "beam_outer_t", "beam_mid", "beam_core", "beam_cap"):
        # same language as the slash VFX: white-hot core, pale body with flecks,
        # lavender streaks running along the beam, frayed dithered edges (cutout alpha)
        W_ = (255, 255, 255)
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                along, across = (y, x) if kind == "beam_outer_t" else (x, y)
                if kind in ("beam_core", "beam_cap"):
                    row.append((W_ if (along + across) % 6 else PALE) + (255,))
                    continue
                if kind == "beam_mid":
                    row.append(PALE + (255,))
                    continue
                e = min(across, h - 1 - across)                  # distance from the beam's edge
                if e == 0:
                    c = MID + (255,) if (along + across) % 2 == 0 else (0, 0, 0, 0)   # frayed edge
                elif e <= 2:
                    c = (LIGHT if (along * 3 + across) % 5 else PALE) + (255,)
                    if e == 1 and along % 4 == 3:
                        c = (0, 0, 0, 0)                                           # gaps in the fray
                elif e <= 5:
                    c = (PALE if (along + e * 2) % 4 == 0 else (LIGHT if (along // 2 + e) % 3 else (180, 140, 250))) + (255,)
                else:
                    c = (W_ if (along * 7 + across) % 9 else PALE) + (255,)     # white-hot core band
                row.append(c)
            out.append(row)
        return out
    elif kind == "nail":
        px = [[MID if (x == 0 and y % 2 == 0) else D0 for x in range(w)] for y in range(h)]
    elif kind == "nail_tip":
        px = [[LIGHT if y == h - 1 else (MID if y == h - 2 else D0) for x in range(w)] for y in range(h)]
    elif kind == "tip":
        for x in range(w):
            px[0][x] = LIGHT
        if h > 2:
            px[1][w // 2] = MID
    return px


def region(kind, w, h, seed=0):
    key = (kind, w, h, seed)
    if key in REGIONS:
        return REGIONS[key]
    x, y, rh = _cursor
    if x + w > 128:
        x, y, rh = 0, y + rh, 0
    assert y + h <= 128, "texture atlas full"
    px = paint(kind, w, h, seed)
    for j in range(h):
        for i in range(w):
            c_ = px[j][i]
            TEX.putpixel((x + i, y + j), c_ if len(c_) == 4 else c_ + (255,))
    REGIONS[key] = (x, y)
    _cursor[:] = [x + w, y, max(rh, h)]
    return REGIONS[key]


def mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot_mat(rx_, ry_, rz_):
    """Bedrock-style euler: X and Y inverted vs right-handed; applied X, then Y, then Z."""
    ax, ay, az = math.radians(-rx_), math.radians(-ry_), math.radians(rz_)
    Xm = [[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]]
    Ym = [[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]]
    Zm = [[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]
    return mm(Zm, mm(Ym, Xm))


def ap(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]



# ================================ geometry ================================
BONES = []


def bone(name, parent, pivot, rotation=None):
    b = {"name": name, "pivot": pivot, "cubes": []}
    if parent:
        b["parent"] = parent
    if rotation:
        b["rotation"] = rotation
    BONES.append(b)
    return b


def cube(b, origin, size, kinds=None, seed=0):
    """kinds: dict face->texture kind; missing faces use 'base' (tops use 'top')."""
    kinds = kinds or {}
    w, h, d = size
    dims = {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h), "up": (w, d), "down": (w, d)}
    uv = {}
    for f, (fw, fh) in dims.items():
        kind = kinds.get(f, "top" if f == "up" else "base")
        u, v = region(kind, fw, fh, seed)
        uv[f] = {"uv": [u, v], "uv_size": [fw, fh]}
    b["cubes"].append({"origin": origin, "size": size, "uv": uv})


def side(sx, outer, inner="base"):
    """For a right-side part (sx=-1) the outer face is west; for left (sx=+1) it is east."""
    return {"west": outer, "east": inner} if sx < 0 else {"east": outer, "west": inner}


def X(sx, x0, w):
    """x origin for a part given in right-side coordinates, mirrored for the left side."""
    return x0 if sx < 0 else -(x0 + w)


root = bone("root", None, [0, 0, 0])
hips = bone("hips", "root", [0, 24, 0])
cube(hips, [-4.5, 22, -3], [9, 5, 6], {"north": "stem", "south": "stem"})
torso = bone("torso", "hips", [0, 27, 0])
cube(torso, [-3.5, 27, -2.5], [7, 4, 5], {"north": "stem", "south": "stem"})
cube(torso, [-5.5, 31, -3.5], [11, 2, 7], {"north": "stem", "south": "stem"})
cube(torso, [-9.5, 33, -5.5], [19, 12, 11],
     {"north": "chest", "south": "back_sigil", "east": "vein", "west": "vein", "up": "top_line"})
for sx in (-1, 1):
    cube(torso, [X(sx, -14.5, 6), 38, -5.5], [6, 8, 11],
         {"north": "pauldron", "south": "pauldron", "up": "top_line", **side(sx, "pauldron")}, seed=1)
    cube(torso, [X(sx, -7, 2), 45, 1], [2, 5, 3], {"up": "tip", "north": "tip", "south": "tip"}, seed=2)  # collar spikes
# back spikes: two columns flanking the spine sigil, biggest at the shoulders, angled up and back
for sx in (-1, 1):
    for y, base_len, tip_len, lean in ((42.5, 8, 5, 40), (38.5, 6, 4, 55), (35, 5, 3, 68)):
        px = sx * 5.5
        ang = math.radians(lean)
        cube(torso, [px - 1, y, 4], [2, base_len, 2], {"south": "vein"}, seed=7)
        torso["cubes"][-1].update(pivot=[px, y, 5], rotation=[-lean, 0, 0])
        ty, tz = y + math.cos(ang) * (base_len - 0.5), 5 + math.sin(ang) * (base_len - 0.5)
        cube(torso, [px - 0.5, ty, tz - 0.5], [1, tip_len, 1],
             {f: "tip" for f in ("north", "south", "east", "west", "up")}, seed=7)
        torso["cubes"][-1].update(pivot=[px, ty, tz], rotation=[-lean, 0, 0])

neck = bone("neck", "torso", [0, 45, 0])
cube(neck, [-2, 45, -2], [4, 2, 4])
head = bone("head", "neck", [0, 47, 0])
cube(head, [-4.5, 47, -4.5], [9, 9, 9],
     {"north": "face", "east": "vein", "west": "vein", "up": "top_cross"}, seed=3)
for sx in (-1, 1):
    # side horns like the reference: a block on each side of the head, a post rising straight up from it,
    # a thinner tip, and a short second prong on the crown
    glow_top = {"up": "tip"}
    cube(head, [X(sx, -6.5, 2), 50, -2], [2, 6, 4], glow_top, seed=5)               # base on the side of the head
    cube(head, [X(sx, -6.5, 2), 56, -1], [2, 4, 2], {"north": "vein"}, seed=4)      # upright post
    cube(head, [X(sx, -6.5, 1), 60, -0.5], [1, 3, 1],
         {f: "tip" for f in ("north", "south", "up")}, seed=4)                      # tip
    cube(head, [X(sx, -3.5, 1), 56, -1], [1, 2, 2], glow_top, seed=6)               # small inner prong

EYE_Y = 51.5
ALLF = ("north", "south", "east", "west", "up", "down")
charge = bone("laser_charge", "head", [0, EYE_Y, -5])
cube(charge, [-2, EYE_Y - 2, -7], [4, 4, 2], {f: "beam_core" for f in ALLF})
cube(charge, [-6, EYE_Y - 0.5, -6.5], [12, 1, 1], {f: "beam_core" for f in ALLF})
cube(charge, [-0.5, EYE_Y - 6, -6.5], [1, 12, 1], {f: "beam_core" for f in ALLF})
beam = bone("laser_beam", "head", [0, EYE_Y, -4.6])


def beam_cube(w, h, kind, length=96, z0=-4.6):
    c = {"origin": [-w / 2, EYE_Y - h / 2, z0 - length], "size": [w, h, length], "uv": {}}
    for f in ALLF:
        k = kind
        if kind == "beam_outer":
            k = {"up": "beam_outer_t", "down": "beam_outer_t", "north": "beam_cap", "south": "beam_cap"}.get(f, kind)
        u, v = region(k, 16, 16)
        c["uv"][f] = {"uv": [u, v], "uv_size": [16, 16]}
    beam["cubes"].append(c)


beam_cube(7, 13, "beam_core")                 # white-hot core
beam_cube(13, 21, "beam_mid")                 # lavender layer
beam_cube(19, 29, "beam_outer")               # outer shell = chest width x (head + torso) height
beam_cube(23, 33, "beam_outer", length=2)     # flare plate right at the face

for sx, s in ((-1, "r"), (1, "l")):
    arm = bone(f"arm_{s}", "torso", [sx * 12, 43, 0], [0, 0, sx * 9])
    cube(arm, [X(sx, -15, 6), 29, -3], [6, 13, 6], {"north": "vein", **side(sx, "vein2")}, seed=6)
    fore = bone(f"forearm_{s}", f"arm_{s}", [sx * 12, 29, 0], [-6, 0, 0])
    cube(fore, [X(sx, -15.5, 7), 14, -3.5], [7, 15, 7],
         {"north": "vein_band", "south": "vein", **side(sx, "vein2_band")}, seed=7)
    cube(fore, [X(sx, -15.5, 7), 8, -3.5], [7, 6, 7],
         {"north": "fist", "south": "fist_side", "east": "fist_side", "west": "fist_side"}, seed=8)
    for (cx, cz, splay, scale) in ((-14.6, -2.4, -10, 1.0), (-12.0, -2.7, 0, 1.12), (-9.4, -2.4, 10, 1.0),
                                   (-12.0, 2.4, 0, 0.75)):
        joint = [cx if sx < 0 else -cx, 8.2, cz]
        for k, (w, ln, bend) in enumerate(((1.6, 3.6, 12), (1.1, 3.3, 32), (0.6, 3.0, 58))):
            ln *= scale
            rz_ = splay if sx < 0 else -splay
            mat = "nail_tip" if k == 2 else "nail"
            u, v = region(mat, 2 if mat == "nail" else 1, 4)
            fore["cubes"].append({"origin": [joint[0] - w / 2, joint[1] - ln, joint[2] - w / 2], "size": [w, ln, w],
                                  "pivot": [round(c, 3) for c in joint], "rotation": [bend, 0, rz_],
                                  "uv": {f: {"uv": [u, v], "uv_size": [2 if mat == "nail" else 1, 4]}
                                         for f in ("north", "south", "east", "west", "up", "down")}})
            step = ap(rot_mat(bend, 0, rz_), [0, -ln, 0])
            joint = [joint[i] + step[i] * 0.92 for i in range(3)]
    leg = bone(f"leg_{s}", "hips", [sx * 3.5, 24, 0], [0, 0, sx * 2])
    cube(leg, [X(sx, -6.5, 6), 12, -3], [6, 12, 6], {"north": "vein", **side(sx, "vein2")}, seed=9)
    shin = bone(f"shin_{s}", f"leg_{s}", [sx * 3.5, 12, 0])
    cube(shin, [X(sx, -6.5, 6), 2, -3], [6, 10, 6], {"north": "vein_knee", **side(sx, "vein2")}, seed=10)
    cube(shin, [X(sx, -7, 7), 0, -4.5], [7, 2, 8], {"north": "toe"}, seed=11)

TEX.save(f"{OUT}/cybersigil_minion.png")
geo = {"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.cybersigil_minion", "texture_width": 128, "texture_height": 128,
                    "visible_bounds_width": 16, "visible_bounds_height": 8, "visible_bounds_offset": [0, 3, 0]},
    "bones": BONES}]}
json.dump(geo, open(f"{OUT}/cybersigil_minion.geo.json", "w"), indent=1)

# ================================ animations ================================
# Bedrock/GeckoLib: limbs X negative = swing forward; torso/head X positive = lean/nod forward.


def sym(anim, bone_r, channel, keys, left=None):
    anim.setdefault(bone_r, {})[channel] = keys
    anim.setdefault(bone_r[:-1] + "l", {})[channel] = left or {t: [v[0], -v[1], -v[2]] for t, v in keys.items()}


def H(y):
    return [0, HOVER + y, 0]


A = {}
idle = {"root": {"position": {"0.0": H(0), "1.5": H(2), "3.0": H(0)}},
        "torso": {"rotation": {"0.0": [0, 0, 0], "1.5": [3, 0, 0], "3.0": [0, 0, 0]}},
        "head": {"rotation": {"0.0": [0, 0, 0], "1.0": [4, 12, 0], "2.0": [4, -12, 0], "3.0": [0, 0, 0]}}}
sym(idle, "arm_r", "rotation", {"0.0": [0, 0, -4], "1.5": [-5, 0, -7], "3.0": [0, 0, -4]})
sym(idle, "forearm_r", "rotation", {"0.0": [-6, 0, 0], "1.5": [-12, 0, 0], "3.0": [-6, 0, 0]})
sym(idle, "leg_r", "rotation", {"0.0": [4, 0, -2], "1.5": [9, 0, -4], "3.0": [4, 0, -2]})
sym(idle, "shin_r", "rotation", {"0.0": [8, 0, 0], "1.5": [14, 0, 0], "3.0": [8, 0, 0]})
A["idle"] = (True, 3.0, idle)

# walk = hover glide: leans into the direction of travel, legs trail together, arms drift and sway
walk = {"root": {"position": {"0.0": H(1), "0.8": H(2.5), "1.6": H(1)}},
        "torso": {"rotation": {"0.0": [14, 0, -3], "0.8": [16, 0, 3], "1.6": [14, 0, -3]}},
        "head": {"rotation": {"0.0": [-12, 0, 2], "0.8": [-14, 0, -2], "1.6": [-12, 0, 2]}}}
sym(walk, "leg_r", "rotation", {"0.0": [26, 0, -2], "0.8": [32, 0, -3], "1.6": [26, 0, -2]})
sym(walk, "shin_r", "rotation", {"0.0": [14, 0, 0], "0.8": [22, 0, 0], "1.6": [14, 0, 0]})
walk["arm_r"] = {"rotation": {"0.0": [14, 0, -4], "0.8": [24, 0, -6], "1.6": [14, 0, -4]}}
walk["arm_l"] = {"rotation": {"0.0": [24, 0, 6], "0.8": [14, 0, 4], "1.6": [24, 0, 6]}}
sym(walk, "forearm_r", "rotation", {"0.0": [-10, 0, 0], "0.8": [-18, 0, 0], "1.6": [-10, 0, 0]})
A["walk"] = (True, 1.6, walk)

# attack_3 (M3 finisher) = rises up and back with the claw raised overhead, kicks off the air and
# dives forward, whole body behind the slam. Joints stay in natural ranges.
attack = {
    "root": {"position": {"0.0": H(0), "0.45": [0, HOVER + 16, 12], "0.6": [0, HOVER + 3, -22],
                          "0.72": [0, HOVER, -24], "0.9": [0, HOVER + 2, -20], "1.3": H(0)},
             "scale": {"0.0": [1, 1, 1], "0.45": [1.02, 0.97, 1.02], "0.6": [0.98, 1.03, 0.98], "0.9": [1, 1, 1]}},
    "hips": {"rotation": {"0.0": [0, 0, 0], "0.45": [-8, 8, 0], "0.6": [14, -8, 0], "0.72": [16, -10, 0],
                          "0.9": [10, -5, 0], "1.3": [0, 0, 0]}},
    "torso": {"rotation": {"0.0": [0, 0, 0], "0.45": [-14, 22, 0], "0.6": [20, -22, 0], "0.72": [24, -25, 0],
                           "1.3": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.45": [6, -16, 0], "0.6": [-18, 16, 0], "0.72": [-18, 16, 0],
                          "1.3": [0, 0, 0]}},
    "arm_r": {"rotation": {"0.0": [0, 0, -4], "0.45": [-155, 0, -20], "0.6": [-60, 0, 0], "0.72": [-30, 0, 8],
                           "0.9": [-25, 0, 4], "1.3": [0, 0, -4]}},
    "forearm_r": {"rotation": {"0.0": [-6, 0, 0], "0.45": [-45, 0, 0], "0.6": [-10, 0, 0], "1.3": [-6, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [0, 0, 4], "0.45": [-20, 0, 35], "0.6": [35, 0, 22], "0.72": [40, 0, 22],
                           "1.3": [0, 0, 4]}},
    "leg_r": {"rotation": {"0.0": [4, 0, -2], "0.45": [-40, 0, -6], "0.6": [30, 0, -4], "0.72": [28, 0, -4],
                           "1.3": [4, 0, -2]}},
    "leg_l": {"rotation": {"0.0": [4, 0, 2], "0.45": [-28, 0, 6], "0.6": [38, 0, 4], "0.72": [35, 0, 4],
                           "1.3": [4, 0, 2]}},
    "shin_r": {"rotation": {"0.0": [8, 0, 0], "0.45": [65, 0, 0], "0.6": [15, 0, 0], "1.3": [8, 0, 0]}},
    "shin_l": {"rotation": {"0.0": [8, 0, 0], "0.45": [55, 0, 0], "0.6": [20, 0, 0], "1.3": [8, 0, 0]}}}
A["attack_3"] = (False, 1.3, attack)

# attack_1 (M1) = right hook: winds back, kicks off the air and swings the whole body through
m1 = {"root": {"position": {"0.0": H(0), "0.22": [0, HOVER + 4, 9], "0.34": [0, HOVER + 1, -14],
                            "0.44": [0, HOVER, -15], "0.75": H(0)},
               "scale": {"0.0": [1, 1, 1], "0.22": [1.02, 0.97, 1.02], "0.34": [0.98, 1.03, 0.98], "0.5": [1, 1, 1]}},
      "hips": {"rotation": {"0.0": [0, 0, 0], "0.22": [-5, 15, 0], "0.34": [9, -15, 0], "0.44": [10, -18, 0],
                            "0.75": [0, 0, 0]}},
      "torso": {"rotation": {"0.0": [0, 0, 0], "0.22": [-8, 28, 0], "0.34": [16, -28, 0], "0.44": [15, -32, 0],
                             "0.75": [0, 0, 0]}},
      "head": {"rotation": {"0.0": [0, 0, 0], "0.22": [4, -20, 0], "0.34": [-8, 20, 0], "0.75": [0, 0, 0]}},
      "arm_r": {"rotation": {"0.0": [0, 0, -4], "0.22": [25, 0, -60], "0.34": [-85, 0, -5], "0.44": [-80, 0, 18],
                             "0.75": [0, 0, -4]}},
      "forearm_r": {"rotation": {"0.0": [-6, 0, 0], "0.22": [-55, 0, 0], "0.34": [-15, 0, 0], "0.75": [-6, 0, 0]}},
      "arm_l": {"rotation": {"0.0": [0, 0, 4], "0.22": [-35, 0, 12], "0.34": [30, 0, 22], "0.75": [0, 0, 4]}}}
sym(m1, "leg_r", "rotation", {"0.0": [4, 0, -2], "0.22": [-28, 0, -5], "0.34": [30, 0, -4], "0.44": [28, 0, -4],
                              "0.75": [4, 0, -2]})
sym(m1, "shin_r", "rotation", {"0.0": [8, 0, 0], "0.22": [50, 0, 0], "0.34": [15, 0, 0], "0.75": [8, 0, 0]})
A["attack_1"] = (False, 0.75, m1)

# attack_2 (M2) = rising backhand: coils low, then launches up and forward as the left claw rips upward
m2 = {"root": {"position": {"0.0": H(0), "0.24": [0, HOVER - 3, 7], "0.38": [0, HOVER + 10, -12],
                            "0.48": [0, HOVER + 12, -13], "0.8": H(0)},
               "scale": {"0.0": [1, 1, 1], "0.24": [1.02, 0.97, 1.02], "0.38": [0.98, 1.03, 0.98], "0.55": [1, 1, 1]}},
      "hips": {"rotation": {"0.0": [0, 0, 0], "0.24": [10, -12, 0], "0.38": [-7, 12, 0], "0.48": [-8, 14, 0],
                            "0.8": [0, 0, 0]}},
      "torso": {"rotation": {"0.0": [0, 0, 0], "0.24": [22, -25, 0], "0.38": [-12, 25, 0], "0.48": [-16, 28, 0],
                             "0.8": [0, 0, 0]}},
      "head": {"rotation": {"0.0": [0, 0, 0], "0.24": [-6, 16, 0], "0.38": [-14, -14, 0], "0.8": [0, 0, 0]}},
      "arm_l": {"rotation": {"0.0": [0, 0, 4], "0.24": [35, 0, 28], "0.38": [-130, 0, 18], "0.48": [-150, 0, 15],
                             "0.8": [0, 0, 4]}},
      "forearm_l": {"rotation": {"0.0": [-6, 0, 0], "0.24": [-45, 0, 0], "0.38": [-25, 0, 0], "0.8": [-6, 0, 0]}},
      "arm_r": {"rotation": {"0.0": [0, 0, -4], "0.24": [-30, 0, -12], "0.38": [35, 0, -22], "0.8": [0, 0, -4]}}}
sym(m2, "leg_r", "rotation", {"0.0": [4, 0, -2], "0.24": [-35, 0, -5], "0.38": [25, 0, -4], "0.8": [4, 0, -2]})
sym(m2, "shin_r", "rotation", {"0.0": [8, 0, 0], "0.24": [60, 0, 0], "0.38": [12, 0, 0], "0.8": [8, 0, 0]})
A["attack_2"] = (False, 0.8, m2)

# laser = eyes charge a sigil spark, the beam erupts and holds, then collapses
lz = {"root": {"position": {"0.0": H(0), "1.2": [0, HOVER + 6, 3], "1.4": [0, HOVER + 5, 6], "3.4": [0, HOVER + 5, 7],
                            "4.0": H(0)}},
      "torso": {"rotation": {"0.0": [0, 0, 0], "1.2": [-22, 0, 0], "1.35": [8, 0, 0], "2.4": [10, 0, 0],
                             "3.4": [10, 0, 0], "4.0": [0, 0, 0]}},
      "head": {"rotation": {"0.0": [0, 0, 0], "1.2": [-12, 0, 0], "1.35": [6, 0, 0], "2.4": [8, -6, 0],
                            "3.4": [8, 6, 0], "4.0": [0, 0, 0]}},
      "laser_charge": {"scale": {"0.0": [0, 0, 0], "0.3": [0.4, 0.4, 0.4], "1.1": [1.6, 1.6, 1.6], "1.2": [2.2, 2.2, 2.2],
                                 "1.3": [0, 0, 0], "4.0": [0, 0, 0]},
                       "rotation": {"0.0": [0, 0, 0], "1.2": [0, 0, 360]}},
      "laser_beam": {"scale": {"0.0": [0, 0, 0], "1.2": [0, 0, 0], "1.25": [0.3, 0.3, 0.2], "1.4": [1.12, 1.12, 1],
                               "1.6": [0.94, 0.94, 1], "1.8": [1.06, 1.06, 1], "2.0": [0.95, 0.95, 1],
                               "2.2": [1.05, 1.05, 1], "2.4": [0.96, 0.96, 1], "2.6": [1.06, 1.06, 1],
                               "2.8": [0.95, 0.95, 1], "3.0": [1.05, 1.05, 1], "3.4": [1, 1, 1],
                               "3.7": [0.15, 0.15, 1], "3.8": [0, 0, 0], "4.0": [0, 0, 0]}}}
sym(lz, "arm_r", "rotation", {"0.0": [0, 0, -4], "1.2": [-30, 0, -55], "1.4": [10, 0, -40], "3.4": [10, 0, -40],
                              "4.0": [0, 0, -4]})
sym(lz, "forearm_r", "rotation", {"0.0": [-6, 0, 0], "1.2": [-50, 0, 0], "1.4": [-20, 0, 0], "4.0": [-6, 0, 0]})
sym(lz, "leg_r", "rotation", {"0.0": [4, 0, -2], "1.2": [-20, 0, -10], "1.4": [30, 0, -6], "3.4": [30, 0, -6],
                              "4.0": [4, 0, -2]})
sym(lz, "shin_r", "rotation", {"0.0": [8, 0, 0], "1.2": [40, 0, 0], "1.4": [15, 0, 0], "4.0": [8, 0, 0]})
A["laser"] = (False, 4.0, lz)

# keep the laser parts hidden in every other animation
for n, (_, _, an) in A.items():
    if n != "laser":
        an.setdefault("laser_beam", {})["scale"] = {"0.0": [0, 0, 0]}
        an.setdefault("laser_charge", {})["scale"] = {"0.0": [0, 0, 0]}

# summon = rises up out of the ground, throws its arms out, roars, settles into the hover
summon = {"root": {"position": {"0.0": [0, -62, 0], "1.0": [0, HOVER + 4, 0], "1.4": [0, HOVER - 1, 0], "2.0": H(0)}},
          "torso": {"rotation": {"0.0": [25, 0, 0], "1.0": [-14, 0, 0], "1.4": [-18, 0, 0], "2.0": [0, 0, 0]}},
          "head": {"rotation": {"0.0": [30, 0, 0], "1.0": [-10, 0, 0], "1.4": [-30, 0, 0], "2.0": [0, 0, 0]}}}
sym(summon, "arm_r", "rotation", {"0.0": [-150, 0, -10], "1.0": [-20, 0, -60], "1.4": [-10, 0, -70], "2.0": [0, 0, -4]})
sym(summon, "forearm_r", "rotation", {"0.0": [-20, 0, 0], "1.4": [-30, 0, 0], "2.0": [-6, 0, 0]})
sym(summon, "leg_r", "rotation", {"0.0": [0, 0, 0], "1.0": [12, 0, -8], "2.0": [4, 0, -2]})
A["summon"] = (False, 2.0, summon)

# death = buckles, the glow fails, sinks and dissolves
death = {"root": {"position": {"0.0": H(0), "0.5": H(3), "1.6": [0, -10, 0]},
                  "scale": {"0.0": [1, 1, 1], "0.5": [1.04, 1.04, 1.04], "1.6": [0.05, 0.05, 0.05]}},
         "torso": {"rotation": {"0.0": [0, 0, 0], "0.5": [-16, 0, 0], "1.6": [50, 0, 10]}},
         "head": {"rotation": {"0.0": [0, 0, 0], "0.5": [-30, 0, 0], "1.6": [40, 20, 0]}}}
sym(death, "arm_r", "rotation", {"0.0": [0, 0, -4], "0.5": [-40, 0, -40], "1.6": [20, 0, -20]})
sym(death, "leg_r", "rotation", {"0.0": [4, 0, -2], "0.5": [-10, 0, -8], "1.6": [50, 0, -12]})
sym(death, "shin_r", "rotation", {"0.0": [8, 0, 0], "1.6": [60, 0, 0]})
A["death"] = (False, 1.6, death)

anim_file = {"format_version": "1.8.0", "animations": {}}
for name, (loop, length, bones_) in A.items():
    anim_file["animations"][f"animation.cybersigil_minion.{name}"] = {
        "loop": True if loop else "hold_on_last_frame", "animation_length": length, "bones": bones_}
json.dump(anim_file, open(f"{OUT}/cybersigil_minion.animation.json", "w"), indent=1)

# ================================ preview renderer ================================
def sample(keys, t):
    ts = sorted(keys, key=float)
    if t <= float(ts[0]):
        return keys[ts[0]]
    for a, b in zip(ts, ts[1:]):
        if float(a) <= t <= float(b):
            f = (t - float(a)) / (float(b) - float(a))
            f = f * f * (3 - 2 * f)                                   # smooth in/out for the preview
            return [keys[a][i] + (keys[b][i] - keys[a][i]) * f for i in range(3)]
    return keys[ts[-1]]


def transforms(anim, t):
    out = {}
    for b in BONES:
        ch = anim.get(b["name"], {})
        r = list(b.get("rotation", [0, 0, 0]))
        if "rotation" in ch:
            r = [r[i] + sample(ch["rotation"], t)[i] for i in range(3)]
        pos = sample(ch["position"], t) if "position" in ch else [0, 0, 0]
        sc = sample(ch["scale"], t) if "scale" in ch else [1, 1, 1]
        R = rot_mat(*r)
        R = [[R[i][j] * sc[j] for j in range(3)] for i in range(3)]
        pv = b["pivot"]
        lo = [pv[i] + pos[i] - ap(R, pv)[i] for i in range(3)]
        if "parent" in b:
            PM, Po = out[b["parent"]]
            out[b["name"]] = (mm(PM, R), [ap(PM, lo)[i] + Po[i] for i in range(3)])
        else:
            out[b["name"]] = (R, lo)
    return out


def face_quads(c):
    (x0, y0, z0), (w, h, d) = c["origin"], c["size"]
    x1, y1, z1 = x0 + w, y0 + h, z0 + d
    return {"north": ((x1, y1, z0), (-w, 0, 0), (0, -h, 0)), "south": ((x0, y1, z1), (w, 0, 0), (0, -h, 0)),
            "west": ((x0, y1, z0), (0, 0, d), (0, -h, 0)), "east": ((x1, y1, z1), (0, 0, -d), (0, -h, 0)),
            "up": ((x0, y1, z0), (w, 0, 0), (0, 0, d)), "down": ((x0, y0, z1), (w, 0, 0), (0, 0, -d))}


SHADE = {"up": 1.0, "down": 0.5, "north": 0.9, "south": 0.72, "east": 0.62, "west": 0.78}
GLOW = {MID, LIGHT, PALE, (255, 255, 255), (190, 150, 250), (180, 140, 250)}
SS = 2
TP = TEX.load()


def render(anim, t, yaw, size=(320, 400), dist=125, pitch=8, bg=(40, 38, 46), ref=False):
    W, Hh = size
    F = (Hh * SS / 2) / math.tan(math.radians(20))
    cy, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def cam(p):
        x, y, z = p[0], p[1] - 33, p[2]
        x, z = x * cy - z * sy_, x * sy_ + z * cy
        y, z = y * cp - z * sp_, y * sp_ + z * cp
        return (x, y, z - dist)

    def proj(v):
        return (W * SS / 2 + F * v[0] / -v[2], Hh * SS / 2 - F * v[1] / -v[2])

    tr = transforms(anim, t)
    quads = []
    for b in BONES:
        M, o = tr[b["name"]]
        for c in b["cubes"]:
            for f, (O, U, V) in face_quads(c).items():
                (ux, uy), (sw, sh) = c["uv"][f]["uv"], c["uv"][f]["uv_size"]
                CR = rot_mat(*c["rotation"]) if "rotation" in c else None
                cpv = c.get("pivot", [0, 0, 0])

                def local(i, j, O=O, U=U, V=V, sw=sw, sh=sh, CR=CR, cpv=cpv):
                    q = [O[n] + U[n] * i / sw + V[n] * j / sh for n in range(3)]
                    if CR:
                        q = [ap(CR, [q[n] - cpv[n] for n in range(3)])[n] + cpv[n] for n in range(3)]
                    return q

                world = lambda i, j: cam([ap(M, local(i, j))[k] + o[k] for k in range(3)])
                p00, p10, p01 = world(0, 0), world(sw, 0), world(0, sh)
                u = [p10[n] - p00[n] for n in range(3)]
                v = [p01[n] - p00[n] for n in range(3)]
                nrm = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
                cen = [p00[n] + (u[n] + v[n]) / 2 for n in range(3)]
                if sum(nrm[n] * -cen[n] for n in range(3)) <= 0:
                    continue
                texels = []
                for j in range(sh):
                    for i in range(sw):
                        col4 = TP[ux + i, uy + j]
                        if col4[3] < 128:
                            continue
                        col = col4[:3]
                        sh_ = 1.0 if col in GLOW else SHADE[f]          # sigils glow: unshaded
                        poly = [proj(world(a, bb)) for a, bb in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                        texels.append((poly, tuple(int(col[k] * sh_) for k in range(3))))
                quads.append((math.dist(cen, (0, 0, 0)), texels))
    img = Image.new("RGB", (W * SS, Hh * SS), bg)
    d = ImageDraw.Draw(img)
    g = [proj(cam((x, 0, z))) for x, z in ((-16, -10), (16, -10), (16, 10), (-16, 10))]
    d.ellipse([min(p[0] for p in g), min(p[1] for p in g), max(p[0] for p in g), max(p[1] for p in g)],
              fill=tuple(max(0, c - 14) for c in bg))
    if ref:
        d.polygon([proj(cam(p)) for p in ((22, 0, 4), (30, 0, 4), (30, 32, 4), (22, 32, 4))], fill=(92, 92, 104))
    for _, texels in sorted(quads, key=lambda q: -q[0]):
        for poly, col in texels:
            d.polygon(poly, fill=col, outline=col)
    return img.resize((W, Hh), Image.LANCZOS)


rest = {"root": {"position": {"0.0": H(0)}}, "laser_beam": {"scale": {"0.0": [0, 0, 0]}},
        "laser_charge": {"scale": {"0.0": [0, 0, 0]}}}
turn = Image.new("RGB", (4 * 320, 420), (40, 38, 46))
dt = ImageDraw.Draw(turn)
for k, (yaw, label) in enumerate(((150, "3/4"), (180, "Front  (grey bar = player height)"), (90, "Side"), (0, "Back"))):
    turn.paste(render(rest, 0, yaw, ref=(k == 1), dist=142), (k * 320, 0))
    dt.text((k * 320 + 10, 402), label, fill=(200, 180, 240))
turn.save(f"{OUT}/previews/minion_turnaround.png")

names = ["idle", "walk", "attack_3", "summon", "death"]
frames = []
for fi in range(30):
    t = fi / 10
    sheet = Image.new("RGB", (5 * 240, 320), (40, 38, 46))
    for k, n in enumerate(names):
        loop, length, an = A[n]
        tt = t % length if loop else min(t % (length + 0.8), length)
        sheet.paste(render(an, tt, 150, size=(240, 300), dist=140), (k * 240, 0))
        ImageDraw.Draw(sheet).text((k * 240 + 100, 302), n, fill=(200, 180, 240))
    frames.append(sheet)
frames[0].save(f"{OUT}/previews/minion_animations.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
print("done:", len(BONES), "bones,", sum(len(b["cubes"]) for b in BONES), "cubes,", len(REGIONS), "texture regions")

# combo preview: chained M1 > M2 > M3 plus each hit on its own
chain = [("attack_1", 0.75), ("attack_2", 0.8), ("attack_3", 1.3)]
total = sum(l for _, l in chain) + 0.5
frames = []
for fi in range(int(total * 10)):
    t = fi / 10
    sheet = Image.new("RGB", (4 * 240, 320), (40, 38, 46))
    acc, cur = 0, None
    for n, l in chain:
        if t < acc + l:
            cur = (n, t - acc)
            break
        acc += l
    cur = cur or ("attack_3", 1.3)
    sheet.paste(render(A[cur[0]][2], cur[1], 150, size=(240, 300), dist=140), (0, 0))
    ImageDraw.Draw(sheet).text((70, 302), "combo M1 > M2 > M3", fill=(200, 180, 240))
    for k, (n, l) in enumerate(chain):
        sheet.paste(render(A[n][2], min(t % (l + 0.5), l), 150, size=(240, 300), dist=140), ((k + 1) * 240, 0))
        ImageDraw.Draw(sheet).text(((k + 1) * 240 + 95, 302), f"M{k + 1}", fill=(200, 180, 240))
    frames.append(sheet)
frames[0].save(f"{OUT}/previews/minion_combo.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)

# laser preview: wide side-on shot so the whole beam fits
frames = [render(A["laser"][2], min(fi / 10, 4.0), 98, size=(760, 360), dist=290, pitch=6) for fi in range(42)]
frames[0].save(f"{OUT}/previews/minion_laser.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
frames[24].save(f"{OUT}/previews/minion_laser.png")
print("previews done")
