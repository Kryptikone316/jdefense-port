"""Sprites for the jDefense 'Nuts & Feathers' skin: squirrels defend their trees, birds want to move in."""
import math
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (34, 22, 16, 255)

# ---- squirrels: 15x15, facing right, tail curling up behind.
# B body, T tail, U tail tip (lighter), L belly, E eye, N nose, A ear, F feet
SQUIRREL = [
    "..UU...........",
    ".UTTU....A.A...",
    "UTTTTU..ABBBA..",
    "UTTTTU..BBBBBB.",
    "UTTTTT..BEBBBBN",
    "UTTTTT..BBBBBB.",
    ".TTTT..LBBBBB..",
    ".TTTT.LLBBBBB..",
    "..TTTBLLBBBBB..",
    "..TTBBLLBBBBB..",
    "...TBBLLBBBBB..",
    "...BBBBBBBBBB..",
    "...BBBBBBBBBB..",
    "....BBBBBBBFF..",
    "....FFF.FFF....",
]
SQ_COL = {
    1: {"B": (146, 148, 160), "T": (170, 172, 184), "U": (214, 216, 226), "L": (232, 232, 238), "A": (110, 112, 124)},   # grey
    2: {"B": (200, 92, 40), "T": (226, 118, 52), "U": (250, 176, 100), "L": (252, 232, 202), "A": (150, 62, 28)},        # red
    3: {"B": (58, 52, 64), "T": (84, 78, 94), "U": (130, 124, 142), "L": (116, 108, 126), "A": (40, 36, 46)},            # black
    4: {"B": (238, 226, 196), "T": (252, 246, 228), "U": (255, 255, 250), "L": (255, 252, 244), "A": (222, 168, 160)},  # albino
}


def squirrel_colors(t):
    c = {k: v + (255,) for k, v in SQ_COL[t].items()}
    c["E"] = (255, 70, 80, 255) if t == 4 else (16, 12, 16, 255)
    c["N"] = (230, 120, 140, 255) if t != 3 else (200, 130, 150, 255)
    c["F"] = shade(SQ_COL[t]["B"], 0.7) + (255,)
    return c


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def leaf_clump(selected):
    """The cluster of leaves each squirrel sits on (35 x 12)."""
    img = Image.new("RGBA", (35, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1, c) in ((1, 3, 17, 11, (40, 120, 50)), (14, 2, 33, 11, (50, 140, 56)), (6, 1, 26, 9, (74, 170, 70) if not selected else (130, 215, 90))):
        d.ellipse((x0, y0, x1, y1), fill=c + (255,), outline=(20, 70, 32, 255))
    d.line((9, 5, 14, 4), fill=(110, 200, 100, 255)); d.line((20, 6, 27, 5), fill=(110, 200, 100, 255))
    return img


def squirrel(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    img.alpha_composite(leaf_clump(selected), (0, 23))
    s = sp.sprite_from(SQUIRREL, squirrel_colors(t), True)          # 17x17
    s = s.resize((int(s.width * 1.75), int(s.height * 1.75)), Image.NEAREST)   # ~29x29
    img.alpha_composite(s, (3, 28 - s.height + 3))
    if selected:
        ImageDraw.Draw(img).rounded_rectangle((0, 0, 34, 34), radius=6, outline=sp.GOLD, width=2)
    return img


# ---- birds: front-facing, 13x12
JAY = [
    ".....B.B.....",
    "....BBBBB....",
    "...BBBBBBB...",
    "..BBWWBWWBB..",
    "..BWKWBWKWB..",
    "..BWWWKWWWB..",
    "...WWWKWWW...",
    ".BB.WWWWW.BB.",
    "BBBBWWWWWBBBB",
    "BBB.WWWWW.BBB",
    "....WW.WW....",
    "....K...K....",
]
ROBIN = [
    ".............",
    "....HHHHH....",
    "...HHHHHHH...",
    "..HHHHHHHHH..",
    "..HHWKHWKHH..",
    "..HHHHYHHHH..",
    "...OOOYOOO...",
    ".HH.OOOOO.HH.",
    "HHHHOOOOOHHHH",
    "HHH.OOOOO.HHH",
    "....OO.OO....",
    "....Y...Y....",
]


def enemy(kind):
    if kind == 1:
        cols = {"B": (60, 120, 232, 255), "W": (236, 242, 252, 255), "K": (24, 28, 44, 255)}
        rows = JAY
    else:
        cols = {"H": (150, 106, 72, 255), "O": (252, 150, 60, 255), "W": (250, 250, 250, 255), "K": (24, 20, 20, 255), "Y": (255, 214, 60, 255)}
        rows = ROBIN
    s = sp.sprite_from(rows, cols, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    s = s.crop((0, 0, min(s.width, 30), min(s.height, 30)))
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


# ---- nuts as ammunition (35x20)
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                        # acorn
        d.ellipse((11, 7, 24, 19), fill=(196, 140, 70, 255), outline=(110, 70, 30, 255))
        d.pieslice((10, 3, 25, 14), 180, 360, fill=(120, 80, 40, 255), outline=(70, 44, 20, 255))
        d.rectangle((16, 1, 18, 4), fill=(90, 60, 30, 255))
    elif t == 2:                                      # pine cone
        d.ellipse((9, 4, 26, 17), fill=(140, 94, 52, 255), outline=(80, 50, 26, 255))
        for (x, y) in ((13, 8), (18, 7), (22, 9), (15, 12), (20, 13), (12, 13)):
            d.arc((x - 3, y - 2, x + 3, y + 3), 200, 340, fill=(80, 50, 26, 255))
    elif t == 3:                                      # walnut
        d.ellipse((9, 3, 26, 18), fill=(210, 170, 110, 255), outline=(120, 86, 46, 255))
        d.line((17, 4, 17, 17), fill=(140, 100, 56, 255))
        for y in (7, 11, 14):
            d.point((13, y), fill=(150, 110, 60, 255)); d.point((22, y), fill=(150, 110, 60, 255))
    else:                                             # golden acorn
        d.ellipse((9, 4, 26, 19), fill=(255, 220, 60, 90))
        d.ellipse((11, 7, 24, 19), fill=(255, 210, 40, 255), outline=(170, 110, 10, 255))
        d.pieslice((10, 3, 25, 14), 180, 360, fill=(220, 150, 20, 255), outline=(150, 90, 10, 255))
        d.rectangle((16, 1, 18, 4), fill=(150, 90, 10, 255))
        d.point((14, 11), fill=(255, 255, 220, 255))
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:                                            # a bright acorn-green leaf
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(30, 90, 36, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(110, 200, 70, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(190, 240, 130, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(50, 38, 30, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(116, 70, 44, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(142, 92, 60, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (36, 100, 48, 255))
    x = 0
    for t in (1, 2, 3, 4):
        sheet.alpha_composite(squirrel(t, False), (x, 0))
        sheet.alpha_composite(squirrel(t, True), (x, 35))
        sheet.alpha_composite(bullet(t), (x, 70))
        x += 35
    sheet.alpha_composite(enemy(1), (x, 0)); sheet.alpha_composite(enemy(2), (x + 35, 0))
    sheet.alpha_composite(sp.cursor(True), (x, 35)); sheet.alpha_composite(sp.cursor(False), (x + 36, 35))
    sheet.alpha_composite(pip(True), (x, 80)); sheet.alpha_composite(pip(False), (x + 40, 80))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(sys.argv[1])
