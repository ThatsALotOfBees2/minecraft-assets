"""Cybersigilism artwork: mirrored, razor-thin tapered thorns around a central spine.

Outputs:
  cybersigilism.png           black ink on a transparent background (tattoo / overlay ready)
  cybersigilism_white.png     the same in white on a transparent background
  cybersigilism_preview.png   black on white, plus white on black, side by side
"""
import math
import sys

EYES = "--eyes" in sys.argv
SUFFIX = "_eyes" if EYES else ""
from PIL import Image, ImageDraw

W, H = 1000, 1400
SS = 3                      # supersampling for smooth, sharp points
CX = W / 2


def bez(p0, p1, p2, p3, s):
    u = 1 - s
    return (u**3 * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s**3 * p3[1])


def width_at(s, w, profile):
    if profile == 'both':    # pointed at both ends
        return w * math.sin(math.pi * s) ** 0.8
    if profile == 'tail':    # thick at the start, needle at the end
        return w * (1 - s) ** 1.2
    if profile == 'head':    # needle at the start, thick at the end
        return w * s ** 1.2
    raise ValueError(profile)


def stroke_poly(ctrl, w, profile, n=120):
    pts = [bez(*ctrl, i / n) for i in range(n + 1)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1
        nx, ny = -ty / ln, tx / ln
        hw = width_at(i / n, w, profile) / 2
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))
    return left + right[::-1], pts


def mirror(ctrl):
    return [(2 * CX - x, y) for x, y in ctrl]


class Ink:
    def __init__(self):
        self.img = Image.new("L", (W * SS, H * SS), 0)
        self.d = ImageDraw.Draw(self.img)

    def poly(self, pts, fill=255):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def stroke(self, ctrl, w, profile='both', sym=True, barbs=(), fill=255):
        for c in ([ctrl, mirror(ctrl)] if sym else [ctrl]):
            poly, pts = stroke_poly(c, w, profile)
            self.poly(poly, fill)
            flip = 1 if c is ctrl else -1
            for s, length, angle, bw in barbs:
                self.barb(pts, s, length, angle * flip, bw)

    def barb(self, pts, s, length, angle, bw):
        """A curved thorn growing off a stroke at position s, angle measured from the tangent."""
        n = len(pts) - 1
        i = int(s * n)
        x, y = pts[i]
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n)]
        base = math.atan2(b[1] - a[1], b[0] - a[0])
        th = base + math.radians(angle)
        th2 = base + math.radians(angle * 0.8)          # curl back toward the stroke direction
        p1 = (x + math.cos(th) * length * 0.4, y + math.sin(th) * length * 0.4)
        p2 = (x + math.cos(th) * length * 0.8, y + math.sin(th) * length * 0.8)
        p3 = (x + math.cos(th2) * length, y + math.sin(th2) * length)
        poly, _ = stroke_poly([(x, y), p1, p2, p3], bw, 'tail', n=40)
        self.poly(poly)

    def diamond(self, cy, hw, hh, hollow=0.0):
        self.poly([(CX, cy - hh), (CX + hw, cy), (CX, cy + hh), (CX - hw, cy)])
        if hollow:
            self.poly([(CX, cy - hh * hollow), (CX + hw * hollow, cy),
                       (CX, cy + hh * hollow), (CX - hw * hollow, cy)], fill=0)


ink = Ink()

# --- central spine and nodes -------------------------------------------------
ink.stroke([(CX, 40), (CX, 500), (CX, 900), (CX, 1360)], 16, 'both', sym=False)
ink.diamond(300, 26, 70, hollow=0.45)
ink.diamond(690, 46, 120, hollow=0.55)
ink.diamond(690, 12, 40)
ink.diamond(1060, 22, 60, hollow=0.4)

# --- crown: sweeping upper wings -------------------------------------------
ink.stroke([(CX + 6, 330), (CX + 120, 250), (CX + 260, 300), (CX + 400, 90)], 26, 'tail',
           barbs=[(0.35, 70, -70, 9), (0.55, 95, -60, 10), (0.75, 70, -55, 7), (0.5, 60, 80, 7)])
ink.stroke([(CX + 8, 380), (CX + 150, 330), (CX + 300, 420), (CX + 450, 260)], 16, 'tail',
           barbs=[(0.6, 60, 65, 6), (0.8, 45, -60, 5)])
ink.stroke([(CX + 4, 250), (CX + 60, 170), (CX + 150, 140), (CX + 190, 40)], 10, 'tail',
           barbs=[(0.5, 40, -70, 5)])
ink.stroke([(CX + 30, 210), (CX + 140, 230), (CX + 210, 200), (CX + 300, 210)], 5, 'both')

# --- cage around the heart diamond --------------------------------------------
ink.stroke([(CX, 540), (CX + 150, 600), (CX + 150, 780), (CX, 840)], 11, 'both',
           barbs=[(0.5, 80, -80, 8), (0.3, 50, -75, 6), (0.7, 50, -85, 6)])
ink.stroke([(CX, 500), (CX + 230, 560), (CX + 250, 820), (CX + 60, 900)], 7, 'both',
           barbs=[(0.45, 110, -75, 8), (0.62, 70, -70, 6)])
