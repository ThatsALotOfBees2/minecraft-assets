"""3D Techguns-style rifle item model for Minecraft Java, built from cuboids measured off the photo.

Barrel points +x; the gun is ~40 units long (x -10..30), z 6.7..9.3 wide.
Outputs (in ./rifle_pack/):
  rifle.json          item model  -> assets/yourmod/models/item/rifle.json
  rifle_atlas.png     32x32 material sheet -> assets/yourmod/textures/item/rifle_atlas.png
  previews/rifle_showcase.png, rifle_gui.png, rifle_firstperson.png
"""
import json, math, os
from PIL import Image, ImageDraw

OUT = "rifle_pack"
os.makedirs(f"{OUT}/previews", exist_ok=True)

# ----------------------------- texture atlas (8x8 swatches) -----------------------------
atlas = Image.new("RGBA", (32, 32), (36, 37, 42, 255))
SW = {}


def swatch(key, col, row, fn):
    SW[key] = [col * 4, row * 4, col * 4 + 4, row * 4 + 4]          # uv in 0-16 model units
    for j in range(8):
        for i in range(8):
            atlas.putpixel((col * 8 + i, row * 8 + j), fn(i, j) + (255,))


swatch("metal", 0, 0, lambda i, j: (60, 62, 68) if j == 0 else ((47, 48, 54) if (i * 7 + j * 3) % 5 == 0 else (37, 38, 43)))
swatch("rail", 1, 0, lambda i, j: (64, 66, 72) if i % 2 else (28, 29, 33))
swatch("tan", 2, 0, lambda i, j: (178, 152, 112) if j == 0 else ((132, 110, 78) if (i * 5 + j * 3) % 7 == 0 else (152, 127, 91)))
swatch("tan_rib", 3, 0, lambda i, j: (126, 104, 74) if j % 2 else (162, 136, 98))
swatch("mag", 0, 1, lambda i, j: (54, 56, 62) if j % 2 == 0 else (33, 34, 39))
swatch("lens", 1, 1, lambda i, j: (150, 180, 255) if (i, j) == (5, 2) else
       ((70, 92, 150) if 2 <= i <= 5 and 2 <= j <= 5 else (20, 22, 30)))
swatch("barrel", 2, 1, lambda i, j: (94, 96, 104) if j == 1 else ((24, 24, 28) if j == 6 else (44, 45, 50)))
swatch("stock", 3, 1, lambda i, j: (13, 13, 16) if (i % 3 == 1 and j in (3, 4)) else ((52, 54, 60) if j == 0 else (35, 36, 41)))
swatch("dark", 0, 2, lambda i, j: (22, 22, 26) if (i + j) % 4 else (30, 30, 35))
for j in range(24, 32):
    for i in range(32):
        atlas.putpixel((i, j), ((66, 68, 74) if j in (24, 25) else (58, 60, 66)) + (255,) if i % 2 else (26, 27, 31, 255))
SW["rail"] = [0, 12, 16, 16]
atlas.save(f"{OUT}/rifle_atlas.png")

# ----------------------------- geometry -----------------------------
ELEMENTS = []
SIDES = ("north", "south", "east", "west", "up", "down")


def box(name, x0, y0, x1, y1, w, mat, side_mat=None, rot=None, zc=8):
    """Cuboid from (x0,y0) to (x1,y1) in side view, w wide (z) around zc. side_mat textures the big side faces."""
    faces = {f: {"uv": SW[mat], "texture": "#gun"} for f in SIDES}
    if side_mat:
        faces["north"]["uv"] = faces["south"]["uv"] = SW[side_mat]
    el = {"name": name, "from": [x0, y0, zc - w / 2], "to": [x1, y1, zc + w / 2], "faces": faces}
    if rot:
        el["rotation"] = {"angle": rot[0], "axis": "z", "origin": rot[1]}
    ELEMENTS.append(el)


