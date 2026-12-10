"""Sprites for the jDefense 'Dust Bunnies' skin: scruffy lint bunnies hold the crevices of a very large sofa
against hazmat-suited cleaners. Cartoon silliness all the way down."""
import math
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (30, 24, 34, 255)

# ---- bunnies, 15x15, front-facing: D fluff, d shaggy tuft, P inner ear, E eye, N nose, M mouth, plus an accessory per kind
BUNNY = [
    "....DD...DD....",
    "....DP...PD....",
    "....DP...PD....",
    "...dDP...PDd...",
    "...DDDDDDDDD...",
    ".d.DDDDDDDDD.d.",
    "dDDDEDDDDDEDDDd",
    "DDDDDDDNDDDDDDD",
    "dDDDDDTDTDDDDDd",
    ".DDDDDDDDDDDDD.",
    "dDDdDDDDDDDdDDd",
    ".DDDDDDDDDDDDD.",
    "..DDdDDDDDdDD..",
    "...dDDDDDDDd...",
    "...d..d..d..d..",
]


def put(rows, r, c, text):
    row = rows[r]
    rows[r] = row[:c] + text + row[c + len(text):]


def bunny_rows(t):
    r = list(BUNNY)
    if t == 1:                       # grey: a bobby pin lodged in the fluff
        put(r, 5, 4, "SSSSS"); put(r, 6, 3, "S")
    elif t == 2:                     # orange (cheese dust): popcorn-kernel crown between the ears
        put(r, 2, 6, "WYW"); put(r, 3, 6, "YWY")
    elif t == 3:                     # pink: a hair-tie bow
        put(r, 1, 6, "BBB"); put(r, 2, 6, "XBX"); put(r, 3, 6, "BBB")
    else:                            # blue (denim lint): a coin held as a shield
        put(r, 10, 5, "CCCCC"); put(r, 11, 5, "CCnCC"); put(r, 12, 5, "CCCCC")
    return r


BUNNY_COL = {
    1: {"D": (176, 176, 186), "d": (136, 136, 150), "P": (226, 190, 200)},
    2: {"D": (244, 170, 66), "d": (200, 120, 36), "P": (252, 214, 150)},
    3: {"D": (246, 170, 200), "d": (206, 120, 156), "P": (255, 226, 236)},
    4: {"D": (128, 160, 206), "d": (88, 118, 170), "P": (200, 214, 238)},
}


def bunny_colors(t):
    c = {k: v + (255,) for k, v in BUNNY_COL[t].items()}
    c.update({"E": (22, 16, 22, 255), "N": (236, 120, 140, 255), "M": (70, 40, 50, 255),
              "S": (210, 214, 224, 255), "T": (252, 252, 252, 255), "Y": (255, 224, 90, 255), "W": (252, 248, 236, 255),
              "B": (230, 60, 90, 255), "X": (170, 30, 60, 255), "C": (244, 200, 70, 255), "n": (190, 140, 30, 255)})
    return c


def tower(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 27, 32, 34), fill=(10, 24, 30, 130))                          # a dent in the cushion
    s = sp.sprite_from(bunny_rows(t), bunny_colors(t), True)                    # 17x17
    s = s.resize((int(s.width * 1.9), int(s.height * 1.9)), Image.NEAREST)
    img.alpha_composite(s, (1, 32 - s.height + 2))
    if selected:
        d.rounded_rectangle((0, 0, 34, 34), radius=6, outline=sp.GOLD, width=2)
    return img


# ---- cleaners, 13 wide
HAZMAT = [
    "...YYYYYYY...",
    "..YYYYYYYYY..",
    ".YYYYYYYYYYY.",
    ".YYVVVVVVVYY.",
    ".YYVwwVVVVYY.",
    ".YYVVVVVVVYY.",
    ".YYYYFFFYYYY.",
    "..YYYFfFYYY..",
    ".YYYYYYYYYYY.",
    "YYYYYYYYYYYYY",
    "YGGYYYYYYYGGY",
    ".GG.YYYYY.GG.",
]
CLEANER = [
    "...CCCCCCC...",
    "..CCCCCCCCC..",
    ".CCCCCCCCCCC.",
    "..KKKKKKKKK..",
    "..KGGKKKGGK..",
    "..KKKKKKKKK..",
    "..WWWWWWWWW..",
    "..WWWWWWWWW..",
    "...AAAAAAA...",
    ".HAAAAAAAAAH.",
    "HHAAAAAAAAAHH",
    "..AAAAAAAAA..",
]


def enemy(kind):
    if kind == 1:
        cols = {"Y": (252, 214, 40, 255), "V": (30, 40, 70, 255), "w": (200, 230, 255, 255), "F": (140, 146, 160, 255), "f": (84, 90, 104, 255), "G": (60, 170, 80, 255)}
        rows = HAZMAT
    else:
        cols = {"C": (60, 110, 220, 255), "K": (240, 196, 160, 255), "G": (160, 210, 240, 255), "W": (244, 246, 250, 255), "A": (255, 140, 40, 255), "H": (240, 120, 170, 255)}
        rows = CLEANER
    s = sp.sprite_from(rows, cols, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    s = s.crop((0, 0, min(s.width, 30), min(s.height, 30)))
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


# ---- ammo found in the sofa (35x20)
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                        # lint puff
        for (x, y, r) in ((14, 11, 6), (20, 9, 6), (18, 13, 5), (11, 8, 4), (23, 13, 4)):
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 210, 255), outline=(130, 130, 146, 255))
        d.ellipse((15, 6, 20, 10), fill=(234, 234, 242, 255))
    elif t == 2:                                      # popcorn
        for (x, y, r) in ((14, 10, 5), (20, 8, 5), (18, 13, 4), (11, 12, 3)):
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 226, 255), outline=(214, 170, 70, 255))
        d.ellipse((16, 14, 22, 18), fill=(255, 214, 80, 255), outline=(180, 120, 20, 255))
    elif t == 3:                                      # coin
        d.ellipse((9, 3, 26, 18), fill=(230, 232, 240, 255), outline=(120, 124, 140, 255))
        d.ellipse((12, 6, 23, 15), outline=(170, 174, 190, 255))
        d.rectangle((16, 8, 18, 13), fill=(170, 174, 190, 255))
    else:                                             # cheese puff
        d.arc((8, 3, 28, 19), 200, 480, fill=(255, 168, 40, 255), width=7)
        d.arc((8, 3, 28, 19), 200, 480, fill=(255, 206, 90, 255), width=3)
        for (x, y) in ((12, 9), (22, 12), (17, 14)):
            d.point((x, y), fill=(220, 120, 20, 255))
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:                                            # a puff of fluff
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(150, 150, 168, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(226, 226, 238, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(252, 252, 255, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=9, fill=(22, 36, 42, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=8, fill=(44, 68, 78, 255))
        d.rounded_rectangle((6, 3, 33, 9), radius=4, fill=(60, 88, 100, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (44, 88, 96, 255))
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
