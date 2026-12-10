"""Cybersigil Minion: hovering entity ~2x player height, in Bedrock/GeckoLib format (opens in Blockbench).

Facing north (-z). Model is ~60px tall (player is 32px) and hovers 6px off the ground via the root bone.
Outputs (in ./minion_pack/):
  cybersigil_minion.geo.json        -> assets/yourmod/geo/
  cybersigil_minion.animation.json  -> assets/yourmod/animations/
  cybersigil_minion.png             -> assets/yourmod/textures/entity/
  previews/minion_turnaround.png, previews/minion_animations.gif
"""
import json, math, os
from PIL import Image, ImageDraw

OUT = "minion_pack"
os.makedirs(f"{OUT}/previews", exist_ok=True)

# ================================ texture (64x64) ================================
D0, D1, D2 = (18, 16, 22), (27, 23, 36), (38, 30, 54)
MID, LIGHT, PALE = (98, 74, 150), (169, 139, 224), (232, 226, 242)
tex = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
SW = {}


def swatch(key, x, y, w, h, fn):
    SW[key] = (x, y, w, h)
    for j in range(h):
        for i in range(w):
            tex.putpixel((x + i, y + j), fn(i, j) + (255,))


def base(i, j):
    return D1 if (i * 7 + j * 5) % 9 == 0 else (D2 if (i * 3 + j * 11) % 23 == 0 else D0)


def head_front(i, j):
    c = 5.5
    di, dj = abs(i - c), abs(j - c)
    if di < 1 and dj < 1:
        return D0                                           # dark heart of the star
    if (di < 1 and dj < 4.6) or (dj < 1 and di < 4.6):
        return LIGHT if max(di, dj) < 3.6 else MID           # four star points
    if 1 <= di <= 2 and 1 <= dj <= 2 and di == dj:
        return MID
    if j == 0 and 3 <= i <= 8:
        return MID
    return base(i, j)


def head_top(i, j):
    if (i in (5, 6) and j not in (3, 8)) or (j in (5, 6) and i not in (3, 8)):
        return MID if (i + j) % 5 else LIGHT
    return base(i, j)


def head_side(i, j):
    if (i == 2 and 1 <= j <= 6) or (i == 3 + (j - 7) and 7 <= j <= 9):
        return MID
    return base(i, j)


def head_back(i, j):
    if abs(i - 5.5) + abs(j - 6.5) in (2, 3):
        return MID
    return base(i, j)


def chest_front(i, j):
    if (j <= 3 and (i == 1 + j or i == 8 - j)) or (i in (4, 5) and j >= 3):
        return LIGHT
    if (j <= 3 and (i == 2 + j or i == 7 - j)):
        return MID
    return base(i, j)


def chest_back(i, j):
    d = abs(i - 4.5) + abs(j - 3.5)
    if d in (2, 3):
        return LIGHT if d == 3 else MID
    return base(i, j)


def waist_front(i, j):
    return MID if i == 2 and j <= 6 else base(i, j)


def forearm(i, j):
    if j == 13:
        return PALE
    if j in (2, 3, 11, 12) or (i == 0 and 3 <= j <= 12):
        return LIGHT
    if j == 7:
        return MID
    return base(i, j)


def upper_arm(i, j):
    if j <= 1:
        return MID
    if i == 1 and 4 <= j <= 6:
        return MID
    return base(i, j)


def leg(i, j):
    if j >= 8:
        return LIGHT if j == 8 else PALE
    return MID if j == 0 else base(i, j)


swatch("head_front", 0, 0, 12, 12, head_front)
swatch("head_side", 12, 0, 12, 12, head_side)
swatch("head_top", 24, 0, 12, 12, head_top)
swatch("head_back", 36, 0, 12, 12, head_back)
swatch("dark", 48, 0, 16, 16, base)
swatch("chest_front", 0, 12, 10, 8, chest_front)
swatch("chest_back", 10, 12, 10, 8, chest_back)
swatch("waist_front", 20, 12, 5, 9, waist_front)
swatch("forearm", 25, 12, 4, 14, forearm)
swatch("upper_arm", 29, 12, 3, 10, upper_arm)
swatch("leg", 32, 12, 2, 10, leg)
swatch("tip", 34, 12, 4, 4, lambda i, j: PALE if j == 0 else LIGHT)
swatch("horn", 38, 12, 2, 4, lambda i, j: LIGHT if j == 0 else (D2 if i == 0 else D0))
swatch("nail", 40, 12, 2, 4, lambda i, j: MID if (i == 0 and j % 2 == 0) else D0)
swatch("nail_tip", 42, 12, 1, 4, lambda i, j: LIGHT if j == 3 else (MID if j == 2 else D0))
tex.save(f"{OUT}/cybersigil_minion.png")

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


