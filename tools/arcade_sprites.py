"""Sprites for the jDefense 'Arcade' skin: chunky 1980s-arcade looks, with characters invented for this port:
a robot, a rocket, a joystick and a trophy defend against beetle-like bugs and corrupted 'glitch' sprites.
Nothing here is taken from, or meant to resemble, any particular game's characters."""
import random

from PIL import Image, ImageDraw

import treefrog_sprites as sp

NEON = {"cyan": (0, 230, 255), "orange": (255, 140, 40), "magenta": (255, 80, 230), "yellow": (255, 230, 0)}

# ---- tower heroes, 13x13 -------------------------------------------------------------
ROBOT = [
    ".....RRR.....",
    ".....RRR.....",
    "......S......",
    "..HHHHHHHHH..",
    "..HYYHHHYYH..",
    "..HYYHHHYYH..",
    "..HHHHHHHHH..",
    "..HMMMMMMMH..",
    "...HHHHHHH...",
    ".BBBBBBBBBBB.",
    ".BBBLBBBLBBB.",
    ".BBBBBBBBBBB.",
    "..SS.....SS..",
]
ROCKET = [
    "......R......",
    ".....RRR.....",
    ".....RRR.....",
    "....WWWWW....",
    "....WWWWW....",
    "....WPPPW....",
    "....WPPPW....",
    "....WWWWW....",
    "...FWWWWWF...",
    "..FFWWWWWFF..",
    "..FF.WWW.FF..",
    ".....YYY.....",
    "......Y......",
]
JOYSTICK = [
    ".............",
    ".....RRR.....",
    "....RRRRR....",
    "...RRWKWKRR..",
    "...RRRRRRR...",
    "....RRRRR....",
    ".....ZZZ.....",
    ".....ZZZ.....",
    ".....ZZZ.....",
    "..BBBBBBBBB..",
    ".BBBBBBBBBBB.",
    ".BYBBBBBGBBB.",
    ".BBBBBBBBBBB.",
]
TROPHY = [
    "..GGGGGGGGG..",
    "G.GGGGWGGGG.G",
    "G.GGGWWWGGG.G",
    "GG.GGGWGGG.GG",
    ".GG.GGGGG.GG.",
    "..G..GGG..G..",
    ".....GGG.....",
    "......G......",
    "......G......",
    "....GGGGG....",
    "...DDDDDDD...",
    "...DDDDDDD...",
    ".............",
]
TOWER_ART = {
    1: (ROBOT, {"R": (255, 60, 80, 255), "S": (170, 180, 200, 255), "H": (150, 230, 255, 255), "Y": (255, 230, 60, 255),
                "M": (20, 40, 80, 255), "B": (40, 120, 210, 255), "L": (255, 230, 60, 255)}, "cyan"),
    2: (ROCKET, {"R": (255, 70, 60, 255), "W": (240, 244, 255, 255), "P": (60, 140, 255, 255), "F": (255, 150, 40, 255), "Y": (255, 220, 60, 255)}, "orange"),
    3: (JOYSTICK, {"R": (255, 50, 70, 255), "W": (255, 255, 255, 255), "K": (20, 20, 30, 255), "Z": (200, 206, 220, 255), "B": (200, 60, 220, 255),
                   "Y": (255, 230, 60, 255), "G": (80, 240, 120, 255)}, "magenta"),
    4: (TROPHY, {"G": (255, 214, 60, 255), "W": (255, 255, 230, 255), "D": (160, 110, 30, 255)}, "yellow"),
}


def tower(t, selected):
    rows, cols, neon = TOWER_ART[t]
    c = NEON[neon]
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((1, 1, 33, 33), radius=5, fill=(10, 12, 40, 255) if not selected else (40, 44, 100, 255))
    d.rounded_rectangle((1, 1, 33, 33), radius=5, outline=c + (255,) if not selected else (255, 255, 255, 255), width=2)
    s = sp.sprite_from(rows, cols, False)           # 15x15 including the transparent margin
    s = s.crop((1, 1, 14, 14)).resize((26, 26), Image.NEAREST)
    img.alpha_composite(s, (5, 5))
    return img


# ---- enemies --------------------------------------------------------------------------
BUG = [
    "..A.......A..",
    "...A.....A...",
    "....HHHHH....",
    "...HEHHHEH...",
    "..RRRRKRRRR..",
    ".LRRRRKRRRRL.",
    ".RRDRRKRRDRR.",
    "LRRRRRKRRRRRL",
    ".RRRRRKRRRRR.",
    "LRRDRRKRRDRRL",
    "..RRRRKRRRR..",
    "...RRRKRRR...",
    ".............",
]
GLITCH = [
    "..XXXXXXXXX..",
    ".XXXXXXXXXXX.",
    "XXXXXXXXXXXXX",
    "XEEEXXXXEEEXX",
    "XXXXXXXXXXXXX",
    "XXMMMMMMMMMXX",
    "XXXXXXXXXXXXX",
    ".XXXXXXXXXXX.",
    "..XX.XXX.XX..",
]


