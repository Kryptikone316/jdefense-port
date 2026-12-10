#!/usr/bin/env python3
"""Builds the larger jDefense maps from routes instead of hand-typed grids.

A route is a list of waypoints (x, y) or (x, y, tag); consecutive points must share a row or
column. Tags: 'S' portal, 'E' castle, 'Y' fork/merge tile. Untagged interior points are corners
(the right one of J L 7 r is chosen from the direction in and out). Straight pieces fill the gaps;
where a route crosses a perpendicular straight, the tile becomes a '#' crossing.

    python3 tools/make_maps.py maps-extra      then check:  tests/mapcheck
"""
import os
import sys


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.t = [["~"] * w for _ in range(h)]

    def put(self, x, y, ch):
        old = self.t[y][x]
        if old == "~" or old == ch:
            if old == ch and ch in "=|":
                raise ValueError("routes overlap on a straight at %d,%d" % (x, y))
            self.t[y][x] = ch
        elif {old, ch} == {"=", "|"}:
            self.t[y][x] = "#"
        elif old in "Y#" and ch in "=|":
            pass
        elif ch == "Y" and old in "=|#":
            self.t[y][x] = "Y"
        else:
            raise ValueError("clash %r vs %r at %d,%d" % (old, ch, x, y))

    def route(self, pts):
        pts = [(p[0], p[1], p[2] if len(p) > 2 else None) for p in pts]
        for i in range(len(pts) - 1):
            (x0, y0, _), (x1, y1, _) = pts[i], pts[i + 1]
            assert x0 == x1 or y0 == y1, "diagonal %r %r" % (pts[i], pts[i + 1])
            dx = (x1 > x0) - (x1 < x0)
            dy = (y1 > y0) - (y1 < y0)
            x, y = x0 + dx, y0 + dy
            while (x, y) != (x1, y1):
                self.put(x, y, "=" if dy == 0 else "|")
                x, y = x + dx, y + dy
        for i, (x, y, tag) in enumerate(pts):
            if tag:
                self.put(x, y, tag)
            else:
                assert 0 < i < len(pts) - 1, "route ends need a tag: %r" % ((x, y),)
                px, py, _ = pts[i - 1]
                nx, ny, _ = pts[i + 1]
                sides = set()
                sides.add("W" if px < x else "E" if px > x else "N" if py < y else "S")   # where it came from
                sides.add("W" if nx < x else "E" if nx > x else "N" if ny < y else "S")   # where it goes
                self.put(x, y, {frozenset("NW"): "J", frozenset("NE"): "L", frozenset("WS"): "7", frozenset("ES"): "r"}[frozenset(sides)])

    def text(self):
        return "%d\n%d\n%s\n" % (self.w, self.h, "\n".join(" ".join(r) for r in self.t))


def serpentine():
    g = Grid(18, 10)
    g.route([(0, 2, "S"), (16, 2), (16, 5), (1, 5), (1, 8), (17, 8, "E")])
    return g


def crossroads():
    g = Grid(20, 12)
    g.route([(0, 2, "S"), (9, 2), (9, 9), (19, 9, "E")])
    g.route([(0, 5, "S"), (14, 5, "Y"), (19, 5, "E")])          # crosses the first route at (9,5)
    g.route([(14, 5, "Y"), (14, 2, "E")])                       # fork to a nearer castle
    return g


def fork_lake():
    g = Grid(22, 13)
    g.route([(0, 6, "S"), (6, 6, "Y")])
    g.route([(6, 6, "Y"), (6, 2), (16, 2), (16, 6, "Y")])
    g.route([(6, 6, "Y"), (6, 10), (16, 10), (16, 6, "Y")])
    g.route([(16, 6, "Y"), (21, 6, "E")])
    return g


def labyrinth():
    g = Grid(30, 22)
    g.route([(0, 2, "S"), (6, 2, "Y")])
    g.route([(6, 2, "Y"), (6, 19), (20, 19, "Y")])                                          # branch A: down, then east
    g.route([(6, 2, "Y"), (12, 2), (12, 8), (2, 8), (2, 14), (14, 14), (14, 17), (20, 17), (20, 19, "Y")])   # branch B weaves across A twice
    g.route([(20, 19, "Y"), (23, 19, "Y"), (25, 19, "Y"), (28, 19, "E")])                   # merge, merge, then a fork
    g.route([(25, 19, "Y"), (25, 15, "E")])
    g.route([(29, 11, "S"), (9, 11), (9, 21), (23, 21), (23, 19, "Y")])                     # second portal crosses A and B, merges at the exit
    return g


def grand_central():
    g = Grid(34, 25)
    g.route([(0, 3, "S"), (12, 3), (12, 20), (17, 20, "Y")])                  # north-west: down the long x=12 road
    g.route([(0, 17, "S"), (4, 17), (4, 8), (17, 8, "Y")])                    # south-west: up, then east along y=8
    g.route([(33, 3, "S"), (25, 3), (25, 8), (17, 8, "Y")])                   # north-east: merges with it at the top hub
    g.route([(17, 8, "Y"), (17, 20, "Y")])                                    # spine between the hubs
    g.route([(0, 12, "S"), (29, 12), (29, 20), (17, 20, "Y")])                # west-middle: crosses everything on y=12
    g.route([(17, 20, "Y"), (17, 22), (20, 22, "Y")])                         # out of the bottom hub (3-way merge)
    g.route([(20, 22, "Y"), (24, 22, "E")])
    g.route([(20, 22, "Y"), (20, 23), (27, 23, "E")])
    return g


def sprint():
    g = Grid(12, 8)
    g.route([(0, 1, "S"), (10, 1), (10, 4), (3, 4), (3, 6), (7, 6, "E")])
    return g


def gauntlet():
    g = Grid(15, 9)
    g.route([(0, 4, "S"), (5, 4, "Y")])
    g.route([(0, 1, "S"), (5, 1), (5, 4, "Y")])
    g.route([(0, 7, "S"), (5, 7), (5, 4, "Y")])
    g.route([(5, 4, "Y"), (13, 4, "E")])
    return g


def ribbit():
    """A frog sitting front-on, drawn by the road itself: eye bumps, wide head, body, splayed feet.
    Enemies enter at the inner end of the left foot, run the whole outline and leave at the right foot."""
    g = Grid(21, 16)
    g.route([(5, 14, "S"), (0, 14), (0, 12), (3, 12), (3, 6), (2, 6), (2, 3), (3, 3),     # left foot, flank, shoulder, head
             (3, 1), (6, 1), (6, 3), (14, 3),                                                # left eye, brow
             (14, 1), (17, 1), (17, 3), (18, 3), (18, 6), (17, 6), (17, 12), (20, 12),       # right eye, head, flank, hip
             (20, 14), (15, 14, "E")])                                                       # right foot
    return g


# category folders (the leading digit orders them in the menu and is not shown)
MAPS = (
    ("2-Small and Fast", "Sprint", sprint),
    ("2-Small and Fast", "Gauntlet", gauntlet),
    ("3-Mid-size", "Serpentine", serpentine),
    ("3-Mid-size", "Crossroads", crossroads),
    ("3-Mid-size", "ForkLake", fork_lake),
    ("4-Grand", "Labyrinth", labyrinth),
    ("4-Grand", "GrandCentral", grand_central),
    ("5-Novelty", "Ribbit", ribbit),
)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "maps-extra"
    for cat, name, fn in MAPS:
        os.makedirs(os.path.join(out, cat), exist_ok=True)
        open(os.path.join(out, cat, name + ".map"), "w").write(fn().text())
        print("wrote", cat + "/" + name)
