"""Sonazzos logo and app icon drafts (2026-12-04): hand-set pixel bitmaps in the five Woodcut inks.

Every bitmap is one cell per character, like the menus' low-res grid (PxSheet, one cell = two play
art px). Letters: . see-through, K black, C cream, R red, G grey-cream, B brown.
"""
import numpy as np

K, C, R, G, B = 0, 1, 2, 3, 4
NONE = 255
PAL = {K: (0x14, 0x10, 0x14), C: (0xEF, 0xE6, 0xD2), R: (0xC8, 0x35, 0x2A),
       G: (0xC9, 0xBB, 0xA0), B: (0x4A, 0x3C, 0x38)}
INK = {".": NONE, "K": K, "C": C, "R": R, "G": G, "B": B}


def grid(text):
    rows = [r for r in text.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    a = np.full((len(rows), w), NONE, dtype=np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            a[y, x] = INK[ch]
    return a


def put(cv, bm, x, y):
    h, w = bm.shape
    sx, sy = max(0, -x), max(0, -y)
    bm = bm[sy:, sx:]
    x, y = x + sx, y + sy
    bm = bm[:cv.shape[0] - y, :cv.shape[1] - x]
    h, w = bm.shape
    sub = cv[y:y + h, x:x + w]
    ok = bm != NONE
    sub[ok] = bm[ok]


def dilate(m, n=1, diag=True):
    out = m.copy()
    for _ in range(n):
        o = out.copy()
        o[1:, :] |= out[:-1, :]
        o[:-1, :] |= out[1:, :]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        if diag:
            o[1:, 1:] |= out[:-1, :-1]
            o[1:, :-1] |= out[:-1, 1:]
            o[:-1, 1:] |= out[1:, :-1]
            o[:-1, :-1] |= out[1:, 1:]
        out = o
    return out


# ------------------------------------------------------------------ the mask, frontal
# The Mamuthone's black wooden visera under the brown headscarf (muncadore), knotted under the chin,
# lit like the title picture: brown planes, black grooves, grey-cream light lines.
MASK_FRONT = grid("""
........KKKKKKKK........
......KKBBBBBBBBKK......
.....KBBBBBBBBBBBBK.....
....KBBBKBBBBBBKBBBK....
...KBBBKKKKKKKKKKBBBK...
...KBBKKKKKKKKKKKKBBK...
..KBBKKGGGGKKGGGGKKBBK..
..KBBKGGKKKGGKKKGGKBBK..
..KBBKKKKKKKGKKKKKKBBK..
..KBBKKKKKKGGKKKKKKBBK..
..KBBKKGGKKGKKKGGKKBBK..
.KBBBKKKKKKGKKKKKKKBBBK.
.KBBBKGKKKKGKKKKKKGKBBK.
.KBBBKKGKKGGKKKKKGKKBBK.
.KBBBKKKKGKKGKKKKKKKBBK.
.KBBBKKKKGGGGKKKKKKKBBK.
.KBBBBKKKKKKKKKKKKKBBBK.
..KBBBKKKGGGGGGKKKKBBK..
..KBBBKKGKKKKKKGKKKBBK..
...KBBBKKGGGGGGKKKBBK...
...KBBBBKKKKKKKKKBBBK...
....KBBBBKKGGKKKBBBK....
.....KBBBBBKKKKBBBBK....
......KKBBBBBBBBBKK.....
""")

# A sonazzo: the big cowbell, squarish mouth wider than its shoulders, a leather loop, a red clapper.
BELL = grid("""
.........KKKKKK.........
........KBBBBBBK........
........KBKKKKBK........
.......KKKKKKKKKK.......
.......KCCCCCCCCK.......
......KCGCCCCCCCCK......
......KCGCCCCCCCCK......
......KCGCCCCCCCCK......
......KCGCCCCCCCCK......
.....KCGCCCCCCCCCCK.....
.....KCGCCCCCCCCCCK.....
.....KCGCCCCCCCCCCK.....
.....KCGCCCCCCCCCCK.....
....KCGCCCCCCCCCCCCK....
....KCGCCCCCCCCCCCCK....
....KCGCCCCCCCCCCCCK....
...KCCGCCCCCCCCCCCCCK...
...KGGGGGGGGGGGGGGGGK...
...KKKKKKKKKKKKKKKKKK...
....KKKKKKKRRKKKKKKK....
.....KKKKKKRRKKKKKK.....
..........KRRK..........
...........KK...........
........................
""")

# ------------------------------------------------------------------ the word, 7x10 cells, 2-cell strokes
GLYPHS = {
    "S": [".######", "#######", "##.....", "##.....", "######.", ".######", ".....##", ".....##", "#######", "######."],
    "O": [".#####.", "#######", "##...##", "##...##", "##...##", "##...##", "##...##", "##...##", "#######", ".#####."],
    "N": ["##...##", "###..##", "####.##", "#######", "##.####", "##..###", "##...##", "##...##", "##...##", "##...##"],
    "A": ["..###..", ".#####.", "###.###", "##...##", "##...##", "#######", "#######", "##...##", "##...##", "##...##"],
    "Z": ["#######", "#######", "....###", "...###.", "..###..", ".###...", "###....", "##.....", "#######", "#######"],
    # the A as a sonazzo standing two cells taller: a loop, shoulders, a lit side (g), the mouth's rim
    # for the crossbar, and the red clapper between the legs
    "a": ["..###..", "..#k#..", ".#####.", ".#g###.", ".#g###.", ".#g###.", "##g####", "##g####",
          "##g####", "##g####", "#######", "ggggggg", "kk###kk", "..###.."],
    # round 3: the bell A nine cells wide, so the word fills the screen's width
    "b": ["...###...", "...#k#...", "..#####..", ".##g####.", ".##g####.", ".##g####.", ".##g####.",
          "##g######", "##g######", "##g######", "#########", "ggggggggg", "kkk###kkk", "...###..."],
    # round 1's bell A (a bell with legs), kept for the record
    "a1": ["..###..", ".#kkk#.", ".#####.", ".#g###.", ".#g###.", "##g####", "##g####", "ggggggg",
           "##kkk##", "##krk##", "##.r.##", "##...##"],
}
GW, GH = 7, 10
