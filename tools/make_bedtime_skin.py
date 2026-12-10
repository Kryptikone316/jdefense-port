#!/usr/bin/env python3
"""Generates the jDefense 'Bedtime' skin: heroic teddy bears keep the monsters under the bed away from a sleeping child.

    ~/venvs/pydev/bin/python tools/make_bedtime_skin.py skins-extra/bedtime

The road is a stitched rug runner on a moonlit bedroom floor; the monsters crawl out from under the bed; the home to
defend is a blanket fort. Cosmetic only (plus reworded HUD labels).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bedtime_sprites as bt
import treefrog_sprites as sp
import make_treefrog_skin as tf

FONT_BOLD = os.path.join(HERE, "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
OUT = bt.OUTLINE


# ------------------------------------------------------------------ the floor
def floor(w, h, seed, dim=1.0, toys=True):
    """Moonlit floorboards with a few toys at the edges, drawn at half size and doubled."""
    rng = random.Random(seed)
    sw, sh = w // 2 + 1, h // 2 + 1
    img = Image.new("RGB", (sw, sh), (74, 52, 44))
    d = ImageDraw.Draw(img)
    for row, y in enumerate(range(0, sh, 9)):                       # boards
        shade = rng.randint(-5, 5)
        d.rectangle((0, y, sw, y + 8), fill=(76 + shade, 54 + shade, 44 + shade))
        d.line((0, y, sw, y), fill=(46, 32, 28))
        x = -rng.randint(0, 40)
        while x < sw:
            x += rng.randint(50, 100)
            d.line((x, y, x, y + 8), fill=(46, 32, 28))             # board ends
        for _ in range(sw // 30):                                    # grain
            gx = rng.randint(0, sw)
            d.line((gx, y + rng.randint(2, 6), gx + rng.randint(5, 16), y + rng.randint(2, 6)), fill=(66, 46, 38))
    moon = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))                 # a window's worth of moonlight, with a cross of window bars
    md = ImageDraw.Draw(moon)
    md.polygon([(sw * 0.05, 0), (sw * 0.38, 0), (sw * 0.62, sh * 0.78), (sw * 0.29, sh * 0.78)], fill=(150, 170, 230, 34))
    md.line((sw * 0.215, 0, sw * 0.455, sh * 0.78), fill=(0, 0, 20, 40), width=2)
    md.line((sw * 0.12, sh * 0.34, sw * 0.5, sh * 0.34 + 4), fill=(0, 0, 20, 40), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), moon).convert("RGB")
    d = ImageDraw.Draw(img)
    if toys:
        for _ in range(7):
            side = rng.choice("lrtb")
            x = rng.randint(0, 14) if side == "l" else sw - rng.randint(0, 14) if side == "r" else rng.randint(0, sw)
            y = rng.randint(0, 12) if side == "t" else sh - rng.randint(0, 12) if side == "b" else rng.randint(0, sh)
            kind = rng.choice(("block", "block", "ball", "car", "crayon"))
            if kind == "block":
                c = rng.choice(((210, 60, 60), (60, 120, 220), (230, 190, 50), (70, 180, 90)))
                d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=c, outline=tuple(v // 2 for v in c)); d.point((x, y), fill=(255, 255, 255))
            elif kind == "ball":
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(220, 90, 140), outline=(120, 30, 70)); d.line((x - 3, y, x + 3, y), fill=(255, 220, 230))
            elif kind == "car":
                d.rectangle((x - 5, y - 1, x + 5, y + 2), fill=(230, 70, 60)); d.rectangle((x - 2, y - 3, x + 2, y - 1), fill=(160, 210, 240))
                d.point((x - 3, y + 3), fill=(20, 20, 20)); d.point((x + 3, y + 3), fill=(20, 20, 20))
            else:
                d.line((x - 5, y, x + 5, y), fill=rng.choice(((240, 90, 70), (80, 190, 110), (90, 130, 240))), width=2)
    img = img.resize((sw * 2, sh * 2), Image.NEAREST).crop((0, 0, w, h))
    if dim != 1.0:
        img = img.point(lambda v: int(v * dim))
    return img


# ------------------------------------------------------------------ rug road
def render_rug(mask, round_rug, seed=17):
    T = tf.T
    rng = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:T, 0:T]
    base = np.zeros((T, T, 3), np.float32)
    base[:] = (64, 90, 190)
    base += rng.randint(-5, 6, (T, T, 1))
    stars = ((xx * 7 + yy * 13) % 29 == 0) | ((xx * 5 + yy * 11) % 37 == 3)          # tiny stars woven in
    base[stars] = (230, 232, 250)
    pad = np.pad(mask, 1, mode="edge")
    er = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= pad[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    edge = mask & ~er
    erp = np.pad(er, 1, mode="edge")
    er2 = er.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er2 &= erp[1 + dy:1 + dy + T, 1 + dx:1 + dx + T]
    stitch = er & ~er2
    img = np.zeros((T, T, 4), np.uint8)
    img[mask, :3] = np.clip(base[mask], 0, 255).astype(np.uint8)
    img[mask, 3] = 255
    dashed = stitch & (((xx + yy) % 4) < 2)                                          # a dashed line of cream stitching
    img[dashed, :3] = (250, 232, 190)
    img[edge] = (34, 44, 112, 255)
    out = Image.fromarray(img, "RGBA")
    shadow = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 255), (1, 2), Image.fromarray((mask * 90).astype(np.uint8), "L"))
    res = Image.alpha_composite(shadow, out)
    if round_rug:                                                                   # a round rug with a moon at the forks
        d = ImageDraw.Draw(res)
        d.ellipse((4, 4, 30, 30), fill=(250, 214, 110, 255), outline=(150, 100, 30, 255))
        d.ellipse((8, 8, 26, 26), fill=(64, 90, 190, 255), outline=(250, 232, 190, 255))
        d.ellipse((11, 11, 24, 24), fill=(255, 244, 190, 255))
        d.ellipse((15, 10, 27, 23), fill=(64, 90, 190, 255))
    return res


def make_tiles(out):
    for name, m, j in (
        ("horizontal path.png", tf.piece_mask("WE"), False), ("vertical path.png", tf.piece_mask("NS"), False),
        ("cross.png", tf.piece_mask("NSWE"), False), ("junction.png", tf.piece_mask("NSWE", plaza=True), True),
        ("cornerUL.png", tf.piece_mask("NW", ("E", "S")), False), ("cornerUR.png", tf.piece_mask("NE", ("W", "S")), False),
        ("cornerDL.png", tf.piece_mask("SW", ("E", "N")), False), ("cornerDR.png", tf.piece_mask("SE", ("W", "N")), False),
    ):
        render_rug(m, j).save(os.path.join(out, name))


# ------------------------------------------------------------------ under the bed, and the blanket fort
def make_underbed():
    """Where they come from: the dark gap beneath a bed, a ruffled bed skirt and eyes glowing in the black (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((2, 30, 33, 42), fill=(214, 120, 170, 255), outline=OUT)                    # mattress edge and quilt
    for x in range(4, 33, 6):
        d.line((x, 31, x, 41), fill=(240, 160, 200, 255))
    for x in range(2, 32, 7):                                                               # ruffled bed skirt
        d.pieslice((x, 40, x + 8, 52), 0, 180, fill=(250, 220, 236, 255), outline=OUT)
    d.rectangle((3, 46, 32, 66), fill=(8, 6, 18, 255), outline=OUT)                         # the dark under the bed
    d.rectangle((1, 40, 5, 69), fill=(120, 80, 50, 255), outline=OUT)                        # bed legs
    d.rectangle((30, 40, 34, 69), fill=(120, 80, 50, 255), outline=OUT)
    for (cx, cy) in ((12, 55), (23, 55)):
        d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(255, 240, 80, 255))
        d.rectangle((cx - 1, cy - 1, cx + 1, cy + 2), fill=(20, 10, 10, 255))
    d.polygon([(10, 61), (13, 64), (16, 61), (19, 64), (22, 61), (25, 64)], fill=(255, 255, 255, 255))   # a toothy grin
    d.ellipse((24, 66, 30, 69), fill=(150, 150, 160, 120))                                   # dust bunny
    return img


