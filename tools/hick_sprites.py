"""Sprites for the jDefense 'Double-Wide' skin: a cartoon trailer-park yard where the folks shoo stray critters
off the lawn with watermelon seeds, slippers, corn cobs and horseshoes. All in good fun."""
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (36, 22, 18, 255)


# ---- towers, 15x15 ----------------------------------------------------------------------
FARMER = [      # straw hat, overalls, big grin
    "....YYYYYYY....",
    "...YYYYYYYYY...",
    ".YYYYYYYYYYYYY.",
    "....KKKKKKK....",
    "....KkKKKkK....",
    "....KKKNKKK....",
    "....KMMMMMK....",
    "...BBWKKKWBB...",
    "..WWBBBBBBBWW..",
    "..WWBBPPPBBWW..",
    "..KWBBPPPBBWK..",
    "...BBBBBBBBB...",
    "....BBB.BBB....",
    "....BBB.BBB....",
    "...HHH...HHH...",
]
GRANNY = [      # curlers, glasses, pink housecoat, rocking chair
    "....GGGGGGG....",
    "...GGPGPGPGG...",
    "...GGGGGGGGG...",
    "....KKKKKKK....",
    "...KgkKKKgkK...",
    "....KKKKKKK....",
    "....KKRRRKK....",
    "...HHHHHHHHH...",
    "..HHHHHHHHHHH..",
    "..HHHHHHHHHHH..",
    ".WWHHHHHHHHHWW.",
    ".WWWWWWWWWWWWW.",
    ".W...........W.",
    "WWWWWWWWWWWWWWW",
    "...............",
]
BUBBA = [       # trucker cap, mullet, mustache, tank top
    "....RRRRRRR....",
    "...RRRRRRRRR...",
    "..RRRRRRRRRRRR.",
    "...MKKKKKKK....",
    "..MMKkKKKkK....",
    "..MMKKKNKKK....",
    "..M.KMMMMMK....",
    "....KKKKKKK....",
    "...WWWWWWWWW...",
    "..KWWWWWWWWWK..",
    "..KWWWWWWWWWK..",
    "...WWWWWWWWW...",
    "....JJJ.JJJ....",
    "....JJJ.JJJ....",
    "...HHH...HHH...",
]
TRUCK = [       # rusty pickup, side view, facing right
    "...............",
    "...............",
    "......CCCCC....",
    ".....CWWCWWC...",
    "...BBCWWCWWCC..",
    "BBBBBCCCCCCCCCC",
    "BXBBBCCCCCCXCCC",
    "BBBBBBBBBBBBBBL",
    "BBBBBBBBBBBBBBB",
    ".KKKBBBBBKKKBB.",
    "KKwKKBBBKKwKK..",
    "KwwwK...KwwwK..",
    "KKwKK...KKwKK..",
    ".KKK.....KKK...",
    "...............",
]
TOWER_ART = {
    1: (FARMER, {"Y": (236, 200, 96, 255), "K": (240, 190, 150, 255), "k": (30, 20, 20, 255), "N": (226, 120, 110, 255),
                 "M": (150, 90, 40, 255), "B": (60, 100, 190, 255), "W": (220, 60, 56, 255), "P": (46, 80, 160, 255), "H": (90, 56, 30, 255)}),
    2: (GRANNY, {"G": (226, 226, 232, 255), "P": (255, 140, 190, 255), "K": (244, 206, 170, 255), "g": (120, 150, 180, 255), "k": (30, 20, 20, 255),
                 "R": (230, 70, 90, 255), "H": (255, 160, 200, 255), "W": (150, 100, 56, 255)}),
    3: (BUBBA, {"R": (212, 50, 50, 255), "M": (120, 76, 36, 255), "K": (236, 184, 146, 255), "k": (30, 20, 20, 255), "N": (226, 120, 110, 255),
                "W": (240, 240, 244, 255), "J": (70, 110, 180, 255), "H": (60, 40, 30, 255)}),
    4: (TRUCK, {"B": (60, 110, 190, 255), "C": (84, 140, 216, 255), "W": (210, 236, 250, 255), "X": (170, 90, 40, 255), "L": (255, 232, 120, 255),
                "K": (30, 30, 36, 255), "w": (190, 190, 200, 255)}),
}


