"""Sprites for the jDefense 'Bedtime' skin: heroic teddy bears keep the things under the bed away from a sleeping kid.
A child's imagination: the monsters are more goofy than scary, the bears are noble to the last stitch."""
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (30, 20, 34, 255)

# ---- bears, 15x15, front-facing. B fur, b dark fur, M muzzle, N nose, E eye
BEAR = [
    "..BB.......BB..",
    ".BbbBBBBBBBbbB.",
    ".BBBBBBBBBBBBB.",
    ".BBBEBBBBBEBBB.",
    ".BBBBBMMMBBBBB.",
    "..BBBMMNMMBBB..",
    "...BBBMMMBBB...",
    "..BBBBBBBBBBB..",
    ".BBBBBBBBBBBBB.",
    ".bBBBBBBBBBBBb.",
    "..bBBBBBBBBBb..",
    "...BBBBBBBBB...",
    "...BBBBBBBBB...",
    "..BBBB...BBBB..",
    "..bbbb...bbbb..",
]


def put(rows, r, c, text):
    row = rows[r]
    rows[r] = row[:c] + text + row[c + len(text):]


def bear_rows(t):
    r = list(BEAR)
    if t == 1:                       # knight: silver helmet with a red plume, wooden sword, pot-lid shield
        put(r, 0, 7, "R"); put(r, 1, 2, "HHHHHHHHHHH"); put(r, 2, 2, "HHHHHHHHHHH")
        for rr in range(3, 8): put(r, rr, 14, "W")
        put(r, 8, 13, "GGG"); put(r, 9, 14, "T")
        put(r, 8, 0, "LL"); put(r, 9, 0, "LlL"); put(r, 10, 0, "LL")
    elif t == 2:                     # wizard: purple hat with a gold star, star wand
        r[0] = ".......G......."; r[1] = ".....PPPPP....."; put(r, 2, 1, "PPPPPPPPPPPPP")
        put(r, 5, 13, "G"); put(r, 6, 13, "T"); put(r, 7, 13, "T"); put(r, 8, 13, "T")
        put(r, 4, 12, "GGG")
    elif t == 3:                     # archer: green cap with a feather, toy bow
        r[0] = ".....F.F......."; put(r, 1, 2, "GGGGGGGGGGG"); put(r, 2, 2, "GGGGGGGGGGG")
        for rr in range(6, 12): put(r, rr, 13, "T")
        put(r, 5, 12, "T"); put(r, 12, 12, "T")
    else:                            # captain: blue cape, flashlight, star badge
        for rr in (8, 9):
            put(r, rr, 0, "CC"); put(r, rr, 13, "CC")
        put(r, 10, 1, "CC"); put(r, 10, 12, "CC")
        put(r, 8, 11, "FF"); put(r, 9, 11, "FF"); put(r, 7, 11, "Y")
        put(r, 9, 6, "G")
    return r


BEAR_COL = {
    1: {"B": (150, 98, 56), "b": (110, 68, 38), "M": (232, 196, 146)},
    2: {"B": (242, 228, 198), "b": (208, 186, 152), "M": (255, 250, 238)},
    3: {"B": (246, 162, 192), "b": (214, 112, 152), "M": (255, 228, 238)},
    4: {"B": (238, 188, 74), "b": (192, 134, 42), "M": (255, 234, 174)},
}


def bear_colors(t):
    c = {k: v + (255,) for k, v in BEAR_COL[t].items()}
    c.update({"N": (40, 24, 28, 255), "E": (24, 16, 20, 255),
              "H": (190, 196, 208, 255), "R": (220, 50, 56, 255), "W": (224, 228, 238, 255), "G": (244, 200, 64, 255),
              "T": (140, 92, 48, 255), "L": (160, 164, 176, 255), "l": (214, 216, 226, 255),
              "P": (130, 76, 190, 255), "F": (110, 150, 120, 255), "C": (52, 100, 220, 255), "Y": (255, 244, 150, 255)})
    if t == 4:
        c["F"] = (150, 154, 168, 255)
    return c


def tower(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 27, 32, 34), fill=(150, 90, 120, 200) if not selected else (255, 220, 120, 230))    # a little rug under each bear
    d.ellipse((5, 29, 29, 33), outline=(255, 240, 220, 180))
    s = sp.sprite_from(bear_rows(t), bear_colors(t), True)           # 17x17
    s = s.resize((int(s.width * 1.9), int(s.height * 1.9)), Image.NEAREST)
    img.alpha_composite(s, (1, 32 - s.height + 2))
    if selected:
        d.rounded_rectangle((0, 0, 34, 34), radius=6, outline=sp.GOLD, width=2)
    return img