def make_fort():
    """The blanket fort worth defending: a sheet draped over chairs, fairy lights, a night-light, a sleeper's slippers (35x70)."""
    img = Image.new("RGBA", (35, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(1, 68), (6, 36), (17, 20), (28, 36), (34, 68)], fill=(120, 190, 160, 255), outline=OUT)      # draped blanket
    d.polygon([(17, 20), (28, 36), (34, 68), (22, 68), (19, 38)], fill=(96, 164, 138, 255))
    for (x0, y0, x1, y1) in ((8, 44, 14, 50), (22, 50, 28, 56), (14, 58, 20, 64), (6, 58, 10, 62)):          # patchwork squares
        d.rectangle((x0, y0, x1, y1), fill=(250, 214, 110, 255), outline=(180, 140, 50, 255))
    d.pieslice((11, 46, 25, 80), 180, 360, fill=(30, 28, 60, 255), outline=OUT)                             # doorway to the fort
    d.rectangle((11, 64, 25, 69), fill=(30, 28, 60, 255))
    d.ellipse((15, 56, 17, 58), fill=(255, 255, 220, 255)); d.ellipse((20, 56, 22, 58), fill=(255, 255, 220, 255))   # the sleeper peeks out
    d.line((17, 20, 17, 8), fill=(160, 120, 80, 255), width=2)                                               # flag on a pole
    d.polygon([(17, 8), (29, 11), (17, 15)], fill=(240, 90, 90, 255), outline=OUT)
    for (x, y, c) in ((6, 40, (255, 90, 90)), (11, 30, (255, 220, 80)), (24, 30, (90, 200, 255)), (30, 42, (255, 130, 220))):   # fairy lights
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c + (255,), outline=(255, 255, 255, 200))
    d.line((6, 40, 11, 30), fill=(60, 60, 70, 255)); d.line((11, 30, 17, 25), fill=(60, 60, 70, 255)); d.line((17, 25, 24, 30), fill=(60, 60, 70, 255)); d.line((24, 30, 30, 42), fill=(60, 60, 70, 255))
    d.ellipse((1, 60, 7, 66), fill=(255, 244, 170, 255), outline=(190, 150, 40, 255))                          # night-light moon
    return img


