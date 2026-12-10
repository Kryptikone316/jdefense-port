#!/usr/bin/env python3
"""Generates the jDefense 'Treefrog' skin (a cosmetic homage to TreeFrogUI).

    ~/venvs/pydev/bin/python tools/make_treefrog_skin.py skins-extra/treefrog

Everything is drawn from code except the title picture, which reuses the TreeFrogUI
logo (pixel frog + wordmark) from TREEFROG_LOGO if that file exists. The skin only
changes looks: every file here is a drop-in for the same-named file of the 'space' skin.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treefrog_sprites as sp

TREEFROG_LOGO = os.path.expanduser("~/handhelds/sf3000-work/TreeFrogUI_main/logo.png")
FONT_BOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts", "DejaVuSans-Bold.ttf")

GOLD = sp.GOLD
GOLD_DK = sp.GOLD_DK
OUT = sp.OUTLINE


# ------------------------------------------------------------------ backdrop
def frond(d, rng, x, y, ang, length, col, hi):
    """Pinnate fern frond: a curved stem with paired leaflets, drawn at low resolution."""
    pts = []
    for i in range(0, 21):
        t = i / 20
        a = ang + 0.9 * t * (1 if math.cos(ang) > 0 else -1) * 0.5
        px = x + math.cos(a) * length * t
        py = y + math.sin(a) * length * t + 0.4 * length * t * t
        pts.append((px, py, a, t))
    d.line([(p[0], p[1]) for p in pts], fill=col, width=1)
    for px, py, a, t in pts[2:]:
        ll = length * 0.22 * (1 - t) ** 0.7 + 1
        for side in (-1, 1):
            la = a + side * 1.0
            d.line((px, py, px + math.cos(la) * ll, py + math.sin(la) * ll), fill=hi if rng.random() < 0.3 else col, width=1)


def jungle(w, h, seed, dim=1.0):
    """w x h jungle backdrop at 1/2 resolution, scaled up so it shares the sprites' pixel size."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    img = Image.new("RGB", (sw, sh))
    px = img.load()
    for y in range(sh):
        t = y / sh
        for x in range(sw):
            px[x, y] = (int(7 + 6 * t), int(24 + 20 * t), int(26 + 6 * t))
    # soft light shafts
    shafts = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shafts)
    for i in range(5):
        x0 = rng.randint(-20, sw)
        sd.polygon([(x0, 0), (x0 + 22, 0), (x0 + 70, sh), (x0 + 30, sh)], fill=(200, 255, 170, 10))
    img = Image.alpha_composite(img.convert("RGBA"), shafts).convert("RGB")
    d = ImageDraw.Draw(img)
    # distant dark foliage, then nearer ferns that stay close to the background tone
    for layer, (col, hi, n, ln) in enumerate((((10, 40, 36), (14, 52, 44), 16, 60), ((12, 52, 38), (18, 70, 48), 12, 46))):
        for _ in range(n):
            side = rng.choice("lrtb")
            if side == "l":
                x, y, a = rng.randint(-6, 12), rng.randint(0, sh), rng.uniform(-0.6, 0.6)
            elif side == "r":
                x, y, a = rng.randint(sw - 12, sw + 6), rng.randint(0, sh), math.pi + rng.uniform(-0.6, 0.6)
            elif side == "t":
                x, y, a = rng.randint(0, sw), rng.randint(-6, 8), math.pi / 2 + rng.uniform(-0.7, 0.7)
            else:
                x, y, a = rng.randint(0, sw), rng.randint(sh - 8, sh + 6), -math.pi / 2 + rng.uniform(-0.7, 0.7)
            frond(d, rng, x, y, a, ln * rng.uniform(0.6, 1.0), col, hi)
    # hanging vines
    for _ in range(9):
        x = rng.randint(0, sw)
        ln = rng.randint(18, 60)
        for y in range(ln):
            xx = x + int(2 * math.sin(y / 5.0))
            d.point((xx, y), fill=(18, 62, 40))
            if y % 7 == 3:
                d.point((xx + 1, y), fill=(26, 90, 52))
    # fireflies and sparkles
    for _ in range(26):
        x, y = rng.randint(0, sw - 1), rng.randint(0, sh - 1)
        c = rng.choice(((255, 240, 130), (150, 255, 200), (255, 200, 120)))
        d.point((x, y), fill=tuple(int(v * 0.85) for v in c))
        if rng.random() < 0.25:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.point((x + dx, y + dy), fill=tuple(int(v * 0.35) for v in c))
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ path tiles
T = 35
LO, HI = 6, 28           # path band is 23 px wide, centred in the tile


