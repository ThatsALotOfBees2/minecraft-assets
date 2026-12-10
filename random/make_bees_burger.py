"""Animated 16x16 Minecraft item texture: the Bees Burger (headless squished bee, dripping blood + honey).

Outputs:
  bees_burger.png          vertical strip of 16x16 frames (game-ready animated texture)
  bees_burger.png.mcmeta   animation settings Minecraft reads next to the PNG
  bees_burger_preview.gif  32x upscaled looping preview
"""
import json
from PIL import Image

FRAMES = 12
FRAMETIME = 2  # game ticks per frame (20 ticks = 1 second)

PALETTE = {
    '.': (0, 0, 0, 0),          # transparent
    'O': (74, 42, 16, 255),     # outline
    'B': (216, 144, 47, 255),   # bun
    'b': (168, 98, 28, 255),    # bun shade
    'h': (240, 181, 82, 255),   # bun highlight
    's': (255, 243, 196, 255),  # sesame
    'H': (232, 150, 20, 255),   # honey
    'y': (190, 105, 10, 255),   # honey shade
    'K': (30, 26, 20, 255),     # bee black
    'Y': (255, 238, 70, 255),   # bee yellow
    'W': (216, 244, 255, 255),  # bee wing
    'R': (200, 20, 20, 255),    # blood
    'r': (120, 8, 8, 255),      # dark blood
}

BASE = [
    "....OOOOOOOO....",
    "..OhhBBsBBBBBO..",
    ".OhBsBBBBBsBBBO.",
    ".OBBBBBsBBBBBbO.",
    ".OHHHHHHHHHHHHO.",
    ".OHKHWWHRHWWKHO.",   # legs up, wings, blood splat
    ".ORYYKKYRKKYYHO.",   # headless: bloody neck stump on the left
    ".ORrYKRYYKKYRKK.",   # squished striped body, stinger out the right
    ".RRyYKKRyKKYyHO.",   # blood leaks out the left side
    ".ORyHHRyHHRHyHH.",   # honey leaks out the right side
    ".OBRBBBBBBBBBBO.",   # blood soaking into the bottom bun
    ".ObBBBBBBBBBBbO.",
    "..ObbbbbbbbbbO..",
    "...OOOOOOOOOO...",
    "................",   # room for drips to fall
    "................",
]
assert len(BASE) == 16 and all(len(r) == 16 for r in BASE)


def side_drip(grid, t, col, src_row, color, trail):
    """Drop forms next to the leak, then slides down the side and off the bottom."""
    if t in (1, 2):
        grid[src_row][col] = color
    elif t >= 3:
        head = src_row + (t - 2)
        if head <= 15:
            grid[head][col] = color
        if head - 1 <= 15:
            grid[head - 1][col] = trail


def bottom_drip(grid, t, col, color, trail):
    """Drop swells under the bottom bun, stretches, then falls off."""
    if t in (4, 5, 6):
        grid[14][col] = color
    elif t in (7, 8):
        grid[14][col] = trail
        grid[15][col] = color
    elif t == 9:
        grid[15][col] = color


def frame(i):
    g = [list(r) for r in BASE]
    side_drip(g, i % FRAMES, 0, 8, 'R', 'r')          # blood down the left
    side_drip(g, (i + 6) % FRAMES, 15, 9, 'H', 'y')   # honey down the right
    bottom_drip(g, (i + 3) % FRAMES, 5, 'R', 'r')     # blood under the bun
    bottom_drip(g, (i + 9) % FRAMES, 10, 'H', 'y')    # honey under the bun
    img = Image.new("RGBA", (16, 16))
    img.putdata([PALETTE[c] for row in g for c in row])
    return img


frames = [frame(i) for i in range(FRAMES)]

strip = Image.new("RGBA", (16, 16 * FRAMES))
for i, f in enumerate(frames):
    strip.paste(f, (0, 16 * i))
strip.save("bees_burger.png")

with open("bees_burger.png.mcmeta", "w") as fh:
    json.dump({"animation": {"frametime": FRAMETIME}}, fh, indent=2)

# GIF has no partial alpha, so the preview sits on a light background.
bg = (235, 235, 235, 255)
big = [Image.alpha_composite(Image.new("RGBA", (512, 512), bg),
                             f.resize((512, 512), Image.NEAREST)).convert("RGB") for f in frames]
big[0].save("bees_burger_preview.gif", save_all=True, append_images=big[1:],
            duration=FRAMETIME * 50, loop=0)
print("done")