# ------------------------------------------------------------------ hud
def make_bar():
    w, h = 770, 160
    img = Image.new("RGB", (w, h), (24, 28, 70))
    d = ImageDraw.Draw(img)
    rng = random.Random(21)
    for y in range(h):                                                  # wallpaper fades down
        c = (22 + y // 14, 26 + y // 14, 64 + y // 10)
        d.line((0, y, w, y), fill=c)
    for _ in range(90):                                                 # little stars
        x, y = rng.randint(0, w), rng.randint(12, h)
        c = rng.choice(((250, 240, 170), (200, 220, 255), (255, 200, 220)))
        d.point((x, y), fill=c)
        if rng.random() < 0.3:
            d.point((x + 1, y), fill=c); d.point((x - 1, y), fill=c); d.point((x, y - 1), fill=c); d.point((x, y + 1), fill=c)
    d.ellipse((560, 40, 590, 70), fill=(252, 240, 190)); d.ellipse((572, 34, 600, 66), fill=(30, 36, 86))         # a crescent moon
    d.rectangle((0, 0, w, 6), fill=(244, 238, 224))                     # the baseboard along the floor edge
    d.rectangle((0, 7, w, 8), fill=(160, 140, 120))
    d.rectangle((0, 9, w, 10), fill=(10, 10, 30))
    return img


def make_plate():
    img = Image.new("RGBA", (245, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 244, 69), radius=9, fill=(252, 240, 210, 255), outline=(214, 120, 150, 255), width=3)    # storybook page
    rng = random.Random(13)
    for _ in range(120):
        x, y = rng.randint(6, 238), rng.randint(6, 62)
        d.point((x, y), fill=(240, 224, 190, 255))
    cols = [(240, 90, 90), (250, 190, 60), (110, 200, 100), (90, 150, 240), (190, 110, 230)]
    for i, x in enumerate(range(10, 236, 12)):                         # crayon-dot border
        d.ellipse((x, 5, x + 4, 9), fill=cols[i % 5] + (255,))
        d.ellipse((x, 60, x + 4, 64), fill=cols[(i + 2) % 5] + (255,))
    for x in (59, 117, 172):
        d.line((x, 14, x, 56), fill=(220, 190, 150, 160))
    return img


# ------------------------------------------------------------------ title picture
def smoke_strand(layer, start, direction, length, width, color, rng, steps=26):
    """A curl of drifting vapour: soft puffs that thin out along a wandering path."""
    d = ImageDraw.Draw(layer)
    x, y = start
    ph = rng.uniform(0, 6.28)
    for n in range(steps):
        t = n / float(steps)
        x += direction[0] * length / steps + math.sin(n * 0.45 + ph) * 3.0
        y += direction[1] * length / steps + math.cos(n * 0.37 + ph) * 2.0
        r = width * (1.0 - 0.55 * t)
        a = int(color[3] * (1.0 - t) ** 1.2)
        if a > 2:
            d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=color[:3] + (a,))