def glitch_sprite():
    """A corrupted sprite: a dark body sliced into bands that slip sideways, with cyan and magenta fringes and neon eyes."""
    shifts = [0, 0, 1, 1, 0, -2, -2, 1, 0]
    w, h = 17, 9
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for dx, col in ((-1, (0, 230, 255)), (1, (255, 60, 220))):                  # the colour-shifted fringes go down first
        for y, row in enumerate(GLITCH):
            for x, ch in enumerate(row):
                xx = x + 2 + shifts[y] + dx
                if ch != "." and 0 <= xx < w and (x + y) % 6:
                    px[xx, y] = col + (255,)
    for y, row in enumerate(GLITCH):                                            # then the dark body, band by band
        for x, ch in enumerate(row):
            xx = x + 2 + shifts[y]
            if ch == "." or not (0 <= xx < w):
                continue
            if ch == "E":
                px[xx, y] = (80, 255, 130, 255)
            elif ch == "M":
                px[xx, y] = (255, 60, 220, 255)
            else:
                px[xx, y] = (34, 12, 70, 255) if y % 2 == 0 else (58, 22, 104, 255)
    rng = random.Random(9)
    for _ in range(6):                                                           # stray corrupted pixels round the edge
        x, y = rng.randint(0, w - 1), rng.randint(0, h - 1)
        if px[x, y][3] == 0:
            px[x, y] = rng.choice(((255, 60, 220, 255), (0, 230, 255, 255), (255, 255, 255, 255)))
    return img


def enemy(kind):
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    if kind == 1:
        s = sp.sprite_from(BUG, {"A": (255, 230, 120, 255), "H": (60, 40, 70, 255), "E": (255, 255, 255, 255), "R": (240, 70, 50, 255),
                                 "K": (50, 20, 30, 255), "D": (40, 20, 30, 255), "L": (255, 160, 60, 255)}, False)
        s = s.crop((1, 1, 14, 14)).resize((26, 26), Image.NEAREST)
    else:
        s = glitch_sprite()
        s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


def bug_sprite():
    return sp.sprite_from(BUG, {"A": (255, 230, 120, 255), "H": (60, 40, 70, 255), "E": (255, 255, 255, 255), "R": (240, 70, 50, 255),
                                "K": (50, 20, 30, 255), "D": (40, 20, 30, 255), "L": (255, 160, 60, 255)}, False).crop((1, 1, 14, 14))


# ---- bullets (35x20) ------------------------------------------------------------------
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                       # arcade token
        d.ellipse((9, 2, 26, 18), fill=(255, 200, 40, 255), outline=(150, 90, 10, 255))
        d.ellipse((12, 5, 23, 15), outline=(190, 130, 20, 255))
        d.rectangle((16, 6, 18, 14), fill=(190, 130, 20, 255))
    elif t == 2:                                     # laser bolt
        d.rectangle((6, 7, 29, 12), fill=(0, 200, 255, 110))
        d.rectangle((8, 8, 27, 11), fill=(0, 230, 255, 255))
        d.rectangle((10, 9, 25, 10), fill=(255, 255, 255, 255))
    elif t == 3:                                     # ball, flat and square
        d.rectangle((13, 5, 22, 14), fill=(255, 255, 255, 255))
    else:                                            # four-point spark
        d.polygon([(17, 1), (20, 8), (27, 10), (20, 12), (17, 19), (14, 12), (7, 10), (14, 8)], fill=(255, 240, 120, 255), outline=(255, 150, 40, 255))
        d.rectangle((16, 9, 18, 11), fill=(255, 255, 255, 255))
    return img


def cursor(valid):
    img = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (255, 255, 255, 255) if valid else (255, 60, 60, 255)
    for (x0, y0, sx, sy) in ((1, 1, 1, 1), (34, 1, -1, 1), (1, 34, 1, -1), (34, 34, -1, -1)):
        box = lambda xa, ya, xb, yb: (min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb))
        d.rectangle(box(x0, y0, x0 + 8 * sx, y0 + 1 * sy), fill=col)
        d.rectangle(box(x0, y0, x0 + 1 * sx, y0 + 8 * sy), fill=col)
    if not valid:
        for i in range(6, 30, 1):
            d.rectangle((i, i, i + 1, i + 1), fill=col)
            d.rectangle((i, 35 - i, i + 1, 36 - i), fill=col)
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:
        d.rectangle((0, 0, 39, 19), fill=(0, 90, 20, 255))
        d.rectangle((2, 2, 37, 17), fill=(60, 255, 90, 255))
        d.rectangle((4, 4, 35, 8), fill=(190, 255, 200, 255))
    else:
        d.rectangle((0, 0, 39, 19), fill=(60, 12, 16, 255))
        d.rectangle((2, 2, 37, 17), fill=(120, 20, 30, 255))
        d.rectangle((4, 4, 35, 8), fill=(150, 36, 46, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (0, 0, 0, 255))
    x = 0
    for t in (1, 2, 3, 4):
        sheet.alpha_composite(tower(t, False), (x, 0))
        sheet.alpha_composite(tower(t, True), (x, 35))
        sheet.alpha_composite(bullet(t), (x, 70))
        x += 35
    sheet.alpha_composite(enemy(1), (x, 0)); sheet.alpha_composite(enemy(2), (x + 35, 0))
    sheet.alpha_composite(cursor(True), (x, 35)); sheet.alpha_composite(cursor(False), (x + 36, 35))
    sheet.alpha_composite(pip(True), (x, 80)); sheet.alpha_composite(pip(False), (x + 40, 80))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(sys.argv[1])