def piece_mask(arms, round_corner=None, plaza=False):
    m = np.zeros((T, T), bool)
    m[LO:HI + 1, LO:HI + 1] = True
    if "N" in arms: m[0:LO, LO:HI + 1] = True
    if "S" in arms: m[HI + 1:T, LO:HI + 1] = True
    if "W" in arms: m[LO:HI + 1, 0:LO] = True
    if "E" in arms: m[LO:HI + 1, HI + 1:T] = True
    if round_corner:                      # round the convex outer corner
        r = 9
        cx = {"E": LO + r, "W": HI - r}.get(round_corner[0])
        cy = {"S": LO + r, "N": HI - r}.get(round_corner[1])
        for y in range(T):
            for x in range(T):
                inx = (x > cx) if round_corner[0] == "E" else (x < cx)
                iny = (y > cy) if round_corner[1] == "S" else (y < cy)
                if inx and iny and m[y, x] and (x - cx) ** 2 + (y - cy) ** 2 > r * r:
                    m[y, x] = False
    if plaza:
        yy, xx = np.mgrid[0:T, 0:T]
        m |= (xx - 17) ** 2 + (yy - 17) ** 2 <= 15 ** 2
    return m


def render_piece(mask, plaza=False, seed=0):
    img = np.zeros((T, T, 4), np.uint8)
    rng = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:T, 0:T]
    # cobbles aligned to the world grid (5 x 7 px stones, rows offset) so tiles join seamlessly
    row = yy // 5
    col = (xx + (row % 2) * 3) // 7
    seam = ((yy % 5) == 0) | (((xx + (row % 2) * 3) % 7) == 0)
    tone = (np.sin(col * 12.9898 + row * 78.233) * 43758.5453) % 1.0
    base = np.stack([196 + 26 * tone, 172 + 24 * tone, 124 + 20 * tone], -1)
    base[seam] *= 0.80
    base += rng.randint(-5, 6, (T, T, 1))
    pad = np.pad(mask, 1, mode="edge")          # replicate, so a path leaving the tile has no border line
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    erp = np.pad(er, 1, mode="edge")
    inner = er & ~erp[0:T, 0:T]                    # light rim on the upper-left inside
    px = np.clip(base, 0, 255).astype(np.uint8)
    img[..., :3] = px
    img[..., 3] = mask * 255
    img[inner & mask, :3] = np.clip(px[inner & mask].astype(int) + 30, 0, 255).astype(np.uint8)
    img[edge] = (62, 46, 28, 255)
    out = Image.fromarray(img, "RGBA")
    shadow = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    sa = Image.fromarray((mask * 90).astype(np.uint8), "L")
    shadow.paste((0, 0, 0, 255), (1, 2), sa)
    res = Image.alpha_composite(shadow, out)
    if plaza:                                       # gold ring + mossy centre for the junction
        d = ImageDraw.Draw(res)
        d.ellipse((5, 5, 29, 29), outline=GOLD_DK, width=1)
        d.ellipse((6, 6, 28, 28), outline=GOLD, width=1)
        d.ellipse((12, 12, 22, 22), fill=(52, 150, 84, 255), outline=(30, 90, 52, 255))
        d.ellipse((15, 15, 19, 19), fill=(120, 215, 120, 255))
    return res


