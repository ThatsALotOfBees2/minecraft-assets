"""Sunglasses Cat: simple Minecraft-style entity with a :3 face (Bedrock/GeckoLib format, ~2 blocks tall).
Outputs in ./cat_pack/: sunglasses_cat.geo.json, .animation.json, .png, previews/
"""
import json, math, os, random
from PIL import Image, ImageDraw

OUT = "cat_pack"
os.makedirs(f"{OUT}/previews", exist_ok=True)

FUR, FUR2, FUR3 = (240, 238, 248), (231, 228, 242), (212, 208, 232)
PINK, BLUSH = (232, 160, 190), (246, 192, 212)
LINE, TONGUE = (78, 56, 88), (222, 120, 155)
LENS, LENS_HI, SHINE = (32, 36, 64), (82, 88, 134), (190, 196, 235)

# ---------- texture ----------
TEX = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
cursor = [0, 0, 0]          # x, y, shelf height


def paint(kind, w, h, rng):
    img = Image.new("RGBA", (w, h))
    p = img.load()
    for y in range(h):
        for x in range(w):
            if kind in ("lens", "lens_top"):
                c = LENS_HI if kind == "lens_top" else LENS
            else:
                r = rng.random()
                c = FUR2 if r < 0.16 else FUR
                if kind == "under" or (kind in ("fur", "paw") and y >= h - 2 and h > 3):
                    c = FUR3 if r < 0.5 else FUR2
            p[x, y] = c + (255,)

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            p[x, y] = c + (255,)

    if kind == "face":                       # 16 x 13, glasses sit over rows 3-7
        for x in (7, 8):
            put(x, 8, PINK)                  # nose
        for x, y in ((4, 9), (5, 10), (6, 10), (7, 9), (8, 9), (9, 10), (10, 10), (11, 9)):   # the :3 mouth
            put(x, y, LINE)
        for x, y in ((1, 8), (2, 8), (1, 9), (2, 9), (13, 8), (14, 8), (13, 9), (14, 9)):
            put(x, y, BLUSH)
    elif kind == "ear":                      # pink inner ear
        for y in range(1, h):
            for x in range(1, w - 1):
                put(x, y, PINK)
    elif kind == "paw":                      # toe lines
        for x in (1, w - 2):
            put(x, h - 1, (176, 170, 204))
    elif kind == "lens_front":
        for y in range(h):
            for x in range(w):
                put(x, y, LENS)
        put(0, 0, SHINE)
        put(1, 0, LENS_HI)
        put(0, 1, LENS_HI)
    return img


def region(kind, w, h, seed):
    x, y, row = cursor
    if x + w > TEX.width:
        x, y, row = 0, y + row, 0
    assert y + h <= TEX.height, "texture full"
    TEX.paste(paint(kind, w, h, random.Random(seed)), (x, y))
    cursor[:] = [x + w, y, max(row, h)]
    return [x, y]


# ---------- geometry ----------
BONES = []
FACES = ("north", "south", "east", "west", "up", "down")


def bone(name, parent, pivot):
    b = {"name": name, "pivot": pivot, "cubes": []}
    if parent:
        b["parent"] = parent
    BONES.append(b)
    return b


def cube(b, origin, size, default="fur", **kinds):
    w, h, d = size
    dims = {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h), "up": (w, d), "down": (w, d)}
    uv = {}
    for f in FACES:
        fw, fh = dims[f]
        kind = kinds.get(f, "under" if f == "down" and default == "fur" else default)
        uv[f] = {"uv": region(kind, fw, fh, len(b["cubes"]) * 7 + len(BONES) * 31 + FACES.index(f)),
                 "uv_size": [fw, fh]}
    b["cubes"].append({"origin": origin, "size": size, "uv": uv})


root = bone("root", None, [0, 0, 0])
body = bone("body", "root", [0, 11, 2])
cube(body, [-6, 6, -5], [12, 10, 14])

head = bone("head", "body", [0, 14, -5])
cube(head, [-8, 11, -13], [16, 13, 11], north="face")
cube(head, [-9, 12, -11], [1, 5, 7])                       # cheek fluff
cube(head, [8, 12, -11], [1, 5, 7])
cube(head, [-3, 24, -11], [6, 1, 6])                       # head tuft

for name, sx in (("ear_r", -1), ("ear_l", 1)):
    ear = bone(name, "head", [sx * 5, 24, -9])
    cube(ear, [-8 if sx < 0 else 3, 24, -10], [5, 3, 2], north="ear")
    cube(ear, [-8 if sx < 0 else 5, 27, -10], [3, 2, 2], north="ear")
    cube(ear, [-8 if sx < 0 else 7, 29, -10], [1, 1, 2])

