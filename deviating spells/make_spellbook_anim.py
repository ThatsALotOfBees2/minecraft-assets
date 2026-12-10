"""Opening + page-flipping animation for the 3D spellbook (Minecraft Java 1.21.4+ item model definition).

Run make_spellbook_3d.py first (it makes the textures and the closed model).

Vanilla item models can't move geometry, so each pose is its own model and
items/spellbook.json swaps between them while the item is being used:
  use ticks 0-7  : cover swings open   (45 -> 90 -> 135 -> flat)
  use ticks 8+   : pages flip forever  (cycle of 8 ticks)
  not in use     : closed book

Outputs (in ./spellbook_pack/):
  spellbook_open_45/90/135.json, spellbook_open.json, spellbook_flip_45/90/135.json  -> models/item/
  items_spellbook.json   -> assets/yourmod/items/spellbook.json
  spellbook_page.png     -> textures/item/
  previews/spellbook_cast.gif
"""
import json, math, os
from PIL import Image

OUT = "spellbook_pack"
NS = "yourmod:item/"
base = json.load(open(f"{OUT}/spellbook.json"))

# --- page texture (inside pages, with faint scribbled rune text) ---
page = Image.new("RGBA", (16, 16), (222, 215, 232, 255))
for y in range(2, 15, 2):
    for x in range(2, 14):
        if (x * 5 + y * 3) % 7 not in (0, 3):
            page.putpixel((x, y), (150, 135, 175, 255))
for p in ((7, 7), (8, 7), (7, 8), (8, 8), (7, 6), (8, 9)):    # tiny ink sigil mark, no glow
    page.putpixel(p, (110, 60, 170, 255))
page.save(f"{OUT}/spellbook_page.png")


def faces(d):
    out = {}
    for f, v in d.items():
        t, uv = v[0], v[1]
        out[f] = {"uv": uv, "texture": t}
        if len(v) > 2:
            out[f]["rotation"] = v[2]
    return out


def rot(el, angle, origin):
    el = json.loads(json.dumps(el))
    el["rotation"] = {"angle": angle, "axis": "z", "origin": origin}
    return el


E = [0, 0, 16, 1.5]
ALL = ("north", "south", "east", "west", "up", "down")
SPINE = {"name": "spine", "from": [1, 0, 1], "to": [2.5, 6, 15], "faces": faces({f: ("#spine", [0, 0, 16, 16]) for f in ALL})}
BACK = {"name": "back_cover", "from": [2.5, 0, 1], "to": [14, 1.5, 15],
        "faces": faces({"down": ("#back", [0, 0, 16, 16]), "up": ("#back", [0, 0, 16, 16]),
                        "north": ("#back", E), "south": ("#back", E), "east": ("#back", E)})}
PAGES_FULL = {"name": "pages", "from": [2.5, 1.5, 1.5], "to": [13.5, 4.5, 14.5],
              "faces": faces({"north": ("#pages", [0, 0, 16, 16]), "south": ("#pages", [0, 0, 16, 16]),
                              "east": ("#pages", [0, 0, 16, 16]), "up": ("#page", [0, 0, 16, 16])})}
FRONT_FLAT = {"name": "front_cover", "from": [2.5, 4.5, 1], "to": [14, 6, 15],
              "faces": faces({"up": ("#cover", [0, 0, 16, 16]), "down": ("#back", [0, 0, 16, 16]),
                              "north": ("#back", E), "south": ("#back", E), "east": ("#back", E)})}
FRONT_UP = {"name": "front_cover", "from": [1, 4.5, 1], "to": [2.5, 16, 15],      # standing at 90 degrees
            "faces": faces({"west": ("#cover", [0, 0, 16, 16], 90), "east": ("#back", [0, 0, 16, 16], 90),
                            "north": ("#back", E), "south": ("#back", E), "up": ("#back", E)})}