def cube(b, origin, size, faces=None, default="dark"):
    faces = faces or {}
    w, h, d = size
    dims = {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h), "up": (w, d), "down": (w, d)}
    uv = {}
    for f, (fw, fh) in dims.items():
        x, y, sw, sh = SW[faces.get(f, default)]
        if faces.get(f, default) == "dark":
            sw, sh = max(1, min(16, round(fw))), max(1, min(16, round(fh)))
        uv[f] = {"uv": [x, y], "uv_size": [sw, sh]}
    b["cubes"].append({"origin": origin, "size": size, "uv": uv})


def _brot(rx_, ry_, rz_):
    """Bedrock-style euler rotation matrix (X, Y inverted vs right-handed; X then Y then Z)."""
    ax, ay, az = math.radians(-rx_), math.radians(-ry_), math.radians(rz_)
    X = [[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]]
    Y = [[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]]
    Z = [[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]
    mm = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mm(Z, mm(Y, X))


def mx(origin, size):
    return [-(origin[0] + size[0]), origin[1], origin[2]]


root = bone("root", None, [0, 0, 0])
hips = bone("hips", "root", [0, 20, 0])
cube(hips, [-3.5, 19, -2], [7, 4, 4])
torso = bone("torso", "hips", [0, 22, 0])
cube(torso, [-2.5, 22, -1.5], [5, 9, 3], {"north": "waist_front"})
cube(torso, [-5, 30, -3], [10, 8, 6], {"north": "chest_front", "south": "chest_back"})
for o, s in (([-7, 35, -2.5], [3, 3, 5]),):
    cube(torso, o, s, {"up": "upper_arm"})
    cube(torso, mx(o, s), s, {"up": "upper_arm"})
neck = bone("neck", "torso", [0, 38, 0])
cube(neck, [-1.5, 38, -1.5], [3, 2, 3])
head = bone("head", "neck", [0, 40, 0])
cube(head, [-6, 40, -6], [12, 12, 12],
     {"north": "head_front", "south": "head_back", "east": "head_side", "west": "head_side", "up": "head_top"})
for side, sx in (("r", -1), ("l", 1)):
    hb = bone(f"horn_{side}", "head", [sx * 4, 52, 0])
    parts = [([-5, 52, -1], [2, 3, 2]), ([-8, 54, -1], [3, 2, 2]), ([-8, 56, -1], [2, 4, 2])]
    for k, (o, s) in enumerate(parts):
        o = o if sx < 0 else mx(o, s)
        cube(hb, o, s, {"up": "horn", "north": "horn", "south": "horn", "east": "horn", "west": "horn"} if k == 2 else None)
for side, sx in (("r", -1), ("l", 1)):
    flip = (lambda o, s: o) if sx < 0 else mx
    arm = bone(f"arm_{side}", "torso", [sx * 6, 36, 0], [0, 0, sx * 8])
    cube(arm, flip([-8, 26, -1.5], [3, 10, 3]), [3, 10, 3],
         {f: "upper_arm" for f in ("north", "south", "east", "west")})
    fore = bone(f"forearm_{side}", f"arm_{side}", [sx * 6.5, 26, 0], [-8, 0, 0])
    cube(fore, flip([-9, 12, -2], [4, 14, 4]), [4, 14, 4],
         {"north": "forearm", "south": "forearm", "east": "forearm", "west": "forearm", "down": "tip"})
    # sharp hooked nails: 3 tapering segments each, every segment bending further forward
    for (cx, cz, splay, curl, scale) in ((-8.6, -1.4, -10, 1.0, 1.0), (-7.0, -1.6, 0, 1.0, 1.1),
                                         (-5.4, -1.4, 10, 1.0, 1.0), (-7.0, 1.6, 0, 1.0, 0.75)):
        joint = [sx * -cx if sx > 0 else cx, 12.2, cz]
        for k, (w, ln, bend) in enumerate(((1.2, 3.2, 12), (0.8, 3.0, 32), (0.4, 2.6, 58))):
            ln *= scale
            rx_, rz_ = curl * bend, (splay if sx < 0 else -splay)
            c = {"origin": [joint[0] - w / 2, joint[1] - ln, joint[2] - w / 2], "size": [w, ln, w],
                 "pivot": list(joint), "rotation": [rx_, 0, rz_]}
            mat = "nail_tip" if k == 2 else "nail"
            fore["cubes"].append(c)
            dims = {"north": (w, ln), "south": (w, ln), "east": (w, ln), "west": (w, ln), "up": (w, w), "down": (w, w)}
            c["uv"] = {f: {"uv": list(SW[mat][:2]), "uv_size": list(SW[mat][2:])} for f in dims}
            d = _brot(rx_, 0, rz_)
            step = [sum(d[i][j] * v for j, v in enumerate((0, -ln, 0))) for i in range(3)]
            joint = [joint[i] + step[i] * 0.92 for i in range(3)]    # slight overlap so segments stay joined
    lg = bone(f"leg_{side}", "hips", [sx * 2, 20, 0], [0, 0, sx * 6])
    cube(lg, flip([-3.5, 10, -1.5], [3, 10, 3]), [3, 10, 3])
    shin = bone(f"shin_{side}", f"leg_{side}", [sx * 2, 10, 0], [10, 0, 0])
    cube(shin, flip([-3, 0, -1], [2, 10, 2]), [2, 10, 2],
         {f: "leg" for f in ("north", "south", "east", "west")} | {"down": "tip"})

geo = {"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.cybersigil_minion", "texture_width": 64, "texture_height": 64,
                    "visible_bounds_width": 4, "visible_bounds_height": 5, "visible_bounds_offset": [0, 2, 0]},
    "bones": BONES}]}
