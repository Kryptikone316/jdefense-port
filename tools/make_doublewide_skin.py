#!/usr/bin/env python3
"""Generates the jDefense 'Double-Wide' skin: a goofy trailer-park yard where the family shoos stray critters
off the lawn with watermelon seeds, slippers, corn cobs and horseshoes.

    ~/venvs/pydev/bin/python tools/make_doublewide_skin.py skins-extra/doublewide

Cosmetic only (plus reworded HUD labels). All in good fun.
"""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hick_sprites as hk
import treefrog_sprites as sp
import make_treefrog_skin as tf

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
OUT = hk.OUTLINE


# ------------------------------------------------------------------ the yard
def yard(w, h, seed, dim=1.0, junk=True):
    """Patchy dry lawn and bare dirt with a little junk round the edges, drawn at half size and doubled."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    a = np.zeros((sh, sw, 3), np.float32)
    a[:] = (112, 126, 62)
    a += np.random.RandomState(seed).randint(-6, 7, (sh, sw, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    for _ in range(sw * sh // 900):                                  # bare dirt patches
        x, y, r = rng.randint(0, sw), rng.randint(0, sh), rng.randint(5, 12)
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(150, 116, 74))
    for _ in range(sw * sh // 22):                                   # yellowed weeds
        x, y = rng.randint(1, sw - 2), rng.randint(2, sh - 1)
        d.line((x, y, x, y - 2), fill=rng.choice(((170, 160, 80), (88, 110, 50), (140, 140, 66))))
    if junk:
        spots = []
        for _ in range(7):                                           # junk stays near the borders
            side = rng.choice("lrtb")
            x = rng.randint(0, 14) if side == "l" else sw - rng.randint(0, 14) if side == "r" else rng.randint(0, sw)
            y = rng.randint(0, 12) if side == "t" else sh - rng.randint(0, 12) if side == "b" else rng.randint(0, sh)
            spots.append((x, y))
        for (x, y) in spots:
            kind = rng.choice(("tire", "tire", "flamingo", "bale", "couch", "gnome"))
            if kind == "tire":
                d.ellipse((x - 5, y - 4, x + 5, y + 4), fill=(30, 30, 34), outline=(14, 14, 18)); d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=(112, 126, 62))
            elif kind == "flamingo":
                d.line((x, y, x, y + 7), fill=(150, 150, 160)); d.ellipse((x - 3, y - 4, x + 3, y + 1), fill=(255, 130, 170)); d.line((x + 2, y - 4, x + 4, y - 7), fill=(255, 130, 170))
            elif kind == "bale":
                d.rectangle((x - 6, y - 4, x + 6, y + 4), fill=(214, 184, 90), outline=(130, 100, 40)); d.line((x - 6, y, x + 6, y), fill=(160, 126, 52))
            elif kind == "couch":
                d.rectangle((x - 8, y - 3, x + 8, y + 4), fill=(200, 96, 56), outline=(110, 44, 24)); d.rectangle((x - 8, y - 6, x + 8, y - 3), fill=(220, 120, 74), outline=(110, 44, 24))
            else:
                d.polygon([(x - 2, y + 4), (x, y - 4), (x + 2, y + 4)], fill=(210, 50, 50)); d.ellipse((x - 2, y + 1, x + 2, y + 6), fill=(240, 220, 200))
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ dirt road
def render_road(mask, junction, horiz, vert, seed=11):
    T = tf.T
    rng = np.random.RandomState(seed)
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (206, 166, 108)
    base += rng.randint(-8, 9, (T, T, 1))
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    img = np.zeros((T, T, 4), np.uint8)
    img[mask, :3] = np.clip(base[mask], 0, 255).astype(np.uint8)
    img[mask, 3] = 255
    gravel = (rng.rand(T, T) < 0.06) & mask
    img[gravel, :3] = (150, 126, 96)
    img[edge] = (150, 112, 70, 255)
    out = Image.fromarray(img, "RGBA")
    d = ImageDraw.Draw(out)
    track = (168, 128, 82, 255)                                       # two tyre ruts down the length of the road
    if horiz and not vert:
        d.line((0, 12, T, 12), fill=track); d.line((0, 22, T, 22), fill=track)
    elif vert and not horiz:
        d.line((12, 0, 12, T), fill=track); d.line((22, 0, 22, T), fill=track)
    res = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 255), (1, 2), Image.fromarray((mask * 70).astype(np.uint8), "L"))
    res = Image.alpha_composite(shadow, out)
    if junction:                                                      # a tyre planter, naturally, with a flower
        d = ImageDraw.Draw(res)
        d.ellipse((7, 7, 27, 27), fill=(30, 30, 34, 255), outline=(10, 10, 14, 255))
        d.ellipse((12, 12, 22, 22), fill=(110, 78, 46, 255), outline=(60, 40, 22, 255))
        d.ellipse((15, 14, 19, 18), fill=(250, 214, 60, 255)); d.ellipse((16, 15, 18, 17), fill=(160, 90, 30, 255))
    return res


def make_tiles(out):
    for name, m, j, hz, vt in (
        ("horizontal path.png", tf.piece_mask("WE"), False, True, False), ("vertical path.png", tf.piece_mask("NS"), False, False, True),
        ("cross.png", tf.piece_mask("NSWE"), False, True, True), ("junction.png", tf.piece_mask("NSWE", plaza=True), True, True, True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False, True, True), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False, True, True),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False, True, True), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False, True, True),
    ):
        render_road(m, j, hz, vt).save(os.path.join(out, name))


# ------------------------------------------------------------------ dumpster and trailer
def make_dumpster():
    """Where the strays come from: a dented green dumpster with a tipped-over can and eyes in the dark (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(3, 68), (1, 40), (34, 40), (32, 68)], fill=(52, 120, 70, 255), outline=OUT)
    d.polygon([(1, 40), (3, 34), (32, 30), (34, 40)], fill=(40, 92, 56, 255), outline=OUT)     # open lid
    d.rectangle((6, 46, 28, 56), fill=(18, 30, 22, 255))                                       # dark opening
    d.ellipse((10, 48, 14, 52), fill=(240, 230, 80, 255)); d.ellipse((19, 48, 23, 52), fill=(240, 230, 80, 255))
    d.rectangle((11, 49, 13, 51), fill=(10, 10, 10, 255)); d.rectangle((20, 49, 22, 51), fill=(10, 10, 10, 255))
    for x in (8, 14, 20, 26):
        d.line((x, 58, x, 66), fill=(36, 92, 52, 255))
    d.ellipse((1, 62, 7, 69), fill=(30, 30, 34, 255)); d.ellipse((27, 62, 33, 69), fill=(30, 30, 34, 255))     # wheels
    d.polygon([(29, 44), (34, 44), (33, 40)], fill=(220, 220, 200, 255))                       # a fish skeleton hanging out, of course
    d.line((20, 28, 28, 20), fill=(190, 190, 200, 255), width=1)
    d.rectangle((2, 20, 14, 26), fill=(40, 40, 46, 255), outline=OUT)                          # a tipped garbage can
    return img