def make_tiles(out):
    pieces = {
        "horizontal path.png": piece_mask("WE"),
        "vertical path.png": piece_mask("NS"),
        "cross.png": piece_mask("NSWE"),
        "junction.png": piece_mask("NSWE", plaza=True),
        "cornerUL.png": piece_mask("NW", ("E", "S")),     # connects north and west
        "cornerUR.png": piece_mask("NE", ("W", "S")),     # north and east
        "cornerDL.png": piece_mask("SW", ("E", "N")),     # south and west
        "cornerDR.png": piece_mask("SE", ("W", "N")),     # south and east
    }
    for name, m in pieces.items():
        render_piece(m, plaza=(name == "junction.png"), seed=7).save(os.path.join(out, name))


# ------------------------------------------------------------------ portal and home
def moss(d, rng, box, n=40):
    x0, y0, x1, y1 = box
    for _ in range(n):
        d.point((rng.randint(x0, x1), rng.randint(y0, y1)), fill=rng.choice(((60, 140, 70, 255), (86, 170, 86, 255), (40, 100, 56, 255))))


def make_portal():
    """Stone arch with a swirling teal-purple pond inside: where the flies come from (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    # swirl
    sw = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    sp_px = sw.load()
    for y in range(18, 66):
        for x in range(8, 28):
            dx, dy = (x - 17.5) / 9.5, (y - 46) / 24
            r = math.hypot(dx, dy)
            if r > 1.0 or (y < 30 and (x - 17.5) ** 2 / 90 + (y - 30) ** 2 / 150 > 1 and False):
                continue
            ang = math.atan2(dy, dx) + r * 5
            v = 0.5 + 0.5 * math.sin(ang * 2)
            c = sp.lerp((120, 60, 210), (50, 230, 210), v)
            sp_px[x, y] = tuple(int(q * (1.0 - 0.35 * r)) for q in c) + (255,)
    d_mask = Image.new("L", (35, 70), 0)
    ImageDraw.Draw(d_mask).rounded_rectangle((8, 16, 27, 66), radius=9, fill=255)
    img.paste(sw, (0, 0), d_mask)
    # stones: two pillars and a curved lintel
    stone, stone_hi, stone_dk = (122, 126, 112, 255), (164, 168, 148, 255), (76, 82, 74, 255)
    d.rounded_rectangle((2, 20, 9, 68), radius=2, fill=stone, outline=OUT)
    d.rounded_rectangle((26, 20, 33, 68), radius=2, fill=stone, outline=OUT)
    d.rounded_rectangle((3, 10, 32, 21), radius=5, fill=stone, outline=OUT)
    d.rectangle((4, 11, 30, 12), fill=stone_hi)
    for y in (28, 38, 48, 58):
        d.line((2, y, 9, y), fill=stone_dk)
        d.line((26, y, 33, y), fill=stone_dk)
    d.line((17, 10, 17, 21), fill=stone_dk)
    d.polygon([(17, 3), (21, 9), (17, 12), (13, 9)], fill=GOLD, outline=GOLD_DK)       # gold keystone
    moss(d, rng, (2, 10, 33, 68), 70)
    return img


def make_home():
    """The citizens' home: a mushroom house with a gold-knobbed door and a lit window (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cream, cream_dk = (244, 228, 190, 255), (206, 184, 140, 255)
    d.rounded_rectangle((9, 34, 26, 67), radius=4, fill=cream, outline=OUT)
    d.rectangle((10, 36, 12, 66), fill=(255, 244, 214, 255))
    d.rectangle((22, 36, 25, 66), fill=cream_dk)
    # cap
    d.pieslice((0, 8, 34, 52), 180, 360, fill=(214, 52, 62, 255), outline=OUT)
    d.pieslice((3, 11, 31, 45), 180, 300, fill=(238, 82, 84, 255))
    d.rectangle((1, 30, 33, 36), fill=(170, 34, 50, 255), outline=OUT)
    for (cx, cy, r) in ((9, 20, 3), (20, 14, 3), (26, 26, 2), (15, 27, 2)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 250, 235, 255))
    # door and window
    d.rounded_rectangle((13, 48, 22, 67), radius=4, fill=(112, 70, 40, 255), outline=OUT)
    d.line((17, 50, 17, 66), fill=(80, 48, 28, 255))
    d.ellipse((19, 58, 20, 59), fill=GOLD)
    d.ellipse((10, 40, 15, 45), fill=(255, 226, 120, 255), outline=OUT)
    d.ellipse((21, 40, 25, 44), fill=(255, 226, 120, 255), outline=OUT)
    # sprout flag
    d.line((17, 8, 17, 2), fill=(60, 150, 70, 255))
    d.polygon([(17, 2), (24, 0), (22, 5)], fill=(110, 210, 90, 255))
    d.ellipse((5, 64, 30, 69), fill=(40, 120, 64, 255))           # grass tuft at the base
    return img