json.dump(geo, open(f"{OUT}/cybersigil_minion.geo.json", "w"), indent=1)

# ================================ animations ================================
# Conventions (Bedrock / GeckoLib): limbs X negative = swing forward; torso/head X positive = lean/nod forward.


def mirror_z(keys):
    return {t: [v[0], -v[1], -v[2]] for t, v in keys.items()}


def sym(anim, bone_r, channel, keys, phase_shift=None):
    anim.setdefault(bone_r, {})[channel] = keys
    other = bone_r[:-1] + "l"
    anim.setdefault(other, {})[channel] = phase_shift or mirror_z(keys)


A = {}
# ---- idle: slow hover bob, breathing sway
idle = {"root": {"position": {"0.0": [0, 6, 0], "1.2": [0, 8, 0], "2.4": [0, 6, 0]}},
        "torso": {"rotation": {"0.0": [2, 0, 0], "1.2": [5, 0, 0], "2.4": [2, 0, 0]}},
        "head": {"rotation": {"0.0": [0, 0, 0], "0.8": [3, 5, 0], "1.6": [3, -5, 0], "2.4": [0, 0, 0]}}}
sym(idle, "arm_r", "rotation", {"0.0": [0, 0, -8], "1.2": [-6, 0, -11], "2.4": [0, 0, -8]})
sym(idle, "forearm_r", "rotation", {"0.0": [-8, 0, 0], "1.2": [-16, 0, 0], "2.4": [-8, 0, 0]})
sym(idle, "leg_r", "rotation", {"0.0": [6, 0, -6], "1.2": [12, 0, -8], "2.4": [6, 0, -6]})
sym(idle, "shin_r", "rotation", {"0.0": [10, 0, 0], "1.2": [18, 0, 0], "2.4": [10, 0, 0]})
A["idle"] = (True, 2.4, idle)

# ---- move: glides forward leaning in, limbs trailing and swaying
move = {"root": {"position": {"0.0": [0, 7, 0], "0.6": [0, 9, 0], "1.2": [0, 7, 0]}},
        "torso": {"rotation": {"0.0": [16, 0, -4], "0.6": [20, 0, 4], "1.2": [16, 0, -4]}},
        "head": {"rotation": {"0.0": [-14, 0, 3], "0.6": [-16, 0, -3], "1.2": [-14, 0, 3]}}}
