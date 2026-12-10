"""Pixel-art sprites for the jDefense 'Medieval' skin: knights-and-castles at its most generic
(on purpose): stone towers with pointed roofs, goblins and skeletons, arrows and cannonballs."""
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (30, 24, 28, 255)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


# ---------------------------------------------------------------- towers (15x15 pixel grids)
# S stone, s mortar, L light stone, R roof, r roof highlight, D dark opening, Y lit window,
# B black, F flame, G gold, X red banner, W white
TOWER_ROWS = {
    1: [   # archer tower: green cone roof, arrow slit
        ".......R.......",
        "......RRR......",
        ".....RRrRR.....",
        "....RRRrRRR....",
        "...RRRRrRRRR...",
        "..RRRRRRRRRRR..",
        "...SSSSSSSSS...",
        "...SLSSSSSLS...",
        "...SSSDDDSSS...",
        "...SSSDDDSSS...",
        "...SSSSSSSSS...",
        "...SsSSSSSsS...",
        "..SSSSSSSSSSS..",
        "..SLSSsSSsSLS..",
        "..SSSSSSSSSSS..",
    ],
    2: [   # cannon tower: battlements and a black cannon
        "...............",
        "...............",
        "..S.S.S.S.S....",
        "..SSSSSSSSS....",
        "..SSSSSSSSS....",
        "..SLSSSSSSSBBBF",
        "..SSSSSSSSBBBBF",
        "..SSSSSSSSSBBB.",
        "..SSSDDSSSSSS..",
        "..SSSDDSSSSSS..",
        "..SsSSSSSSsSS..",
        ".SSSSSSSSSSSSS.",
        ".SLSSsSSsSSSLS.",
        ".SSSSSSSSSSSSS.",
        ".SSSSSSSSSSSSS.",
    ],
    3: [   # wizard tower: tall purple cone with a gold star, glowing window
        ".......G.......",
        "......GGG......",
        "......RRR......",
        ".....RRRRR.....",
        ".....RrRRR.....",
        "....RRRrRRR....",
        "...RRRRRRRRR...",
        "..RRRRRRRRRRR..",
        "....SSSSSSS....",
        "....SSYYYSS....",
        "....SSYYYSS....",
        "....SSSSSSS....",
        "...SSSSSSSSS...",
        "...SLSSsSSLS...",
        "...SSSSSSSSS...",
    ],
    4: [   # king's keep: gold dome, red band, a proper gate
        ".......G.......",
        "......GGG......",
        ".....GGGGG.....",
        "....GGGWGGG....",
        "...GGGGWGGGG...",
        "..GGGGGGGGGGG..",
        "..XXXXXXXXXXX..",
        "...SSSSSSSSS...",
        "...SSYSSSYSS...",
        "...SSSSSSSSS...",
        "...SSSDDDSSS...",
        "...SSSDDDSSS...",
        "..SSSSDDDSSSS..",
        "..SLSSDDDsSLS..",
        "..SSSSSSSSSSS..",
    ],
}
TOWER_COL = {
    1: {"S": (156, 158, 168), "R": (64, 168, 78)},
    2: {"S": (116, 106, 108), "R": (150, 60, 50)},
    3: {"S": (132, 142, 184), "R": (136, 74, 196)},
    4: {"S": (232, 218, 178), "R": (240, 190, 56)},
}


def tower_colors(t):
    base = TOWER_COL[t]
    S, R = base["S"], base["R"]
    return {
        "S": S + (255,), "s": shade(S, 0.68) + (255,), "L": shade(S, 1.2) + (255,),
        "R": R + (255,), "r": shade(R, 1.3) + (255,),
        "D": (28, 22, 30, 255), "Y": (255, 232, 120, 255), "B": (34, 34, 40, 255),
        "F": (255, 150, 40, 255), "G": (244, 196, 60, 255), "X": (204, 40, 52, 255), "W": (255, 250, 220, 255),
    }


def tower(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if selected:
        d.rounded_rectangle((0, 0, 34, 34), radius=6, fill=(255, 220, 90, 70), outline=sp.GOLD, width=2)
    d.ellipse((3, 27, 31, 34), fill=(0, 0, 0, 70))                     # ground shadow
    s = sp.sprite_from(TOWER_ROWS[t], tower_colors(t), True)          # 17x17
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)          # 34x34
    img.alpha_composite(s, (0, 1))
    return img


# ---------------------------------------------------------------- enemies
GOBLIN = [
    "G...........G",
    "GG..GGGGG..GG",
    ".GGGGGGGGGGG.",
    "..GGGGGGGGG..",
    "..GRRGGGRRG..",
    "..GGGGgGGGG..",
    "..GGGGGGGGG..",
    "...GWGWGWG...",
    "...GGGGGGG...",
    "....GGGGG....",
]
SKULL = [
    "...WWWWWWW...",
    "..WWWWWWWWW..",
    ".WWWWWWWWWWW.",
    ".WWKKWWWKKWW.",
    ".WWKKWWWKKWW.",
    ".WWWWWKWWWWW.",
    "..WWWWWWWWW..",
    "...WWWWWWW...",
    "...WKWKWKW...",
    "...WWWWWWW...",
]


def enemy(kind):
    if kind == 1:
        cols = {"G": (92, 190, 70, 255), "g": (50, 120, 44, 255), "R": (255, 70, 50, 255), "W": (255, 250, 230, 255)}
        rows = GOBLIN
    else:
        cols = {"W": (240, 238, 226, 255), "K": (30, 24, 36, 255)}
        rows = SKULL
    s = sp.sprite_from(rows, cols, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2 + 1))
    return img


# ---------------------------------------------------------------- bullets (35x20)
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                      # arrow
        d.line((6, 10, 28, 10), fill=(150, 98, 46, 255), width=2)
        d.polygon([(34, 10), (27, 6), (27, 14)], fill=(190, 194, 205, 255), outline=OUTLINE)
        d.polygon([(4, 10), (9, 5), (11, 10), (9, 15)], fill=(220, 60, 60, 255), outline=OUTLINE)
    elif t == 2:                                    # cannonball with a spark
        d.ellipse((9, 3, 26, 17), fill=(40, 40, 48, 255), outline=OUTLINE)
        d.ellipse((12, 5, 16, 9), fill=(120, 124, 140, 255))
        d.ellipse((5, 7, 11, 13), fill=(255, 190, 60, 160))
    elif t == 3:                                    # magic star
        d.ellipse((8, 1, 28, 19), fill=(170, 100, 255, 80))
        pts = [(17, 2), (20, 8), (27, 8), (21, 12), (23, 18), (17, 14), (11, 18), (13, 12), (7, 8), (14, 8)]
        d.polygon(pts, fill=(200, 140, 255, 255), outline=(250, 230, 255, 255))
    else:                                           # royal gold coin
        d.ellipse((8, 2, 27, 18), fill=(244, 196, 60, 255), outline=(150, 100, 20, 255))
        d.ellipse((12, 5, 23, 15), outline=(186, 138, 30, 255), width=1)
        d.rectangle((16, 7, 18, 13), fill=(186, 138, 30, 255))
    return img


# ---------------------------------------------------------------- upgrade pips
def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:
        d.rounded_rectangle((0, 0, 39, 19), radius=7, fill=(120, 84, 30, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=6, fill=(40, 170, 90, 255))
        d.rounded_rectangle((5, 3, 34, 9), radius=4, fill=(120, 240, 150, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=7, fill=(70, 56, 48, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=6, fill=(110, 30, 44, 255))
        d.rounded_rectangle((5, 3, 34, 9), radius=4, fill=(142, 46, 60, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (86, 150, 66, 255))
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