# fully open: front cover + half the pages lie flat on the left
OPEN = [
    {"name": "spine", "from": [1.5, -0.5, 1], "to": [3.5, 0, 15], "faces": faces({f: ("#spine", [0, 0, 16, 16]) for f in ALL})},
    BACK,
    {"name": "pages_right", "from": [2.5, 1.5, 1.5], "to": [13.5, 3, 14.5],
     "faces": faces({"north": ("#pages", [0, 0, 16, 8]), "south": ("#pages", [0, 0, 16, 8]),
                     "east": ("#pages", [0, 0, 16, 8]), "up": ("#page", [0, 0, 16, 16])})},
    {"name": "front_cover", "from": [-9, 0, 1], "to": [2.5, 1.5, 15],
     "faces": faces({"down": ("#cover", [0, 0, 16, 16]), "up": ("#back", [0, 0, 16, 16]),
                     "north": ("#back", E), "south": ("#back", E), "west": ("#back", E)})},
    {"name": "pages_left", "from": [-8.5, 1.5, 1.5], "to": [2.5, 3, 14.5],
     "faces": faces({"north": ("#pages", [0, 0, 16, 8]), "south": ("#pages", [0, 0, 16, 8]),
                     "west": ("#pages", [0, 0, 16, 8]), "up": ("#page", [0, 0, 16, 16])})},
]
# tilt the left half up so the book opens ~160 degrees instead of lying fully flat
# (22.5 is the closest angle Minecraft model rotations allow -> 157.5 degrees)
OPEN_TILT = -22.5
OPEN[3] = rot(OPEN[3], OPEN_TILT, [2.5, 0, 8])
OPEN[4] = rot(OPEN[4], OPEN_TILT, [2.5, 0, 8])
PAGE_FLAT = {"name": "turning_page", "from": [2.5, 3, 1.5], "to": [13.5, 3.1, 14.5],
             "faces": faces({"up": ("#page", [0, 0, 16, 16]), "down": ("#page", [0, 0, 16, 16])})}
PAGE_UP = {"name": "turning_page", "from": [2.4, 3, 1.5], "to": [2.5, 14, 14.5],
           "faces": faces({"east": ("#page", [0, 0, 16, 16], 90), "west": ("#page", [0, 0, 16, 16], 90)})}

HINGE = [2.5, 4.5, 8]
GUTTER = [2.5, 3, 8]
POSES = {
    "spellbook": [SPINE, BACK, PAGES_FULL, FRONT_FLAT],
    "spellbook_open_45": [SPINE, BACK, PAGES_FULL, rot(FRONT_FLAT, 45, HINGE)],
    "spellbook_open_90": [SPINE, BACK, PAGES_FULL, FRONT_UP],
    "spellbook_open_135": [SPINE, BACK, PAGES_FULL, rot(FRONT_UP, 45, HINGE)],
    "spellbook_open": OPEN,
    "spellbook_flip_45": OPEN + [rot(PAGE_FLAT, 45, GUTTER)],
    "spellbook_flip_90": OPEN + [PAGE_UP],
    "spellbook_flip_135": OPEN + [rot(PAGE_UP, 45, GUTTER)],
}
textures = dict(base["textures"], page=NS + "spellbook_page")
for name, els in POSES.items():
    json.dump({"textures": textures, "elements": els, "display": base["display"]},
              open(f"{OUT}/{name}.json", "w"), indent=2)


def m(name):
    return {"type": "minecraft:model", "model": NS + name}


item_def = {"model": {
    "type": "minecraft:condition", "property": "minecraft:using_item",
    "on_false": m("spellbook"),
    "on_true": {
        "type": "minecraft:range_dispatch", "property": "minecraft:use_duration",
        "entries": [
            {"threshold": 0, "model": m("spellbook_open_45")},
            {"threshold": 2, "model": m("spellbook_open_90")},
            {"threshold": 4, "model": m("spellbook_open_135")},
            {"threshold": 6, "model": m("spellbook_open")},
            {"threshold": 8, "model": {
                "type": "minecraft:range_dispatch", "property": "minecraft:use_cycle", "period": 8,
                "entries": [
                    {"threshold": 0, "model": m("spellbook_open")},
                    {"threshold": 2, "model": m("spellbook_flip_45")},
                    {"threshold": 4, "model": m("spellbook_flip_90")},
                    {"threshold": 6, "model": m("spellbook_flip_135")},
                ]}},
        ]}}}
json.dump(item_def, open(f"{OUT}/items_spellbook.json", "w"), indent=2)

# ======================= preview renderer (handles rotated elements) =======================
TEX = {"#back": Image.open(f"{OUT}/spellbook_back.png").convert("RGBA"),
       "#pages": Image.open(f"{OUT}/spellbook_pages.png").convert("RGBA"),
       "#spine": Image.open(f"{OUT}/spellbook_spine.png").convert("RGBA"),
       "#page": page}
cover_strip = Image.open(f"{OUT}/spellbook_cover.png").convert("RGBA")
COVERS = [cover_strip.crop((0, 32 * i, 32, 32 * i + 32)) for i in range(8)]

S, W, H = 20, 640, 520
OX, OY = W // 2, 300
YAW, PITCH = math.radians(28), math.radians(32)        # camera looks mostly along the spine
VIEW = (math.sin(YAW) * math.cos(PITCH), math.sin(PITCH), math.cos(YAW) * math.cos(PITCH))
RIGHT = (math.cos(YAW), 0, -math.sin(YAW))
UPV = (-math.sin(YAW) * math.sin(PITCH), math.cos(PITCH), -math.cos(YAW) * math.sin(PITCH))
CEN = (3, 4, 8)