def tower(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 27, 32, 34), fill=(60, 40, 22, 120))                            # patch of bare dirt
    rows, cols = TOWER_ART[t]
    s = sp.sprite_from(rows, cols, True)                                           # 17x17
    s = s.resize((int(s.width * 1.9), int(s.height * 1.9)), Image.NEAREST)         # 32x32
    img.alpha_composite(s, (1, 32 - s.height + 2))
    if selected:
        d.rounded_rectangle((0, 0, 34, 34), radius=6, outline=sp.GOLD, width=2)
    return img


# ---- stray critters (front-facing) ------------------------------------------------------
DOG = [
    "DD.........DD",
    "DDD.FFFFF.DDD",
    "DDDFFFFFFFDDD",
    "DDFFkFFFkFFDD",
    ".DFFFFFFFFFD.",
    "..FFWWKWWFF..",
    "..FWWWWWWWF..",
    "...WWRRRWW...",
    "....WRRRW....",
]
CAT = [
    ".G.........G.",
    ".GG.......GG.",
    ".GGGGGGGGGGG.",
    "..GSGGGGGSG..",
    "..GGyGGGyGG..",
    "..GGGGPGGGG..",
    "-GGGGWWWGGGG-",
    "..GGGWWWGGG..",
    "...GGGGGGG...",
]


def enemy(kind):
    if kind == 1:
        cols = {"D": (110, 66, 36, 255), "F": (206, 150, 84, 255), "k": (24, 16, 12, 255), "W": (244, 232, 210, 255), "K": (30, 20, 20, 255), "R": (240, 100, 120, 255)}
        rows = DOG
    else:
        cols = {"G": (150, 156, 170, 255), "S": (92, 96, 110, 255), "y": (240, 220, 60, 255), "P": (250, 150, 170, 255), "W": (236, 236, 244, 255), "-": (240, 240, 240, 255)}
        rows = CAT
    s = sp.sprite_from(rows, cols, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    s = s.crop((0, 0, min(s.width, 30), min(s.height, 30)))
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


# ---- thrown things (35x20) --------------------------------------------------------------
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                           # watermelon seed
        d.polygon([(8, 10), (16, 5), (26, 8), (26, 12), (16, 15)], fill=(30, 24, 24, 255), outline=(0, 0, 0, 255))
        d.line((12, 8, 18, 7), fill=(150, 150, 150, 255))
    elif t == 2:                                         # flying slipper
        d.ellipse((5, 5, 29, 16), fill=(255, 150, 200, 255), outline=(150, 60, 100, 255))
        d.ellipse((19, 6, 27, 14), fill=(255, 220, 238, 255))
        d.rectangle((6, 14, 24, 16), fill=(140, 80, 100, 255))
    elif t == 3:                                         # corn cob
        d.ellipse((6, 5, 29, 15), fill=(250, 214, 60, 255), outline=(150, 110, 20, 255))
        for x in range(10, 27, 4):
            d.line((x, 6, x, 14), fill=(220, 170, 30, 255))
        d.polygon([(6, 10), (2, 5), (11, 7)], fill=(90, 170, 70, 255)); d.polygon([(6, 10), (2, 15), (11, 13)], fill=(70, 150, 60, 255))
    else:                                                # horseshoe (open end up)
        d.arc((7, 1, 28, 19), 0, 180, fill=(54, 54, 64, 255), width=6)
        d.arc((8, 2, 27, 18), 0, 180, fill=(176, 178, 192, 255), width=3)
        d.rectangle((7, 6, 12, 10), fill=(54, 54, 64, 255)); d.rectangle((23, 6, 28, 10), fill=(54, 54, 64, 255))
        d.rectangle((8, 6, 11, 9), fill=(176, 178, 192, 255)); d.rectangle((24, 6, 27, 9), fill=(176, 178, 192, 255))
        for x in (11, 17, 24):
            d.point((x, 15), fill=(54, 54, 64, 255))
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:                                               # a slice of watermelon, rind and all
        d.rounded_rectangle((0, 0, 39, 19), radius=8, fill=(30, 110, 40, 255))
        d.rounded_rectangle((3, 3, 36, 17), radius=6, fill=(232, 56, 70, 255))
        for x in (11, 19, 27):
            d.ellipse((x, 7, x + 2, 11), fill=(30, 24, 24, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=8, fill=(60, 50, 40, 255))
        d.rounded_rectangle((3, 3, 36, 17), radius=6, fill=(120, 96, 76, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (124, 134, 70, 255))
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
