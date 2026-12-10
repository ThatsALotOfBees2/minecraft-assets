"""Example of the M1 > M2 > M3 combo with slash trails that follow the claws.
Reuses the model/animations/renderer from make_minion.py and the pixel bloom from make_minion_vfx.py.
Output: minion_pack/previews/minion_combo_vfx.gif
"""
import math
from PIL import Image, ImageDraw

src = open("make_minion.py").read()
exec(src[:src.index("rest = {")])          # model, animations and render()
vfx_src = open("make_minion_vfx.py").read()
exec(vfx_src[:vfx_src.index("def crescent(")])   # bloom() and its colours

FPS, W, Hh, YAW, PITCH, DIST, PX = 20, 480, 420, 150, 8, 200, 4
CHAIN = [("attack_1", 0.75), ("attack_2", 0.8), ("attack_3", 1.3)]
# swinging arm, strike start, strike end, trail width (fraction of the forearm)
SWING = {"attack_1": ("r", 0.22, 0.40, 0.8), "attack_2": ("l", 0.24, 0.46, 0.5), "attack_3": ("r", 0.45, 0.70, 0.65)}
TRAIL, FADE = 0.11, 0.12                   # seconds of claw path shown, seconds to vanish
SHAKE_AT = 1.55 + 0.62                     # M3 impact
TIP_Y = {s: min(c["origin"][1] for b in BONES if b["name"] == f"forearm_{s}" for c in b["cubes"]) for s in "rl"}


def screen(p):
    """World point -> screen pixel, same camera as render()."""
    x, y, z = p[0], p[1] - 33, p[2]
    cy, sy = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    cp, sp = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
    x, z = x * cy - z * sy, x * sy + z * cy
    y, z = y * cp - z * sp, y * sp + z * cp
    z -= DIST
    F = (Hh / 2) / math.tan(math.radians(20))
    return (W / 2 + F * x / -z, Hh / 2 - F * y / -z)


def claw(name, t):
    """Screen positions of the claw tip and the elbow at time t of an attack."""
    side = SWING[name][0]
    sx = -1 if side == "r" else 1
    M, o = transforms(A[name][2], t)[f"forearm_{side}"]
    world = lambda p: [ap(M, p)[k] + o[k] for k in range(3)]
    return screen(world([sx * 12, TIP_Y[side], -2])), screen(world([sx * 12, 29, 0]))


def trail(name, t):
    _, a, b, width = SWING[name]
    if not a < t < b + FADE:
        return None
    head = min(t, b)
    tail = max(a, head - TRAIL) if t <= b else max(a, b - TRAIL) + (t - b) / FADE * min(TRAIL, b - a)
    if head - tail < 0.01:
        return None
    n = 32
    edge = []
    for i in range(n + 1):
        k = i / n                                          # 0 = old end, 1 = at the claw
        tip, elbow = claw(name, tail + (head - tail) * k)
        taper = width * math.sin(math.pi * (0.04 + 0.86 * k)) ** 0.8
        out = (tip[0] + (tip[0] - elbow[0]) * 0.12, tip[1] + (tip[1] - elbow[1]) * 0.12)
        edge.append((out, (elbow[0] - out[0], elbow[1] - out[1]), taper))
    core = Image.new("L", (W // PX, Hh // PX), 0)
    d = ImageDraw.Draw(core)
    dim = 1 if t <= b else 1 - 0.5 * (t - b) / FADE

    def at(i, q):
        o, v, tp = edge[i]
        return ((o[0] + v[0] * tp * q) / PX, (o[1] + v[1] * tp * q) / PX)

    # inner frayed band first, white cutting edge last
    for q0, q1, vals in ((0.66, 1.0, (60, 0)), (0.42, 0.66, (120, 175, 120)), (0.18, 0.42, (185, 185, 185, 240)),
                         (0.0, 0.18, (255,))):
        for i in range(n):
            v = int(vals[(i // 2) % len(vals)] * dim)
            if v:
                d.polygon([at(i, q0), at(i + 1, q0), at(i + 1, q1), at(i, q1)], fill=v, outline=v)
    d.line([at(i, 0) for i in range(n // 3, n + 1)], fill=int(255 * dim), width=1)
    return bloom(core).resize((W, Hh), Image.NEAREST)


total = sum(l for _, l in CHAIN) + 0.5
frames = []
for fi in range(int(total * FPS)):
    t = fi / FPS
    acc, cur = 0.0, ("attack_3", 1.3)
    for n_, l in CHAIN:
        if t < acc + l:
            cur = (n_, t - acc)
            break
        acc += l
    img = render(A[cur[0]][2], cur[1], YAW, size=(W, Hh), dist=DIST, pitch=PITCH).convert("RGBA")
    fx = trail(*cur)
    if fx:
        img.alpha_composite(fx)
    dt = t - SHAKE_AT
    if 0 <= dt < 0.15:                         # camera shake on the finisher
        off = [(6, -4), (-5, 3), (3, -2)][int(dt * FPS) % 3]
        img = img.transform(img.size, Image.AFFINE, (1, 0, off[0], 0, 1, off[1]), fillcolor=(40, 38, 46, 255))
    frames.append(img.convert("RGB"))

frames[0].save("minion_pack/previews/minion_combo_vfx.gif", save_all=True, append_images=frames[1:],
               duration=1000 // FPS, loop=0)
print("done", len(frames), "frames")
