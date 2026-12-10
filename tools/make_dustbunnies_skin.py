#!/usr/bin/env python3
"""Generates the jDefense 'Dust Bunnies' skin: scruffy lint bunnies hold the crevices of an enormous sofa
against hazmat-suited cleaners.

    ~/venvs/pydev/bin/python tools/make_dustbunnies_skin.py skins-extra/dustbunnies

Cosmetic only (plus reworded HUD labels).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dust_sprites as ds
import treefrog_sprites as sp
import make_treefrog_skin as tf

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
OUT = ds.OUTLINE


# ------------------------------------------------------------------ upholstery
def sofa(w, h, seed, dim=1.0, items=True):
    """Tufted teal upholstery with a woven grain, buttons at the diamond corners and lost things in the folds."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    a = np.zeros((sh, sw, 3), np.float32)
    a[:] = (44, 88, 98)
    yy, xx = np.mgrid[0:sh, 0:sw]
    a += (((xx + yy) % 2) * 5 - 2)[..., None]                       # woven grain
    a += np.random.RandomState(seed).randint(-3, 4, (sh, sw, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    step = 44                                                         # tufted diamonds
    for k in range(-sh, sw + sh, step):
        d.line((k, 0, k + sh, sh), fill=(34, 70, 78))
        d.line((k, sh, k + sh, 0), fill=(34, 70, 78))
        d.line((k + 1, 0, k + 1 + sh, sh), fill=(60, 110, 120))
        d.line((k + 1, sh, k + 1 + sh, 0), fill=(60, 110, 120))
    for gx in range(0, sw + step, step):                              # buttons where the seams cross
        for gy in range(0, sh + step, step):
            for (bx, by) in ((gx, gy), (gx + step // 2, gy + step // 2)):
                d.ellipse((bx - 3, by - 3, bx + 3, by + 3), fill=(30, 58, 66), outline=(20, 40, 46))
                d.point((bx - 1, by - 1), fill=(90, 140, 150))
    if items:
        for _ in range(9):
            side = rng.choice("lrtb")
            x = rng.randint(0, 14) if side == "l" else sw - rng.randint(0, 14) if side == "r" else rng.randint(0, sw)
            y = rng.randint(0, 12) if side == "t" else sh - rng.randint(0, 12) if side == "b" else rng.randint(0, sh)
            kind = rng.choice(("coin", "coin", "popcorn", "clip", "pen", "crumb"))
            if kind == "coin":
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(210, 212, 224), outline=(110, 112, 128)); d.point((x, y), fill=(150, 152, 168))
            elif kind == "popcorn":
                d.ellipse((x - 3, y - 3, x + 3, y + 2), fill=(252, 246, 224), outline=(214, 170, 70)); d.point((x + 1, y + 3), fill=(255, 214, 80))
            elif kind == "clip":
                d.arc((x - 3, y - 4, x + 3, y + 4), 90, 450, fill=(190, 194, 206)); d.arc((x - 1, y - 2, x + 5, y + 6), 90, 450, fill=(190, 194, 206))
            elif kind == "pen":
                d.line((x - 7, y, x + 7, y + 1), fill=(60, 90, 220), width=2); d.line((x + 7, y + 1, x + 9, y + 1), fill=(240, 240, 240))
            else:
                for _k in range(4):
                    d.point((x + rng.randint(-3, 3), y + rng.randint(-2, 2)), fill=(214, 184, 120))
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ crevice road
def render_crevice(mask, button, seed=23):
    T = tf.T
    rng = np.random.RandomState(seed)
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (30, 22, 34)
    base += rng.randint(-4, 5, (T, T, 1))
    specks = (rng.rand(T, T) < 0.05) & mask
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    erp = np.pad(er, 1, mode="edge")
    er2 = er.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er2 &= erp[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    ring2 = er & ~er2
    yy, xx = np.mgrid[0:T, 0:T]
    img = np.zeros((T, T, 4), np.uint8)
    img[mask, :3] = np.clip(base[mask], 0, 255).astype(np.uint8)
    img[mask, 3] = 255
    img[specks, :3] = (120, 108, 96)
    twist = ring2 & (((xx + yy) % 4) < 2)                              # a twisted piping cord along each edge
    img[ring2, :3] = (176, 150, 112)
    img[twist, :3] = (222, 198, 150)
    img[edge] = (18, 12, 22, 255)
    out = Image.fromarray(img, "RGBA")
    res = out
    if button:                                                          # a big tufting button where seams meet
        d = ImageDraw.Draw(res)
        d.ellipse((7, 7, 27, 27), fill=(50, 96, 106, 255), outline=(18, 36, 42, 255))
        d.ellipse((10, 10, 24, 24), fill=(66, 120, 132, 255), outline=(30, 60, 68, 255))
        d.line((13, 13, 21, 21), fill=(24, 44, 50, 255), width=2); d.line((21, 13, 13, 21), fill=(24, 44, 50, 255), width=2)
        d.point((15, 14), fill=(150, 200, 210, 255))
    return res


def make_tiles(out):
    for name, m, b in (
        ("horizontal path.png", tf.piece_mask("WE"), False), ("vertical path.png", tf.piece_mask("NS"), False),
        ("cross.png", tf.piece_mask("NSWE"), False), ("junction.png", tf.piece_mask("NSWE", plaza=True), True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False),
    ):
        render_crevice(m, b).save(os.path.join(out, name))


# ------------------------------------------------------------------ the nozzle and the burrow
def make_nozzle():
    """Where the cleaners come from: a vacuum hose poking into the seam, with a wide nozzle and a little suction (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.arc((-20, -30, 28, 36), 270, 360, fill=(70, 74, 88, 255), width=11)                       # ribbed hose arcing in from above
    d.arc((-20, -30, 28, 36), 270, 360, fill=(110, 114, 130, 255), width=7)
    for t in range(0, 90, 12):
        a = math.radians(270 + t)
        x, y = 4 + 24 * math.cos(a), 3 + 33 * math.sin(a) + 3
        d.line((x - 2, y - 5, x + 2, y + 5), fill=(52, 56, 68, 255))
    d.polygon([(18, 30), (34, 30), (34, 48), (12, 56), (6, 44)], fill=(210, 60, 60, 255), outline=OUT)   # the nozzle
    d.polygon([(10, 46), (20, 52), (14, 66), (2, 62)], fill=(40, 40, 52, 255), outline=OUT)             # the mouth
    d.line((4, 60, 16, 54), fill=(20, 20, 28, 255), width=2)
    for k, (x0, y0, x1, y1) in enumerate(((0, 66, 8, 66), (2, 69, 12, 69), (24, 62, 34, 64))):          # suction lines
        d.line((x0, y0, x1, y1), fill=(220, 230, 240, 160), width=1)
    d.rectangle((24, 34, 30, 38), fill=(250, 240, 240, 255))
    return img


def make_burrow():
    """A cosy torn seam: stuffing bulging out, a lint nest, a stash of coins and a nose peeking from the dark (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(2, 68), (3, 38), (10, 28), (26, 28), (32, 38), (33, 68)], fill=(52, 100, 112, 255), outline=OUT)   # a cushion corner
    for (x, y) in ((6, 40), (28, 42), (8, 56), (28, 58)):                                                          # buttons
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(30, 60, 68, 255))
    d.polygon([(10, 36), (26, 34), (28, 62), (8, 64)], fill=(244, 238, 226, 255), outline=OUT)                    # torn flap showing stuffing
    for (x, y) in ((12, 38), (18, 36), (24, 40), (11, 46), (25, 48), (12, 56), (24, 58)):
        d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(252, 248, 240, 255), outline=(200, 190, 176, 255))          # puffs of batting
    d.ellipse((12, 44, 24, 62), fill=(24, 18, 28, 255), outline=OUT)                                                # the hole
    d.ellipse((15, 48, 21, 56), fill=(176, 176, 186, 255)); d.ellipse((17, 50, 19, 52), fill=(236, 120, 140, 255))  # a bunny nose in the dark
    d.polygon([(14, 46), (12, 36), (17, 46)], fill=(176, 176, 186, 255)); d.polygon([(22, 46), (24, 36), (19, 46)], fill=(176, 176, 186, 255))   # ears
    for (x, y) in ((28, 66), (31, 64), (26, 68)):
        d.ellipse((x - 3, y - 2, x + 3, y + 1), fill=(210, 212, 224, 255), outline=(110, 112, 128, 255))          # coin stash
    d.line((6, 24, 9, 12), fill=(150, 110, 70, 255), width=2); d.polygon([(9, 12), (20, 14), (9, 18)], fill=(250, 214, 80, 255), outline=OUT)   # a sock flag, naturally
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    w, h = 770, 160
    img = Image.new("RGB", (w, h), (46, 34, 50))
    d = ImageDraw.Draw(img)
    rng = random.Random(14)
    for gy in range(14, h, 26):                                         # a very grandmotherly floral print
        for gx in range(10 + (gy // 26 % 2) * 15, w, 30):
            c = rng.choice(((92, 62, 86), (84, 70, 100), (100, 74, 82)))
            for k in range(5):
                a = k * 1.2566
                d.ellipse((gx + 5 * math.cos(a) - 3, gy + 5 * math.sin(a) - 3, gx + 5 * math.cos(a) + 3, gy + 5 * math.sin(a) + 3), fill=c)
            d.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=(120, 98, 84))
    d.rectangle((0, 0, w, 6), fill=(116, 84, 56)); d.rectangle((0, 7, w, 8), fill=(60, 42, 28))          # the wooden arm of the sofa
    for x in range(0, w, 16):
        d.line((x, 1, x + 8, 5), fill=(140, 104, 70))
    d.rectangle((0, 9, w, 10), fill=(22, 14, 22))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=8, fill=(244, 236, 216, 255))                              # a crocheted doily
    for x in range(6, 240, 11):                                                                           # scalloped lace edge
        d.pieslice((x - 4, -5, x + 5, 9), 0, 180, fill=(30, 22, 34, 255))
        d.pieslice((x - 4, 60, x + 5, 74), 180, 360, fill=(30, 22, 34, 255))
        d.ellipse((x - 1, 6, x + 1, 8), fill=(200, 184, 150, 255)); d.ellipse((x - 1, 61, x + 1, 63), fill=(200, 184, 150, 255))
    for y in range(8, 62, 8):
        for x in range(10, 236, 14):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), outline=(214, 200, 170, 255))
    for x in (59, 117, 172):
        d.line((x, 12, x, 58), fill=(214, 200, 170, 255))
    d.rounded_rectangle((0, 0, 244, 69), radius=8, outline=(150, 130, 100, 255), width=2)
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = sofa(w, h, 3, 0.9, items=True).convert("RGBA")
    d = ImageDraw.Draw(img)
    # a dark crevice across the middle where our heroes stand
    d.rectangle((0, 330, w, 400), fill=(30, 22, 34, 255)); d.line((0, 330, w, 330), fill=(222, 198, 150), width=4); d.line((0, 332, w, 332), fill=(176, 150, 112), width=2)
    # a bunny army on the left, a hazmat cleaner and a vacuum hose looming on the right
    for k, (t, x, sc) in enumerate(((1, 30, 6), (2, 150, 7), (3, 280, 6))):
        b = sp.sprite_from(ds.bunny_rows(t), ds.bunny_colors(t), True)
        b = b.resize((b.width * sc, b.height * sc), Image.NEAREST)
        img.alpha_composite(b, (x, 344 - b.height + 18))
    cl = sp.sprite_from(ds.HAZMAT, {"Y": (252, 214, 40, 255), "V": (30, 40, 70, 255), "w": (200, 230, 255, 255), "F": (140, 146, 160, 255), "f": (84, 90, 104, 255), "G": (60, 170, 80, 255)}, True)
    cl = cl.resize((cl.width * 9, cl.height * 9), Image.NEAREST)
    img.alpha_composite(cl, (520, 344 - cl.height + 10))
    hose = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hose)
    hd.rectangle((344, -10, 392, 128), fill=(70, 74, 88, 255), outline=OUT)                    # the hose, straight down from above
    hd.rectangle((352, -10, 384, 128), fill=(110, 114, 130, 255))
    for y in range(0, 126, 12):
        hd.line((344, y, 392, y + 4), fill=(52, 56, 68, 255), width=3)                           # ribs
    hd.polygon([(330, 130), (400, 120), (420, 190), (310, 200)], fill=(210, 60, 60, 255), outline=OUT)
    hd.polygon([(312, 192), (418, 184), (424, 220), (306, 226)], fill=(40, 40, 52, 255), outline=OUT)
    for k in range(6):
        hd.line((300 + k * 14, 232, 296 + k * 14, 258), fill=(230, 238, 248, 150), width=2)       # suction streaks
    img.alpha_composite(hose)
    # the title in fluffy cream letters
    font = ImageFont.truetype(FONT_BOLD, 108)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 20
    for ox in range(-5, 6, 5):
        for oy in range(-5, 6, 5):
            d.text((x0 + ox, y0 + oy), title, font=font, fill=(30, 56, 66))
    d.text((x0, y0), title, font=font, fill=(250, 244, 226))
    small = ImageFont.truetype(FONT_BOLD, 28)
    cap = "Not the vacuum!"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 134), cap, font=small, fill=(30, 56, 66))
    d.text(((w - cw) / 2, 132), cap, font=small, fill=(255, 236, 190))
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