move["arm_r"] = {"rotation": {"0.0": [22, 0, -10], "0.6": [36, 0, -14], "1.2": [22, 0, -10]}}
move["arm_l"] = {"rotation": {"0.0": [36, 0, 14], "0.6": [22, 0, 10], "1.2": [36, 0, 14]}}
sym(move, "forearm_r", "rotation", {"0.0": [-12, 0, 0], "0.6": [-20, 0, 0], "1.2": [-12, 0, 0]})
move["leg_r"] = {"rotation": {"0.0": [28, 0, -6], "0.6": [44, 0, -8], "1.2": [28, 0, -6]}}
move["leg_l"] = {"rotation": {"0.0": [44, 0, 8], "0.6": [28, 0, 6], "1.2": [44, 0, 8]}}
sym(move, "shin_r", "rotation", {"0.0": [24, 0, 0], "0.6": [34, 0, 0], "1.2": [24, 0, 0]})
A["move"] = (True, 1.2, move)

# ---- attack: rears back, raises both claws overhead, slams them down
attack = {"root": {"position": {"0.0": [0, 6, 0], "0.35": [0, 10, 2], "0.5": [0, 4, -5], "0.9": [0, 6, 0]}},
          "torso": {"rotation": {"0.0": [2, 0, 0], "0.35": [-14, 0, 0], "0.5": [28, 0, 0], "0.9": [2, 0, 0]}},
          "head": {"rotation": {"0.0": [0, 0, 0], "0.35": [-18, 0, 0], "0.5": [16, 0, 0], "0.9": [0, 0, 0]}}}
sym(attack, "arm_r", "rotation", {"0.0": [0, 0, -8], "0.35": [-160, 0, -18], "0.5": [-45, 0, -4], "0.9": [0, 0, -8]})
sym(attack, "forearm_r", "rotation", {"0.0": [-8, 0, 0], "0.35": [-40, 0, 0], "0.5": [-4, 0, 0], "0.9": [-8, 0, 0]})
sym(attack, "leg_r", "rotation", {"0.0": [6, 0, -6], "0.35": [-10, 0, -10], "0.5": [24, 0, -6], "0.9": [6, 0, -6]})
A["attack"] = (False, 0.9, attack)

# ---- summon: rises out of the ground spinning, arms flung wide, then settles
summon = {"root": {"position": {"0.0": [0, -36, 0], "0.8": [0, 12, 0], "1.2": [0, 5, 0], "1.6": [0, 6, 0]},
                   "rotation": {"0.0": [0, -180, 0], "0.8": [0, 0, 0]},
                   "scale": {"0.0": [0.3, 0.3, 0.3], "0.8": [1.08, 1.08, 1.08], "1.2": [1, 1, 1]}},
          "torso": {"rotation": {"0.0": [30, 0, 0], "0.8": [-16, 0, 0], "1.2": [6, 0, 0], "1.6": [2, 0, 0]}},
          "head": {"rotation": {"0.0": [35, 0, 0], "0.9": [-24, 0, 0], "1.6": [0, 0, 0]}}}
sym(summon, "arm_r", "rotation", {"0.0": [0, 0, -5], "0.8": [-20, 0, -75], "1.2": [0, 0, -12], "1.6": [0, 0, -8]})
sym(summon, "forearm_r", "rotation", {"0.0": [-60, 0, 0], "0.8": [-10, 0, 0], "1.6": [-8, 0, 0]})
sym(summon, "leg_r", "rotation", {"0.0": [40, 0, -20], "0.8": [0, 0, -14], "1.6": [6, 0, -6]})
A["summon"] = (False, 1.6, summon)

# ---- death: limbs go limp, sinks and shrinks into nothing
death = {"root": {"position": {"0.0": [0, 6, 0], "0.6": [0, 9, 0], "1.4": [0, -4, 0]},
                  "scale": {"0.0": [1, 1, 1], "0.6": [1.05, 1.05, 1.05], "1.4": [0.05, 0.05, 0.05]}},
         "torso": {"rotation": {"0.0": [2, 0, 0], "0.6": [-12, 0, 0], "1.4": [45, 0, 0]}},
         "head": {"rotation": {"0.0": [0, 0, 0], "0.6": [-25, 0, 8], "1.4": [35, 0, 15]}}}