# stock
box("buttpad", -10, 4.0, -9.2, 10.7, 2.6, "dark")
box("stock_body", -9.2, 6.8, 0.2, 10.6, 2.4, "metal", "stock")
box("stock_toe", -9.2, 4.0, -5.0, 6.8, 2.4, "metal", "stock")
box("cheek_rest", -8.6, 10.6, -2.0, 11.0, 2.0, "dark")
box("buffer_tube", 0.2, 8.4, 1.0, 10.0, 1.6, "barrel")
# receivers
box("upper_receiver", 0.8, 8.5, 11.2, 11.4, 2.0, "metal")
box("charging_handle", 0.4, 10.6, 1.4, 11.2, 2.4, "dark")
box("ejection_port", 4.5, 9.2, 8.0, 10.4, 2.1, "dark")
box("lower_receiver", 0.6, 6.0, 9.8, 8.5, 2.0, "tan")
box("mag_well", 6.4, 5.2, 9.8, 6.0, 2.0, "tan")
box("trigger_guard", 3.2, 5.2, 6.4, 5.6, 1.4, "tan")
box("trigger", 4.4, 5.6, 4.8, 6.0, 0.4, "dark")
# grip (raked back) and magazine
box("pistol_grip", 1.6, 1.6, 4.0, 6.0, 1.6, "metal", "tan_rib", rot=(-22.5, [2.8, 6.0, 8]))
box("magazine", 6.2, 0.0, 9.6, 5.2, 1.6, "mag")
box("mag_base", 6.0, -0.3, 9.8, 0.3, 1.8, "dark")
# handguard + rails
box("handguard", 11.2, 8.2, 21.6, 11.4, 2.6, "metal", "rail")
box("top_rail", 1.0, 11.4, 21.6, 11.9, 1.6, "rail")
box("bottom_rail", 11.6, 7.8, 21.2, 8.2, 1.6, "rail")
box("side_rail", 11.6, 9.3, 21.2, 10.3, 2.9, "rail")
# barrel, sights
box("gas_block", 20.2, 9.0, 21.8, 10.6, 1.4, "dark")
box("front_sight_base", 20.4, 10.6, 21.4, 11.6, 1.2, "metal")
box("front_sight_post", 20.7, 11.6, 21.1, 13.0, 0.5, "dark")
box("barrel", 21.6, 9.2, 28.2, 10.0, 0.8, "barrel")
box("flash_hider", 28.2, 9.0, 30.0, 10.2, 1.1, "dark")
box("rear_sight", 1.6, 11.9, 2.4, 13.2, 1.2, "dark")
# optic
box("optic_mount", 6.0, 11.9, 9.6, 12.3, 1.8, "dark")
box("optic_tube", 5.4, 12.3, 11.0, 14.3, 2.0, "metal")
box("optic_front_ring", 10.4, 12.0, 11.4, 14.6, 2.4, "metal", "dark")
box("optic_lens", 11.4, 12.6, 11.5, 14.0, 1.4, "lens")
box("optic_rear", 5.2, 12.5, 5.4, 14.1, 1.6, "lens")
box("optic_turret_top", 7.2, 14.3, 8.4, 14.9, 1.0, "dark")
box("optic_turret_side", 7.2, 12.8, 8.4, 13.8, 2.6, "dark")
# foregrip
box("foregrip_mount", 15.4, 7.3, 18.4, 7.8, 1.6, "dark")
box("foregrip", 15.8, 1.6, 17.8, 7.3, 1.6, "tan", "tan_rib")
box("foregrip_cap", 15.6, 1.2, 18.0, 1.6, 1.8, "dark")

model = {
    "textures": {"gun": "yourmod:item/rifle_atlas", "particle": "yourmod:item/rifle_atlas"},
    "elements": ELEMENTS,
    "display": {
        "gui": {"rotation": [0, 0, 0], "translation": [-0.72, 0.25, 0], "scale": [0.36, 0.36, 0.36]},
        "fixed": {"rotation": [0, 180, 0], "translation": [0.72, 0.25, 0], "scale": [0.36, 0.36, 0.36]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.3, 0.3, 0.3]},
        "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [0, 2, 2], "scale": [0.45, 0.45, 0.45]},
        "thirdperson_lefthand": {"rotation": [0, 90, 0], "translation": [0, 2, 2], "scale": [0.45, 0.45, 0.45]},
        "firstperson_righthand": {"rotation": [0, 95, 0], "translation": [2, -1, -3], "scale": [0.5, 0.5, 0.5]},
        "firstperson_lefthand": {"rotation": [0, 85, 0], "translation": [2, -1, -3], "scale": [0.5, 0.5, 0.5]},
    },
}
json.dump(model, open(f"{OUT}/rifle.json", "w"), indent=2)

# ----------------------------- renderer (Minecraft item-in-hand order) -----------------------------
SS = 2


def rx(p, a):
    c, s = math.cos(a), math.sin(a); x, y, z = p
    return (x, y * c - z * s, y * s + z * c)


