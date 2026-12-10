#!/usr/bin/env python3
"""Generates the jDefense 'Medieval' skin: a deliberately generic, cheerful knights-and-castles look.

    ~/venvs/pydev/bin/python tools/make_medieval_skin.py skins-extra/medieval

Cosmetic only: every file is a drop-in for the same-named file of the 'space' skin.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import medieval_sprites as ms
import treefrog_sprites as sp
import make_treefrog_skin as tf          # reuse the tile geometry

SERIF_BOLD = os.path.join(HERE, "fonts", "DejaVuSerif-Bold.ttf")
OUT = ms.OUTLINE
GOLD, GOLD_DK = sp.GOLD, sp.GOLD_DK


# ------------------------------------------------------------------ meadow
def tree(d, x, y, r, trunk=True):
    if trunk:
        d.rectangle((x - 1, y, x + 1, y + r), fill=(96, 62, 34))
    for (dx, dy, rr, c) in ((0, 0, r, (30, 96, 44)), (-r // 3, -r // 4, r * 3 // 4, (40, 120, 54)), (r // 3, -r // 3, r * 2 // 3, (54, 142, 64))):
        d.ellipse((x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr), fill=c)


def meadow(w, h, seed, dim=1.0):
    """Grass with tufts, flowers and round trees near the edges, drawn at half size and doubled."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    a = np.zeros((sh, sw, 3), np.float32)
    a[:] = (70, 138, 56)
    noise = np.random.RandomState(seed).randint(-7, 8, (sh, sw, 1))
    a += noise
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    for _ in range(sw * sh // 40):                           # grass tufts
        x, y = rng.randint(1, sw - 2), rng.randint(2, sh - 1)
        d.line((x, y, x, y - 1), fill=(46, 108, 42))
        d.point((x + 1, y), fill=(90, 164, 70))
    for _ in range(sw * sh // 400):                          # flowers
        x, y = rng.randint(1, sw - 2), rng.randint(1, sh - 2)
        d.point((x, y), fill=rng.choice(((255, 244, 200), (250, 220, 70), (240, 110, 130))))
    for _ in range(18):                                      # trees and bushes crowd the border, centre stays open
        side = rng.choice("lrtb")
        if side == "l":
            x, y = rng.randint(-2, 12), rng.randint(0, sh)
        elif side == "r":
            x, y = rng.randint(sw - 12, sw + 2), rng.randint(0, sh)
        elif side == "t":
            x, y = rng.randint(0, sw), rng.randint(-2, 10)
        else:
            x, y = rng.randint(0, sw), rng.randint(sh - 10, sh + 2)
        tree(d, x, y, rng.randint(5, 9), trunk=rng.random() < 0.6)
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ road
def render_road(mask, plaza, seed=3):
    T = tf.T
    rng = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:T, 0:T]
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (196, 152, 98)
    base += rng.randint(-9, 10, (T, T, 1))
    peb = rng.rand(T, T) < 0.07
    base[peb] = (150, 112, 70)
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    erp = np.pad(er, 1, mode="edge")
    inner = er & ~erp[0:T, 0:T]
    img = np.zeros((T, T, 4), np.uint8)
    img[..., :3] = np.clip(base, 0, 255).astype(np.uint8)
    img[..., 3] = mask * 255
    img[inner & mask, :3] = np.clip(img[inner & mask, :3].astype(int) + 26, 0, 255).astype(np.uint8)
    img[edge] = (104, 72, 40, 255)
    out = Image.fromarray(img, "RGBA")
    shadow = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 255), (1, 2), Image.fromarray((mask * 80).astype(np.uint8), "L"))
    res = Image.alpha_composite(shadow, out)
    if plaza:                                   # cobbled crossroads with a little signpost
        d = ImageDraw.Draw(res)
        d.ellipse((4, 4, 30, 30), fill=(146, 148, 156, 255), outline=(70, 70, 82, 255))
        for (cx, cy) in ((10, 12), (17, 9), (24, 13), (9, 20), (17, 17), (25, 21), (14, 25), (21, 26)):
            d.ellipse((cx - 3, cy - 2, cx + 3, cy + 2), outline=(98, 100, 112, 255), fill=(166, 168, 176, 255))
        d.rectangle((16, 11, 18, 24), fill=(110, 72, 38, 255))
        d.polygon([(18, 12), (26, 14), (18, 16)], fill=(150, 100, 52, 255), outline=OUT)
        d.polygon([(16, 17), (9, 19), (16, 21)], fill=(150, 100, 52, 255), outline=OUT)
    return res


