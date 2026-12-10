#!/usr/bin/env python3
"""Generates the jDefense 'Arcade' skin: a 1980s arcade look (neon grid roads, chunky sprites, CRT black) with characters of its own.

    ~/venvs/pydev/bin/python tools/make_arcade_skin.py skins-extra/arcade

Cosmetic only: every file is a drop-in for the same-named file of the 'space' skin.
"""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arcade_sprites as ar
import treefrog_sprites as sp
import make_treefrog_skin as tf          # tile geometry

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
CYAN, MAGENTA_DIM, ROAD = (0, 230, 255, 255), (110, 30, 130, 255), (5, 6, 28, 255)


# ------------------------------------------------------------------ backdrop
def crt_black(w, h, seed, stars=70):
    img = np.zeros((h, w, 3), np.uint8)
    img[1::2] = (4, 4, 10)                                   # scanlines
    im = Image.fromarray(img, "RGB")
    rng = random.Random(seed)
    px = im.load()
    for _ in range(stars):
        x, y = rng.randint(0, w - 1), rng.randint(0, h - 1)
        c = rng.choice(((60, 60, 110), (110, 60, 60), (60, 110, 110), (110, 110, 60)))
        for dx in (0, 1):
            for dy in (0, 1):
                if x + dx < w and y + dy < h:
                    px[x + dx, y + dy] = c
    return im


# ------------------------------------------------------------------ neon grid road
def render_road(mask, arms, junction):
    T = tf.T
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    er2 = er.copy()
    erp = np.pad(er, 1, mode="edge")
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er2 &= erp[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    ring2 = er & ~er2
    yy, xx = np.mgrid[0:T, 0:T]
    spine = np.zeros((T, T), bool)                                   # a dashed centre line down each arm
    if "W" in arms: spine[16:18, 0:18] = True
    if "E" in arms: spine[16:18, 17:T] = True
    if "N" in arms: spine[0:18, 16:18] = True
    if "S" in arms: spine[17:T, 16:18] = True
    dash = spine & mask & (((xx + yy) % 8) < 4)
    img = np.zeros((T, T, 4), np.uint8)
    img[mask] = ROAD
    img[dash] = (150, 50, 165, 255)
    img[ring2] = MAGENTA_DIM                                        # inner glow line
    img[edge] = CYAN                                                # neon edge
    out = Image.fromarray(img, "RGBA")
    if junction:                                                    # a ring with a plus where roads meet
        d = ImageDraw.Draw(out)
        d.ellipse((9, 9, 25, 25), fill=ROAD, outline=CYAN, width=2)
        d.rectangle((16, 12, 18, 22), fill=(255, 80, 230, 255)); d.rectangle((12, 16, 22, 18), fill=(255, 80, 230, 255))
    return out


def make_tiles(out):
    for name, m, arms, j in (
        ("horizontal path.png", tf.piece_mask("WE"), "WE", False), ("vertical path.png", tf.piece_mask("NS"), "NS", False),
        ("cross.png", tf.piece_mask("NSWE"), "NSWE", False), ("junction.png", tf.piece_mask("NSWE", plaza=True), "NSWE", True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), "NW", False), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), "NE", False),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), "SW", False), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), "SE", False),
    ):
        render_road(m, arms, j).save(os.path.join(out, name))