# ------------------------------------------------------------------ hud
def gold_frame(d, box, radius, width=3):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=radius, outline=GOLD_DK, width=width)
    d.rounded_rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), radius=radius - 1, outline=GOLD, width=max(1, width - 2))


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=9, fill=(10, 34, 30, 255))
    bg = jungle(245, 70, 11, 1.3).convert("RGBA")
    m = Image.new("L", (245, 70), 0)
    ImageDraw.Draw(m).rounded_rectangle((2, 2, 242, 67), radius=8, fill=255)
    img.paste(bg, (0, 0), m)
    d = ImageDraw.Draw(img)
    for x in (59, 117, 172):                                       # column dividers
        d.line((x, 8, x, 61), fill=(236, 190, 70, 70))
    gold_frame(d, (0, 0, 244, 69), 9)
    for (x, y) in ((6, 6), (238, 6), (6, 63), (238, 63)):          # corner studs
        d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=GOLD)
    return img


def make_bar():
    img = jungle(770, 160, 21, 0.9)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 769, 1), fill=GOLD)
    d.rectangle((0, 2, 769, 3), fill=GOLD_DK)
    d.rectangle((0, 4, 769, 5), fill=(8, 20, 18))
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = jungle(w, h, 5, 1.0).convert("RGBA")
    # vignette so the title stands out
    v = Image.new("L", (w, h), 0)
    ImageDraw.Draw(v).ellipse((60, 20, w - 60, h - 160), fill=170)
    v = v.filter(ImageFilter.GaussianBlur(70))
    img = Image.composite(Image.new("RGBA", (w, h), (4, 14, 14, 255)), img, v.point(lambda p: 170 - p))
    d = ImageDraw.Draw(img)
    # title
    font = ImageFont.truetype(FONT_BOLD, 112)
    text = "jDefense"
    tw = d.textlength(text, font=font)
    x0, y0 = (w - tw) / 2, 28
    for ox, oy in ((4, 5), (3, 4)):
        d.text((x0 + ox, y0 + oy), text, font=font, fill=(0, 10, 8, 255))
    for ox in (-2, 2):
        for oy in (-2, 2):
            d.text((x0 + ox, y0 + oy), text, font=font, fill=(90, 60, 10, 255))
    d.text((x0, y0), text, font=font, fill=(250, 214, 96, 255))
    # TreeFrogUI logo (black background -> alpha from brightness)
    if os.path.exists(TREEFROG_LOGO):
        lg = Image.open(TREEFROG_LOGO).convert("RGB").crop((190, 340, 1470, 650))
        a = np.asarray(lg).astype(np.float32)
        al = np.clip((a.max(-1) - 22.0) * 4.0, 0, 255)      # drop the logo's faint dark paper texture
        rgba = np.dstack([np.clip(a * (255.0 / np.maximum(a.max(-1, keepdims=True), 1)), 0, 255), al]).astype(np.uint8)
        lgo = Image.fromarray(rgba, "RGBA")
        lgo = lgo.resize((600, int(600 * lgo.height / lgo.width)), Image.LANCZOS)
        img.alpha_composite(lgo, ((w - lgo.width) // 2, 190))
    small = ImageFont.truetype(FONT_BOLD, 21)
    cap = "a TreeFrogUI skin"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 1, 341), cap, font=small, fill=(0, 10, 8, 255))
    d.text(((w - cw) / 2, 340), cap, font=small, fill=(150, 235, 160, 255))
    d.line(((w - 300) / 2, 332, (w + 300) / 2, 332), fill=GOLD_DK, width=1)
    # fade the sides to black: the game shows this picture with black margins on a 4:3 screen
    fade = np.ones((h, w), np.float32)
    for x in range(w):
        fade[:, x] = min(1.0, x / 110.0, (w - 1 - x) / 110.0)
    arr = np.asarray(img.convert("RGB")).astype(np.float32) * fade[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ------------------------------------------------------------------ main
CONFIG = """name=Treefrog
## A cosmetic skin, a tribute to TreeFrogUI. Gameplay is untouched.
## TOWERS ##
tower.1=tower1.png
tower.2=tower2.png
tower.3=tower3.png
tower.4=tower4.png
tower.1.bullet=bullet1.png
tower.2.bullet=bullet2.png
tower.3.bullet=bullet3.png
tower.4.bullet=bullet4.png
tower.1.selected=tower1s.png
tower.2.selected=tower2s.png
tower.3.selected=tower3s.png
tower.4.selected=tower4s.png

## ENEMIES ##
enemy.1=enemy1.png
enemy.2=enemy2.png

## Course Pieces ##
course.SW=cornerDL.png
course.SE=cornerDR.png
course.NW=cornerUL.png
course.NE=cornerUR.png
course.EW=vertical path.png
course.NS=horizontal path.png
course.NSEW=cross.png
course.split=junction.png
course.start=portal.png
course.stop=castle.png

## BACKGROUNDS ##
background.menu=menuBG.png
background.menu.top=tMenuBG.png
background=bigBG.png
background.splash=loadScreen.png

## OTHER ##
upgrade.valid=green.png
upgrade.invalid=red.png
cursor.valid=selection.png
cursor.invalid=badselection.png

## HUD text colours (RRGGBB), read by the native port; the Java game ignores them ##
hud.label=C8E6BE
hud.time=FFC83C
hud.citizens=7CC4FF
hud.wave=FF7468
hud.money=6EF078
"""


README = """Treefrog skin for jDefense (SF3500 port)

A cosmetic tribute to TreeFrogUI: pixel frogs in the logo's fern-and-gradient style as towers,
dragonflies and fireflies as enemies, a mushroom house as the castle, jungle ferns and gold frames.
It changes looks only; gameplay is the original jDefense.

Drawn by code (tools/make_treefrog_skin.py in native-source's parent project), released under the
GNU GPL v2 with the game. The title picture shows the TreeFrogUI logo, which belongs to TreeFrogUI.
Title text uses DejaVu Sans Bold (free licence, see fonts/).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(sp.tower(t, False), "tower%d.png" % t)
        save(sp.tower(t, True), "tower%ds.png" % t)
        save(sp.bullet(t), "bullet%d.png" % t)
    save(sp.enemy(1), "enemy1.png")
    save(sp.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(sp.pip(True), "green.png")
    save(sp.pip(False), "red.png")
    make_tiles(out)
    save(make_portal(), "portal.png")
    save(make_home(), "castle.png")
    save(jungle(770, 490, 1, 1.0), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    with open(os.path.join(out, "skin.config"), "w") as f:
        f.write(CONFIG)
    with open(os.path.join(out, "README.txt"), "w") as f:
        f.write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/treefrog")