def make_tiles(out):
    for name, m, plaza in (
        ("horizontal path.png", tf.piece_mask("WE"), False), ("vertical path.png", tf.piece_mask("NS"), False),
        ("cross.png", tf.piece_mask("NSWE"), False), ("junction.png", tf.piece_mask("NSWE", plaza=True), True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False),
    ):
        render_road(m, plaza).save(os.path.join(out, name))


# ------------------------------------------------------------------ cave and castle
def make_cave():
    """The enemies' spawn: a rocky hill with a dark cave and two glowing red eyes (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rock, rock_hi, rock_dk = (122, 112, 104, 255), (160, 150, 140, 255), (84, 76, 72, 255)
    d.polygon([(1, 68), (3, 40), (9, 24), (17, 16), (25, 24), (31, 40), (34, 68)], fill=rock, outline=OUT)
    d.polygon([(9, 26), (17, 18), (14, 30)], fill=rock_hi)
    for (x, y) in ((6, 50), (27, 46), (24, 34), (10, 40), (29, 60), (4, 62)):
        d.ellipse((x - 2, y - 2, x + 2, y + 1), fill=rock_dk)
    d.pieslice((8, 36, 27, 80), 180, 360, fill=(14, 8, 16, 255), outline=OUT)         # cave mouth
    d.rectangle((8, 58, 27, 69), fill=(14, 8, 16, 255))
    d.ellipse((12, 50, 15, 53), fill=(255, 50, 40, 255)); d.ellipse((20, 50, 23, 53), fill=(255, 50, 40, 255))
    d.point((13, 51), fill=(255, 230, 160, 255)); d.point((21, 51), fill=(255, 230, 160, 255))
    d.rectangle((16, 4, 18, 18), fill=(90, 56, 30, 255))                                # a skull-and-bones flag, naturally
    d.polygon([(18, 4), (30, 8), (18, 13)], fill=(40, 30, 40, 255), outline=OUT)
    d.ellipse((21, 6, 25, 10), fill=(240, 238, 226, 255))
    return img


def make_castle():
    """A storybook castle: two towers with red cone roofs and flags, a gate with a portcullis (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    st, st_hi, st_dk = (176, 178, 190, 255), (206, 208, 218, 255), (116, 118, 134, 255)
    d.rectangle((10, 36, 25, 67), fill=st, outline=OUT)                                  # curtain wall
    for x in (10, 15, 20):
        d.rectangle((x, 32, x + 3, 36), fill=st, outline=OUT)                            # battlements
    for (x0, x1) in ((1, 11), (24, 34)):                                                 # towers
        d.rectangle((x0, 24, x1, 67), fill=st, outline=OUT)
        d.rectangle((x0 + 1, 25, x0 + 2, 66), fill=st_hi)
        d.rectangle((x0, 20, x1, 24), fill=st_dk, outline=OUT)
        d.polygon([(x0 - 1, 20), ((x0 + x1) // 2, 8), (x1 + 1, 20)], fill=(206, 50, 54, 255), outline=OUT)
        d.rectangle(((x0 + x1) // 2 - 1, 35, (x0 + x1) // 2 + 1, 42), fill=(30, 24, 34, 255))     # arrow slits
    d.line((6, 8, 6, 1), fill=(90, 56, 30, 255))
    d.polygon([(6, 1), (13, 3), (6, 6)], fill=(60, 110, 230, 255), outline=OUT)                # blue pennant
    d.line((29, 8, 29, 1), fill=(90, 56, 30, 255))
    d.polygon([(29, 1), (22, 3), (29, 6)], fill=(240, 200, 60, 255), outline=OUT)             # gold pennant
    d.pieslice((13, 46, 22, 66), 180, 360, fill=(52, 36, 28, 255), outline=OUT)               # gate
    d.rectangle((13, 56, 22, 67), fill=(52, 36, 28, 255))
    for x in (15, 17, 19, 21):
        d.line((x, 50, x, 67), fill=(150, 150, 160, 255))
    d.line((13, 58, 22, 58), fill=(150, 150, 160, 255))
    d.rectangle((16, 38, 19, 44), fill=(230, 196, 90, 255), outline=OUT)                       # royal window
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    w, h = 770, 160
    img = Image.new("RGB", (w, h), (64, 64, 74))
    d = ImageDraw.Draw(img)
    rng = random.Random(8)
    for row in range(0, h, 10):                         # stone bricks
        off = 12 if (row // 10) % 2 else 0
        for x in range(-24 + off, w, 24):
            c = 60 + rng.randint(-5, 8)
            d.rectangle((x + 1, row + 1, x + 23, row + 9), fill=(c + 8, c + 8, c + 20))
    d.rectangle((0, 0, w, 3), fill=(120, 78, 40))       # wooden beam on top
    d.rectangle((0, 0, w, 0), fill=(176, 120, 64))
    d.rectangle((0, 4, w, 5), fill=(52, 34, 20))
    for x in range(10, w, 60):
        d.ellipse((x, 1, x + 2, 3), fill=(196, 196, 206))   # rivets
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=7, fill=(104, 66, 34, 255), outline=(52, 34, 20, 255))
    d.rounded_rectangle((5, 5, 239, 64), radius=4, fill=(238, 214, 164, 255), outline=(150, 108, 56, 255))
    rng = random.Random(4)
    for _ in range(260):                                # parchment grain
        x, y = rng.randint(7, 237), rng.randint(7, 62)
        d.point((x, y), fill=(220 + rng.randint(-10, 8), 194 + rng.randint(-10, 8), 142 + rng.randint(-10, 8), 255))
    for x in (59, 117, 172):
        d.line((x, 12, x, 58), fill=(150, 108, 56, 120))
    for (x, y) in ((3, 3), (241, 3), (3, 66), (241, 66)):
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(236, 200, 90, 255), outline=(120, 84, 30, 255))
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = Image.new("RGB", (w, h))
    px = img.load()
    stops = [(0.0, (34, 40, 108)), (0.38, (170, 78, 130)), (0.58, (250, 150, 80)), (0.64, (255, 210, 120))]
    for y in range(h):
        c = sp.gradient(stops, y / h) if y < h * 0.66 else (60, 110, 50)
        for x in range(w):
            px[x, y] = c
    d = ImageDraw.Draw(img)
    rng = random.Random(2)
    for _ in range(60):                                                      # stars in the dark top
        x, y = rng.randint(0, w), rng.randint(0, 150)
        d.point((x, y), fill=(255, 255, 230))
    d.ellipse((560, 330, 660, 430), fill=(255, 236, 170))                    # low sun
    for _ in range(7):                                                       # fluffy clouds
        cx, cy = rng.randint(40, w - 80), rng.randint(250, 330)
        for k in range(5):
            d.ellipse((cx + k * 18 - 6, cy - 10 + (k % 2) * 6, cx + k * 18 + 28, cy + 16), fill=(255, 196, 170))
    d.polygon([(0, 440), (90, 360), (170, 430), (260, 340), (360, 440), (470, 380), (560, 450), (670, 360), (770, 430), (770, 520), (0, 520)], fill=(104, 70, 120))   # far mountains
    d.ellipse((-200, 470, 970, 760), fill=(66, 128, 54))                    # rolling hill
    d.ellipse((-100, 520, 500, 760), fill=(56, 112, 46))
    # the castle on the hill: pure silhouette cliché with lit windows
    k = (46, 40, 70)
    d.rectangle((290, 440, 480, 520), fill=k)
    for (x0, x1, top) in ((270, 320, 380), (450, 500, 380), (350, 420, 350)):
        d.rectangle((x0, top, x1, 520), fill=k)
        d.polygon([(x0 - 8, top), ((x0 + x1) // 2, top - 54), (x1 + 8, top)], fill=(120, 36, 56))
        d.line(((x0 + x1) // 2, top - 54, (x0 + x1) // 2, top - 80), fill=(60, 40, 30), width=2)
        d.polygon([((x0 + x1) // 2, top - 80), ((x0 + x1) // 2 + 22, top - 72), ((x0 + x1) // 2, top - 64)], fill=(230, 60, 60))
    for x in range(290, 480, 22):
        d.rectangle((x, 430, x + 12, 442), fill=k)
    for (x, y) in ((292, 410), (472, 410), (378, 380), (310, 470), (445, 470)):
        d.rectangle((x, y, x + 6, y + 14), fill=(255, 214, 110))
    d.pieslice((365, 470, 405, 540), 180, 360, fill=(255, 190, 80))
    for (x, y) in ((140, 250), (210, 215), (620, 270)):                      # a few birds
        d.arc((x, y, x + 16, y + 10), 200, 340, fill=(40, 30, 50), width=2)
        d.arc((x + 14, y, x + 30, y + 10), 200, 340, fill=(40, 30, 50), width=2)
    # a very straightforward title banner
    font = ImageFont.truetype(SERIF_BOLD, 108)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 22
    d.rounded_rectangle((x0 - 30, y0 + 6, x0 + tw + 30, y0 + 140), radius=10, fill=(120, 30, 40), outline=(236, 190, 70), width=4)
    d.text((x0 + 4, y0 + 8), title, font=font, fill=(40, 8, 12))
    d.text((x0, y0 + 2), title, font=font, fill=(250, 214, 96))
    small = ImageFont.truetype(SERIF_BOLD, 28)
    cap = "~  Defend the Kingdom!  ~"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 190), cap, font=small, fill=(40, 8, 12))
    d.text(((w - cw) / 2, 188), cap, font=small, fill=(255, 236, 190))
    fade = np.ones((h, w), np.float32)                 # fade the sides to black: the game centres this on a 4:3 screen
    for x in range(w):
        fade[:, x] = min(1.0, x / 110.0, (w - 1 - x) / 110.0)
    arr = np.asarray(img).astype(np.float32) * fade[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGB")


CONFIG = """name=Medieval
## A cosmetic skin: knights, castles and goblins, as generic as it gets. Gameplay is untouched.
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
hud.label=4A2E12
hud.time=B06A00
hud.citizens=1F4FC8
hud.wave=B01818
hud.money=1B7A2A
"""

README = """Medieval skin for jDefense (SF3500 port)

A deliberately generic knights-and-castles look: meadow and dirt road, stone towers with pointed roofs
(archer, cannon, wizard, king's keep), goblins and skeletons, a cave for a portal and a storybook castle.
It changes looks only; gameplay is the original jDefense.

Drawn by code (tools/make_medieval_skin.py), released under the GNU GPL v2 with the game. The title uses
DejaVu Serif Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(ms.tower(t, False), "tower%d.png" % t)
        save(ms.tower(t, True), "tower%ds.png" % t)
        save(ms.bullet(t), "bullet%d.png" % t)
    save(ms.enemy(1), "enemy1.png")
    save(ms.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(ms.pip(True), "green.png")
    save(ms.pip(False), "red.png")
    make_tiles(out)
    save(make_cave(), "portal.png")
    save(make_castle(), "castle.png")
    save(meadow(770, 490, 1), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/medieval")