def tether(layer, pts, color, bead=13):
    """A thin glowing thread with beads: the tie that keeps the nightmare anchored on its own side."""
    d = ImageDraw.Draw(layer)
    d.line(pts, fill=color[:3] + (110,), width=1)
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // bead))
        for i in range(n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=color)


def make_splash():
    w, h = 770, 650
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if y < 300:
                t = y / 300
                px[x, y] = (int(22 + 18 * t), int(26 + 16 * t), int(74 + 40 * t))
            else:
                px[x, y] = (74, 52, 44)
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    for _ in range(90):                                                        # wallpaper stars
        x, y = rng.randint(0, w), rng.randint(0, 330)
        c = rng.choice(((250, 240, 170), (200, 220, 255), (255, 200, 220)))
        d.rectangle((x, y, x + 1, y + 1), fill=c)
    d.rectangle((0, 296, w, 310), fill=(244, 238, 224))                       # baseboard
    d.rectangle((0, 310, w, 313), fill=(150, 130, 110))
    for y in range(316, h, 22):                                               # floorboards
        d.line((0, y, w, y), fill=(50, 36, 30))
    d.ellipse((40, 40, 70, 70), fill=(252, 240, 190)); d.ellipse((50, 35, 78, 63), fill=(30, 40, 96))        # crescent moon
    mon, mon_hi, edge = (46, 26, 80), (74, 44, 112), (16, 8, 30)
    # --- the monster: only partly here. A solid face, a body that thins into smoke, wisps and tethers back into the dark
    rng2 = random.Random(77)
    ml = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    md = ImageDraw.Draw(ml)
    md.polygon([(770, 0), (590, 30), (520, 104), (500, 190), (432, 262), (372, 304), (372, 346), (770, 346)], fill=mon)
    md.polygon([(770, 0), (700, 10), (610, 56), (548, 132), (566, 116), (650, 66), (770, 30)], fill=mon_hi)
    for k in range(6):
        x = 700 - k * 24
        md.polygon([(x, 6 + k * 14), (x + 22, -4 + k * 14), (x + 14, 30 + k * 14)], fill=(20, 10, 38))
    md.line((432, 266, 372, 306), fill=mon_hi, width=4)
    md.ellipse((540, 262, 780, 372), fill=(62, 38, 98))
    for k, y in enumerate((284, 304, 324)):
        md.arc((560 + k * 6, y - 20, 760 - k * 6, y + 26), 200, 340, fill=(30, 16, 54), width=3)
    md.line((650, 270, 650, 346), fill=(30, 16, 54), width=3)
    t2 = [(744, 300), (716, 262), (722, 224), (748, 196), (742, 170), (718, 168), (708, 188)]
    t2p = []
    for n in range(len(t2) - 1):
        for st in range(12):
            a, b = t2[n], t2[n + 1]
            t2p.append((a[0] + (b[0] - a[0]) * st / 12.0, a[1] + (b[1] - a[1]) * st / 12.0))
    for k, (x, y) in enumerate(t2p):
        r = max(2.0, 11 * (1 - k / len(t2p)) ** 0.9)
        md.ellipse((x - r, y - r, x + r, y + r), fill=(58, 34, 94))
    md.polygon([(466, 150), (442, 78), (508, 126)], fill=mon)
    md.polygon([(652, 124), (704, 50), (676, 152)], fill=mon)
    md.ellipse((450, 126, 676, 266), fill=mon, outline=(104, 72, 160), width=3)       # a faint rim keeps the head readable
    # soften the edges and let the body fade with distance from the face; patchy, like smoke
    soft = ml.filter(ImageFilter.GaussianBlur(2.6))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.hypot(xx - 565, (yy - 190) * 1.15)
    fademask = np.clip(1.12 - dist / 360.0, 0.16, 1.0)
    fademask[(xx > 450) & (xx < 676) & (yy > 126) & (yy < 270)] = np.maximum(fademask[(xx > 450) & (xx < 676) & (yy > 126) & (yy < 270)], 0.9)   # the face stays solid
    sh_zone = (xx > 366) & (xx < 540) & (yy > 236) & (yy < 350)                       # the shoulder stays firmer: the tentacle grows from something
    fademask[sh_zone] = np.maximum(fademask[sh_zone], 0.78)
    noise = np.random.RandomState(5).rand(h // 8 + 1, w // 8 + 1).astype(np.float32)
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255.0
    patchy = 0.7 + 0.5 * noise
    a = np.asarray(soft.getchannel("A")).astype(np.float32) * np.clip(fademask * patchy, 0, 1)
    soft.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L"))
    img = Image.alpha_composite(img.convert("RGBA"), soft)
    # drifting wisps leaving the silhouette
    wl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for (px0, py0, dx, dy) in ((520, 110, -0.6, -0.8), (505, 190, -1.0, -0.2), (440, 258, -1.0, -0.4), (380, 300, -1.0, 0.1),
                               (610, 40, -0.3, -1.0), (690, 14, 0.2, -1.0), (560, 340, -0.4, 0.9), (740, 340, 0.3, 1.0), (500, 150, -0.9, -0.5)):
        for rep in range(2):
            smoke_strand(wl, (px0 + rng2.randint(-6, 6), py0 + rng2.randint(-6, 6)), (dx, dy), rng2.randint(60, 120), rng2.randint(7, 13), (110, 74, 170, 80), rng2)
    wl = wl.filter(ImageFilter.GaussianBlur(4.2))
    img = Image.alpha_composite(img, wl)
    # the ties that hold it to its own plane: beaded threads trailing off into the dark
    tl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tether(tl, [(700, 120), (730, 80), (748, 40), (770, 4)], (190, 150, 255, 200))
    tether(tl, [(690, 300), (730, 330), (752, 352), (770, 372)], (190, 150, 255, 170))
    tether(tl, [(600, 330), (620, 350), (610, 380)], (190, 150, 255, 150))
    img = Image.alpha_composite(img, tl).convert("RGB")
    d = ImageDraw.Draw(img)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for (cx, cy) in ((506, 194), (606, 182)):
        gd.ellipse((cx - 36, cy - 22, cx + 36, cy + 22), fill=(255, 170, 30, 52))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1) in ((484, 188, 530, 202), (584, 172, 630, 190)):
        d.polygon([(x0, y1), (x0 + 8, y0), (x1, y0 + 4), (x1 - 6, y1 + 2)], fill=(255, 200, 50), outline=edge)
        d.rectangle(((x0 + x1) // 2 - 2, y0 + 3, (x0 + x1) // 2 + 2, y1 - 1), fill=(24, 8, 20))
    d.polygon([(472, 172), (538, 194), (538, 186)], fill=edge); d.polygon([(644, 160), (580, 170), (580, 178)], fill=edge)
    d.polygon([(466, 236), (560, 254), (660, 230), (642, 264), (560, 282), (476, 264)], fill=(112, 18, 50), outline=edge)
    for k, x in enumerate(range(480, 640, 20)):
        d.polygon([(x, 242 + (k % 2)), (x + 11, 242), (x + 5, 259)], fill=(250, 244, 230))
    for x in (498, 540, 584):
        d.polygon([(x, 274), (x + 10, 274), (x + 5, 260)], fill=(250, 244, 230))
    # --- the bed and the sleeping child: mostly a shape under the covers, face half-hidden on the pillow
    d.rectangle((0, 296, 440, 318), fill=(236, 226, 206), outline=(30, 20, 34), width=3)
    for x in range(0, 440, 22):
        d.pieslice((x, 314, x + 24, 340), 0, 180, fill=(250, 220, 236), outline=(30, 20, 34))
    d.ellipse((12, 262, 134, 304), fill=(250, 246, 236), outline=(150, 140, 130), width=2)                                   # pillow
    d.ellipse((50, 250, 108, 296), fill=(250, 208, 170), outline=(150, 100, 70), width=2)                                    # head, turned on the pillow
    d.pieslice((46, 246, 112, 290), 170, 360, fill=(120, 80, 44))                                                            # hair
    d.line((62, 272, 72, 273), fill=(80, 50, 40), width=2); d.line((82, 273, 92, 272), fill=(80, 50, 40), width=2)           # closed eyes
    d.polygon([(46, 282), (120, 262), (178, 252), (240, 258), (300, 268), (360, 266), (412, 276), (440, 292), (440, 302), (46, 302)],
              fill=(150, 190, 240), outline=(60, 90, 150))                                                                  # covers pulled to the chin, body-shaped
    d.arc((108, 252, 190, 300), 190, 330, fill=(110, 150, 210), width=3)                                                     # shoulder
    d.arc((240, 254, 340, 306), 190, 330, fill=(110, 150, 210), width=3)                                                     # hip
    for x in (130, 200, 300, 380):
        d.line((x, 270, x + 8, 298), fill=(112, 152, 212), width=2)
    # the shadow of the monster spreading over the bed
    shade_l = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade_l)
    sd.polygon([(260, 250), (460, 240), (470, 346), (190, 346), (170, 300)], fill=(10, 6, 30, 92))
    img = Image.alpha_composite(img.convert("RGBA"), shade_l).convert("RGB")
    d = ImageDraw.Draw(img)
    # --- the tentacle: solid at the shoulder, dispersing as it reaches into the child's world, ripples where it presses through
    pts = [(446, 280), (412, 292), (376, 290), (346, 272), (324, 246), (326, 224), (344, 220), (356, 232), (350, 246)]
    def catmull(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1))
    pp = [pts[0]] + pts + [pts[-1]]
    path = []
    for n in range(1, len(pp) - 2):
        for st in range(14):
            path.append(catmull(pp[n - 1], pp[n], pp[n + 1], pp[n + 2], st / 14.0))
    total = len(path)
    radii = [max(2.5, 19 * (1 - k / total) ** 0.8) for k in range(total)]
    tl2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tl2)
    for (x, y), r in zip(path, radii):
        td.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=edge)
    for (x, y), r in zip(path, radii):
        td.ellipse((x - r, y - r, x + r, y + r), fill=mon)
    for k in range(0, total, 2):
        x, y = path[k]; r = radii[k]
        td.ellipse((x - r * 0.45, y - r * 0.75, x + r * 0.25, y - r * 0.2), fill=mon_hi)
    for k in range(6, total - 4, 7):
        (x0, y0), (x1, y1) = path[k], path[k + 2]
        dx, dy = x1 - x0, y1 - y0
        ln = max(1.0, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / ln, dx / ln
        if ny < 0:
            nx, ny = -nx, -ny
        r = radii[k]
        cx, cy = x0 + nx * r * 0.55, y0 + ny * r * 0.55
        sr = max(1.6, r * 0.28)
        td.ellipse((cx - sr - 1, cy - sr - 1, cx + sr + 1, cy + sr + 1), fill=(150, 96, 150))
        td.ellipse((cx - sr, cy - sr, cx + sr, cy + sr), fill=(214, 170, 206))
    fade = Image.new("L", (w, h), 0)                                      # opacity along the limb: full at the shoulder, ghostly at the tip
    fd = ImageDraw.Draw(fade)
    for k in range(total - 1, -1, -1):
        x, y = path[k]; r = radii[k] + 3
        fd.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * (1.0 - 0.82 * (k / float(total)) ** 1.5)))
    tl2.putalpha(ImageChops.multiply(tl2.getchannel("A"), fade))
    tl2 = Image.blend(tl2, tl2.filter(ImageFilter.GaussianBlur(1.6)), 0.55)
    img = Image.alpha_composite(img.convert("RGBA"), tl2)
    vap = Image.new("RGBA", (w, h), (0, 0, 0, 0))                         # the tip breaks up into vapour
    for rep in range(5):
        smoke_strand(vap, (path[-1][0] + rng2.randint(-5, 5), path[-1][1] + rng2.randint(-4, 4)), (rng2.uniform(-0.3, 0.5), -1.0), rng2.randint(30, 60), rng2.randint(5, 9), (150, 110, 210, 90), rng2, 18)
    vap = vap.filter(ImageFilter.GaussianBlur(3))
    rings = Image.new("RGBA", (w, h), (0, 0, 0, 0))                       # ripples in the dream where the nightmare presses through
    rd = ImageDraw.Draw(rings)
    cx, cy = path[-1]
    for k, (rx, ry, al) in enumerate(((22, 14, 90), (36, 24, 60), (52, 34, 34))):
        rd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(210, 190, 255, al), width=2)
    img = Image.alpha_composite(Image.alpha_composite(img, vap), rings).convert("RGB")
    d = ImageDraw.Draw(img)
    # --- the one small teddy standing between them, sword raised
    bear = sp.sprite_from(bt.bear_rows(1), bt.bear_colors(1), True)
    bear = bear.resize((bear.width * 5, bear.height * 5), Image.NEAREST)
    img.paste(bear, (176, 264 - bear.height + 6), bear)
    d.line((250, 196, 306, 150), fill=(226, 230, 240), width=7)
    d.line((250, 196, 306, 150), fill=(150, 156, 172), width=2)
    d.rectangle((236, 194, 258, 202), fill=(244, 200, 64), outline=(120, 80, 20))
    font = ImageFont.truetype(FONT_BOLD, 108)
    title = "jDefense"
    tw = d.textlength(title, font=font)
    x0, y0 = (w - tw) / 2, 22
    for ox in range(-5, 6, 5):
        for oy in range(-5, 6, 5):
            d.text((x0 + ox, y0 + oy), title, font=font, fill=(20, 24, 80))
    d.text((x0, y0), title, font=font, fill=(255, 238, 150))
    small = ImageFont.truetype(FONT_BOLD, 28)
    cap = "Nothing gets past Teddy!"
    cw = d.textlength(cap, font=small)
    d.text(((w - cw) / 2 + 2, 134), cap, font=small, fill=(20, 24, 80))
    d.text(((w - cw) / 2, 132), cap, font=small, fill=(255, 236, 214))
    arr = np.asarray(img).astype(np.float32)
    fade = np.ones((h, w), np.float32)
    for xx in range(w):
        fade[:, xx] = min(1.0, xx / 110.0, (w - 1 - xx) / 110.0)
    return Image.fromarray((arr * fade[..., None]).astype(np.uint8), "RGB")


