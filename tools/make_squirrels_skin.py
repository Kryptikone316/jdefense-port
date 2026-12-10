#!/usr/bin/env python3
"""Generates the jDefense 'Nuts & Feathers' skin: squirrels defend their trees against birds house-hunting.

    ~/venvs/pydev/bin/python tools/make_squirrels_skin.py skins-extra/squirrels

The road is a tree branch through a leafy canopy; towers are squirrels on leaf clumps throwing nuts;
enemies are jays and robins; the home to defend is the squirrels' hollow tree. Cosmetic only.
The skin also renames the HUD (Acorns, Nests, "nuts") through the optional hud.* text keys.
"""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import squirrel_sprites as sq
import treefrog_sprites as sp
import make_treefrog_skin as tf

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
OUT = sq.OUTLINE


# ------------------------------------------------------------------ canopy
def canopy(w, h, seed, dim=1.0, autumn=0.015):
    """A sea of leaves seen from above, drawn at half size and doubled."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    img = Image.new("RGB", (sw, sh), (24, 70, 36))
    d = ImageDraw.Draw(img)
    palette = [(30, 82, 42), (34, 90, 46), (38, 98, 48), (28, 76, 40), (42, 104, 52)]
    for _ in range(sw * sh // 14):
        x, y = rng.randint(-3, sw), rng.randint(-3, sh)
        r = rng.randint(2, 4)
        c = rng.choice(palette)
        if rng.random() < autumn:
            c = rng.choice(((190, 120, 40), (170, 70, 36), (210, 170, 50)))
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=c)
        d.point((x, y - r // 2), fill=tuple(min(255, v + 36) for v in c))
    for _ in range(sw * sh // 700):                                   # an acorn or two caught in the leaves
        x, y = rng.randint(2, sw - 3), rng.randint(2, sh - 3)
        d.ellipse((x - 1, y - 1, x + 1, y + 2), fill=(196, 140, 70))
        d.rectangle((x - 1, y - 2, x + 1, y - 1), fill=(110, 70, 34))
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ branch road
def render_branch(mask, knot, horiz, vert, seed=9):
    T = tf.T
    rng = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:T, 0:T]
    streak = np.zeros((T, T), np.float32)
    if horiz and not vert:
        streak = np.sin(yy * 1.7) * 7 + np.sin(yy * 0.6 + 1) * 5
    elif vert and not horiz:
        streak = np.sin(xx * 1.7) * 7 + np.sin(xx * 0.6 + 1) * 5
    else:
        streak = np.sin((xx + yy) * 0.9) * 5
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (128, 88, 52)
    base += streak[..., None] + rng.randint(-6, 7, (T, T, 1))
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    erp = np.pad(er, 1, mode="edge")
    hi = er & ~erp[0:T, 0:T]
    img = np.zeros((T, T, 4), np.uint8)
    img[mask, :3] = np.clip(base[mask], 0, 255).astype(np.uint8)
    img[mask, 3] = 255
    img[hi & mask, :3] = np.clip(img[hi & mask, :3].astype(int) + 28, 0, 255).astype(np.uint8)
    img[edge] = (62, 38, 22, 255)
    out = Image.fromarray(img, "RGBA")
    shadow = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 255), (1, 3), Image.fromarray((mask * 90).astype(np.uint8), "L"))
    res = Image.alpha_composite(shadow, out)
    d = ImageDraw.Draw(res)
    leaves = random.Random(seed + int(mask.sum()))
    for _ in range(3):                                                # little leaves sprouting along the branch
        x, y = leaves.randint(4, T - 6), leaves.randint(2, T - 4)
        if not mask[min(T - 1, y), min(T - 1, x)] and (mask[min(T - 1, y + 3), x] or mask[max(0, y - 3), x] or mask[y, min(T - 1, x + 3)] or mask[y, max(0, x - 3)]):
            d.ellipse((x, y, x + 4, y + 2), fill=(70, 170, 70, 255), outline=(30, 90, 40, 255))
    if knot:                                                          # a knot where branches fork: tree rings
        for r, c in ((13, (84, 54, 30, 255)), (10, (150, 106, 62, 255)), (7, (96, 62, 34, 255)), (4, (166, 120, 72, 255)), (2, (84, 54, 30, 255))):
            d.ellipse((17 - r, 17 - r, 17 + r, 17 + r), fill=c)
    return res


def make_tiles(out):
    for name, m, knot, hz, vt in (
        ("horizontal path.png", tf.piece_mask("WE"), False, True, False), ("vertical path.png", tf.piece_mask("NS"), False, False, True),
        ("cross.png", tf.piece_mask("NSWE"), False, True, True), ("junction.png", tf.piece_mask("NSWE", plaza=True), True, True, True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False, True, True), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False, True, True),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False, True, True), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False, True, True),
    ):
        render_branch(m, knot, hz, vt).save(os.path.join(out, name))


# ------------------------------------------------------------------ birdhouse and hollow tree
def make_birdhouse():
    """Where the birds come from: a birdhouse on a pole, a fat jay already waiting on the perch (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((16, 40, 19, 68), fill=(112, 76, 44, 255), outline=OUT)                    # pole
    d.rectangle((9, 66, 26, 69), fill=(80, 130, 60, 255))
    d.rectangle((6, 18, 29, 42), fill=(250, 214, 96, 255), outline=OUT)                    # house
    d.rectangle((8, 20, 11, 40), fill=(255, 232, 140, 255))
    d.polygon([(2, 20), (17, 6), (32, 20)], fill=(212, 64, 56, 255), outline=OUT)         # roof
    d.polygon([(7, 19), (17, 10), (27, 19)], fill=(236, 96, 84, 255))
    d.ellipse((13, 24, 22, 33), fill=(40, 28, 22, 255), outline=OUT)                       # round entrance hole
    d.rectangle((14, 34, 21, 36), fill=(120, 80, 46, 255))                                 # perch
    d.ellipse((9, 4, 17, 11), fill=(60, 120, 232, 255), outline=OUT)                       # a jay perched on the roof
    d.polygon([(17, 7), (21, 8), (17, 9)], fill=(255, 214, 60, 255))
    d.point((12, 6), fill=(255, 255, 255, 255))
    return img


def make_home():
    """The squirrels' hollow tree with two eyes peeking out of the hole, acorns piled at the foot (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(10, 68), (8, 30), (27, 30), (25, 68)], fill=(124, 84, 50, 255), outline=OUT)   # trunk
    d.polygon([(1, 69), (8, 56), (27, 56), (34, 69)], fill=(124, 84, 50, 255), outline=OUT)     # roots
    for x in (12, 16, 20, 24):
        d.line((x, 32, x - 1 + (x % 3), 66), fill=(88, 56, 32, 255))
    d.rectangle((10, 32, 12, 64), fill=(160, 114, 70, 255))
    for (cx, cy, r, c) in ((17, 14, 15, (34, 104, 46)), (7, 20, 9, (44, 124, 54)), (28, 20, 8, (44, 124, 54)), (17, 8, 10, (62, 152, 66))):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (255,), outline=(20, 70, 32, 255))
    d.ellipse((22, 8, 27, 12), fill=(196, 140, 70, 255))                                    # acorns hanging in the crown
    d.ellipse((9, 15, 13, 19), fill=(196, 140, 70, 255))
    d.ellipse((12, 40, 24, 56), fill=(34, 22, 18, 255), outline=OUT)                        # the hollow
    d.ellipse((14, 44, 17, 47), fill=(255, 255, 255, 255)); d.ellipse((19, 44, 22, 47), fill=(255, 255, 255, 255))
    d.point((15, 45), fill=(20, 12, 12, 255)); d.point((20, 45), fill=(20, 12, 12, 255))
    for (x, y) in ((6, 64), (10, 66), (25, 65), (29, 63), (14, 68)):                        # the acorn stash
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(196, 140, 70, 255), outline=(110, 70, 30, 255))
    return img


# ------------------------------------------------------------------ hud
def wood(w, h, seed, base=(86, 58, 36)):
    img = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    for y in range(0, h, 12):
        d.line((0, y, w, y), fill=(52, 34, 20))
        for _ in range(w // 18):
            x = rng.randint(0, w)
            c = tuple(v + rng.randint(-10, 10) for v in base)
            d.line((x, y + 2, x + rng.randint(6, 24), y + 2), fill=c)
    return img


def make_bar():
    img = wood(770, 160, 12)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 769, 2), fill=(70, 150, 66))                       # moss along the top
    for x in range(0, 770, 9):
        d.rectangle((x, 3, x + 4, 3 + (x * 7) % 5), fill=(60, 134, 58))
    d.rectangle((0, 8, 769, 9), fill=(40, 26, 16))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    base = wood(245, 70, 3, (132, 92, 56)).convert("RGBA")
    m = Image.new("L", (245, 70), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 244, 69), radius=8, fill=255)
    img.paste(base, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=8, outline=(40, 26, 16, 255), width=2)
    d.rounded_rectangle((5, 5, 239, 64), radius=5, outline=(230, 196, 120, 255), width=1)
    for x in (59, 117, 172):
        d.line((x, 9, x, 60), fill=(60, 38, 22, 160))
    for (x, y) in ((8, 8), (236, 8), (8, 61), (236, 61)):                 # acorn caps in the corners
        d.pieslice((x - 4, y - 4, x + 4, y + 3), 180, 360, fill=(110, 70, 34, 255), outline=(50, 30, 16, 255))
        d.ellipse((x - 3, y - 1, x + 3, y + 5), fill=(196, 140, 70, 255), outline=(90, 56, 26, 255))
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = canopy(w, h, 4, 1.0, autumn=0.12).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((-30, 292, w + 30, 352), radius=30, fill=(124, 84, 50, 255), outline=(62, 38, 22, 255), width=4)   # a big branch
    for x in range(10, w, 24):
        d.line((x, 300, x + 14, 345), fill=(96, 62, 36, 255))
    d.line((0, 298, w, 298), fill=(166, 120, 72, 255), width=3)
    # the standoff: a squirrel with an acorn against a jay with a twig
    s = sp.sprite_from(sq.SQUIRREL, sq.squirrel_colors(1), True)
    s = s.resize((s.width * 9, s.height * 9), Image.NEAREST)
    img.alpha_composite(s, (60, 300 - s.height + 40))
    acorn = sq.bullet(1).crop((8, 0, 28, 20)).resize((60, 60), Image.NEAREST)
    img.alpha_composite(acorn, (225, 222))
    jay = sp.sprite_from(sq.JAY, {"B": (60, 120, 232, 255), "W": (236, 242, 252, 255), "K": (24, 28, 44, 255)}, True)
    jay = jay.resize((jay.width * 9, jay.height * 9), Image.NEAREST)
    img.alpha_composite(jay, (540, 300 - jay.height + 40))
    d.line((560, 214, 640, 190), fill=(110, 76, 44, 255), width=6)                      # twig in its beak
    d.line((590, 202, 604, 178), fill=(110, 76, 44, 255), width=4)
    d.ellipse((596, 170, 616, 188), fill=(70, 170, 70, 255), outline=(30, 90, 40, 255))
    # title
    font = ImageFont.truetype(FONT_BOLD, 112)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 26
    for ox in range(-5, 6, 5):
        for oy in range(-5, 6, 5):
            d.text((x0 + ox, y0 + oy), title, font=font, fill=(52, 30, 16))
    d.text((x0, y0), title, font=font, fill=(255, 224, 150))
    small = ImageFont.truetype(FONT_BOLD, 30)
    cap = "Not in my tree!"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 160), cap, font=small, fill=(52, 30, 16))
    d.text(((w - cw) / 2, 158), cap, font=small, fill=(255, 244, 214))
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


CONFIG = """name=Nuts & Feathers
## A cosmetic skin: squirrels defend their trees against birds house-hunting. Gameplay is untouched.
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
hud.label=FFF0D0
hud.time=FFD24A
hud.citizens=A8E890
hud.wave=FF9A7A
hud.money=FFD070
hud.unit=nuts
hud.name.time=Next in
hud.name.citizens=Nests
hud.name.wave=Flock
hud.name.money=Acorns
"""

README = """Nuts & Feathers skin for jDefense (SF3500 port)

Squirrels defend their trees; the birds only want to move in. The road is a tree branch through a leafy canopy,
the towers are four squirrels (grey, red, black and albino) on leaf clumps throwing acorns, pine cones, walnuts
and a golden acorn, the enemies are jays and robins coming out of a birdhouse, and the home to keep safe is the
squirrels' hollow tree. The HUD is renamed to match (Acorns, Nests, Flock, "nuts").
It changes looks and wording only; gameplay is the original jDefense.

Drawn by code (tools/make_squirrels_skin.py), released under the GNU GPL v2 with the game.
Title text uses DejaVu Sans Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(sq.squirrel(t, False), "tower%d.png" % t)
        save(sq.squirrel(t, True), "tower%ds.png" % t)
        save(sq.bullet(t), "bullet%d.png" % t)
    save(sq.enemy(1), "enemy1.png")
    save(sq.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(sq.pip(True), "green.png")
    save(sq.pip(False), "red.png")
    make_tiles(out)
    save(make_birdhouse(), "portal.png")
    save(make_home(), "castle.png")
    save(canopy(770, 490, 1, 0.78), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/squirrels")