ink.stroke([(CX + 60, 690), (CX + 220, 690), (CX + 340, 660), (CX + 460, 700)], 14, 'both',
           barbs=[(0.6, 45, -80, 5), (0.6, 45, 80, 5)])

# --- side blades ---------------------------------------------------------------
ink.stroke([(CX + 260, 580), (CX + 360, 470), (CX + 390, 560), (CX + 480, 470)], 11, 'both')
ink.stroke([(CX + 260, 810), (CX + 360, 900), (CX + 400, 830), (CX + 480, 940)], 11, 'both')

# --- lower thorns ----------------------------------------------------------------
ink.stroke([(CX + 6, 960), (CX + 120, 1030), (CX + 230, 1000), (CX + 330, 1290)], 22, 'tail',
           barbs=[(0.3, 70, 70, 8), (0.55, 90, 60, 9), (0.8, 55, 60, 6), (0.45, 50, -80, 6)])
ink.stroke([(CX + 4, 1120), (CX + 80, 1160), (CX + 120, 1260), (CX + 110, 1370)], 12, 'tail',
           barbs=[(0.5, 45, -70, 5)])
ink.stroke([(CX + 40, 1000), (CX + 200, 1110), (CX + 330, 1100), (CX + 420, 1180)], 5, 'both')

# --- little chevron spikes up the spine ---------------------------------------------
for y in (150, 440, 880, 1200, 1290):
    ink.stroke([(CX + 4, y), (CX + 30, y - 10), (CX + 60, y - 30), (CX + 85, y - 60)], 9, 'tail')

# --- eyes (only with --eyes) -----------------------------------------------------------
def lens(cx, cy, hw, hh, n=80):
    top = [(cx - hw + 2 * hw * i / n, cy - hh * math.sin(math.pi * i / n) ** 0.85) for i in range(n + 1)]
    bot = [(cx + hw - 2 * hw * i / n, cy + hh * math.sin(math.pi * i / n) ** 0.85) for i in range(n + 1)]
    return top + bot


def circle(cx, cy, r, n=60):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def eye(cx, cy, hw, hh, lashes=5):
    ink.poly(lens(cx, cy, hw * 1.08, hh * 1.5), fill=0)       # clear whatever was under it
    ink.poly(lens(cx, cy, hw, hh))                              # lids
    ink.poly(lens(cx, cy, hw * 0.86, hh * 0.68), fill=0)        # white of the eye
    r = hh * 0.6
    ink.poly(circle(cx, cy, r))                                 # iris
    slit = [(cx, cy - r * 0.9), (cx + r * 0.2, cy), (cx, cy + r * 0.9), (cx - r * 0.2, cy)]
    ink.poly(slit, fill=0)                                      # slit pupil
    ink.poly(circle(cx + r * 0.45, cy - r * 0.4, r * 0.14), fill=0)  # glint
    # thorny lashes off the upper lid, fanning outward
    for k in range(lashes):
        s = (k + 1) / (lashes + 1)
        x = cx - hw + 2 * hw * s
        y = cy - hh * math.sin(math.pi * s) ** 0.85
        lean = (s - 0.5) * 2                                    # -1 left .. +1 right
        L = hh * (0.9 + 0.5 * (1 - abs(lean)))
        ink.stroke([(x, y + 2), (x + lean * L * 0.2, y - L * 0.4),
                    (x + lean * L * 0.6, y - L * 0.8), (x + lean * L * 0.9, y - L)],
                   max(4, hh * 0.16), 'tail', sym=False)
    # a single spike "tear" dropping from the lower lid
    ink.stroke([(cx, cy + hh - 2), (cx, cy + hh * 1.5), (cx + 2, cy + hh * 2.2), (cx, cy + hh * 3)],
               max(5, hh * 0.22), 'tail', sym=False)
    # needle tails out of both corners
    for side in (-1, 1):
        x0 = cx + side * hw
        ink.stroke([(x0 - side * 4, cy), (x0 + side * hw * 0.25, cy + 2),
                    (x0 + side * hw * 0.45, cy - hh * 0.1), (x0 + side * hw * 0.7, cy - hh * 0.35)],
                   max(5, hh * 0.18), 'tail', sym=False)


if EYES:
    eye(CX, 690, 100, 46, lashes=7)          # the big central eye
    eye(CX, 300, 46, 20, lashes=3)           # third eye on the crown
    for side in (-1, 1):                     # pierced eyes on the horizontal blades
        eye(CX + side * 360, 690, 46, 21, lashes=3)

# --- render ---------------------------------------------------------------------------
mask = ink.img.resize((W, H), Image.LANCZOS)


def colored(rgb):
    img = Image.new("RGBA", (W, H), rgb + (0,))
    img.putalpha(mask)
    return img


black = colored((10, 10, 12))
white = colored((245, 245, 250))
black.save(f"cybersigilism{SUFFIX}.png")
white.save(f"cybersigilism_white{SUFFIX}.png")

preview = Image.new("RGBA", (W * 2, H), (255, 255, 255, 255))
preview.paste(Image.new("RGBA", (W, H), (8, 8, 10, 255)), (W, 0))
preview.alpha_composite(black, (0, 0))
preview.alpha_composite(white, (W, 0))
preview.convert("RGB").save(f"cybersigilism_preview{SUFFIX}.png")
print("done")