CONFIG = """name=Bedtime
## A cosmetic skin: teddy bears hold off the monsters under the bed. Gameplay is untouched.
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
hud.label=5A3A6A
hud.time=C07A00
hud.citizens=2A5ACC
hud.wave=C02850
hud.money=1F8A3A
hud.unit=cookies
hud.name.time=Next in
hud.name.citizens=Dreams
hud.name.wave=Bumps
hud.name.money=Cookies
"""

README = """Bedtime skin for jDefense (SF3500 port)

A child's imagination at lights-out. Four heroic teddy bears (a knight with sword and pot-lid shield, a star-wand
wizard, an archer with a feather cap and a flashlight-wielding captain in a blue cape) keep the monsters away: a fuzzy purple
one-eyed horned monster and a green slime with fangs and eye-stalks, crawling out from under the bed. The road is a
stitched rug runner on a moonlit floorboard floor, the forks are round moon rugs, and the home to protect is a blanket
fort with fairy lights and a night-light. The bears throw foam darts, stars, suction arrows and a beam of torchlight;
the HUD is reworded (Cookies, Dreams, Bumps).
It changes looks and wording only; gameplay is the original jDefense.

Drawn by code (tools/make_bedtime_skin.py), released under the GNU GPL v2 with the game.
Title text uses DejaVu Sans Bold (free licence).
"""


def main(out):
    os.makedirs(out, exist_ok=True)
    save = lambda im, n: im.save(os.path.join(out, n))
    for t in (1, 2, 3, 4):
        save(bt.tower(t, False), "tower%d.png" % t)
        save(bt.tower(t, True), "tower%ds.png" % t)
        save(bt.bullet(t), "bullet%d.png" % t)
    save(bt.enemy(1), "enemy1.png")
    save(bt.enemy(2), "enemy2.png")
    save(sp.cursor(True), "selection.png")
    save(sp.cursor(False), "badselection.png")
    save(bt.pip(True), "green.png")
    save(bt.pip(False), "red.png")
    make_tiles(out)
    save(make_underbed(), "portal.png")
    save(make_fort(), "castle.png")
    save(floor(770, 490, 1), "bigBG.png")
    save(make_bar(), "menuBG.png")
    save(make_plate(), "tMenuBG.png")
    save(make_splash(), "loadScreen.png")
    open(os.path.join(out, "skin.config"), "w").write(CONFIG)
    open(os.path.join(out, "README.txt"), "w").write(README)
    print("wrote", out, len(os.listdir(out)), "files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skins-extra/bedtime")
