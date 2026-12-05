"""Round 3 icon tries (Daniele, 2026-12-05: "the icon is horrible, retry several times"): built from
the main menu's Mamuthone at the menus' cell resolution, then each try reviewed at phone sizes.

usage: python3 icon_tries.py OUTDIR [try ...]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "menu_alt"))
import drafts as D  # noqa: E402
from motifs import K, C, R, G, B  # noqa: E402


def menu_cells():
    """The title picture (no logo, no sheet) at one ink per menu cell: 87 x 68."""
    import render_c as rc
    rc.draw_logo_lo = lambda hv: None
    cv = rc.render(0.3)[:rc.SHEET_Y]
    return cv[::2, ::2].copy()


def components(mask):
    """4-connected labels of a boolean mask."""
    lab = np.zeros(mask.shape, int)
    n = 0
    h, w = mask.shape
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                st = [(y, x)]
                lab[y, x] = n
                while st:
                    a, b = st.pop()
                    for (p, q) in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= p < h and 0 <= q < w and mask[p, q] and not lab[p, q]:
                            lab[p, q] = n
                            st.append((p, q))
    return lab, n


def despeckle(a, ink, under, max_size=3):
    lab, n = components(a == ink)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() <= max_size:
            a[m] = under
    return a


def review_sheet(a, name, outdir, ref=None):
    """One picture for the reviewer: the master big, then iPhone and Android at real sizes."""
    n = a.shape[0]
    s = 1024 // n
    big = D.to_img(a, s)
    big.save(os.path.join(outdir, f"{name}_1024.png"))
    W, H = 1500, 760
    sh = Image.new("RGB", (W, H), (0x2b, 0x3a, 0x55))
    d = ImageDraw.Draw(sh)
    sh.paste(big.resize((512, 512), Image.NEAREST), (20, 40))
    d.text((20, 12), f"{name}: master (1024, shown at 512)", fill=(255, 255, 255))
    x, y = 560, 40
    for sz in (180, 120, 87, 60, 40):
        im = big.resize((sz, sz), Image.LANCZOS)
        sh.paste(im, (x, y), D.squircle_mask(sz))
        d.text((x, y + sz + 4), f"iPhone {sz}px", fill=(255, 255, 255))
        x += sz + 24
    fg, bgl = D.android_layers(a, True, a[0, 0]) if n == 32 else android64(a)
    ap = D.android_preview(fg, bgl, "circle")
    sh.paste(ap, (560, 320), ap)
    d.text((560, 505), "Android round (safe zone)", fill=(255, 255, 255))
    small = ap.resize((72, 72), Image.LANCZOS)
    sh.paste(small, (780, 320), small)
    if ref is not None:
        r = D.to_img(ref, 4)
        sh.paste(r, (W - r.width - 20, 40))
        d.text((W - r.width - 20, 12), "main menu picture (reference)", fill=(255, 255, 255))
    sh.save(os.path.join(outdir, f"{name}_review.png"))


def android64(a):
    """64-cell icons on Android's 432 px layers: 6 px a cell (384 px), the ground's ink round it."""
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    big = D.to_img(a, 6).convert("RGBA")
    fg.paste(big, (24, 24))
    bgl = Image.new("RGB", (432, 432), D.M.PAL[int(a[0, 0])])
    return fg, bgl


# ------------------------------------------------------------------ tries
def t1():
    """The menu picture cropped round the head, background specks cleared."""
    c = menu_cells()
    a = c[4:68, 4:68].copy()
    return despeckle(a, B, K, 3)


def flood(a, seeds, ink):
    """Cells of `ink` reachable from the seeds (4-connected)."""
    h, w = a.shape
    seen = np.zeros(a.shape, bool)
    st = [p for p in seeds if a[p] == ink]
    for p in st:
        seen[p] = True
    while st:
        y, x = st.pop()
        for (p, q) in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= p < h and 0 <= q < w and not seen[p, q] and a[p, q] == ink:
                seen[p, q] = True
                st.append((p, q))
    return seen


def sky(a):
    """The black sky round the head (reached from the top edge and the right edge's upper half), with
    the embers in it. Filled on the picture with its embers still in, which keeps the fill out of the
    eye socket (it touches the sky only where embers sit)."""
    a0 = t1()
    m = sky_raw(a0)
    for ink in (R, C, G):
        lab, n = components(a0 == ink)
        for i in range(1, n + 1):
            e = lab == i
            if e.sum() <= 4 and (m[D.dilate(e, 1) & ~e]).mean() > 0.7:
                m |= e
    return m


def sky_raw(a):
    w = a.shape[1]
    seeds = [(0, x) for x in range(w)] + [(y, w - 1) for y in range(a.shape[0] // 2)]
    return flood(a, seeds, K)


def no_embers(a):
    """Lone red and cream specks in the sky (embers) go black first, so the sky fills cleanly."""
    for ink in (R, C, G):
        lab, n = components(a == ink)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() <= 4:
                ring = D.dilate(m, 1) & ~m
                if (a[ring] == K).mean() > 0.7:
                    a[m] = K
    return a


def t2():
    """t1 on a red fire-glow ground: the sky turns red, the head keeps a black edge."""
    a = no_embers(t1())
    m = sky(a)
    edge = D.dilate(~m, 1) & m
    a[m] = R
    a[edge] = K
    return a


def t3():
    """t1 printed on cream paper: the sky turns cream, the head keeps a black edge."""
    a = no_embers(t1())
    m = sky(a)
    edge = D.dilate(~m, 1) & m
    a[m] = C
    a[edge] = K
    return a


def t4():
    """t1 with the scarf darkened (black with brown folds) so the brown mask stands out from it."""
    a = no_embers(t1())
    m = sky(a)
    # the scarf: brown cells left of the mask's edge groove, found per row as the brown run before the
    # first long black run that starts the face plane
    hood = np.zeros(a.shape, bool)
    for y in range(a.shape[0]):
        row = a[y]
        xs = np.where(row == B)[0]
        if len(xs) == 0:
            continue
        x = xs[0]
        while x < a.shape[1] and row[x] != K:
            hood[y, x] = row[x] == B
            x += 1
    folds = hood & ((np.arange(a.shape[1])[None, :] + np.arange(a.shape[0])[:, None] // 3) % 4 == 0)
    a[hood] = K
    a[folds] = B
    return a


TRIES = {"t1": t1, "t2": t2, "t3": t3, "t4": t4}




# ------------------------------------------------------------------ round 3b: reviewer's fixes
def tongue(a, fx, by, h, w, lean, ink, x0=0):
    import math
    n_h, n_w = a.shape
    for y in range(by - h, by + 1):
        t = (by - y) / h
        cx = fx + lean * math.sin(t * math.pi * 0.9) * t - x0
        half = w * math.sin(min(1.0, (1 - t) * 1.6) * math.pi / 2) * (1 - t) ** 0.35
        if half < 0.5 or not 0 <= y < n_h:
            continue
        a[y, max(0, round(cx - half)):min(n_w, round(cx + half) + 1)] = ink


def t5(x0=14, rim=True):
    """Reviewer round 1 fixes on the menu cells: tighter crop (scarf 6 cells), a solid eye almond under
    a 2-cell brow, a continuous 2-cell lit edge with the red rim outside, a 3-cell mouth slot with a lit
    lower lip, two big flames instead of embers and dither, a clean bottom."""
    c = menu_cells()
    wide = np.full((87, 68 + 20), K, np.uint8)
    wide[:, :68] = c
    a = wide[0:64, :].copy()
    head = ~sky_full(a)
    # clear everything outside the head: embers, dotted dither, the old flames, the fleece
    a[~head] = K
    a[56:, :] = np.where(a[56:, :] == C, K, a[56:, :])
    # --- the brow: a 2-cell ridge, cream on top, grey under
    a[17, 22:35] = C
    a[18, 21:35] = G
    a[19, 21:37] = K
    # --- the eye: one solid black almond
    for y, (l, r) in {19: (22, 36), 20: (21, 37), 21: (21, 37), 22: (22, 37), 23: (24, 36), 24: (27, 35), 25: (29, 34)}.items():
        a[y, l:r + 1] = K
    # --- the lit edge: grey + cream down the face's right side, red outside
    if rim:
        edges = {}
        for y in range(4, 57):
            xs = np.where(np.isin(c[y, 30:52], (B, G, C)))[0]
            if len(xs):
                edges[y] = 30 + xs[-1]
        ys = sorted(edges)
        sm = {y: int(np.median([edges[q] for q in ys if abs(q - y) <= 2])) for y in ys}
        for y in ys:
            e = sm[y]
            a[y, e + 1:] = K
            a[y, e - 2:e + 1] = np.where(a[y, e - 2:e + 1] == K, B, a[y, e - 2:e + 1])
            if y >= 8:
                a[y, e - 1] = G
                a[y, e] = C
            a[y, e + 1:e + 3] = R
    # --- the mouth: a 3-cell black slot, a lit lower lip under it
    a[43:46, 30:47] = K
    a[46, 32:46] = G
    a[47, 31:46] = B
    # --- the red forehead mark, 2x2
    a[10:12, 42:44] = R
    # --- two big flames with cream hearts, right of the head
    tongue(a, 61, 63, 36, 6, -3, R)
    tongue(a, 72, 63, 26, 5, 2, R)
    tongue(a, 61, 63, 20, 3, -1.5, C)
    tongue(a, 72, 63, 13, 2.5, 1, C)
    a[head] = np.where(a[head] == K, K, a[head])
    out = a[:, x0:x0 + 64]
    return out


def sky_full(a):
    """Everything outside the head: flood the black sky from the top and the right, through embers,
    dither dots and flames (all inks but brown and grey-cream count as sky beyond the red rim)."""
    h, w = a.shape
    open_ = np.zeros(a.shape, bool)
    for y in range(h):
        # the head ends at the red rim: everything right of the last rim cell in the head's band
        rr = np.where(a[y, 30:56] == R)[0]
        lim = 30 + rr[-1] + 1 if len(rr) else 30
        open_[y, lim:] = True
    s = flood(np.where(open_, 9, a), [(0, x) for x in range(w)], K) | open_
    return s




def t6():
    """t5 without the redrawn lit edge (the menu's own profile kept)."""
    return t5(rim=False)


def t7():
    """t5 halved to 32 cells (ink by weighted majority, light lines win), for big pixels at small sizes."""
    a = t5()
    blk = a.reshape(32, 2, 32, 2).transpose(0, 2, 1, 3).reshape(32, 32, 4)
    wgt = [1.0, 2.6, 2.2, 2.4, 1.1]
    cnt = np.stack([(blk == i).sum(-1) * wgt[i] for i in range(5)], -1)
    return cnt.argmax(-1).astype(np.uint8)




# ------------------------------------------------------------------ round 3c: designed shapes
def poly_fill(a, pts, ink):
    im = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    a[np.array(im) > 0] = ink


def line(a, pts, ink, width=1):
    im = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(im).line(pts, fill=1, width=width)
    a[np.array(im) > 0] = ink


PROFILE8 = [(40, 5), (43, 10), (45, 16), (44, 19), (41, 21), (41, 24), (44, 28), (47, 32), (48, 35),
            (45, 37), (42, 38), (43, 41), (41, 43), (42, 46), (41, 50), (39, 54), (35, 58), (31, 62), (30, 64)]


def t8(fire=True):
    """Designed from the menu's Mamuthone rather than cut from it: the same three-quarter head facing
    the fire, built from a few big shapes so it holds at 60 px: scarf, mask, lit profile (brow, nose,
    lips, chin), one black eye almond, one mouth slot, two flames."""
    a = np.full((64, 64), K, np.uint8)
    if fire:
        tongue(a, 52, 63, 40, 6, -2.5, R)
        tongue(a, 61, 63, 28, 5, 2, R)
        tongue(a, 52, 63, 22, 3, -1.2, C)
        tongue(a, 61, 63, 14, 2.5, 1, C)
    # the scarf: a hood round the mask, down past the bottom edge
    hood = [(0, 64), (1, 40), (4, 24), (10, 11), (18, 4), (28, 0), (38, 1), (40, 5)] + PROFILE8[:1] + \
        [(36, 8), (24, 12), (18, 20), (15, 34), (17, 48), (22, 58), (26, 64)]
    poly_fill(a, hood, B)
    # the mask: from the scarf's front edge to the profile
    mask = [(24, 12), (36, 8)] + PROFILE8 + [(24, 64), (19, 54), (17, 42), (18, 26)]
    poly_fill(a, mask, B)
    line(a, [(36, 8), (24, 12), (19, 20), (17, 32), (17, 44), (20, 54), (25, 63)], K)   # scarf/mask groove
    line(a, [(8, 20), (5, 36), (5, 56)], K)                                              # one scarf fold
    # the lit edge: grey-cream then cream inside the profile, red outside
    for dx, ink in ((-2, G), (-1, C)):
        line(a, [(x + dx, y) for (x, y) in PROFILE8[:-4]], ink)
    line(a, [(x + 1, y) for (x, y) in PROFILE8[:-3]], R)
    line(a, [(x + 2, y) for (x, y) in PROFILE8[:-3]], R)
    line(a, [(20, 3), (28, 0), (38, 1), (41, 4)], R)                                     # rim over the hood
    # brow ridge: cream on top, grey under, running into the lit edge
    line(a, [(20, 16), (30, 14), (42, 16)], C)
    line(a, [(20, 17), (30, 15), (42, 17)], G)
    # the eye: one black almond under the brow
    poly_fill(a, [(21, 19), (28, 18), (37, 19), (39, 21), (35, 24), (27, 25), (22, 23)], K)
    line(a, [(26, 26), (34, 25)], G)                                                     # lit lower lid
    # the nose: a lit ridge down to the tip, a black nostril under it
    line(a, [(39, 23), (43, 30), (45, 34)], G)
    poly_fill(a, [(38, 36), (44, 36), (42, 38), (38, 38)], K)
    # mouth: one black slot, a lit lower lip
    poly_fill(a, [(24, 41), (41, 41), (40, 44), (25, 44)], K)
    line(a, [(26, 46), (39, 46)], G)
    line(a, [(37, 46), (40, 46)], C)
    # chin: a shadow under it
    line(a, [(26, 53), (37, 53)], K)
    # the red forehead mark
    a[9:11, 32:34] = R
    return a




PROFILE9 = [(42, 6), (46, 10), (49, 15), (48, 18), (44, 20), (43, 23), (46, 26), (50, 30), (53, 35),
            (52, 37), (49, 38), (45, 39), (46, 41), (43, 43), (45, 45), (44, 50), (40, 55), (34, 60), (30, 64)]
SEAM9 = [(42, 6), (32, 6), (25, 10), (21, 20), (19, 32), (19, 44), (22, 54), (27, 64)]


def t9(mark=False, tuft=True):
    """Reviewer round 3: black wooden mask on a brown scarf with a grey-cream seam; a grim profile
    (brow overhang, deep socket notch, big hooked nose, heavy chin) lit cream and red from behind;
    a brow ridge, one eye hole with a brown rim, a cheekbone and nose-bridge light; a short downturned
    mouth; the fire big and behind the head; the hood filling the top left; a sheepskin tuft."""
    a = np.full((64, 64), K, np.uint8)
    # fire behind the head
    tongue(a, 57, 63, 58, 7, -3, R)
    tongue(a, 63, 63, 46, 5, 2, R)
    tongue(a, 50, 63, 26, 5, 1.5, R)
    tongue(a, 57, 63, 34, 3.5, -1.5, C)
    tongue(a, 63, 63, 22, 2.5, 1, C)
    # the scarf fills the top left, down to the bottom
    poly_fill(a, [(0, 0), (40, 0), (44, 3)] + SEAM9 + [(0, 64)], B)
    line(a, [(40, 0), (44, 3), (45, 6)], R, 2)                     # glow on the hood's edge
    line(a, [(12, 6), (6, 22), (4, 40), (5, 60)], K)                # scarf folds
    line(a, [(20, 3), (14, 14), (12, 30), (12, 50)], K)
    # the mask: black wood
    poly_fill(a, SEAM9 + PROFILE9[::-1], K)
    poly_fill(a, PROFILE9 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10), (32, 6)], K)
    line(a, SEAM9, G)                                               # the seam where scarf meets mask
    # rim light: cream inside the profile, red outside
    line(a, [(x - 1, y) for (x, y) in PROFILE9[:-3]], C)
    line(a, [(x + 1, y) for (x, y) in PROFILE9[:-2]], R)
    # brow ridge: thick on the right, tapering left
    poly_fill(a, [(30, 15), (40, 14), (47, 14), (47, 17), (40, 17), (31, 16)], G)
    # eye: an almond hole with a brown rim, under the brow
    poly_fill(a, [(35, 19), (39, 18), (43, 19), (42, 22), (38, 23), (35, 21)], B)
    poly_fill(a, [(36, 20), (39, 19), (42, 20), (41, 21), (38, 22), (36, 21)], K)
    # nose bridge light and cheekbone plane
    line(a, [(45, 22), (48, 27), (51, 33)], G)
    poly_fill(a, [(37, 28), (43, 27), (45, 30), (40, 32), (37, 31)], G)
    # nostril shadow is the black wood; a short grim mouth with a lit lower lip
    line(a, [(33, 43), (35, 41), (44, 41)], B)
    line(a, [(36, 44), (44, 44)], G)
    if mark:
        a[11:13, 36:38] = R
    if tuft:   # sheepskin at the bottom left
        for (cx, cy, r) in [(4, 60, 4), (11, 62, 3.5), (2, 54, 3)]:
            yy, xx = np.mgrid[0:64, 0:64]
            m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
            a[m] = C
            a[m & ((xx - cx) + (yy - cy) > r * 0.4)] = G
        line(a, [(0, 50), (7, 56), (15, 58), (17, 64)], K)
    return a