glasses = bone("glasses", "head", [0, 19, -13])
for x0 in (-8, 2):                                         # each lens: rounded shape from 3 boxes
    cube(glasses, [x0 + 1, 16, -14], [4, 5, 1], "lens", north="lens_front", up="lens_top")
    cube(glasses, [x0, 17, -14], [1, 3, 1], "lens", up="lens_top")
    cube(glasses, [x0 + 5, 17, -14], [1, 3, 1], "lens", up="lens_top")
cube(glasses, [-2, 19, -14], [4, 1, 1], "lens")            # bridge

tail = bone("tail", "body", [0, 13, 9])
cube(tail, [-2, 11, 9], [4, 5, 4])
tail2 = bone("tail2", "tail", [0, 15, 12])
cube(tail2, [-3, 14, 11], [6, 7, 5])
tail3 = bone("tail3", "tail2", [0, 21, 13])
cube(tail3, [-3.5, 21, 10], [7, 5, 6])
cube(tail3, [-2, 26, 11], [4, 2, 4])

for name, x0, z0 in (("leg_front_r", -5.5, -5), ("leg_front_l", 1.5, -5),
                     ("leg_back_r", -5.5, 5), ("leg_back_l", 1.5, 5)):
    leg = bone(name, "root", [x0 + 2, 7, z0 + 2])
    cube(leg, [x0, 0, z0], [4, 7, 4], north="paw")

# ---------- animations ----------
idle = {
    "body": {"position": {"0.0": [0, 0, 0], "1.0": [0, 0.4, 0], "2.0": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 0, 5], "1.0": [0, 0, 0], "1.5": [0, 0, -5], "2.0": [0, 0, 0]}},
    "tail": {"rotation": {"0.0": [0, -12, 0], "1.0": [0, 12, 0], "2.0": [0, -12, 0]}},
    "tail2": {"rotation": {"0.0": [0, 0, -8], "1.0": [0, 0, 8], "2.0": [0, 0, -8]}},
    "tail3": {"rotation": {"0.0": [-6, 0, -10], "1.0": [6, 0, 10], "2.0": [-6, 0, -10]}},
    "ear_r": {"rotation": {"0.0": [0, 0, 0], "1.3": [0, 0, 0], "1.4": [0, 0, -14], "1.5": [0, 0, 0], "2.0": [0, 0, 0]}},
}
walk = {
    "body": {"position": {"0.0": [0, 0, 0], "0.2": [0, 0.8, 0], "0.4": [0, 0, 0], "0.6": [0, 0.8, 0], "0.8": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 4], "0.4": [0, 0, -4], "0.8": [0, 0, 4]}},
    "tail": {"rotation": {"0.0": [8, -16, 0], "0.4": [8, 16, 0], "0.8": [8, -16, 0]}},
    "tail3": {"rotation": {"0.0": [0, 0, -12], "0.4": [0, 0, 12], "0.8": [0, 0, -12]}},
}
for name, sign in (("leg_front_r", 1), ("leg_back_l", 1), ("leg_front_l", -1), ("leg_back_r", -1)):
    walk[name] = {"rotation": {"0.0": [28 * sign, 0, 0], "0.4": [-28 * sign, 0, 0], "0.8": [28 * sign, 0, 0]}}
ANIMS = {"idle": (2.0, idle), "walk": (0.8, walk)}

# ---------- export ----------
TEX.save(f"{OUT}/sunglasses_cat.png")
json.dump({"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.sunglasses_cat", "texture_width": 128, "texture_height": 128,
                    "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1, 0]},
    "bones": BONES}]}, open(f"{OUT}/sunglasses_cat.geo.json", "w"), indent=1)
json.dump({"format_version": "1.8.0", "animations": {
    f"animation.sunglasses_cat.{n}": {"loop": True, "animation_length": length, "bones": a}
    for n, (length, a) in ANIMS.items()}}, open(f"{OUT}/sunglasses_cat.animation.json", "w"), indent=1)


# ---------- preview renderer ----------
def sample(keys, t):
    ts = sorted(keys, key=float)
    for a, b in zip(ts, ts[1:]):
        if float(a) <= t <= float(b):
            k = (t - float(a)) / (float(b) - float(a))
            return [keys[a][i] + (keys[b][i] - keys[a][i]) * k for i in range(3)]
    return keys[ts[-1]]


def rotate(p, r):
    """Bedrock euler: X and Y inverted vs right-handed; applied X, then Y, then Z."""
    x, y, z = p
    ax, ay, az = math.radians(-r[0]), math.radians(-r[1]), math.radians(r[2])
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return [x, y, z]


BY_NAME = {b["name"]: b for b in BONES}


def place(name, p, anim, t, direction=False):
    while name:
        b = BY_NAME[name]
        a = anim.get(name, {})
        r = sample(a["rotation"], t) if "rotation" in a else [0, 0, 0]
        if direction:
            p = rotate(p, r)
        else:
            o = sample(a["position"], t) if "position" in a else [0, 0, 0]
            q = rotate([p[i] - b["pivot"][i] for i in range(3)], r)
            p = [q[i] + b["pivot"][i] + o[i] for i in range(3)]
        name = b.get("parent")
    return p


NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}
SHADE = {"north": 0.96, "south": 0.84, "east": 0.86, "west": 0.86, "up": 1.0, "down": 0.7}


def corners(c):
    """face -> (top-left corner, u edge, v edge) as seen from outside"""
    (x, y, z), (w, h, d) = c["origin"], c["size"]
    X1, Y1, Z1 = x + w, y + h, z + d
    return {"north": ((X1, Y1, z), (-w, 0, 0), (0, -h, 0)), "south": ((x, Y1, Z1), (w, 0, 0), (0, -h, 0)),
            "east": ((X1, Y1, Z1), (0, 0, -d), (0, -h, 0)), "west": ((x, Y1, z), (0, 0, d), (0, -h, 0)),
            "up": ((X1, Y1, z), (-w, 0, 0), (0, 0, d)), "down": ((x, y, Z1), (w, 0, 0), (0, 0, -d))}


TP = TEX.load()


def render(anim, t, yaw, size=(320, 320), dist=100, pitch=12, bg=(58, 54, 74), SS=2):
    W, H = size[0] * SS, size[1] * SS
    F = (H / 2) / math.tan(math.radians(20))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def turn(p):
        x, y, z = p
        x, z = x * cy - z * sy, x * sy + z * cy
        y, z = y * cp - z * sp, y * sp + z * cp
        return x, y, z

    def cam(p):
        x, y, z = turn((p[0], p[1] - 15, p[2]))
        return x, y, z - dist

    def proj(v):
        return (W / 2 + F * v[0] / -v[2], H / 2 - F * v[1] / -v[2])

    polys = []
    for b in BONES:
        for c in b["cubes"]:
            for f, (O, U, V) in corners(c).items():
                (ux, uy), (tw, th) = c["uv"][f]["uv"], c["uv"][f]["uv_size"]
                at = lambda i, j: cam(place(b["name"], [O[n] + U[n] * i / tw + V[n] * j / th for n in range(3)],
                                            anim, t))
                n_ = turn(place(b["name"], list(NORMALS[f]), anim, t, direction=True))
                mid = at(tw / 2, th / 2)
                if sum(n_[k] * -mid[k] for k in range(3)) <= 0:
                    continue
                grid = [[at(i, j) for i in range(tw + 1)] for j in range(th + 1)]
                for j in range(th):
                    for i in range(tw):
                        quad = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                        col = TP[ux + i, uy + j]
                        depth = sum(math.dist(q, (0, 0, 0)) for q in quad) / 4
                        polys.append((depth, [proj(q) for q in quad], tuple(int(col[k] * SHADE[f]) for k in range(3))))
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    g = [proj(cam((x, 0, z))) for x, z in ((-11, -12), (11, -12), (11, 13), (-11, 13))]
    d.ellipse([min(p[0] for p in g), min(p[1] for p in g), max(p[0] for p in g), max(p[1] for p in g)],
              fill=tuple(c - 14 for c in bg))
    for _, poly, col in sorted(polys, key=lambda q: -q[0]):
        d.polygon(poly, fill=col, outline=col)
    return img.resize(size, Image.LANCZOS)


BG = (58, 54, 74)
sheet = Image.new("RGB", (1280, 760), BG)
sheet.paste(render({}, 0, 145, size=(640, 440), dist=70, pitch=14), (0, 0))
sheet.paste(render({}, 0, 180, size=(640, 440), dist=70, pitch=4), (640, 0))
for k, (yaw, label) in enumerate(((90, "Side"), (0, "Back"), (35, "Back 3/4"), (215, "Other side"))):
    sheet.paste(render({}, 0, yaw, dist=86), (k * 320, 440))
    ImageDraw.Draw(sheet).text((k * 320 + 140, 742), label, fill=(210, 204, 235))
sheet.save(f"{OUT}/previews/cat_turnaround.png")

frames = []
for i in range(40):                    # 2 s at 20 fps: one idle loop, 2.5 walk loops
    t = i / 20
    fr = Image.new("RGB", (720, 360), BG)
    fr.paste(render(idle, t, 148, size=(360, 340), dist=86), (0, 0))
    fr.paste(render(walk, t % 0.8, 122, size=(360, 340), dist=86), (360, 0))
    d = ImageDraw.Draw(fr)
    d.text((165, 342), "idle", fill=(210, 204, 235))
    d.text((525, 342), "walk", fill=(210, 204, 235))
    frames.append(fr)
frames[0].save(f"{OUT}/previews/cat_animations.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
print("done:", len(BONES), "bones,", sum(len(b["cubes"]) for b in BONES), "cubes")