def proj(p):
    q = [p[i] - CEN[i] for i in range(3)]
    return (OX + S * sum(q[i] * RIGHT[i] for i in range(3)), OY - S * sum(q[i] * UPV[i] for i in range(3)))


def rotate(p, el):
    r = el.get("rotation")
    if not r:
        return p
    a = math.radians(r["angle"])
    ox, oy, oz = r["origin"]
    x, y = p[0] - ox, p[1] - oy
    return (ox + x * math.cos(a) - y * math.sin(a), oy + x * math.sin(a) + y * math.cos(a), p[2])


def face_frame(f, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"up": ((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)),
            "down": ((x0, y0, z1), (x1 - x0, 0, 0), (0, 0, -(z1 - z0))),
            "north": ((x1, y1, z0), (-(x1 - x0), 0, 0), (0, -(y1 - y0), 0)),
            "south": ((x0, y1, z1), (x1 - x0, 0, 0), (0, -(y1 - y0), 0)),
            "west": ((x0, y1, z0), (0, 0, z1 - z0), (0, -(y1 - y0), 0)),
            "east": ((x1, y1, z1), (0, 0, -(z1 - z0)), (0, -(y1 - y0), 0))}[f]


SHADE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "east": 0.62, "west": 0.62}


def render(els, cover):
    TEX["#cover"] = cover
    polys = []
    for el in els:
        for f, spec in el["faces"].items():
            O, U, V = face_frame(f, el["from"], el["to"])
            P0 = rotate(O, el)
            PU = rotate(tuple(O[i] + U[i] for i in range(3)), el)
            PV = rotate(tuple(O[i] + V[i] for i in range(3)), el)
            u = [PU[i] - P0[i] for i in range(3)]
            v = [PV[i] - P0[i] for i in range(3)]
            n = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
            if sum(n[i] * VIEW[i] for i in range(3)) <= 1e-6:
                continue                                           # facing away
            c = [P0[i] + (u[i] + v[i]) / 2 for i in range(3)]
            polys.append((sum(c[i] * VIEW[i] for i in range(3)), f, spec, P0, PU, PV))
    img = Image.new("RGBA", (W, H), (14, 11, 22, 255))
    for _, f, spec, P0, PU, PV in sorted(polys, key=lambda t: t[0]):
        tex = TEX[spec["texture"]]
        k = tex.size[0] / 16
        uv = spec["uv"]
        crop = tex.crop((int(uv[0] * k), int(uv[1] * k), max(int(uv[2] * k), int(uv[0] * k) + 1),
                         max(int(uv[3] * k), int(uv[1] * k) + 1)))
        if spec.get("rotation"):
            crop = crop.rotate(-spec["rotation"], expand=True)
        cw, ch = crop.size
        O, Uo, Vo = proj(P0), proj(PU), proj(PV)
        a, b = (Uo[0] - O[0]) / cw, (Vo[0] - O[0]) / ch
        c, d = (Uo[1] - O[1]) / cw, (Vo[1] - O[1]) / ch
        det = a * d - b * c
        if abs(det) < 1e-6:
            continue
        ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
        sh = SHADE[f]
        shaded = crop.point(lambda q: int(q * sh))
        shaded.putalpha(crop.getchannel("A"))
        img.alpha_composite(shaded.transform((W, H), Image.AFFINE,
                                             (ia, ib, -(ia * O[0] + ib * O[1]), ic, id_, -(ic * O[0] + id_ * O[1])),
                                             Image.NEAREST, fillcolor=(0, 0, 0, 0)))
    return img.convert("RGB")


seq = (["spellbook"] * 4 + ["spellbook_open_45", "spellbook_open_90", "spellbook_open_135", "spellbook_open"]
       + ["spellbook_open", "spellbook_flip_45", "spellbook_flip_90", "spellbook_flip_135"] * 3
       + ["spellbook_open"] * 2)
shots = [render(POSES[n], COVERS[i % 8]) for i, n in enumerate(seq)]
shots[0].save(f"{OUT}/previews/spellbook_cast.gif", save_all=True, append_images=shots[1:], duration=100, loop=0)
sheet = Image.new("RGB", (4 * 320, 2 * 260))
for i, n in enumerate(["spellbook", "spellbook_open_45", "spellbook_open_90", "spellbook_open_135",
                       "spellbook_open", "spellbook_flip_45", "spellbook_flip_90", "spellbook_flip_135"]):
    sheet.paste(render(POSES[n], COVERS[2]).resize((320, 260)), ((i % 4) * 320, (i // 4) * 260))
sheet.save(f"{OUT}/previews/spellbook_poses.png")
print("done")