def make_trailer():
    """The home to keep: a single-wide with a tin roof, a satellite dish, a flamingo and an old couch on the stoop (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line((22, 38, 22, 28), fill=(150, 150, 160, 255))                                         # TV antenna
    d.line((18, 32, 26, 32), fill=(150, 150, 160, 255)); d.line((19, 29, 25, 29), fill=(150, 150, 160, 255))
    d.ellipse((4, 30, 14, 38), fill=(220, 220, 228, 255), outline=OUT)                          # satellite dish
    d.line((9, 38, 9, 42), fill=(120, 120, 130, 255))
    d.rectangle((1, 42, 33, 62), fill=(236, 232, 214, 255), outline=OUT)                         # body
    d.rectangle((1, 40, 33, 44), fill=(170, 176, 188, 255), outline=OUT)                         # tin roof, rusty at the corner
    d.rectangle((26, 40, 33, 43), fill=(176, 100, 56, 255))
    d.rectangle((1, 52, 33, 54), fill=(80, 140, 170, 255))                                       # trim stripe
    d.rectangle((4, 46, 13, 51), fill=(170, 220, 240, 255), outline=OUT); d.line((8, 46, 8, 51), fill=OUT)   # window
    d.rectangle((22, 46, 29, 62), fill=(120, 84, 52, 255), outline=OUT); d.rectangle((24, 48, 27, 54), fill=(190, 230, 240, 255))    # screen door
    d.rectangle((20, 62, 31, 64), fill=(150, 150, 156, 255), outline=OUT)                        # cinder-block step
    d.ellipse((2, 60, 8, 66), fill=(30, 30, 34, 255))                                            # a tire on the roof-less side, why not
    d.line((30, 66, 30, 58), fill=(150, 150, 160, 255)); d.ellipse((28, 53, 33, 58), fill=(255, 130, 170, 255)); d.line((32, 54, 34, 51), fill=(255, 130, 170, 255))   # flamingo
    d.rectangle((0, 65, 34, 68), fill=(112, 126, 62, 255))
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    w, h = 770, 160
    img = Image.new("RGB", (w, h), (50, 44, 40))
    d = ImageDraw.Draw(img)
    rng = random.Random(12)
    for x in range(0, w, 32):                                          # corrugated tin, rusty
        d.rectangle((x, 0, x + 15, h), fill=(66, 70, 78))
        d.rectangle((x + 16, 0, x + 31, h), fill=(48, 52, 60))
        d.line((x + 6, 0, x + 6, h), fill=(86, 90, 98))
    for _ in range(40):                                                # rust blotches
        x, y = rng.randint(0, w), rng.randint(0, h)
        d.ellipse((x - 8, y - 4, x + 8, y + 4), fill=(92, 56, 36))
    d.rectangle((0, 0, w, 3), fill=(80, 56, 36))
    d.rectangle((0, 4, w, 5), fill=(30, 20, 14))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=4, fill=(206, 170, 110, 255), outline=(60, 40, 24, 255), width=2)        # plywood
    rng = random.Random(8)
    for _ in range(90):
        x, y = rng.randint(4, 240), rng.randint(4, 64)
        d.line((x, y, x + rng.randint(6, 18), y), fill=(186, 150, 94, 255))
    for x in (59, 117, 172):
        d.line((x, 10, x, 60), fill=(120, 84, 50, 140))
    for (x, y) in ((6, 6), (238, 6), (6, 63), (238, 63)):
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(90, 90, 100, 255))
    for (x, y, ang) in ((10, 8, 1), (234, 62, 1)):                      # duct tape across two corners
        pts = [(x - 14, y - 6), (x - 6, y - 14), (x + 14, y + 6), (x + 6, y + 14)] if ang else []
        d.polygon(pts, fill=(168, 172, 180, 255), outline=(110, 114, 122, 255))
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = Image.new("RGB", (w, h))
    px = img.load()
    sky = [(0.0, (250, 120, 70)), (0.4, (255, 176, 90)), (0.7, (255, 220, 140))]
    for y in range(h):
        c = sp.gradient(sky, y / 330) if y < 330 else (118, 112, 64)
        for x in range(w):
            px[x, y] = c
    d = ImageDraw.Draw(img)
    d.ellipse((330, 250, 440, 360), fill=(255, 240, 190))                         # setting sun
    d.rectangle((0, 330, w, h), fill=(136, 118, 70))
    # silhouettes: water tower, power poles, a row of trailers
    k = (74, 40, 40)
    d.rectangle((600, 230, 612, 330), fill=k); d.rectangle((650, 230, 662, 330), fill=k)
    d.ellipse((590, 190, 672, 250), fill=k); d.polygon([(590, 220), (631, 190), (672, 220)], fill=k)
    for x in (80, 250, 520, 700):
        d.rectangle((x, 250, x + 5, 336), fill=k); d.line((x - 20, 262, x + 25, 262), fill=k, width=3)
    d.line((60, 264, 720, 264), fill=k, width=1)
    for (x, wd) in ((40, 120), (190, 130), (360, 100), (500, 110)):
        d.rectangle((x, 296, x + wd, 336), fill=k); d.rectangle((x + 6, 302, x + 22, 316), fill=(255, 210, 120))
    for x in (60, 330, 540):                                                        # crows on the line, obviously
        d.ellipse((x, 256, x + 9, 264), fill=(20, 16, 20)); d.polygon([(x + 9, 259), (x + 14, 261), (x + 9, 262)], fill=(20, 16, 20))
    # the standoff: the farmer in overalls, a dog and a cat, a trail of seeds
    cl = sp.sprite_from(hk.FARMER, hk.TOWER_ART[1][1], True)
    cl = cl.resize((cl.width * 7, cl.height * 7), Image.NEAREST)
    img.paste(cl, (60, 352 - cl.height), cl)
    for (dx, dy) in ((200, 306), (262, 292), (324, 288), (386, 296)):
        s = hk.bullet(1).resize((38, 22), Image.NEAREST)
        img.paste(s, (dx, dy), s)
    dog = sp.sprite_from(hk.DOG, {"D": (110, 66, 36, 255), "F": (206, 150, 84, 255), "k": (24, 16, 12, 255), "W": (244, 232, 210, 255), "K": (30, 20, 20, 255), "R": (240, 100, 120, 255)}, True)
    dog = dog.resize((dog.width * 6, dog.height * 6), Image.NEAREST)
    img.paste(dog, (470, 352 - dog.height), dog)
    cat = sp.sprite_from(hk.CAT, {"G": (150, 156, 170, 255), "S": (92, 96, 110, 255), "y": (240, 220, 60, 255), "P": (250, 150, 170, 255), "W": (236, 236, 244, 255), "-": (240, 240, 240, 255)}, True)
    cat = cat.resize((cat.width * 6, cat.height * 6), Image.NEAREST)
    img.paste(cat, (590, 352 - cat.height), cat)
    font = ImageFont.truetype(FONT_BOLD, 112)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 20
    for ox in range(-5, 6, 5):
        for oy in range(-5, 6, 5):
            d.text((x0 + ox, y0 + oy), title, font=font, fill=(150, 20, 20))
    d.text((x0 + 6, y0 + 6), title, font=font, fill=(60, 8, 8))
    d.text((x0, y0), title, font=font, fill=(255, 224, 70))
    small = ImageFont.truetype(FONT_BOLD, 30)
    cap = "Git off my lawn!"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 152), cap, font=small, fill=(60, 8, 8))
    d.text(((w - cw) / 2, 150), cap, font=small, fill=(255, 250, 230))
    arr = np.asarray(img).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


CONFIG = """name=Double-Wide
## A cosmetic skin: a trailer-park yard, strays on the lawn, watermelon seeds in the air. Gameplay is untouched.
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
hud.label=3C2414
hud.time=A05A00
hud.citizens=1F4FA8
hud.wave=B01818
hud.money=1B6A24
hud.unit=bucks
hud.name.time=Next in
hud.name.citizens=Kin
hud.name.wave=Strays
hud.name.money=Bucks
"""

README = """Double-Wide skin for jDefense (SF3500 port)

A goofy trailer-park yard. The family shoos stray dogs and cats off the lawn: The farmer in overalls spits watermelon
seeds, Granny lobs slippers from her rocker, Bubba throws corn cobs, and a rusty pickup tosses horseshoes. The strays
come out of a dumpster, and the double-wide they are after has a satellite dish, a flamingo and a cinder-block step.
The road is a dirt driveway with tyre ruts; the forks are tyre planters. The HUD is reworded to match (Kin, Strays, Bucks).
It changes looks and wording only; gameplay is the original jDefense, and nobody is hurt: the critters just get shooed.

Drawn by code (tools/make_doublewide_skin.py), released under the GNU GPL v2 with the game.
Title text uses DejaVu Sans Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(hk.tower(t, False), "tower%d.png" % t)
        save(hk.tower(t, True), "tower%ds.png" % t)
        save(hk.bullet(t), "bullet%d.png" % t)
    save(hk.enemy(1), "enemy1.png")
    save(hk.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(hk.pip(True), "green.png")
    save(hk.pip(False), "red.png")
    make_tiles(out)
    save(make_dumpster(), "portal.png")
    save(make_trailer(), "castle.png")
    save(yard(770, 490, 1), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/doublewide")