PROFILE10 = [(42, 5), (47, 10), (50, 15), (49, 18), (45, 20), (44, 23), (48, 27), (53, 32), (56, 37),
             (54, 39), (50, 39), (46, 40), (47, 42), (44, 44), (46, 46), (45, 51), (41, 56), (35, 61), (32, 64)]


def t10(seam=True, glint=False):
    """t9 with clean edges: the rim light and the seam come from the mask's own edge cells instead of
    drawn lines; a bigger hooked nose; a bigger eye with an ember glint; a thicker mouth."""
    a = np.full((64, 64), K, np.uint8)
    tongue(a, 58, 63, 58, 7, -3, R)
    tongue(a, 64, 63, 44, 5, 2, R)
    tongue(a, 51, 63, 22, 5, 1.5, R)
    tongue(a, 58, 63, 34, 3.5, -1.5, C)
    tongue(a, 64, 63, 22, 2.5, 1, C)
    poly_fill(a, [(0, 0), (40, 0), (44, 3)] + SEAM9 + [(0, 64)], B)
    line(a, [(12, 6), (6, 22), (4, 40), (5, 60)], K)
    line(a, [(20, 3), (14, 14), (12, 30), (12, 50)], K)
    mk = np.zeros((64, 64), np.uint8)
    poly_fill(mk, SEAM9[::-1] + [(32, 6)] + PROFILE10 + [(27, 64)], 1)
    poly_fill(mk, [(32, 6), (42, 5)] + PROFILE10 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    m = mk.astype(bool)
    # hood top edge glow: hood cells next to the sky on the right
    hood = a == B
    a[m] = K
    right_out = np.zeros_like(m)
    right_out[:, 1:] = m[:, :-1] & ~m[:, 1:]
    right_in = np.zeros_like(m)
    right_in[:, :-1] = m[:, :-1] & ~m[:, 1:]
    top_in = np.zeros_like(m)
    top_in[1:] = m[1:] & ~m[:-1]
    right_out2 = np.zeros_like(m)
    right_out2[:, 1:] = right_out[:, :-1]
    xs = np.arange(64)[None, :]
    rim_zone = xs >= 36
    a[(right_out | right_out2) & rim_zone & ~hood] = R
    a[(right_in | (top_in & (xs >= 42))) & rim_zone] = C
    if seam:
        left_in = np.zeros_like(m)
        left_in[:, 1:] = m[:, 1:] & ~m[:, :-1]
        a[left_in & (xs < 36)] = G
        a[top_in & (xs < 42)] = G
    # hood edge glow
    hood_r = np.zeros_like(hood)
    hood_r[:, :-1] = hood[:, :-1] & ~hood[:, 1:] & ~m[:, 1:]
    a[hood_r & (np.arange(64)[:, None] < 8) & (xs >= 36)] = R
    # brow ridge, eye, nose bridge, cheekbone, mouth
    poly_fill(a, [(29, 15), (40, 13), (49, 14), (48, 17), (40, 17), (30, 17)], G)
    a[13:15, 46:49] = np.where(a[13:15, 46:49] == G, C, a[13:15, 46:49])
    poly_fill(a, [(33, 19), (38, 18), (44, 19), (43, 23), (38, 24), (34, 22)], B)
    poly_fill(a, [(35, 20), (38, 19), (42, 20), (41, 22), (38, 23), (35, 21)], K)
    if glint:
        a[21, 39] = R
    line(a, [(46, 22), (50, 28), (54, 34)], G)
    poly_fill(a, [(36, 28), (43, 27), (46, 30), (41, 33), (36, 31)], G)
    poly_fill(a, [(32, 44), (34, 41), (46, 41), (46, 43), (35, 43)], B)
    line(a, [(36, 46), (45, 46)], G)
    for (cx, cy, r) in [(4, 60, 4), (11, 62, 3.5), (2, 54, 3)]:
        yy, xx = np.mgrid[0:64, 0:64]
        t = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        a[t] = C
        a[t & ((xx - cx) + (yy - cy) > r * 0.4)] = G
    line(a, [(0, 50), (7, 56), (15, 58), (17, 64)], K)
    return a




PROFILE11 = [(42, 4), (48, 9), (52, 14), (52, 17), (47, 19), (46, 22), (50, 25), (55, 28), (58, 31),
             (58, 34), (55, 37), (52, 37), (47, 38), (47, 40), (50, 41), (50, 44), (47, 45), (49, 47),
             (51, 49), (51, 54), (46, 58), (36, 61), (32, 64)]


def t11():
    """Reviewer round 4: a carved profile (brow out, socket notch, hooked nose, lips, forward chin), one
    heavy brow angled to the nose, one almond eye with a grey glint, a nose-bridge line and cheek arc,
    a short grim slit, a brown far-side plane for the three-quarter turn, the fire rising behind the
    head with its cream heart behind the nose, two sheepskin clumps."""
    a = np.full((64, 64), K, np.uint8)
    tongue(a, 59, 63, 62, 8, -2, R)
    tongue(a, 66, 63, 50, 6, 2, R)
    tongue(a, 53, 63, 26, 5, 1.5, R)
    tongue(a, 60, 63, 46, 4, -1.5, C)
    tongue(a, 66, 63, 30, 2.5, 1, C)
    poly_fill(a, [(0, 0), (40, 0), (44, 3)] + SEAM9 + [(0, 64)], B)
    line(a, [(12, 6), (6, 22), (4, 40), (5, 50)], K)
    line(a, [(20, 3), (14, 14), (12, 30), (12, 48)], K)
    mk = np.zeros((64, 64), np.uint8)
    poly_fill(mk, [(32, 6), (42, 4)] + PROFILE11 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    m = mk.astype(bool)
    hood = a == B
    a[m] = K
    xs = np.arange(64)[None, :]
    ys = np.arange(64)[:, None]
    r_out = np.zeros_like(m)
    r_out[:, 1:] = m[:, :-1] & ~m[:, 1:]
    r_out2 = np.zeros_like(m)
    r_out2[:, 1:] = r_out[:, :-1]
    r_in = np.zeros_like(m)
    r_in[:, :-1] = m[:, :-1] & ~m[:, 1:]
    t_in = np.zeros_like(m)
    t_in[1:] = m[1:] & ~m[:-1]
    b_in = np.zeros_like(m)
    b_in[:-1] = m[:-1] & ~m[1:]
    zone = xs >= 40
    a[(r_out | r_out2) & zone & ~hood] = K          # a black keyline against the fire first
    a[r_out2 & zone & ~hood] = R
    a[(r_in | (t_in & (xs >= 44)) | (b_in & (xs >= 44))) & zone] = C
    l_in = np.zeros_like(m)
    l_in[:, 1:] = m[:, 1:] & ~m[:, :-1]
    a[l_in & (xs < 36)] = G
    a[t_in & (xs < 44)] = G
    hood_r = np.zeros_like(hood)
    hood_r[:, :-1] = hood[:, :-1] & ~hood[:, 1:] & ~m[:, 1:]
    a[hood_r & (ys < 8) & (xs >= 36)] = R
    # far-side plane: brown, inside the seam
    far = m & (xs >= 21) & (xs <= 27) & (ys >= 12) & (ys <= 54)
    l2 = np.zeros_like(m)
    l2[:, 2:] = l_in[:, :-2]
    a[far & ~l_in] = B
    # heavy brow, angled down to the nose
    poly_fill(a, [(28, 15), (36, 14), (42, 13), (51, 14), (51, 17), (44, 18), (36, 17), (28, 17)], G)
    poly_fill(a, [(42, 13), (51, 14), (51, 15), (42, 14)], C)
    # the eye
    poly_fill(a, [(37, 20), (41, 19), (46, 20), (45, 23), (41, 24), (38, 22)], B)
    poly_fill(a, [(39, 21), (41, 20), (44, 21), (43, 22), (41, 23), (39, 22)], K)
    a[21, 44] = G
    # nose bridge, cheek arc
    line(a, [(46, 21), (50, 26), (54, 31)], G)
    line(a, [(29, 32), (33, 31), (38, 32)], G)
    # mouth
    line(a, [(39, 41), (48, 41)], B)
    poly_fill(a, [(38, 42), (48, 42), (48, 43), (38, 43)], K)
    a[43, 37] = K
    line(a, [(37, 50), (46, 50)], G)
    # sheepskin: two clumps
    yy, xx = np.mgrid[0:64, 0:64]
    for (cx, cy, r) in [(3, 59, 4.5), (11, 61, 4)]:
        t = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        a[t] = C
        a[t & ((xx - cx) + (yy - cy) > r * 0.5)] = G
    return a




def t12():
    """Reviewer round 5, and the menu's own tones: a brown mask (black only as shadow) inside a black
    hood with brown folds, so the face is the lightest big shape; a brow wedge; a nose plane with a
    lit bridge; an eye with a lit lower lid; a lit cheek; a black slit mouth; the fire's cream heart
    behind the nose; sheepskin round the bottom."""
    a = np.full((64, 64), K, np.uint8)
    tongue(a, 59, 63, 62, 8, -2, R)
    tongue(a, 66, 63, 50, 6, 2, R)
    tongue(a, 52, 63, 30, 5, 1.5, R)
    tongue(a, 50, 8, 8, 2, 1, R)
    tongue(a, 60, 43, 24, 3, -1, C)
    yy, xx = np.mgrid[0:64, 0:64]
    xs, ys = xx[:1, :], yy[:, :1]
    hood = np.zeros((64, 64), np.uint8)
    poly_fill(hood, [(0, 2), (12, 0), (40, 0), (44, 3)] + SEAM9 + [(0, 64)], 1)
    hood = hood.astype(bool)
    a[hood] = K
    # hood edge: a brown outline against the sky, red where the fire lights it
    edge = D.dilate(~hood, 1) & hood
    a[edge] = B
    for pts in ([(12, 6), (6, 22), (4, 40), (5, 50)], [(20, 3), (14, 14), (12, 30), (12, 48)],
                [(28, 2), (20, 12), (17, 26)]):
        line(a, pts, B)
    mk = np.zeros((64, 64), np.uint8)
    poly_fill(mk, [(32, 6), (42, 4)] + PROFILE11 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    m = mk.astype(bool)
    a[m] = B
    r_out = np.zeros_like(m)
    r_out[:, 1:] = m[:, :-1] & ~m[:, 1:]
    r_out2 = np.zeros_like(m)
    r_out2[:, 1:] = r_out[:, :-1]
    r_in = np.zeros_like(m)
    r_in[:, :-1] = m[:, :-1] & ~m[:, 1:]
    t_in = np.zeros_like(m)
    t_in[1:] = m[1:] & ~m[:-1]
    zone = xs >= 40
    a[(r_out | r_out2) & zone & ~hood] = K
    a[r_out2 & zone & ~hood] = R
    a[(r_in | (t_in & (xs >= 44))) & zone] = C
    hood_r = np.zeros_like(hood)
    hood_r[:, :-1] = hood[:, :-1] & ~hood[:, 1:] & ~m[:, 1:]
    a[(hood_r | (edge & (ys < 4))) & (xs >= 30)] = R
    # far side in shadow, split from the hood by black
    l_in = np.zeros_like(m)
    l_in[:, 1:] = m[:, 1:] & ~m[:, :-1]
    a[m & (xx <= 28) & (yy >= 10)] = K
    a[l_in] = K
    # brow wedge: thick at the nose end, tapering left; black socket shadow under it
    poly_fill(a, [(31, 16), (42, 13), (51, 13), (51, 18), (44, 19), (36, 18), (31, 17)], G)
    poly_fill(a, [(42, 13), (51, 13), (51, 14), (40, 14)], C)
    poly_fill(a, [(32, 18), (36, 19), (45, 20), (46, 23), (41, 25), (35, 24), (31, 21)], K)
    # the eye: lit lower lid, a cream glint
    line(a, [(37, 24), (41, 25), (45, 23)], G)
    a[21, 43] = C
    # nose bridge and nostril
    line(a, [(45, 20), (50, 25), (55, 30)], G)
    poly_fill(a, [(47, 36), (52, 36), (51, 38), (47, 38)], K)
    # cheek: a 2-cell lit arc
    poly_fill(a, [(29, 31), (35, 30), (41, 31), (41, 33), (35, 32), (29, 33)], G)
    # mouth: a black slit, a lit lower lip, a chin light
    poly_fill(a, [(37, 41), (48, 40), (48, 42), (38, 43)], K)
    line(a, [(39, 44), (47, 44)], G)
    line(a, [(41, 50), (47, 50)], G)
    # sheepskin round the bottom
    for (cx, cy, r) in [(4, 58, 5.5), (13, 61, 5), (22, 63, 4), (34, 64, 4.5), (42, 63, 3.5)]:
        t = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        a[t] = C
        a[t & ((xx - cx) + (yy - cy) > r * 0.5)] = G
    return a




HOOD13 = [(46, 4), (42, 1), (34, 0), (24, 2), (16, 8), (12, 18), (10, 32), (11, 46), (14, 56), (16, 64)]


def t13():
    """Reviewer round 6: a real headscarf framing the mask (brown with black strands, a grey-cream rim on
    its top and left, red where the fire lights it), black sky only outside it; the mask split from it
    by a black shadow strip; a short cheekbone light; the mouth where the profile's lips are; a tapered
    cream tongue in the fire; one scalloped sheepskin band along the bottom."""
    a = np.full((64, 64), K, np.uint8)
    tongue(a, 59, 63, 62, 8, -2, R)
    tongue(a, 66, 63, 50, 6, 2, R)
    tongue(a, 52, 63, 30, 5, 1.5, R)
    tongue(a, 50, 8, 8, 2, 1, R)
    tongue(a, 60, 44, 20, 2.2, -1, C)
    yy, xx = np.mgrid[0:64, 0:64]
    mk = np.zeros((64, 64), np.uint8)
    poly_fill(mk, [(32, 6), (42, 4)] + PROFILE11 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    m = mk.astype(bool)
    hd = np.zeros((64, 64), np.uint8)
    poly_fill(hd, HOOD13 + [(30, 64), (40, 64)] + PROFILE11[::-1][:3] + [(46, 4)], 1)
    poly_fill(hd, HOOD13[::-1] + [(32, 6), (42, 4)], 1)
    hood = hd.astype(bool) & ~m
    # fill gaps between hood and mask on the left
    for y in range(64):
        xs_m = np.where(m[y])[0]
        xs_h = np.where(hood[y])[0]
        if len(xs_m) and len(xs_h):
            hood[y, xs_h[0]:xs_m[0]] = True
    a[hood] = B
    for pts in ([(20, 6), (15, 20), (14, 36), (16, 54)], [(26, 4), (21, 14), (19, 30)], [(34, 2), (28, 6)]):
        line(a, pts, K)
    sky = ~(hood | m)
    out_l = np.zeros_like(hood)
    out_l[:, 1:] = hood[:, 1:] & sky[:, :-1]
    out_t = np.zeros_like(hood)
    out_t[1:] = hood[1:] & sky[:-1]
    a[(out_l | out_t) & (xx < 40)] = G
    a[(out_l | out_t) & (xx >= 40)] = R
    a[m] = B
    r_out = np.zeros_like(m)
    r_out[:, 1:] = m[:, :-1] & ~m[:, 1:]
    r_out2 = np.zeros_like(m)
    r_out2[:, 1:] = r_out[:, :-1]
    r_in = np.zeros_like(m)
    r_in[:, :-1] = m[:, :-1] & ~m[:, 1:]
    zone = xx >= 40
    a[(r_out | r_out2) & zone & ~hood] = K
    a[r_out2 & zone & ~hood] = R
    a[r_in & zone] = C
    t_in = np.zeros_like(m)
    t_in[1:] = m[1:] & ~m[:-1]
    a[t_in & (xx >= 44)] = C
    # the mask's far side: a black seam and a 2-cell shadow strip
    l_in = np.zeros_like(m)
    l_in[:, 1:] = m[:, 1:] & ~m[:, :-1]
    l2 = np.zeros_like(m)
    l2[:, 1:] = l_in[:, :-1]
    l3 = np.zeros_like(m)
    l3[:, 1:] = l2[:, :-1]
    a[(l_in | l2 | l3) & m] = K
    # brow wedge, socket, eye
    poly_fill(a, [(31, 16), (42, 13), (51, 13), (51, 18), (44, 19), (36, 18), (31, 17)], G)
    poly_fill(a, [(42, 13), (51, 13), (51, 14), (40, 14)], C)
    poly_fill(a, [(32, 18), (36, 19), (45, 20), (46, 23), (41, 25), (35, 24), (31, 21)], K)
    line(a, [(37, 24), (41, 25), (45, 23)], G)
    a[21, 43] = C
    # nose bridge, cheekbone
    line(a, [(45, 20), (50, 25), (55, 30)], G)
    poly_fill(a, [(39, 29), (46, 29), (46, 30), (39, 30)], G)
    # nostril: a small shadow under the tip
    poly_fill(a, [(49, 37), (52, 37), (51, 38), (49, 38)], K)
    # mouth at the profile's lip notch, lower lip, chin light
    poly_fill(a, [(38, 44), (47, 44), (47, 45), (39, 45)], K)
    line(a, [(41, 47), (48, 47)], G)
    line(a, [(42, 52), (48, 52)], G)
    # sheepskin: uneven woolly clumps along the bottom, lit cream, shaded grey-cream, black between
    clumps = [(2, 60, 4.2), (9, 62, 4.6), (16, 59, 3.6), (22, 62, 4.4), (29, 60, 3.8), (36, 63, 4.4),
              (43, 61, 3.4), (6, 56, 2.8), (26, 57, 2.6)]
    for (cx, cy, r) in clumps:
        t = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        ring = D.dilate(t, 1) & ~t
        a[ring & (yy >= 54)] = K
    for (cx, cy, r) in clumps:
        t = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        a[t] = C
        a[t & ((xx - cx) * 0.6 + (yy - cy) > r * 0.35)] = G
    return a




def spike(a, x, by, h, w, ink, lean=0.0):
    """A pointed flame: linear taper from w half-width at the base to a point."""
    for y in range(by - h, by + 1):
        t = (by - y) / h
        half = w * (1 - t)
        cx = x + lean * t
        if 0 <= y < 64:
            a[y, max(0, int(round(cx - half))):min(64, int(round(cx + half)) + 1)] = ink


BELL14 = M_BELL = None


def t14():
    """Reviewer round 7: black hood with brown folds and a grey-cream outer rim, so the brown mask is the
    only big brown shape; a peaked crown and the scarf wrapping under the chin; pointed flames with black
    gaps and one tapered cream tongue; curly fleece locks; a black cowbell under the chin; a short mouth
    and one chin light."""
    a = np.full((64, 64), K, np.uint8)
    # fire: pointed red tongues with black gaps, one cream tongue behind the nose
    for (x, h, w, lean) in [(51, 22, 3, 1), (56, 46, 4, -1.5), (61, 60, 4, -2), (65, 50, 4, 1)]:
        spike(a, x, 63, h, w, R, lean)
    for (x, y0, h) in [(54, 30, 10), (59, 20, 12), (63, 26, 10)]:
        spike(a, x, y0, h, 0.6, K)
    spike(a, 60, 44, 18, 2.2, C, -1)
    yy, xx = np.mgrid[0:64, 0:64]
    mk = np.zeros((64, 64), np.uint8)
    poly_fill(mk, [(32, 6), (42, 4)] + PROFILE11 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    m = mk.astype(bool)
    hood_pts = [(46, 4), (40, 1), (31, 0), (26, 1), (18, 6), (12, 18), (10, 32), (11, 46), (14, 56), (18, 64),
                (40, 64), (46, 58), (50, 54)]
    hd = np.zeros((64, 64), np.uint8)
    poly_fill(hd, hood_pts + PROFILE11[::-1][2:] , 1)
    hood = hd.astype(bool)
    for y in range(64):
        xs_m = np.where(m[y])[0]
        xs_h = np.where(hood[y])[0]
        if len(xs_m) and len(xs_h):
            hood[y, xs_h[0]:xs_m[0]] = True
    hood &= ~m
    a[hood] = K
    for pts in ([(22, 4), (16, 16), (15, 32), (16, 50)], [(28, 2), (22, 12), (20, 26)], [(13, 30), (13, 46)],
                [(34, 1), (30, 4)], [(26, 60), (38, 58), (46, 54)]):
        line(a, pts, B)
    sky = ~(hood | m)
    edge = D.dilate(sky, 1) & hood
    a[edge & (xx < 40)] = G
    a[edge & (xx >= 40)] = R
    a[m] = B
    l_in = np.zeros_like(m)
    l_in[:, 1:] = m[:, 1:] & ~m[:, :-1]
    a[l_in] = K
    r_out = np.zeros_like(m)
    r_out[:, 1:] = m[:, :-1] & ~m[:, 1:]
    r_out2 = np.zeros_like(m)
    r_out2[:, 1:] = r_out[:, :-1]
    r_in = np.zeros_like(m)
    r_in[:, :-1] = m[:, :-1] & ~m[:, 1:]
    zone = (xx >= 40) & (yy < 54)
    a[(r_out | r_out2) & zone & ~hood] = K
    a[r_out2 & zone & ~hood] = R
    a[r_in & zone] = C
    t_in = np.zeros_like(m)
    t_in[1:] = m[1:] & ~m[:-1]
    a[t_in & (xx >= 44)] = C
    a[t_in & (xx < 44)] = G
    # far side shadow strip
    l2 = np.zeros_like(m)
    l2[:, 1:] = l_in[:, :-1]
    a[l2 & m & (yy > 12)] = K
    # brow wedge, socket, eye
    poly_fill(a, [(31, 16), (42, 13), (51, 13), (51, 18), (44, 19), (36, 18), (31, 17)], G)
    poly_fill(a, [(42, 13), (51, 13), (51, 14), (40, 14)], C)
    poly_fill(a, [(32, 18), (36, 19), (45, 20), (46, 23), (41, 25), (35, 24), (31, 21)], K)
    line(a, [(37, 24), (41, 25), (45, 23)], G)
    a[21, 43] = C
    line(a, [(45, 20), (50, 25), (55, 30)], G)
    poly_fill(a, [(39, 29), (46, 29), (46, 30), (39, 30)], G)
    poly_fill(a, [(49, 37), (52, 37), (51, 38), (49, 38)], K)
    poly_fill(a, [(43, 44), (49, 44), (49, 45), (44, 45)], K)
    line(a, [(44, 50), (48, 50)], G)
    # fleece: vertical curly locks along the bottom
    for i, x in enumerate(range(0, 40, 4)):
        top = 56 + (i * 5) % 4
        a[top:64, x:x + 3] = C
        a[top:64, x + 2] = G
        a[top, x + 2] = C
        a[top + 3::3, x] = G
        a[top:64, x + 3:x + 4] = K
    # a black cowbell under the chin
    bell = [(29, 53), (36, 53), (38, 63), (27, 63)]
    poly_fill(a, [(28, 52), (37, 52), (39, 64), (26, 64)], K)
    poly_fill(a, bell, K)
    line(a, [(30, 54), (28, 62)], C)
    line(a, [(31, 50), (31, 52)], B)
    line(a, [(34, 50), (34, 52)], B)
    line(a, [(31, 50), (34, 50)], B)
    line(a, [(27, 63), (38, 63)], G)
    return a




def t15():
    """t14's face and black hood, with fuller fire (t13's red mass, a pointed cream tongue), rounded
    woolly locks of uneven height, and a brown cowbell with a lit side under the chin."""
    a = t14()
    yy, xx = np.mgrid[0:64, 0:64]
    b = t13()
    # fire: take t13's fire wherever t14 shows sky or fire on the right
    fire_zone = (xx >= 50) & ~np.isin(t14_mask(), [1])
    keep = fire_zone & np.isin(a, [K, R, C]) & np.isin(b, [K, R, C])
    a[keep] = b[keep]
    a[(xx >= 50) & (a == C) & (b != C)] = R
    a[(xx >= 55) & (yy >= 24) & (yy <= 46) & (a == C)] = R
    spike(a, 60, 46, 22, 2.0, C, -1.0)
    # fleece: rounded locks of uneven height
    a[55:64, 0:26] = K
    locks = [(0, 3, 57), (4, 3, 55), (8, 4, 58), (13, 3, 56), (17, 4, 57), (22, 3, 59)]
    for (x, w, top) in locks:
        a[top + 1:64, x:x + w] = C
        a[top, x + 1:x + w - 1] = C
        a[top + 4:64, x + w - 1] = G
        a[top + 6::4, x + 1] = G
    # cowbell under the chin: brown, a cream lit side, a grey rim, a black mouth
    poly_fill(a, [(27, 52), (35, 52), (37, 63), (25, 63)], K)
    poly_fill(a, [(28, 53), (34, 53), (36, 62), (26, 62)], B)
    line(a, [(29, 54), (27, 61)], C)
    line(a, [(26, 62), (36, 62)], G)
    a[63, 25:38] = K
    line(a, [(30, 50), (32, 49), (33, 50)], G)
    return a


def t14_mask():
    m = np.zeros((64, 64), np.uint8)
    poly_fill(m, [(32, 6), (42, 4)] + PROFILE11 + [(27, 64), (22, 54), (19, 44), (19, 32), (21, 20), (25, 10)], 1)
    return m




def t16():
    """t15 without the fleece (the hood runs to the bottom edge) and a bigger cowbell under the chin."""
    a = t15()
    h = t14()
    yy, xx = np.mgrid[0:64, 0:64]
    z = (yy >= 54) & (xx < 27)
    a[z] = K
    hood_cells = z & (xx >= 10)
    a[hood_cells] = K
    line(a, [(13, 46), (13, 63)], B)
    line(a, [(18, 52), (19, 63)], B)
    line(a, [(9, 52), (10, 63)], G)
    # bigger bell
    poly_fill(a, [(24, 50), (37, 50), (40, 64), (21, 64)], K)
    poly_fill(a, [(26, 51), (35, 51), (38, 62), (23, 62)], B)
    line(a, [(27, 52), (24, 61)], C)
    line(a, [(28, 52), (26, 60)], G)
    line(a, [(23, 62), (38, 62)], G)
    a[63, 21:41] = K
    line(a, [(28, 49), (30, 47), (33, 47), (35, 49)], G)
    return a




def t17():
    """t16 without the bell: hood to the bottom, the chin free."""
    a = t16()
    h = t14()
    yy, xx = np.mgrid[0:64, 0:64]
    z = (yy >= 46) & (xx >= 20) & (xx < 50)
    a[z] = h[z]
    a[(yy >= 50) & (xx >= 20) & (xx < 42) & np.isin(h, [C, G]) & (yy > 54)] = K
    return a




def lone_clean(a):
    """Single light cells with no light neighbour take their neighbours' most common ink."""
    out = a.copy()
    h, w = a.shape
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if a[y, x] in (C, G):
                nb = [a[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
                if not any(v in (C, G) for v in nb):
                    out[y, x] = max(set(nb), key=nb.count)
    return out


def t18():
    """t17, lone light specks cleaned."""
    return lone_clean(t17())




def t19():
    """Reviewer round 8 on t15: a grey-cream cowbell as the second focus, clumped woolly locks round it,
    the brow grey-cream with a cream top edge only, a cheek groove, two cream fire tips, edge specks
    cleaned."""
    a = t15()
    yy, xx = np.mgrid[0:64, 0:64]
    # brow: grey-cream, cream only on its top edge
    brow = (a == C) & (yy >= 12) & (yy <= 19) & (xx >= 30) & (xx <= 52)
    a[brow] = G
    for x in range(30, 53):
        col = np.where((a[10:20, x] == G))[0]
        if len(col):
            a[10 + col[0], x] = C
    # cheek groove
    line(a, [(41, 35), (39, 41), (37, 47)], K)
    # fire: two cream tips
    fire = (xx >= 54) & (a == C) & (yy >= 20) & (yy <= 50)
    a[fire] = R
    spike(a, 59, 46, 20, 1.8, C, -1.0)
    spike(a, 63, 46, 12, 1.4, C, 0.5)
    # bottom: clear, then fleece clumps, then the bell
    z = (yy >= 53) & (xx < 46)
    mask = t14_mask().astype(bool)
    a[z & ~mask] = K
    a[z & mask & (yy >= 58)] = K
    rng = np.random.default_rng(5)
    locks = [(1, 4, 6), (5, 4, 8), (9, 3, 5), (13, 4, 7), (33, 4, 6), (37, 4, 4), (41, 4, 3), (16, 3, 4)]
    for (x, w, h) in locks:
        top = 63 - h
        a[top + 1:64, x:x + w] = C
        a[top, x + 1:x + w - 1] = C
        a[top + 2:64, x + w - 1] = G
        a[top + 1:64, x + w:x + w + 1] = np.where(a[top + 1:64, x + w:x + w + 1] == C, C, K)
    # the bell: grey-cream body, cream shoulder light, black outline and mouth
    poly_fill(a, [(20, 50), (29, 50), (32, 64), (17, 64)], K)
    poly_fill(a, [(21, 51), (28, 51), (31, 61), (18, 61)], G)
    line(a, [(21, 52), (19, 60)], C)
    line(a, [(22, 52), (27, 52)], C)
    a[62:64, 17:33] = K
    a[62, 19:31] = B
    line(a, [(22, 48), (24, 47), (26, 47), (27, 48)], G)
    a[49, 22] = G
    a[49, 27] = G
    # specks along the face edge
    return lone_clean(a)




def t20():
    """Reviewer round 9: the head on a solid red bonfire ground (the sky turns red, the flames turn to
    cream and black tongues), a black keyline round the head, a bell with a black mouth and a cream
    clapper, the fleece as brown and grey-cream curls."""
    a = t19()
    yy, xx = np.mgrid[0:64, 0:64]
    base = t14()
    mask = t14_mask().astype(bool)
    # the head = everything not sky in t14 (hood + mask) and the bottom band
    sky = flood(base, [(0, x) for x in range(64)] + [(y, 0) for y in range(50)] + [(y, 63) for y in range(64)], K)
    sky |= np.isin(base, [R]) & (xx >= 44)
    sky &= ~mask
    sky &= yy < 56
    fire = sky & np.isin(a, [R, C])
    a[sky] = R
    a[fire & (a == R) & np.isin(t19(), [C])] = C
    # flame tongues in the red: black pointed shapes so the ground still reads as fire
    for (x, h, w, lean) in [(3, 18, 2, 1), (8, 12, 1.5, -1), (60, 16, 1.6, -1)]:
        spike(a, x, 30 + h, h, w, K, lean)
    for (x, h) in [(57, 22), (62, 14)]:
        spike(a, x, 54, h, 1.6, C, -1)
    head = ~sky & (yy < 56)
    ring = D.dilate(head, 1) & sky
    a[ring] = K
    # bell: a black mouth and a cream clapper
    a[62, 19:31] = K
    a[63, 23:26] = C
    a[62, 24] = C
    # fleece: brown curls with grey-cream tops, black gaps
    for (x, w, h) in [(0, 4, 7), (4, 4, 9), (8, 4, 6), (12, 4, 8), (33, 4, 6), (37, 4, 5), (41, 5, 4)]:
        top = 63 - h
        a[top:64, x:x + w] = B
        a[top, x + 1:x + w - 1] = G
        a[top + 1, x:x + w] = G
        a[top + 3::3, x + 1] = K
        a[top:64, x + w - 1] = K
    return a




def t21():
    """t20 simplified: the plain red ground, the head and the hood down to the bottom edge with a black
    keyline, the profile's cream rim, the bell with its mouth and clapper, two cream tongues low right."""
    a = t19()
    yy, xx = np.mgrid[0:64, 0:64]
    base = t14()
    mask = t14_mask().astype(bool)
    sky = flood(base, [(0, x) for x in range(64)] + [(y, 0) for y in range(64)] + [(y, 63) for y in range(64)], K)
    sky |= np.isin(base, [R, C]) & (xx >= 44) & ~mask
    sky &= ~mask
    # the hood comes down to the bottom edge on the left (no fleece)
    hood_low = (yy >= 52) & (xx >= 8) & (xx <= 30) & ~mask
    sky &= ~hood_low
    a[hood_low & ~np.isin(a, [G, C, B])] = K
    a[hood_low & np.isin(a, [C]) & (xx < 17)] = K
    a[hood_low & (a == G) & (xx < 17)] = K
    line(a, [(13, 46), (14, 63)], B)
    line(a, [(19, 50), (20, 63)], B)
    a[sky] = R
    for (x, h, w) in [(56, 18, 2.4), (61, 26, 2.6)]:
        spike(a, x, 63, h, w, C, -1)
        spike(a, x, 63, h // 2, w / 2, R, -0.5)
    head = ~sky
    ring = D.dilate(head, 1) & sky
    a[ring] = K
    edge_l = head & D.dilate(sky, 1) & (xx < 40)
    a[edge_l & (a == K)] = G
    # bell mouth and clapper
    a[62, 19:31] = K
    a[63, 23:26] = C
    a[62, 24] = C
    return lone_clean(a)




def t22():
    """t21 cleaned: no fire tongues (the red ground is the fire), no leftover fleece at the bottom left,
    the hood's keyline closed there."""
    a = t21()
    yy, xx = np.mgrid[0:64, 0:64]
    a[(xx >= 50) & (a == C) & (yy >= 36)] = R
    bl = (xx < 9) & (yy >= 44)
    a[bl] = R
    # re-run the keyline on the left of the hood
    head = ~((a == R) & ~D.dilate(t14_mask().astype(bool), 0))
    head = a != R
    ring = D.dilate(head, 1) & ~head
    hood_edge = head & ~D.dilate(~head, 0)
    a[(D.dilate(~head, 1) & head) & (xx < 12) & (yy >= 40)] = K
    a[(D.dilate(~head, 2) & head & ~(D.dilate(~head, 1) & head)) & (xx < 14) & (yy >= 40)] = G
    return lone_clean(a)




def t23():
    """Reviewer round 10 on t22: a whole bell inside the frame (crown, flare, lip, mouth, clapper), no
    cream stubs under the chin, black flame tongues cut into the red behind the jaw, the keyline round
    the nose tip cleaned."""
    a = t22()
    yy, xx = np.mgrid[0:64, 0:64]
    # clear the old bell and the stubs: hood black below the chin
    zone = (yy >= 46) & (xx >= 15) & (xx <= 42) & (a != R)
    mask = t14_mask().astype(bool)
    a[zone & ~mask] = K
    a[zone & mask & (yy >= 56)] = K
    # the bell
    body = [(23, 48), (28, 48), (33, 59), (18, 59)]
    poly_fill(a, [(22, 46), (29, 46), (35, 61), (16, 61)], K)
    poly_fill(a, body, G)
    line(a, [(23, 49), (20, 57)], C)
    line(a, [(24, 49), (27, 49)], C)
    a[59, 18:34] = C
    a[60, 17:35] = K
    a[61, 24:27] = C
    a[62, 25] = C
    a[44:46, 24:28] = B                    # the strap
    a[44, 24:28] = K
    # black flame tongues behind the jaw
    for (x, h, w, lean) in [(50, 18, 2.2, 1.5), (56, 26, 2.6, -1.5), (62, 20, 2.2, 1)]:
        spike(a, x, 63, h, w, K, lean)
    a[mask] = t22()[mask] if False else a[mask]
    # keep the head over the tongues
    head = np.isin(t22(), [B, G, C]) & (xx < 56)
    a[head & (yy < 46)] = t22()[head & (yy < 46)]
    # nose tip keyline: single red cells inside the black ring become black
    for y in range(30, 44):
        for x in range(54, 62):
            if a[y, x] == R:
                nb = a[y - 1:y + 2, x - 1:x + 2]
                if (nb == R).sum() <= 2:
                    a[y, x] = K
    return lone_clean(a)




def g1():
    """Daniele's ChatGPT painting (sources/chatgpt_icon_painted.png, 2026-12-05) snapped to the five
    inks on 64 x 64 cells (snap_icon.py), lone light specks cleaned."""
    import snap_icon
    a = snap_icon.snap(os.path.join(HERE, "sources", "chatgpt_icon_painted.png"), 64)
    return lone_clean(a)




def g2(redraw_bell=True):
    """Reviewer pass on g1: a clear bell (dome, cream highlight, rim, black mouth, clapper, strap), the
    fleece and flame specks merged or cleared, three sparks left in the sky."""
    a = g1()
    yy, xx = np.mgrid[0:64, 0:64]
    # specks: light components of 1-2 cells in the lower half go black
    for ink in (C, G):
        lab, n = components(a == ink)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() <= 2 and yy[m].min() >= 38:
                a[m] = K
    # sparks: keep the three biggest red specks in the upper right sky
    lab, n = components(a == R)
    sparks = []
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() <= 4 and xx[m].min() >= 44 and yy[m].max() < 30:
            sparks.append((m.sum(), i))
    sparks.sort(reverse=True)
    for _, i in sparks[3:]:
        a[lab == i] = K
    if not redraw_bell:
        return a
    # the bell
    a[44:63, 28:43] = np.where(np.isin(a[44:63, 28:43], [G, C]), K, a[44:63, 28:43])
    a[45:49, 34:37] = B
    poly_fill(a, [(32, 48), (38, 48), (41, 57), (29, 57)], K)
    poly_fill(a, [(33, 49), (37, 49), (40, 56), (30, 56)], G)
    line(a, [(32, 50), (31, 55)], C)
    line(a, [(33, 49), (36, 49)], C)
    a[49:57, 40] = np.where(a[49:57, 40] == G, R, a[49:57, 40])
    a[57, 29:42] = C
    a[58, 28:43] = K
    a[59:61, 34:36] = G
    a[61, 33:37] = K
    return a




def g3():
    """Reviewer pass on g2: a bigger cowbell (16 wide, boxy with a flared rim, brown shadow on its left,
    firelight on its right, a 2-row mouth, a 2x2 clapper), a continuous brow with a grey under-edge."""
    a = g2()
    a[44:63, 26:45] = np.where(np.isin(a[44:63, 26:45], [G, C, B]) & (np.arange(44, 63)[:, None] >= 46), K, a[44:63, 26:45])
    a[44:47, 33:37] = B
    a[44, 33:37] = K
    poly_fill(a, [(29, 46), (41, 46), (44, 57), (26, 57)], K)
    poly_fill(a, [(30, 47), (40, 47), (43, 56), (27, 56)], G)
    poly_fill(a, [(30, 47), (32, 47), (30, 56), (27, 56)], B)          # shadow side
    line(a, [(33, 48), (32, 55)], C)                                    # highlight
    line(a, [(33, 47), (38, 47)], C)
    line(a, [(41, 48), (43, 56)], R)                                    # firelight edge
    a[57, 26:45] = C
    a[58:60, 25:46] = K
    a[60:62, 34:36] = G
    a[62, 33:37] = K
    # brow: one continuous cream line with a grey under-edge
    a[14, 23:34] = C
    a[15, 23:34] = np.where(a[15, 23:34] == B, G, a[15, 23:34])
    return a




def g4():
    """g1 with only the specks and sparks cleared: the bell and the brow as painted (Daniele: "why did
    you change the bell so much")."""
    a = g1()
    b = g2(redraw_bell=False)
    yy = np.arange(64)[:, None]
    xx = np.arange(64)[None, :]
    bell = (yy >= 46) & (yy <= 62) & (xx >= 27) & (xx <= 43)
    b[bell] = a[bell]
    return b


def main(outdir, names):
    os.makedirs(outdir, exist_ok=True)
    ref = menu_cells()
    for nm in names or TRIES:
        a = TRIES[nm]() if nm in TRIES else globals()[nm]()
        np.save(os.path.join(outdir, f"{nm}.npy"), a)
        review_sheet(a, nm, outdir, ref)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
