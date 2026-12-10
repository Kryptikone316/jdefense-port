"""Pixel-art sprites for the jDefense 'Treefrog' skin (homage to TreeFrogUI).

Everything is drawn from code so the skin can be regenerated: frogs use the
TreeFrogUI logo's look (side-profile pixel frog, fern-leaf pattern, colour
gradient); enemies are dragonflies and fireflies; bullets are glowing orbs.
"""
from PIL import Image, ImageDraw

OUTLINE = (14, 34, 28, 255)
GOLD = (236, 190, 70, 255)
GOLD_DK = (150, 108, 30, 255)

# '.' empty, 'X' body, 'E' eye white, 'P' pupil, 'B' belly/throat (lighter), 'M' mouth line
FROG = [
    "...........EEE....",
    "..........EEEPE...",
    ".........XEEEEEX..",
    "........XXXXXXXXX.",
    ".......XXXXXXXXXXX",
    "......XXXXXXXXXXXX",
    ".....XXXXXXXXMMMMM",
    "....XXXXXXXXXXXXX.",
    "...XXXXXXXXXXBBB..",
    "..XXXXXXXXXXXBBBX.",
    ".XXXXXXXXXXXXXBBX.",
    "XXXXXXXXXXXXXXXXX.",
    "XXXXXXXXXXXXXX.XXX",
    ".XXXXXXXXXXXXXXXXX",
]

