"""3D spellbook model for Minecraft Java (block-style item model) + its textures + a preview render.

The book lies flat: back cover on the bottom, a smaller page block in the middle,
the sigil cover on top, and a spine down the left (west) edge.

Outputs (in ./spellbook_pack/):
  spellbook.json                         item model with elements (use as models/item/spellbook.json)
  textures: spellbook_cover.png + .mcmeta (animated sigil cover), spellbook_back.png,
            spellbook_pages.png, spellbook_spine.png
  previews/spellbook_3d.gif              isometric preview of the model
"""
import json, os
from PIL import Image

OUT = "spellbook_pack"
NS = "yourmod:item/"
os.makedirs(f"{OUT}/previews", exist_ok=True)

C = {'cov': (52, 54, 62), 'hi': (71, 74, 84), 'lo': (40, 42, 48), 'edge': (24, 24, 30),
     'metal': (122, 60, 196), 'metal_hi': (216, 168, 255), 'glow': (74, 53, 96),
     'pupil': (20, 6, 30), 'spine': (30, 31, 37), 'page': (214, 207, 226), 'page2': (172, 162, 190),
     'page3': (140, 130, 160)}
NEON = [(130, 40, 230), (176, 77, 255), (214, 150, 255)]
WHITE = (250, 240, 255)

# --- the sigil (same design as the flat book) ---
CX = 16
SIGIL = {(CX, y) for y in list(range(4, 12)) + list(range(18, 27))}
SIGIL |= {(CX - 1, 5), (CX + 1, 5), (CX - 1, 25), (CX + 1, 25)}
for k in range(1, 5):
    SIGIL |= {(CX + k, 9 - k), (CX - k, 9 - k), (CX + k, 21 + k), (CX - k, 21 + k)}
SIGIL |= {(CX + 3, 8), (CX - 3, 8), (CX + 3, 22), (CX - 3, 22)}
SIGIL |= {(x, 13) for x in range(14, 19)} | {(x, 17) for x in range(14, 19)}
SIGIL |= {(13, 14), (19, 14), (13, 16), (19, 16), (12, 15), (20, 15), (11, 15), (10, 14), (21, 15), (22, 14)}
SIGIL |= {(14, 12), (CX, 12), (18, 12)}
IRIS = {(x, y) for x in range(15, 18) for y in range(14, 17)}
PUPIL = {(CX, 14), (CX, 15), (CX, 16)}


def cover(f=0, sigil=True):
    img = Image.new("RGBA", (32, 32))
    p = img.load()
    for y in range(32):
        for x in range(32):
            c = C['cov']
            if x in (0, 31) or y in (0, 31):
                c = C['edge']
            elif x == 1 or y == 1:
                c = C['hi']
            elif x == 30 or y == 30 or (x * 7 + y * 3) % 11 == 0:
                c = C['lo']                                        # graphite grain
            p[x, y] = c + (255,)
    for (cx, cy, sx, sy) in ((1, 1, 1, 1), (30, 1, -1, 1), (1, 30, 1, -1), (30, 30, -1, -1)):
        p[cx, cy] = C['metal_hi'] + (255,)                         # corner guards
        for k in (1, 2):
            p[cx + sx * k, cy] = C['metal'] + (255,)
            p[cx, cy + sy * k] = C['metal'] + (255,)
    if not sigil:
        return img
    level = [0, 1, 2, 2, 1, 0, 0, 1][f]
    for (x, y) in SIGIL:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in SIGIL and q not in IRIS and 3 <= q[0] <= 28 and 3 <= q[1] <= 28:
                    p[q] = (C['glow'] if level else C['cov']) + (255,)
    for q in SIGIL:
        p[q] = NEON[level] + (255,)
    for q in IRIS:
        p[q] = NEON[2] + (255,)
    for q in PUPIL:
        p[q] = C['pupil'] + (255,)
    if (CX, 4 + f * 3) in SIGIL:
        p[CX, 4 + f * 3] = WHITE + (255,)
    return img


def pages():
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        c = C['page3'] if y % 4 == 3 else (C['page2'] if y % 2 else C['page'])
        for x in range(16):
            img.putpixel((x, y), c + (255,))
    return img


def spine():
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            c = C['spine'] if (x + y * 2) % 7 else C['lo']
            if y in (3, 12):
                c = C['metal']                                     # plain purple bands, no glow
            img.putpixel((x, y), c + (255,))
    return img


# --- textures ---
frames = [cover(f) for f in range(8)]
strip = Image.new("RGBA", (32, 32 * 8))
for i, fr in enumerate(frames):
    strip.paste(fr, (0, 32 * i))
strip.save(f"{OUT}/spellbook_cover.png")
json.dump({"animation": {"frametime": 3}}, open(f"{OUT}/spellbook_cover.png.mcmeta", "w"), indent=2)
back = cover(sigil=False)
back.save(f"{OUT}/spellbook_back.png")
pg = pages(); pg.save(f"{OUT}/spellbook_pages.png")
sp = spine(); sp.save(f"{OUT}/spellbook_spine.png")
for old in ("spellbook.png", "spellbook.png.mcmeta", "previews/spellbook.gif"):
    if os.path.exists(f"{OUT}/{old}"):
        os.remove(f"{OUT}/{old}")          # the flat sprite is replaced by the 3D model