# ---- monsters, 13 wide
FUZZY = [
    "..H.......H..",
    "..HP.....PH..",
    "..PPPPPPPPP..",
    ".PPPPPPPPPPP.",
    ".PPPWWWWWPPP.",
    ".PPPWWKKWPPP.",
    ".PPPWWKKWPPP.",
    ".PPPPWWWPPPP.",
    ".PPPPPPPPPPP.",
    ".PPTTTTTTTPP.",
    ".PPDTDTDTDPP.",
    "..PPPPPPPPP..",
    "..PP.PPP.PP..",
]
SLIME = [
    "..E.......E..",
    "..EK.....KE..",
    "..GG.....GG..",
    "...GGGGGGG...",
    "..GGGGGGGGG..",
    ".GGGGGGGGGGG.",
    ".GGDDDDDDDGG.",
    ".GGDWDDDWDGG.",
    ".GGGDDDDDGGG.",
    ".GGGGGGGGGGG.",
    "GGGGGGGGGGGGG",
    ".G.GG.GGG.G..",
]


def enemy(kind):
    if kind == 1:
        cols = {"H": (246, 238, 214, 255), "P": (150, 90, 210, 255), "W": (255, 255, 255, 255), "K": (20, 14, 30, 255), "T": (255, 255, 255, 255), "D": (60, 20, 50, 255)}
        rows = FUZZY
    else:
        cols = {"E": (255, 255, 255, 255), "K": (20, 14, 30, 255), "G": (96, 214, 90, 255), "D": (40, 70, 40, 255), "W": (255, 255, 255, 255)}
        rows = SLIME
    s = sp.sprite_from(rows, cols, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    s = s.crop((0, 0, min(s.width, 30), min(s.height, 30)))
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


# ---- what the bears throw (35x20)
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                        # foam dart
        d.rectangle((7, 8, 24, 12), fill=(70, 150, 240, 255), outline=(20, 60, 140, 255))
        d.polygon([(33, 10), (24, 6), (24, 14)], fill=(255, 140, 40, 255), outline=(150, 70, 10, 255))
        d.rectangle((4, 7, 8, 13), fill=(255, 220, 90, 255))
    elif t == 2:                                      # gold star
        import math
        pts = []
        for i in range(10):
            r = 9 if i % 2 == 0 else 4
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((17 + r * math.cos(a), 10 + r * math.sin(a)))
        d.polygon(pts, fill=(255, 224, 80, 255), outline=(190, 130, 20, 255))
        d.ellipse((15, 8, 19, 12), fill=(255, 250, 200, 255))
    elif t == 3:                                      # suction-cup arrow
        d.line((6, 10, 26, 10), fill=(150, 100, 56, 255), width=2)
        d.ellipse((24, 5, 33, 15), fill=(230, 60, 80, 255), outline=(130, 20, 40, 255))
        d.polygon([(4, 10), (10, 5), (10, 15)], fill=(240, 130, 180, 255), outline=(150, 60, 100, 255))
    else:                                             # flashlight beam
        d.ellipse((5, 2, 30, 18), fill=(255, 244, 150, 90))
        d.ellipse((10, 5, 26, 15), fill=(255, 248, 190, 180))
        d.ellipse((14, 7, 22, 13), fill=(255, 255, 240, 255))
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:                                            # a glowing night-light yellow
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(160, 110, 20, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(255, 214, 70, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(255, 244, 170, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(24, 28, 64, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(46, 54, 110, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(64, 74, 134, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (70, 50, 40, 255))
    x = 0
    for t in (1, 2, 3, 4):
        sheet.alpha_composite(tower(t, False), (x, 0))
        sheet.alpha_composite(tower(t, True), (x, 35))
        sheet.alpha_composite(bullet(t), (x, 70))
        x += 35
    sheet.alpha_composite(enemy(1), (x, 0)); sheet.alpha_composite(enemy(2), (x + 35, 0))
    sheet.alpha_composite(sp.cursor(True), (x, 35)); sheet.alpha_composite(sp.cursor(False), (x + 36, 35))
    sheet.alpha_composite(pip(True), (x, 80)); sheet.alpha_composite(pip(False), (x + 40, 80))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(sys.argv[1])