CONFIG = """name=Dust Bunnies
## A cosmetic skin: scruffy dust bunnies hold the cushions against hazmat cleaners. Gameplay is untouched.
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

## HUD text colours (RRGGBB) and wording, read by the native port; the Java game ignores them ##
hud.label=4A3A30
hud.time=B06A00
hud.citizens=1F5AC0
hud.wave=B02828
hud.money=1B7A2A
hud.unit=crumbs
hud.name.time=Next in
hud.name.citizens=Bunnies
hud.name.wave=Raids
hud.name.money=Crumbs
"""

README = """Dust Bunnies skin for jDefense (SF3500 port)

Scruffy dust bunnies live in the cushions of an enormous sofa and will defend them against the cleaners. Four lint
bunnies (grey with a bobby pin, cheese-dust orange with a popcorn crown, pink with a hair-tie bow and denim-blue with a
coin for a shield) throw lint puffs, popcorn, coins and cheese puffs at hazmat-suited cleaners who come in on the end of
a vacuum hose. The road is the crevice between cushions with piped edges and a big tufting button at each fork; the
home to defend is a torn seam stuffed with batting. The HUD is reworded (Bunnies, Raids, Crumbs).
It changes looks and wording only; gameplay is the original jDefense.

Drawn by code (tools/make_dustbunnies_skin.py), released under the GNU GPL v2 with the game.
Title text uses DejaVu Sans Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(ds.tower(t, False), "tower%d.png" % t)
        save(ds.tower(t, True), "tower%ds.png" % t)
        save(ds.bullet(t), "bullet%d.png" % t)
    save(ds.enemy(1), "enemy1.png")
    save(ds.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(ds.pip(True), "green.png")
    save(ds.pip(False), "red.png")
    make_tiles(out)
    save(make_nozzle(), "portal.png")
    save(make_burrow(), "castle.png")
    save(sofa(770, 490, 1, 0.82), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/dustbunnies")