sym(death, "arm_r", "rotation", {"0.0": [0, 0, -8], "0.6": [-30, 0, -45], "1.4": [10, 0, -25]})
sym(death, "leg_r", "rotation", {"0.0": [6, 0, -6], "1.4": [30, 0, -20]})
A["death"] = (False, 1.4, death)

anim_file = {"format_version": "1.8.0", "animations": {}}
for name, (loop, length, bones_) in A.items():
    entry = {"animation_length": length, "bones": bones_}
    entry["loop"] = True if loop else "hold_on_last_frame"
    anim_file["animations"][f"animation.cybersigil_minion.{name}"] = entry
json.dump(anim_file, open(f"{OUT}/cybersigil_minion.animation.json", "w"), indent=1)

# ================================ preview renderer ================================
def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot_mat(rx_, ry_, rz_):
    """Bedrock-style euler (degrees): X and Y are inverted vs right-handed, applied X then Y then Z."""
    ax, ay, az = math.radians(-rx_), math.radians(-ry_), math.radians(rz_)
    X = [[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]]
    Y = [[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]]
    Z = [[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]
    return mat_mul(Z, mat_mul(Y, X))


def apply(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def sample(keys, t):
    ts = sorted(keys, key=float)
    if t <= float(ts[0]):
        return keys[ts[0]]
    for a, b in zip(ts, ts[1:]):
        if float(a) <= t <= float(b):
            f = (t - float(a)) / (float(b) - float(a))
            return [keys[a][i] + (keys[b][i] - keys[a][i]) * f for i in range(3)]
    return keys[ts[-1]]


BY = {b["name"]: b for b in BONES}


def pose_transforms(anim, t):
    """World transform (M, offset) per bone: p_world = M p + o."""
    out = {}
    for b in BONES:                                   # parents come first in BONES
        ch = anim.get(b["name"], {}) if anim else {}
        r = list(b.get("rotation", [0, 0, 0]))
        if "rotation" in ch:
            r = [r[i] + sample(ch["rotation"], t)[i] for i in range(3)]
        pos = sample(ch["position"], t) if "position" in ch else [0, 0, 0]
        sc = sample(ch["scale"], t) if "scale" in ch else [1, 1, 1]
        R = rot_mat(*r)
        R = [[R[i][j] * sc[j] for j in range(3)] for i in range(3)]
        pv = b["pivot"]
        # local: p -> R (p - pivot) + pivot + pos
        lo = [pv[i] + pos[i] - apply(R, pv)[i] for i in range(3)]
        if "parent" in b:
            PM, Po = out[b["parent"]]
            M = mat_mul(PM, R)
            o = [apply(PM, lo)[i] + Po[i] for i in range(3)]
        else:
            M, o = R, lo
        out[b["name"]] = (M, o)
    return out


def face_quads(c):
    (x0, y0, z0), (w, h, d) = c["origin"], c["size"]
    x1, y1, z1 = x0 + w, y0 + h, z0 + d
    return {"north": ((x1, y1, z0), (-w, 0, 0), (0, -h, 0)), "south": ((x0, y1, z1), (w, 0, 0), (0, -h, 0)),
            "west": ((x0, y1, z0), (0, 0, d), (0, -h, 0)), "east": ((x1, y1, z1), (0, 0, -d), (0, -h, 0)),
            "up": ((x0, y1, z0), (w, 0, 0), (0, 0, d)), "down": ((x0, y0, z1), (w, 0, 0), (0, 0, -d))}


SHADE = {"up": 1.0, "down": 0.5, "north": 0.85, "south": 0.7, "east": 0.6, "west": 0.75}
SS = 2


def render(anim, t, yaw, size=(320, 400), dist=118, pitch=10, bg=(52, 50, 58), ref=False):
    W, H = size
    F = (H * SS / 2) / math.tan(math.radians(20))
    cy, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def cam(p):
        x, y, z = p[0], p[1] - 34, p[2]
        x, z = x * cy - z * sy_, x * sy_ + z * cy             # turn model to face the camera
        y, z = y * cp - z * sp_, y * sp_ + z * cp
        return (x, y, z - dist)

    def proj(v):
        return (W * SS / 2 + F * v[0] / -v[2], H * SS / 2 - F * v[1] / -v[2])

    tr = pose_transforms(anim, t)
    quads = []
    for b in BONES:
        M, o = tr[b["name"]]
        for c in b["cubes"]:
            for f, (O, U, V) in face_quads(c).items():
                spec = c["uv"][f]
                (ux, uy), (sw, sh) = spec["uv"], spec["uv_size"]
                crop = tex.crop((ux, uy, ux + sw, uy + sh))
                CR = rot_mat(*c["rotation"]) if "rotation" in c else None
                cpv = c.get("pivot", [0, 0, 0])

                def local(i, j, O=O, U=U, V=V, sw=sw, sh=sh, CR=CR, cpv=cpv):
                    q = [O[n] + U[n] * i / sw + V[n] * j / sh for n in range(3)]
                    if CR:
                        q = [apply(CR, [q[n] - cpv[n] for n in range(3)])[n] + cpv[n] for n in range(3)]
                    return q

                world = lambda i, j: cam([apply(M, local(i, j))[k] + o[k] for k in range(3)])
                p00, p10, p01 = world(0, 0), world(sw, 0), world(0, sh)
                u = [p10[n] - p00[n] for n in range(3)]
                v = [p01[n] - p00[n] for n in range(3)]
                nrm = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
                cen = [p00[n] + (u[n] + v[n]) / 2 for n in range(3)]
                if sum(nrm[n] * -cen[n] for n in range(3)) <= 0:
                    continue
                px, texels = crop.load(), []
                for j in range(sh):
                    for i in range(sw):
                        col = px[i, j]
                        poly = [proj(world(a, bb)) for a, bb in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                        texels.append((poly, tuple(int(col[k] * SHADE[f]) for k in range(3))))
                quads.append((math.dist(cen, (0, 0, 0)), texels))
    img = Image.new("RGB", (W * SS, H * SS), bg)
    d = ImageDraw.Draw(img)
    gy = [proj(cam((x, 0, z))) for x, z in ((-14, -9), (14, -9), (14, 9), (-14, 9))]
    d.ellipse([min(p[0] for p in gy), min(p[1] for p in gy), max(p[0] for p in gy), max(p[1] for p in gy)],
              fill=tuple(max(0, c - 18) for c in bg))         # ground shadow shows the hover gap
    if ref:                                                   # 32px-tall player-sized reference block
        pts = [proj(cam(p)) for p in ((-30, 0, 0), (-22, 0, 0), (-22, 32, 0), (-30, 32, 0))]
        d.polygon(pts, fill=(95, 95, 105))
    for _, texels in sorted(quads, key=lambda q: -q[0]):
        for poly, col in texels:
            d.polygon(poly, fill=col, outline=col)
    return img.resize((W, H), Image.LANCZOS)


# turnaround (rest pose hovering) with a player-height reference
rest = {"root": {"position": {"0.0": [0, 6, 0]}}}
turn = Image.new("RGB", (4 * 320, 400), (52, 50, 58))
for k, yaw in enumerate((145, 180, 90, 0)):
    turn.paste(render(rest, 0, yaw, ref=(k == 1)), (k * 320, 0))
dt = ImageDraw.Draw(turn)
for k, label in enumerate(("3/4", "Front (grey bar = player height)", "Side", "Back")):
    dt.text((k * 320 + 10, 380), label, fill=(200, 190, 230))
turn.save(f"{OUT}/previews/minion_turnaround.png")

# animation sheet GIF: four panels playing together
names = ["idle", "move", "attack", "summon", "death"]
frames = []
for fi in range(30):
    t = fi / 10
    sheet = Image.new("RGB", (5 * 240, 320), (52, 50, 58))
    for k, n in enumerate(names):
        loop, length, an = A[n]
        tt = t % length if loop else min(t % (length + 0.6), length)
        panel = render(an, tt, 150, size=(240, 300), dist=125)
        sheet.paste(panel, (k * 240, 0))
        ImageDraw.Draw(sheet).text((k * 240 + 100, 302), n, fill=(200, 190, 230))
    frames.append(sheet)
frames[0].save(f"{OUT}/previews/minion_animations.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
print("done:", len(BONES), "bones,", sum(len(b["cubes"]) for b in BONES), "cubes")