def ry(p, a):
    c, s = math.cos(a), math.sin(a); x, y, z = p
    return (x * c + z * s, y, -x * s + z * c)


def rz(p, a):
    c, s = math.cos(a), math.sin(a); x, y, z = p
    return (x * c - y * s, x * s + y * c, z)


def elem_rot(p, el):
    r = el.get("rotation")
    if not r:
        return p
    o = r["origin"]
    q = rz((p[0] - o[0], p[1] - o[1], p[2] - o[2]), math.radians(r["angle"]))
    return (q[0] + o[0], q[1] + o[1], q[2] + o[2])


def face_frame(f, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"up": ((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)),
            "down": ((x0, y0, z1), (x1 - x0, 0, 0), (0, 0, -(z1 - z0))),
            "north": ((x1, y1, z0), (-(x1 - x0), 0, 0), (0, -(y1 - y0), 0)),
            "south": ((x0, y1, z1), (x1 - x0, 0, 0), (0, -(y1 - y0), 0)),
            "west": ((x0, y1, z0), (0, 0, z1 - z0), (0, -(y1 - y0), 0)),
            "east": ((x1, y1, z1), (0, 0, -(z1 - z0)), (0, -(y1 - y0), 0))}[f]


SHADE = {"up": 1.0, "down": 0.55, "north": 0.8, "south": 0.8, "east": 0.65, "west": 0.65}


def render(disp, offset, size, bg, fov=70):
    W, H = size
    F = (H * SS / 2) / math.tan(math.radians(fov / 2))

    def view(p):
        q = [p[i] / 16 - 0.5 for i in range(3)]
        s = disp["scale"]
        q = (q[0] * s[0], q[1] * s[1], q[2] * s[2])
        r = disp["rotation"]
        q = rz(q, math.radians(r[2])); q = ry(q, math.radians(r[1])); q = rx(q, math.radians(r[0]))
        t = disp["translation"]
        return (q[0] + t[0] / 16 + offset[0], q[1] + t[1] / 16 + offset[1], q[2] + t[2] / 16 + offset[2])

    def proj(v):
        return (W * SS / 2 + F * v[0] / -v[2], H * SS / 2 - F * v[1] / -v[2])

    quads = []
    for el in ELEMENTS:
        for f, spec in el["faces"].items():
            O, U, V = face_frame(f, el["from"], el["to"])
            uv = spec["uv"]
            crop = atlas.crop((uv[0] * 2, uv[1] * 2, uv[2] * 2, uv[3] * 2))
            cw, ch = crop.size
            pts = lambda i, j: view(elem_rot(tuple(O[n] + U[n] * i / cw + V[n] * j / ch for n in range(3)), el))
            p00, p10, p01 = pts(0, 0), pts(cw, 0), pts(0, ch)
            u = [p10[n] - p00[n] for n in range(3)]
            v = [p01[n] - p00[n] for n in range(3)]
            nrm = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
            cen = [p00[n] + (u[n] + v[n]) / 2 for n in range(3)]
            if sum(nrm[n] * -cen[n] for n in range(3)) <= 0:
                continue
            cp, texels = crop.load(), []
            for j in range(ch):
                for i in range(cw):
                    c = cp[i, j]
                    poly = [proj(pts(a, b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                    texels.append((poly, tuple(int(c[k] * SHADE[f]) for k in range(3))))
            quads.append((math.dist(cen, (0, 0, 0)), texels))
    img = Image.new("RGB", (W * SS, H * SS), bg)
    d = ImageDraw.Draw(img)
    for _, texels in sorted(quads, key=lambda q: -q[0]):
        for poly, col in texels:
            d.polygon(poly, fill=col, outline=col)
    return img.resize((W, H), Image.LANCZOS)


showcase = {"rotation": [18, -32, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}
render(showcase, (-0.25, -0.02, -2.1), (900, 520), (205, 205, 210)).save(f"{OUT}/previews/rifle_showcase.png")
gui = model["display"]["gui"]
render(gui, (0, 0, -2.0), (256, 256), (139, 139, 139), fov=30).save(f"{OUT}/previews/rifle_gui.png")
render(model["display"]["firstperson_righthand"], (0.56, -0.52, -0.72), (640, 360), (110, 140, 190)).save(
    f"{OUT}/previews/rifle_firstperson.png")
print("done,", len(ELEMENTS), "elements")
