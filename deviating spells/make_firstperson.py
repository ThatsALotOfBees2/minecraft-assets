"""First-person 'held in right hand' preview of the spellbook, using the real model JSON files.

Mimics Minecraft's pipeline: model centred on its block, display transform
(translation -> rotation XYZ -> scale) from "firstperson_righthand", then the
right-hand arm offset (0.56, -0.52, -0.72) in camera space, perspective FOV 70.

Output: spellbook_pack/previews/spellbook_firstperson.gif (+ a still .png)
"""
import json, math
from PIL import Image, ImageDraw

OUT = "spellbook_pack"
W, H, SS = 640, 360, 2
FOV = 70
F = (H * SS / 2) / math.tan(math.radians(FOV / 2))

TEX = {}


def tex(ref):
    name = ref.split("/")[-1]
    if name not in TEX:
        TEX[name] = Image.open(f"{OUT}/{name}.png").convert("RGBA")
    return TEX[name]


cover_strip = tex("x/spellbook_cover")
COVERS = [cover_strip.crop((0, 32 * i, 32, 32 * i + 32)) for i in range(cover_strip.size[1] // 32)]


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
    a = math.radians(r["angle"])
    o = r["origin"]
    q = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
    q = {"x": rx, "y": ry, "z": rz}[r["axis"]](q, a)
    return (q[0] + o[0], q[1] + o[1], q[2] + o[2])


def to_view(p, disp):
    """model px -> camera space (Minecraft item-in-hand order)."""
    q = [p[i] / 16 - 0.5 for i in range(3)]
    s = disp.get("scale", [1, 1, 1])
    q = (q[0] * s[0], q[1] * s[1], q[2] * s[2])
    r = disp.get("rotation", [0, 0, 0])
    q = rz(q, math.radians(r[2])); q = ry(q, math.radians(r[1])); q = rx(q, math.radians(r[0]))
    t = disp.get("translation", [0, 0, 0])
    q = (q[0] + t[0] / 16, q[1] + t[1] / 16, q[2] + t[2] / 16)
    return (q[0] + 0.56, q[1] - 0.52, q[2] - 0.72)


def project(v):
    return (W * SS / 2 + F * v[0] / -v[2], H * SS / 2 - F * v[1] / -v[2])


def face_frame(f, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"up": ((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)),
            "down": ((x0, y0, z1), (x1 - x0, 0, 0), (0, 0, -(z1 - z0))),
            "north": ((x1, y1, z0), (-(x1 - x0), 0, 0), (0, -(y1 - y0), 0)),
            "south": ((x0, y1, z1), (x1 - x0, 0, 0), (0, -(y1 - y0), 0)),
            "west": ((x0, y1, z0), (0, 0, z1 - z0), (0, -(y1 - y0), 0)),
            "east": ((x1, y1, z1), (0, 0, -(z1 - z0)), (0, -(y1 - y0), 0))}[f]


SHADE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "east": 0.6, "west": 0.6}


def background():
    img = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(img)
    hz = int(H * SS * 0.55)
    for y in range(hz):                                    # dusk sky
        t = y / hz
        d.line([(0, y), (W * SS, y)], fill=(int(40 + 60 * t), int(30 + 40 * t), int(80 + 50 * t)))
    for bx in range(0, W * SS, 16 * SS):                   # blocky ground
        for by in range(hz, H * SS, 16 * SS):
            shade = 70 + ((bx * 7 + by * 13) // (16 * SS)) % 3 * 8
            d.rectangle([bx, by, bx + 16 * SS, by + 16 * SS], fill=(shade - 30, shade, shade - 40))
    c = (W * SS // 2, H * SS // 2)                         # crosshair
    d.rectangle([c[0] - 9 * SS, c[1] - SS, c[0] + 9 * SS, c[1] + SS], fill=(230, 230, 230))
    d.rectangle([c[0] - SS, c[1] - 9 * SS, c[0] + SS, c[1] + 9 * SS], fill=(230, 230, 230))
    return img


BG = background()


def render(model_name, cover_i):
    m = json.load(open(f"{OUT}/{model_name}.json"))
    disp = m["display"]["firstperson_righthand"]
    textures = m["textures"]
    quads = []
    for el in m["elements"]:
        for f, spec in el["faces"].items():
            O, U, V = face_frame(f, el["from"], el["to"])
            img = COVERS[cover_i] if spec["texture"] == "#cover" else tex(textures[spec["texture"][1:]])
            k = img.size[0] / 16
            uv = spec["uv"]
            crop = img.crop((int(uv[0] * k), int(uv[1] * k), max(int(uv[2] * k), int(uv[0] * k) + 1),
                             max(int(uv[3] * k), int(uv[1] * k) + 1)))
            if spec.get("rotation"):
                crop = crop.rotate(-spec["rotation"], expand=True)
            cw, ch = crop.size
            # step texels so thin faces don't produce slivers thinner than a pixel
            pts = lambda i, j: to_view(elem_rot(tuple(O[n] + U[n] * i / cw + V[n] * j / ch for n in range(3)), el), disp)
            p00, p10, p01 = pts(0, 0), pts(cw, 0), pts(0, ch)
            u = [p10[n] - p00[n] for n in range(3)]
            v = [p01[n] - p00[n] for n in range(3)]
            nrm = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
            cen = [p00[n] + (u[n] + v[n]) / 2 for n in range(3)]
            if sum(nrm[n] * -cen[n] for n in range(3)) <= 0:
                continue                                    # facing away from the camera
            texels = []
            px = crop.load()
            for j in range(ch):
                for i in range(cw):
                    c = px[i, j]
                    if c[3] < 128:
                        continue
                    poly = [project(pts(a, b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                    sh = SHADE[f]
                    texels.append((poly, (int(c[0] * sh), int(c[1] * sh), int(c[2] * sh))))
            quads.append((math.dist(cen, (0, 0, 0)), texels))
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for _, texels in sorted(quads, key=lambda q: -q[0]):    # far to near
        for poly, col in texels:
            d.polygon(poly, fill=col, outline=col)
    return img.resize((W, H), Image.LANCZOS)


seq = (["spellbook"] * 6 + ["spellbook_open_45", "spellbook_open_90", "spellbook_open_135", "spellbook_open"]
       + ["spellbook_open", "spellbook_flip_45", "spellbook_flip_90", "spellbook_flip_135"] * 3
       + ["spellbook_open"] * 2)
shots = [render(n, i % len(COVERS)) for i, n in enumerate(seq)]
shots[0].save(f"{OUT}/previews/spellbook_firstperson.gif", save_all=True, append_images=shots[1:], duration=100, loop=0)
still = Image.new("RGB", (W * 2, H))
still.paste(shots[2], (0, 0)); still.paste(shots[12], (W, 0))
still.save(f"{OUT}/previews/spellbook_firstperson.png")
print("done")
