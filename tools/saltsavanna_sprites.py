"""Sprites for the jDefense 'Salt & Savanna' skin: tuna defend the sea, lions come walking in from the land.
A friendly, abstract nod to the old land-versus-sea predator argument; no names, no quotes."""
from PIL import Image, ImageDraw

import treefrog_sprites as sp

OUTLINE = (8, 26, 48, 255)

# ---- tuna towers: 18x9, facing right. B back, S belly, T tail, D dorsal fin, F pectoral fin,
#      E eye, Y finlets, Z stripe
TUNA = [
    "..........DD......",
    ".........DDDD.....",
    "..T....BBYYYBBB...",
    "..TT..BBBBBBBBBBB.",
    "...TTBBBBBBBBEBBBB",
    ".TTTTZZZZZZZZZZZBB",
    "..TTTSSSSSSSSSSSS.",
    "...TT.SSSSSSSSS...",
    "..........FF......",
]
TUNA_COL = {
    1: {"B": (36, 78, 176), "S": (196, 214, 238), "T": (22, 52, 130), "D": (22, 52, 130), "F": (50, 100, 210), "Y": (36, 78, 176), "Z": (110, 160, 230)},     # bluefin
    2: {"B": (46, 98, 160), "S": (226, 230, 214), "T": (252, 212, 40), "D": (252, 212, 40), "F": (252, 212, 40), "Y": (255, 232, 70), "Z": (255, 218, 60)},   # yellowfin
    3: {"B": (30, 150, 128), "S": (214, 242, 226), "T": (20, 104, 100), "D": (20, 104, 100), "F": (60, 180, 150), "Y": (30, 150, 128), "Z": (20, 110, 100)},  # albacore-green
    4: {"B": (206, 72, 72), "S": (248, 204, 192), "T": (152, 42, 52), "D": (152, 42, 52), "F": (234, 116, 92), "Y": (206, 72, 72), "Z": (240, 130, 110)},      # bigeye red
}


def tuna(t, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 21, 33, 34), outline=(235, 250, 255, 200 if selected else 120), width=2)        # ripples
    d.ellipse((5, 24, 29, 32), outline=(235, 250, 255, 150 if selected else 70), width=1)
    cols = {k: v + (255,) for k, v in TUNA_COL[t].items()}
    cols["E"] = (255, 255, 255, 255)
    s = sp.sprite_from(TUNA, cols, True)                       # 20x11 with outline
    s = s.resize((s.width * 3 // 2 * 1, s.height * 3 // 2), Image.NEAREST) if False else s.resize((s.width * 2 - 4, s.height * 2 - 2), Image.NEAREST)
    img.alpha_composite(s, ((35 - s.width) // 2, 3))
    px = img.load()
    for yy in range(7, 8):                                      # eye pupil on the 2x sprite
        pass
    if selected:
        d.rounded_rectangle((0, 0, 34, 34), radius=6, outline=sp.GOLD, width=2)
    return img


# ---- lions: 13 wide
LION = [
    "...MMMMMMM...",
    "..MMMMMMMMM..",
    ".MMMFFFFFMMM.",
    "MMMFFFFFFFMMM",
    "MMFFEFFFEFFMM",
    "MMFFFFNFFFFMM",
    "MMFFFFNFFFFMM",
    "MMMFFKNKFFMMM",
    ".MMMFFFFFMMM.",
    "..MMMMMMMMM..",
    "...MMMMMMM...",
]
LIONESS = [
    "..AA.....AA..",
    ".AAFF...FFAA.",
    "..FFFFFFFFF..",
    ".FFFFFFFFFFF.",
    ".FFEFFFFFEFF.",
    ".FFFFFNFFFFF.",
    ".FFFFFNFFFFF.",
    "..FFFKNKFFF..",
    "...FFFFFFF...",
    "....FFFFF....",
]


def enemy(kind):
    if kind == 1:
        s = sp.sprite_from(LION, {"M": (150, 82, 34, 255), "F": (232, 176, 86, 255), "E": (30, 20, 12, 255), "N": (214, 110, 120, 255), "K": (40, 20, 16, 255)}, True)
    else:
        s = sp.sprite_from(LIONESS, {"F": (236, 190, 110, 255), "A": (170, 110, 60, 255), "E": (30, 20, 12, 255), "N": (214, 110, 120, 255), "K": (40, 20, 16, 255)}, True)
    s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    s = s.crop((0, 0, min(s.width, 30), min(s.height, 30)))
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    img.alpha_composite(s, ((30 - s.width) // 2, (30 - s.height) // 2))
    return img


# ---- bullets (35x20)
def bullet(t):
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if t == 1:                                       # water drop
        d.polygon([(17, 1), (24, 12), (22, 17), (12, 17), (10, 12)], fill=(70, 170, 255, 255), outline=(10, 60, 150, 255))
        d.ellipse((13, 9, 16, 13), fill=(220, 245, 255, 255))
    elif t == 2:                                     # bubble
        d.ellipse((9, 2, 26, 18), fill=(190, 240, 255, 90), outline=(230, 250, 255, 255))
        d.arc((12, 5, 20, 12), 200, 290, fill=(255, 255, 255, 255), width=2)
    elif t == 3:                                     # pearl
        d.ellipse((10, 3, 25, 18), fill=(246, 242, 236, 255), outline=(150, 140, 160, 255))
        d.ellipse((13, 6, 17, 10), fill=(255, 255, 255, 255))
    else:                                            # starfish
        pts = []
        import math
        for i in range(10):
            r = 9 if i % 2 == 0 else 4
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((17 + r * math.cos(a), 10 + r * math.sin(a)))
        d.polygon(pts, fill=(255, 140, 60, 255), outline=(150, 60, 20, 255))
        d.ellipse((15, 8, 19, 12), fill=(255, 200, 120, 255))
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:
        d.rounded_rectangle((0, 0, 39, 19), radius=8, fill=(10, 80, 90, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=7, fill=(40, 200, 190, 255))
        d.rounded_rectangle((5, 3, 34, 9), radius=4, fill=(170, 250, 240, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=8, fill=(40, 40, 54, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=7, fill=(112, 44, 54, 255))
        d.rounded_rectangle((5, 3, 34, 9), radius=4, fill=(140, 62, 72, 255))
    return img


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGBA", (35 * 10, 35 * 4), (24, 96, 140, 255))
    x = 0
    for t in (1, 2, 3, 4):
        sheet.alpha_composite(tuna(t, False), (x, 0))
        sheet.alpha_composite(tuna(t, True), (x, 35))
        sheet.alpha_composite(bullet(t), (x, 70))
        x += 35
    sheet.alpha_composite(enemy(1), (x, 0)); sheet.alpha_composite(enemy(2), (x + 35, 0))
    sheet.alpha_composite(sp.cursor(True), (x, 35)); sheet.alpha_composite(sp.cursor(False), (x + 36, 35))
    sheet.alpha_composite(pip(True), (x, 80)); sheet.alpha_composite(pip(False), (x + 40, 80))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(sys.argv[1])