# --- model ---
def faces(tex_by_face):
    return {f: {"uv": uv, "texture": t} for f, (t, uv) in tex_by_face.items()}


E = [0, 0, 16, 1.5]      # thin edge strip of the cover texture
elements = [
    {"name": "spine", "from": [1, 0, 1], "to": [2.5, 6, 15],
     "faces": faces({f: ("#spine", [0, 0, 16, 16]) for f in ("north", "south", "east", "west", "up", "down")})},
    {"name": "back_cover", "from": [2.5, 0, 1], "to": [14, 1.5, 15],
     "faces": faces({"down": ("#back", [0, 0, 16, 16]), "up": ("#back", [0, 0, 16, 16]),
                     "north": ("#back", E), "south": ("#back", E), "east": ("#back", E)})},
    {"name": "pages", "from": [2.5, 1.5, 1.5], "to": [13.5, 4.5, 14.5],
     "faces": faces({"north": ("#pages", [0, 0, 16, 16]), "south": ("#pages", [0, 0, 16, 16]),
                     "east": ("#pages", [0, 0, 16, 16])})},
    {"name": "front_cover", "from": [2.5, 4.5, 1], "to": [14, 6, 15],
     "faces": faces({"up": ("#cover", [0, 0, 16, 16]), "down": ("#back", [0, 0, 16, 16]),
                     "north": ("#back", E), "south": ("#back", E), "east": ("#back", E)})},
]
model = {
    "textures": {"cover": NS + "spellbook_cover", "back": NS + "spellbook_back",
                 "pages": NS + "spellbook_pages", "spine": NS + "spellbook_spine",
                 "particle": NS + "spellbook_back"},
    "elements": elements,
    "display": {
        "gui": {"rotation": [30, 225, 0], "translation": [0, 1.5, 0], "scale": [0.8, 0.8, 0.8]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]},
        "fixed": {"rotation": [-90, 0, 0], "translation": [0, 0, -2], "scale": [0.8, 0.8, 0.8]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.5, 0.5, 0.5]},
        "firstperson_righthand": {"rotation": [55, 0, -8], "translation": [1, 4, -1], "scale": [0.42, 0.42, 0.42]},
        "firstperson_lefthand": {"rotation": [55, 0, 8], "translation": [1, 4, -1], "scale": [0.42, 0.42, 0.42]},
    },
}
json.dump(model, open(f"{OUT}/spellbook.json", "w"), indent=2)

# --- isometric preview (textured, painter's order) ---
S = 26
W, H = 560, 600
OX, OY = W // 2, 170


def proj(x, y, z):
    return (OX + (x - z) * 0.866 * S, OY + (x + z) * 0.5 * S - y * S)


def draw_face(canvas, tex, uv, o, U, V, shade):
    tw, th = tex.size
    k = tw / 16
    crop = tex.crop((int(uv[0] * k), int(uv[1] * k), max(int(uv[2] * k), int(uv[0] * k) + 1),
                     max(int(uv[3] * k), int(uv[1] * k) + 1)))
    cw, ch = crop.size
    O, Uo, Vo = proj(*o), proj(*[o[i] + U[i] for i in range(3)]), proj(*[o[i] + V[i] for i in range(3)])
    a, b = (Uo[0] - O[0]) / cw, (Vo[0] - O[0]) / ch
    c, d = (Uo[1] - O[1]) / cw, (Vo[1] - O[1]) / ch
    det = a * d - b * c
    ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
    data = (ia, ib, -(ia * O[0] + ib * O[1]), ic, id_, -(ic * O[0] + id_ * O[1]))
    shaded = crop.point(lambda v: int(v * shade)) if shade < 1 else crop
    shaded.putalpha(crop.getchannel("A"))
    layer = shaded.transform((W, H), Image.AFFINE, data, Image.NEAREST, fillcolor=(0, 0, 0, 0))
    canvas.alpha_composite(layer)


TEX = {"#spine": sp, "#back": back, "#pages": pg}


def render(cover_tex):
    TEX["#cover"] = cover_tex
    img = Image.new("RGBA", (W, H), (14, 11, 22, 255))
    for el in elements:                       # already back-to-front for this view
        (x0, y0, z0), (x1, y1, z1) = el["from"], el["to"]
        fc = el["faces"]
        if "up" in fc:
            draw_face(img, TEX[fc["up"]["texture"]], fc["up"]["uv"], (x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 1.0)
        if "south" in fc:
            draw_face(img, TEX[fc["south"]["texture"]], fc["south"]["uv"], (x0, y1, z1), (x1 - x0, 0, 0), (0, -(y1 - y0), 0), 0.8)
        if "east" in fc:
            draw_face(img, TEX[fc["east"]["texture"]], fc["east"]["uv"], (x1, y1, z1), (0, 0, -(z1 - z0)), (0, -(y1 - y0), 0), 0.62)
    return img.convert("RGB")


shots = [render(fr) for fr in frames]
shots[0].save(f"{OUT}/previews/spellbook_3d.gif", save_all=True, append_images=shots[1:], duration=150, loop=0)
shots[2].save(f"{OUT}/previews/spellbook_3d.png")
print("done")