# ------------------------------------------------------------------ spawn and home
def make_spawn():
    """Where they come from: a glitch gate, a neon frame full of crawling static and torn scanlines (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((3, 24, 31, 68), radius=4, fill=(6, 4, 24, 255), outline=CYAN, width=2)
    rng = random.Random(12)
    for y in range(27, 66):
        x = 6
        while x < 29:
            run = rng.randint(1, 5)
            if rng.random() < 0.3:
                c = rng.choice(((0, 230, 255), (255, 60, 220), (250, 250, 255), (80, 255, 130)))
                d.line((x, y, min(28, x + run), y), fill=c + (255,))
            x += run + rng.randint(1, 4)
    for ty in (38, 52):                                              # torn scanlines
        d.line((6, ty, 28, ty), fill=(255, 60, 220, 255)); d.line((9, ty + 1, 25, ty + 1), fill=(0, 230, 255, 255))
    for (x, y) in ((5, 23), (29, 23)):
        d.rectangle((x - 1, y - 2, x + 1, y + 1), fill=(255, 80, 230, 255))
    return img


def make_cabinet():
    """The arcade cabinet that must be defended (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body, trim = (52, 30, 90, 255), (0, 230, 255, 255)
    d.polygon([(5, 69), (5, 14), (9, 5), (26, 5), (30, 14), (30, 69)], fill=body, outline=(10, 6, 22, 255))
    d.rectangle((9, 7, 26, 14), fill=(255, 60, 70, 255))                         # lit marquee
    for x in range(11, 25, 4):
        d.rectangle((x, 9, x + 1, 12), fill=(255, 236, 190, 255))
    d.rectangle((8, 16, 27, 38), fill=(8, 8, 14, 255), outline=trim)             # screen
    d.rectangle((10, 18, 25, 36), outline=MAGENTA_DIM)
    d.rectangle((11, 22, 12, 30), fill=(0, 230, 255, 255)); d.rectangle((23, 24, 24, 32), fill=(255, 80, 230, 255))   # a tiny game on the screen
    d.rectangle((17, 26, 18, 27), fill=(255, 255, 255, 255))
    for y in range(19, 36, 4):
        d.point((17, y), fill=(60, 60, 100, 255))
    d.polygon([(4, 44), (31, 44), (29, 52), (6, 52)], fill=(80, 50, 130, 255), outline=(10, 6, 22, 255))   # control panel
    d.rectangle((11, 44, 12, 47), fill=(180, 180, 190, 255)); d.ellipse((9, 40, 14, 45), fill=(255, 50, 50, 255))
    d.ellipse((19, 46, 23, 50), fill=(250, 220, 40, 255)); d.ellipse((25, 46, 29, 50), fill=(60, 220, 255, 255))
    d.rectangle((14, 58, 21, 63), fill=(20, 12, 36, 255), outline=trim)          # coin slot
    d.rectangle((16, 59, 19, 60), fill=(255, 220, 90, 255))
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    img = crt_black(770, 160, 31, stars=40)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 769, 1), fill=(0, 230, 255))
    d.rectangle((0, 2, 769, 3), fill=(0, 70, 110))
    for x in range(0, 770, 14):
        d.point((x, 90), fill=(30, 30, 70))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 244, 69), fill=(2, 2, 10, 255))
    for y in range(1, 70, 2):
        d.line((0, y, 244, y), fill=(8, 8, 18, 255))
    d.rectangle((0, 0, 244, 69), outline=(255, 230, 0, 255), width=2)
    d.rectangle((4, 4, 240, 65), outline=(0, 230, 255, 255), width=1)
    for x in (59, 117, 172):
        d.line((x, 10, x, 59), fill=(40, 50, 130, 255))
    m = Image.new("L", (245, 70), 255)                               # clipped corners, like a pixel bezel
    md = ImageDraw.Draw(m)
    for (x, y) in ((0, 0), (244, 0), (0, 69), (244, 69)):
        md.rectangle((x - 2, y - 2, x + 2, y + 2), fill=0)
    img.putalpha(m)
    return img