# gradient stops run from the tail (bottom-left) to the head (top-right), like the logo
PALETTES = {
    1: [(0.0, (30, 140, 190)), (0.35, (40, 190, 90)), (0.7, (130, 215, 40)), (1.0, (245, 215, 40))],   # logo: teal > green > yellow
    2: [(0.0, (190, 40, 70)), (0.45, (240, 90, 60)), (0.8, (250, 160, 40)), (1.0, (255, 215, 70))],     # warm: red > orange
    3: [(0.0, (60, 80, 200)), (0.4, (130, 70, 200)), (0.75, (210, 70, 170)), (1.0, (255, 140, 190))],   # cool: blue > purple > pink
    4: [(0.0, (20, 120, 150)), (0.4, (30, 190, 170)), (0.75, (90, 225, 190)), (1.0, (200, 250, 170))],  # teal: deep > mint
}


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(stops, t):
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            return lerp(c0, c1, (t - t0) / (t1 - t0 or 1))
    return stops[-1][1]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def frog_pixels(type_):
    """15x13 frog in the type's gradient with fern leaflets, plus a dark outline (17x15 RGBA)."""
    h, w = len(FROG), len(FROG[0])
    img = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    px = img.load()
    stops = PALETTES[type_]
    for y, row in enumerate(FROG):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            t = (x / (w - 1) + (1 - y / (h - 1))) / 2
            c = gradient(stops, t)
            # fern leaflets: short diagonal dashes that darken every few pixels
            if ch == "X" and ((x + 2 * y) % 5 == 0 or (x - y) % 7 == 3):
                c = shade(c, 0.78)
            if ch == "B":
                c = shade(c, 1.22)
            if ch == "E":
                c = (250, 250, 240)
            if ch == "P":
                c = (20, 24, 30)
            if ch == "M":
                c = (24, 44, 36)
            px[x + 1, y + 1] = c + (255,)
    # outline: 4-neighbour dilation
    base = img.copy().load()
    for y in range(h + 2):
        for x in range(w + 2):
            if base[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w + 2 and 0 <= ny < h + 2 and base[nx, ny][3]:
                    px[x, y] = OUTLINE
                    break
    return img


def lily_pad(selected):
    """Round pad under each frog (35 wide x 12 tall) so towers read as frogs sitting on the swamp."""
    img = Image.new("RGBA", (35, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 1, 34, 11), fill=OUTLINE)
    d.ellipse((1, 2, 33, 10), fill=(46, 150, 80, 255) if not selected else (96, 200, 100, 255))
    d.ellipse((4, 3, 30, 8), fill=(62, 178, 96, 255) if not selected else (130, 226, 120, 255))
    d.polygon([(17, 6), (23, 1), (27, 3)], fill=(0, 0, 0, 0))     # the notch of a lily pad
    d.line((17, 6, 24, 2), fill=OUTLINE)
    return img


def tower(type_, selected):
    img = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    img.alpha_composite(lily_pad(selected), (0, 23))
    f = frog_pixels(type_)                       # 20x16 incl. outline, drawn at 1.7x ~ 34x27
    f = f.resize((f.width * 17 // 10, f.height * 17 // 10), Image.NEAREST)
    img.alpha_composite(f, (0, 28 - f.height + 2))
    if selected:     # gold halo ring: the Java 'selected' tower is the same icon with a highlight
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, 34, 34), radius=6, outline=GOLD, width=2)
    return img


# ---------------------------------------------------------------- enemies (30x30)
DRAGONFLY = [
    ".....RBR.....",
    ".....BBB.....",
    "WWWWW.B.WWWWW",
    "WWWWWBBBWWWWW",
    "WWWWW.B.WWWWW",
    ".WWWWWBWWWWW.",
    "..WWWWBWWWW..",
    "......B......",
    "......B......",
    "......B......",
    ".....BBB.....",
]
FIREFLY = [
    "....DDDD....",
    "...DDDDDD...",
    ".WW.DDDD.WW.",
    "WWWWDDDDWWWW",
    "WWW.DDDD.WWW",
    "....GGGG....",
    "...GGGGGG...",
    "...GGHHGG...",
    "...GGHHGG...",
    "....GGGG....",
]


def sprite_from(rows, colors, outline=True):
    h, w = len(rows), len(rows[0])
    img = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x + 1, y + 1] = colors[ch]
    if outline:
        base = img.copy().load()
        for y in range(h + 2):
            for x in range(w + 2):
                if base[x, y][3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w + 2 and 0 <= ny < h + 2 and base[nx, ny][3] == 255:
                        px[x, y] = OUTLINE
                        break
    return img


def enemy(kind):
    if kind == 1:
        s = sprite_from(DRAGONFLY, {"W": (200, 240, 255, 175), "B": (70, 160, 255, 255), "R": (255, 70, 70, 255)}, True)
        s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)          # 30x26, wings stay see-through
    else:
        s = sprite_from(FIREFLY, {"W": (255, 250, 210, 150), "D": (70, 40, 30, 255), "G": (235, 220, 60, 255), "H": (255, 255, 200, 255)}, False)
        s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    img = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
    if kind == 2:                                                          # soft glow behind the lantern
        gd = ImageDraw.Draw(img)
        gd.ellipse((6, 10, 24, 29), fill=(255, 235, 80, 70))
    img.alpha_composite(s.crop((0, 0, min(30, s.width), min(30, s.height))), ((30 - min(30, s.width)) // 2, (30 - min(30, s.height)) // 2))
    return img


# ---------------------------------------------------------------- bullets (35x20)
ORB = [
    "...OOO...",
    "..OOOOO..",
    ".OOHHOOO.",
    "OOOHHOOOO",
    "OOOOOOOOO",
    "OOOOOOOOO",
    ".OOOOOOO.",
    "..OOOOO..",
    "...OOO...",
]
BULLET_COL = {1: (90, 210, 255), 2: (255, 150, 40), 3: (190, 90, 255), 4: (110, 255, 190)}


def bullet(type_):
    col = BULLET_COL[type_]
    img = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    o = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
    px = o.load()
    for y, row in enumerate(ORB):
        for x, ch in enumerate(row):
            if ch == "O":
                px[x, y] = shade(col, 0.85 + 0.2 * (1 - y / 9)) + (255,)
            elif ch == "H":
                px[x, y] = (255, 255, 255, 255)
    o = o.resize((18, 18), Image.NEAREST)
    glow = Image.new("RGBA", (35, 20), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((8, 0, 26, 19), fill=col + (70,))
    img.alpha_composite(glow)
    img.alpha_composite(o, (8, 1))
    return img


# ---------------------------------------------------------------- cursor and pips
def cursor(valid):
    img = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = GOLD if valid else (255, 70, 60, 255)
    for (x0, y0, sx, sy) in ((1, 1, 1, 1), (34, 1, -1, 1), (1, 34, 1, -1), (34, 34, -1, -1)):
        d.line((x0, y0, x0 + 9 * sx, y0), fill=col, width=3)
        d.line((x0, y0, x0, y0 + 9 * sy), fill=col, width=3)
    if valid:
        d.ellipse((13, 13, 22, 22), outline=col + (0,) if False else col, width=1)
    else:
        d.line((10, 10, 25, 25), fill=col, width=3)
        d.line((25, 10, 10, 25), fill=col, width=3)
    return img


def pip(on):
    img = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if on:
        d.rounded_rectangle((0, 0, 39, 19), radius=6, fill=GOLD_DK)
        d.rounded_rectangle((2, 2, 37, 17), radius=5, fill=(90, 205, 70, 255))
        d.rounded_rectangle((4, 3, 35, 9), radius=3, fill=(170, 245, 110, 255))
    else:
        d.rounded_rectangle((0, 0, 39, 19), radius=6, fill=(60, 50, 40, 255))
        d.rounded_rectangle((2, 2, 37, 17), radius=5, fill=(120, 36, 40, 255))
        d.rounded_rectangle((4, 3, 35, 9), radius=3, fill=(150, 52, 54, 255))
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    sheet = Image.new("RGBA", (35 * 12, 35 * 4), (40, 70, 50, 255))
    x = 0
    for t in (1, 2, 3, 4):
        sheet.alpha_composite(tower(t, False), (x, 0))
        sheet.alpha_composite(tower(t, True), (x, 35))
        sheet.alpha_composite(bullet(t), (x, 70))
        x += 35
    sheet.alpha_composite(enemy(1), (x, 0)); sheet.alpha_composite(enemy(2), (x + 35, 0))
    sheet.alpha_composite(cursor(True), (x, 35)); sheet.alpha_composite(cursor(False), (x + 36, 35))
    sheet.alpha_composite(pip(True), (x, 80)); sheet.alpha_composite(pip(False), (x + 40, 80))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out)
