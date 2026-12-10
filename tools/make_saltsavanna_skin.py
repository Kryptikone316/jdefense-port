#!/usr/bin/env python3
"""Generates the jDefense 'Salt & Savanna' skin: tuna hold the sea, lions come walking in from the land.

    ~/venvs/pydev/bin/python tools/make_saltsavanna_skin.py skins-extra/saltsavanna

An abstract, friendly nod to the old land-versus-sea predator argument. Cosmetic only: every file is a
drop-in for the same-named file of the 'space' skin.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import saltsavanna_sprites as ss
import treefrog_sprites as sp
import make_treefrog_skin as tf

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
OUT = ss.OUTLINE


# ------------------------------------------------------------------ the sea
def ocean(w, h, seed, dim=1.0):
    """Deep teal water with pixel wave crests, drawn at half size and doubled."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    a = np.zeros((sh, sw, 3), np.float32)
    for y in range(sh):
        t = y / sh
        a[y, :] = (22 + 6 * t, 98 - 24 * t, 138 - 20 * t)
    a += np.random.RandomState(seed).randint(-4, 5, (sh, sw, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    for row in range(3, sh, 7):                                   # wave crests in staggered rows
        off = rng.randint(0, 12)
        for x in range(-off, sw, 17):
            if rng.random() < 0.8:
                d.line((x, row, x + 4, row), fill=(60, 150, 180))
                d.point((x + 5, row - 1), fill=(120, 200, 220))
    for _ in range(sw * sh // 500):                               # sparkles of sun
        x, y = rng.randint(0, sw - 1), rng.randint(0, sh - 1)
        d.point((x, y), fill=(190, 240, 250))
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ sandbar
def render_bar(mask, junction, seed=5):
    T = tf.T
    rng = np.random.RandomState(seed)
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (236, 214, 156)
    base += rng.randint(-8, 9, (T, T, 1))
    shell = rng.rand(T, T) < 0.03
    base[shell] = (250, 236, 230)
    pad = np.pad(mask, 3, mode="edge")                              # open ends keep the surf going into the next tile
    def grow(n):
        g = np.zeros_like(pad)
        for dy in range(-n, n + 1):
            for dx in range(-n, n + 1):
                if abs(dy) + abs(dx) <= n:
                    g |= np.roll(np.roll(pad, dy, 0), dx, 1)
        return g[3:3 + T, 3:3 + T]
    g1, g2 = grow(1), grow(3)
    erp = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= erp[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    img = np.zeros((T, T, 4), np.uint8)
    img[g2 & ~mask] = (130, 224, 232, 150)                          # shallows
    img[g1 & ~mask] = (246, 252, 255, 235)                          # foam line
    img[mask, :3] = np.clip(base[mask], 0, 255).astype(np.uint8)
    img[mask, 3] = 255
    img[edge] = (206, 176, 112, 255)                                # wet-sand edge
    out = Image.fromarray(img, "RGBA")
    if junction:                                                    # a life ring on the sand where roads meet
        d = ImageDraw.Draw(out)
        d.ellipse((9, 9, 25, 25), fill=(238, 60, 60, 255), outline=(120, 20, 20, 255))
        for (a0, a1) in ((0, 45), (90, 135), (180, 225), (270, 315)):
            d.pieslice((9, 9, 25, 25), a0, a1, fill=(250, 250, 250, 255))
        d.ellipse((13, 13, 21, 21), fill=(236, 214, 156, 255), outline=(120, 20, 20, 255))
    return out


def make_tiles(out):
    for name, m, j in (
        ("horizontal path.png", tf.piece_mask("WE"), False), ("vertical path.png", tf.piece_mask("NS"), False),
        ("cross.png", tf.piece_mask("NSWE"), False), ("junction.png", tf.piece_mask("NSWE", plaza=True), True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False),
    ):
        render_bar(m, j).save(os.path.join(out, name))


# ------------------------------------------------------------------ land outcrop and lighthouse
def make_outcrop():
    """Where the lions come from: a sunbaked rock with dry grass and a flat-topped acacia (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 54, 34, 69), fill=(246, 252, 255, 220))                       # surf around the rock
    d.polygon([(2, 66), (4, 52), (12, 46), (24, 46), (31, 52), (33, 66)], fill=(176, 122, 72, 255), outline=OUT)
    d.polygon([(6, 52), (12, 47), (18, 47), (14, 56)], fill=(210, 158, 100, 255))
    for x in range(5, 31, 3):
        d.line((x, 52, x - 1 + (x % 2) * 2, 47), fill=(214, 186, 84, 255))       # dry savanna grass
    d.rectangle((16, 28, 19, 50), fill=(92, 58, 30, 255))                       # acacia trunk
    d.line((17, 36, 10, 31), fill=(92, 58, 30, 255), width=2)
    d.line((18, 34, 25, 29), fill=(92, 58, 30, 255), width=2)
    for (x0, y0, x1, y1) in ((1, 20, 20, 31), (13, 17, 33, 28), (7, 24, 28, 33)):
        d.ellipse((x0, y0, x1, y1), fill=(76, 142, 60, 255), outline=(40, 90, 36, 255))
    d.ellipse((6, 21, 18, 26), fill=(110, 178, 80, 255))
    return img


def make_lighthouse():
    """The place to keep safe: a red-and-white lighthouse on a rock (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 58, 34, 69), fill=(246, 252, 255, 220))
    d.polygon([(3, 68), (6, 58), (29, 58), (32, 68)], fill=(120, 124, 140, 255), outline=OUT)
    d.polygon([(10, 58), (13, 20), (22, 20), (25, 58)], fill=(246, 246, 250, 255), outline=OUT)
    for (y0, y1) in ((26, 34), (42, 50)):                                       # red bands
        d.polygon([(12 - (y0 - 20) // 12, y0), (23 + (y0 - 20) // 12, y0), (24 + (y1 - 20) // 12, y1), (11 - (y1 - 20) // 12, y1)], fill=(220, 50, 56, 255))
    d.rectangle((15, 50, 20, 58), fill=(110, 70, 40, 255), outline=OUT)         # door
    d.rectangle((9, 18, 26, 21), fill=(60, 60, 76, 255), outline=OUT)           # gallery
    d.rectangle((13, 9, 22, 18), fill=(255, 238, 140, 255), outline=OUT)        # lamp room
    d.line((13, 13, 22, 13), fill=(255, 255, 255, 255))
    d.polygon([(11, 9), (17, 2), (24, 9)], fill=(220, 50, 56, 255), outline=OUT)
    d.polygon([(22, 12), (34, 7), (34, 17)], fill=(255, 244, 170, 110))         # a beam of light
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    w, h = 770, 160
    img = ocean(w, h, 41, 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 2), fill=(246, 252, 255))                            # a line of foam where the dock meets the water
    for x in range(0, w, 14):
        d.ellipse((x, 2, x + 8, 7), fill=(210, 240, 248))
    d.rectangle((0, 7, w, 8), fill=(20, 60, 92))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=7, fill=(78, 50, 30, 255), outline=(36, 22, 14, 255))
    rng = random.Random(6)
    for y in range(5, 66, 12):                                                  # weathered planks
        d.rectangle((4, y, 240, y + 10), fill=(126 + rng.randint(-8, 8), 86 + rng.randint(-6, 6), 54, 255), outline=(60, 38, 22, 255))
    d.rounded_rectangle((4, 4, 240, 65), radius=4, outline=(220, 190, 120, 255), width=1)
    for (x, y) in ((8, 8), (236, 8), (8, 61), (236, 61)):
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(190, 190, 200, 255), outline=(70, 70, 84, 255))
    return img


# ------------------------------------------------------------------ title picture
def make_splash():
    w, h = 770, 650
    img = Image.new("RGB", (w, h))
    px = img.load()
    sky = [(0.0, (252, 190, 120)), (0.2, (255, 214, 150)), (0.34, (255, 236, 190))]
    for y in range(h):
        for x in range(w):
            if y < 250:
                px[x, y] = sp.gradient(sky, y / 250 * 0.34)
    sea = ocean(w, h - 250, 7)
    img.paste(sea, (0, 250))
    d = ImageDraw.Draw(img)
    d.ellipse((560, 170, 650, 260), fill=(255, 250, 220))                      # low sun on the horizon
    d.rectangle((0, 249, w, 252), fill=(250, 244, 220))
    d.polygon([(0, 252), (110, 300), (330, 300), (440, 252)], fill=(246, 252, 255))     # surf
    d.polygon([(0, 252), (110, 292), (330, 292), (440, 252)], fill=(236, 214, 156))     # sandbar
    # a lion on the sandbar, a leaping tuna in an arc over the water: friendly standoff
    lion = sp.sprite_from(ss.LION, {"M": (150, 82, 34, 255), "F": (232, 176, 86, 255), "E": (30, 20, 12, 255), "N": (214, 110, 120, 255), "K": (40, 20, 16, 255)}, True)
    lion = lion.resize((lion.width * 7, lion.height * 7), Image.NEAREST)
    img.paste(lion, (88, 200), lion)
    cols = {k: v + (255,) for k, v in ss.TUNA_COL[2].items()}
    cols["E"] = (255, 255, 255, 255)
    t = sp.sprite_from(ss.TUNA, cols, True)
    t = t.resize((t.width * 8, t.height * 8), Image.NEAREST).rotate(28, expand=True, resample=Image.NEAREST)
    img.paste(t, (470, 226), t)
    for (cx, cy, r) in ((560, 366, 30), (560, 366, 52)):                      # splash rings
        d.ellipse((cx - r * 1.6, cy - r * 0.4, cx + r * 1.6, cy + r * 0.4), outline=(235, 250, 255), width=3)
    # title in bold white with a deep-blue edge
    font = ImageFont.truetype(FONT_BOLD, 112)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 26
    for ox in range(-5, 6, 5):
        for oy in range(-5, 6, 5):
            d.text((x0 + ox, y0 + oy), title, font=font, fill=(14, 52, 110))
    d.text((x0, y0), title, font=font, fill=(255, 250, 235))
    small = ImageFont.truetype(FONT_BOLD, 28)
    cap = "Who rules the waves?"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 160), cap, font=small, fill=(14, 52, 110))
    d.text(((w - cw) / 2, 158), cap, font=small, fill=(255, 250, 235))
    arr = np.asarray(img).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


CONFIG = """name=Salt & Savanna
## A cosmetic skin: tuna hold the sea and lions come walking in from the land. Gameplay is untouched.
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
hud.label=F6E8C4
hud.time=FFD24A
hud.citizens=84DCFF
hud.wave=FF8E72
hud.money=94FF94
"""

README = """Salt & Savanna skin for jDefense (SF3500 port)

Tuna hold the sea; lions come walking in from the land. The road is a sandbar with surf along its edges, the towers
are four species of tuna (bluefin, yellowfin, albacore, bigeye) leaping from rippling water, the enemies are lions and
lionesses coming off a sunbaked acacia rock, and the home to keep safe is a lighthouse. Shots are drops, bubbles,
pearls and starfish.
It changes looks only; gameplay is the original jDefense.

Drawn by code (tools/make_saltsavanna_skin.py), released under the GNU GPL v2 with the game.
Title text uses DejaVu Sans Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(ss.tuna(t, False), "tower%d.png" % t)
        save(ss.tuna(t, True), "tower%ds.png" % t)
        save(ss.bullet(t), "bullet%d.png" % t)
    save(ss.enemy(1), "enemy1.png")
    save(ss.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(ss.pip(True), "green.png")
    save(ss.pip(False), "red.png")
    make_tiles(out)
    save(make_outcrop(), "portal.png")
    save(make_lighthouse(), "castle.png")
    save(ocean(770, 490, 1), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/saltsavanna")