# ------------------------------------------------------------------ title picture
def pixel_text(txt, size, scale, rows):
    """Chunky pixel lettering: render small, threshold, enlarge, then colour by row bands."""
    f = ImageFont.truetype(FONT_BOLD, size)
    probe = Image.new("L", (10, 10))
    x0, y0, x1, y1 = ImageDraw.Draw(probe).textbbox((0, 0), txt, font=f)
    m = Image.new("L", (x1 - x0 + 2, y1 - y0 + 2), 0)
    ImageDraw.Draw(m).text((1 - x0, 1 - y0), txt, font=f, fill=255)
    m = m.point(lambda v: 255 if v > 110 else 0).resize((m.width * scale, m.height * scale), Image.NEAREST)
    col = Image.new("RGBA", m.size, (0, 0, 0, 0))
    cp = col.load()
    mp = m.load()
    for y in range(m.height):
        c = rows[min(len(rows) - 1, y * len(rows) // m.height)]
        for x in range(m.width):
            if mp[x, y]:
                cp[x, y] = c + (255,)
    return col


def make_splash():
    w, h = 770, 650
    img = crt_black(w, h, 5, stars=160).convert("RGBA")
    rainbow = [(255, 60, 60), (255, 130, 40), (255, 220, 0), (80, 255, 80), (0, 220, 255), (120, 120, 255)]
    t = pixel_text("jDefense", 22, 6, rainbow)
    shadow = Image.new("RGBA", t.size, (0, 0, 0, 0))
    shadow.paste((70, 0, 110, 255), (0, 0), t.getchannel("A"))
    x = (w - t.width) // 2
    img.alpha_composite(shadow, (x + 6, 34))
    img.alpha_composite(t, (x, 28))
    # the line-up of heroes and enemies, attract-mode style
    heroes = [tower_img(t) for t in (1, 2, 3, 4)]
    total = sum(p.width for p in heroes) + 34 * (len(heroes) - 1)
    x = (w - total) // 2
    for p in heroes:
        img.alpha_composite(p, (x, 196))
        x += p.width + 34
    bug = ar.bug_sprite().resize((52, 52), Image.NEAREST)
    gl = ar.glitch_sprite().resize((17 * 4, 9 * 4), Image.NEAREST)
    foes = [bug, gl, bug, gl, bug]
    total = sum(p.width for p in foes) + 36 * (len(foes) - 1)
    x = (w - total) // 2
    for p in foes:
        img.alpha_composite(p, (x, 262 + (52 - p.height) // 2))
        x += p.width + 36
    ins = pixel_text("INSERT COIN", 20, 2, [(255, 236, 0)])
    img.alpha_composite(ins, ((w - ins.width) // 2, 318))
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


def tower_img(t):
    rows, cols, _ = ar.TOWER_ART[t]
    return ar.sp.sprite_from(rows, cols, False).crop((1, 1, 14, 14)).resize((52, 52), Image.NEAREST)


CONFIG = """name=Arcade
## A cosmetic skin: neon grid roads and chunky sprites, 1980s arcade style. Gameplay is untouched.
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
hud.label=9FF4FF
hud.time=FF4848
hud.citizens=40D0FF
hud.wave=FF60FF
hud.money=FFE000
"""

README = """Arcade skin for jDefense (SF3500 port)

A 1980s arcade look: neon grid roads with a dashed centre line, chunky pixel sprites on a CRT-black screen with
scanlines. The towers are a robot, a rocket, a joystick with a face and a high-score trophy; the enemies are
beetle-like bugs and corrupted "glitch" sprites sliced into colour-shifted bands; shots are an arcade token, a
laser, a square ball and a spark; enemies come through a gate of crawling static and the home you defend is an
arcade cabinet. All of the characters were invented for this port.
It changes looks only; gameplay is the original jDefense.

Drawn by code (tools/make_arcade_skin.py), released under the GNU GPL v2 with the game.
Title lettering uses DejaVu Sans Bold (free licence) rendered as chunky pixels.
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(ar.tower(t, False), "tower%d.png" % t)
        save(ar.tower(t, True), "tower%ds.png" % t)
        save(ar.bullet(t), "bullet%d.png" % t)
    save(ar.enemy(1), "enemy1.png")
    save(ar.enemy(2), "enemy2.png")
    save(ar.cursor(True), "selection.png")
    save(ar.cursor(False), "badselection.png")
    save(ar.pip(True), "green.png")
    save(ar.pip(False), "red.png")
    make_tiles(out)
    save(make_spawn(), "portal.png")
    save(make_cabinet(), "castle.png")
    save(crt_black(770, 490, 1), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/arcade")
