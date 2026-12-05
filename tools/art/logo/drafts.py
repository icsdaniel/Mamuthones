"""Render the Sonazzos logo and icon drafts.

usage: python3 drafts.py OUTDIR
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "menu_alt"))
import motifs as M  # noqa: E402
from motifs import K, C, R, G, B, NONE, dilate, put  # noqa: E402

PAL = np.zeros((256, 3), np.uint8)
for k, v in M.PAL.items():
    PAL[k] = v


def to_img(a, s, bg=None):
    rgb = PAL[a]
    if bg is not None:
        rgb[a == NONE] = M.PAL[bg]
    im = Image.fromarray(rgb, "RGB")
    return im.resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)


def keyline(cv, ink, fill_bg):
    """A one-cell keyline round everything drawn on a see-through canvas."""
    m = cv != NONE
    ring = dilate(m, 1) & ~m
    cv[ring] = ink
    return cv


# ------------------------------------------------------------------ wordmarks
def word_mask(word, gap=1):
    widths = [len(M.GLYPHS[ch][0]) for ch in word]
    w = sum(widths) + (len(word) - 1) * gap
    hmax = max(len(M.GLYPHS[ch]) for ch in word)
    m = np.zeros((hmax, w), bool)
    red = np.zeros_like(m)
    gray = np.zeros_like(m)
    word_mask.black = np.zeros_like(m)
    for i, ch in enumerate(word):
        x = sum(widths[:i]) + i * gap
        top = hmax - len(M.GLYPHS[ch])
        for y0, row in enumerate(M.GLYPHS[ch]):
            y = y0 + top
            for dx, c in enumerate(row):
                if c == "#":
                    m[y, x + dx] = True
                elif c == "r":
                    red[y, x + dx] = True
                elif c == "k":
                    word_mask.black[y, x + dx] = True
                elif c == "g":
                    m[y, x + dx] = True
                    gray[y, x + dx] = True
    word_mask.gray = gray
    return m, red


def stamp_word(word, face=C, drop=R, outline=K, pad=2):
    """Cream letters, a red drop one cell under them, a black outline round both (the title's look)."""
    m, red = word_mask(word)
    h, w = m.shape
    cv = np.full((h + 2 * pad + 1, w + 2 * pad), NONE, np.uint8)
    mm = np.zeros(cv.shape, bool)
    mm[pad:pad + h, pad:pad + w] = m
    ext = np.zeros_like(mm)
    ext[1:] = mm[:-1]
    cv[dilate(mm | ext, 1)] = outline
    cv[ext & ~mm] = drop
    cv[mm] = face
    rr = np.zeros(cv.shape, bool)
    rr[pad:pad + h, pad:pad + w] = red
    cv[rr] = R
    gg = np.zeros(cv.shape, bool)
    gg[pad:pad + h, pad:pad + w] = word_mask.gray
    cv[gg] = G
    kk = np.zeros(cv.shape, bool)
    kk[pad:pad + h, pad:pad + w] = word_mask.black
    cv[kk] = K
    return cv


def logo_bell_a():
    return stamp_word("SONaZZOS")


def logo_bell_o():
    return stamp_word("SoNAZZoS")


def logo_block(word="SONAZZOS"):
    """The word cut out of a red block, like a lino print: cream letters, a black cut shadow. A bell
    glyph taller than the letters stands up out of the block's top edge."""
    m, red = word_mask(word)
    gray = word_mask.gray
    black = word_mask.black
    h, w = m.shape
    rise = h - M.GH
    px, py = 1, 2
    bw, bh = w + 2 * px, M.GH + 2 * py
    top = max(0, rise - py) + 1                  # the block's outline row
    cv = np.full((top + bh + 3, bw + 2), NONE, np.uint8)
    cv[top:top + bh, 0:bw] = K                   # outline
    cv[top + 2:top + bh + 2, 2:bw + 2] = K       # drop shadow
    cv[top + 1:top + bh - 1, 1:bw - 1] = R
    rng = np.random.default_rng(7)               # gouge nicks along the block's edges
    for x in range(3, bw - 3):
        if rng.random() < 0.18:
            cv[top + 1, x] = K
        if rng.random() < 0.18:
            cv[top + bh - 2, x] = K
    ly = top + py - rise + 1                     # the letters' mask top (a bell pokes above)
    mm = np.zeros(cv.shape, bool)
    mm[ly:ly + h, px:px + w] = m
    above = mm.copy()
    above[top + 1:] = False
    ring = dilate(above, 1) & (cv == NONE)
    cv[ring] = K
    sh = np.zeros_like(mm)
    sh[1:, 1:] = mm[:-1, :-1]
    cv[sh & ~mm & (np.arange(cv.shape[0])[:, None] > top)] = K
    cv[mm] = C
    for src, ink in [(gray, G), (black, K), (red, R)]:
        q = np.zeros(cv.shape, bool)
        q[ly:ly + h, px:px + w] = src
        cv[q] = ink
    return cv


def logo_band(word="SONAZZOS", width=68):
    """Round 3 (Daniele, 2026-12-05: "fit the logo in the whole horizontal space"): L4's red block as a
    band running off both screen edges, the letters spread over the whole width (the bell A nine cells
    wide), a black edge and drop shadow above and below only."""
    m, red = word_mask(word)
    gray, black = word_mask.gray, word_mask.black
    h, w = m.shape
    rise = h - M.GH
    py = 2
    bh = M.GH + 2 * py
    top = rise - py + 1
    cv = np.full((top + bh + 2, width), NONE, np.uint8)
    cv[top:top + bh + 2] = K                     # edges + shadow under
    cv[top + 1:top + bh - 1] = R
    rng = np.random.default_rng(7)
    for x in range(1, width - 1):
        if rng.random() < 0.18:
            cv[top + 1, x] = K
        if rng.random() < 0.18:
            cv[top + bh - 2, x] = K
    px = (width - w) // 2
    ly = top + py - rise + 1
    mm = np.zeros(cv.shape, bool)
    mm[ly:ly + h, px:px + w] = m
    above = mm.copy()
    above[top + 1:] = False
    cv[dilate(above, 1) & (cv == NONE)] = K
    sh = np.zeros_like(mm)
    sh[1:, 1:] = mm[:-1, :-1]
    cv[sh & ~mm & (np.arange(cv.shape[0])[:, None] > top)] = K
    cv[mm] = C
    for src, ink in [(gray, G), (black, K), (red, R)]:
        q = np.zeros(cv.shape, bool)
        q[ly:ly + h, px:px + w] = src
        cv[q] = ink
    return cv


SMALL_BELL = M.grid("""
..KKKKK..
..KCCCK..
..KCKCK..
.KKKKKKK.
.KCGCCCK.
.KCGCCCK.
KCCGCCCCK
KCGCCCCCK
KGGGGGGGK
KKKKRKKKK
....R....
....K....
""")


def logo_harness():
    """The word with the bell strap under it: a black leather band and three bells hanging off it."""
    word = stamp_word("SONAZZOS")
    h, w = word.shape
    cv = np.full((h + 13, w), NONE, np.uint8)
    y = h - 1
    cv[y - 1:y + 4, 1:w - 1] = K                  # the strap: keylined leather with rivets
    cv[y, 2:w - 2] = C
    cv[y + 1, 2:w - 2] = B
    cv[y + 2, 2:w - 2] = C
    for x in range(5, w - 4, 6):
        cv[y + 1, x] = G
    for x in [3, 20, 37, 54]:
        put(cv, SMALL_BELL, x, y + 2)
    put(cv, word, 0, 0)
    return cv


LOGOS = {
    "L1_bell_a": ("Bell A", logo_bell_a),
    "L2_block": ("Carved block", logo_block),
    "L3_harness": ("Bell strap", logo_harness),
    "L4_block_bell": ("Carved block with the bell A", lambda: logo_block("SONaZZOS")),
    "L5_band": ("Full-width band with the big bell A", lambda: logo_band("SONbZZOS")),
}


# ------------------------------------------------------------------ title screen with each logo
def title_with(logo_fn, out):
    import render_c as rc
    def draw_logo_lo(hv):
        lg = logo_fn()
        lh, lw = lg.shape
        x0 = (hv.shape[1] - lw) // 2
        y0 = rc.SHEET_Y // 2 - lh - 2
        put(hv, lg, x0, y0)
    rc.draw_logo_lo = draw_logo_lo
    cv = rc.render(0.3)
    rc.to_image(cv).save(out)


# ------------------------------------------------------------------ icons
def title_crop():
    """The title picture's mask, cropped square at cell resolution (no logo, no sheet)."""
    import render_c as rc
    rc.draw_logo_lo = lambda hv: None
    cv = rc.render(0.3)[:rc.SHEET_Y]
    cells = cv[::2, ::2]
    return cells


def icon_grid(motif, bg, key=C, n=32):
    cv = np.full((n, n), NONE, np.uint8)
    mh, mw = motif.shape
    put(cv, motif, (n - mw) // 2, (n - mh) // 2)
    if key is not None:
        keyline(cv, key, bg)
    cv[cv == NONE] = bg
    return cv


def sound_marks(cv, ink):
    n = cv.shape[0]
    for (x, y) in [(3, 11), (3, 14), (3, 17)]:
        cv[y, x:x + 2] = ink
        cv[y, n - x - 2:n - x] = ink
    return cv


def mamuthone_icon():
    """Round 2 (Daniele, 2026-12-05): the main menu's Mamuthone shrunk to 32 cells (half the menu's
    cells), then cleaned by hand: icon_mamuthone.txt, one ink letter per cell."""
    ink = {"K": K, "C": C, "R": R, "G": G, "B": B}
    rows = open(os.path.join(HERE, "icon_mamuthone.txt")).read().split()
    return np.array([[ink[c] for c in r] for r in rows], np.uint8)


def icons():
    out = {}
    mb = np.full((32, 32), NONE, np.uint8)
    for x in (1, 22):
        put(mb, SMALL_BELL, x, 19)
    put(mb, M.MASK_FRONT, 4, 2)
    keyline(mb, C, R)
    mb[mb == NONE] = R
    out["I1_mask_red"] = ("Mask and bells on red", mb)
    bell = icon_grid(M.BELL, K, key=None)
    out["I2_bell_black"] = ("Bell on black", sound_marks(bell, R))
    pb = M.BELL.copy()
    pb[pb == C] = R
    pb[pb == G] = B
    rb = icon_grid(pb, C, key=None)
    out["I3_bell_paper"] = ("Red bell on paper", sound_marks(rb, K))
    import controluce_icon
    out["I4_controluce"] = ("The title's mask against the fire", controluce_icon.draw())
    out["I5_menu_mamuthone"] = ("The main menu's Mamuthone, shrunk and cleaned", mamuthone_icon())
    return out


# ------------------------------------------------------------------ icon previews
def squircle_mask(size, rad=0.225):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * rad), fill=255)
    return m


def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    return m


def icon_sheet(name, label, ic, outdir):
    big = to_img(ic, 32)                       # 1024, iOS master
    big.save(os.path.join(outdir, f"{name}_1024.png"))
    W = 1100
    sheet = Image.new("RGB", (W, 520), (0x22, 0x22, 0x26))
    d = ImageDraw.Draw(sheet)
    x = 20
    for sz, shape in [(360, "ios"), (180, "android")]:
        im = big.resize((sz, sz), Image.LANCZOS if sz < 1024 else Image.NEAREST)
        mk = squircle_mask(sz) if shape == "ios" else circle_mask(sz)
        sheet.paste(im, (x, 40), mk)
        d.text((x, 410), f"{shape} {sz}px", fill=(200, 200, 200))
        x += sz + 30
    y = 40
    for sz in [120, 87, 58, 40, 29]:
        im = big.resize((sz, sz), Image.LANCZOS)
        sheet.paste(im, (x, y), squircle_mask(sz))
        d.text((x + sz + 8, y + sz // 2 - 6), f"{sz}px", fill=(200, 200, 200))
        y += sz + 14
    d.text((20, 12), label, fill=(240, 240, 240))
    sheet.save(os.path.join(outdir, f"{name}_sizes.png"))


def android_layers(ic, full_art, bg_ink):
    """Adaptive icon layers, 432 x 432 each: the motif at a whole scale inside the 288 px safe circle
    (full pictures at 9 px a cell so the whole 32 cells show; drafts with a plain ground at 12, the
    ground's ink filling the rest)."""
    s = 9
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    big = to_img(ic, s).convert("RGBA")
    o = (432 - big.width) // 2
    fg.paste(big, (o, o))
    bgl = Image.new("RGB", (432, 432), M.PAL[bg_ink])
    return fg, bgl


def android_preview(fg, bgl, shape):
    comp = bgl.convert("RGBA")
    comp.alpha_composite(fg)
    vis = comp.crop((72, 72, 360, 360)).resize((180, 180), Image.LANCZOS)
    mk = circle_mask(180) if shape == "circle" else squircle_mask(180, 0.3)
    out = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    out.paste(vis, (0, 0), mk)
    return out


def home_screen(icon_list, outdir):
    """A phone home screen row with every draft, at the real size (60 pt at 3x = 180 px)."""
    W, H = 1179, 700
    bg = Image.new("RGB", (W, H), (0x2b, 0x3a, 0x55))
    g = ImageDraw.Draw(bg)
    for i in range(H):
        g.line([(0, i), (W, i)], fill=(0x2b + i // 20, 0x3a + i // 30, 0x55 - i // 40))
    sz = 180
    gap = (W - len(icon_list) * sz) // (len(icon_list) + 1)
    for i, (name, label, ic) in enumerate(icon_list):
        im = to_img(ic, 32).resize((sz, sz), Image.LANCZOS)
        x = gap + i * (sz + gap)
        bg.paste(im, (x, 120), squircle_mask(sz))
        g.text((x + sz // 2 - 30, 120 + sz + 16), "Sonazzos", fill=(255, 255, 255))
        g.text((x, 60), name.split("_")[0], fill=(255, 255, 255))
        small = to_img(ic, 32).resize((sz // 3, sz // 3), Image.LANCZOS)
        bg.paste(small, (x + sz // 3, 600), squircle_mask(sz // 3))
        full = name.startswith("I4")
        fgl, bgl = android_layers(ic, full, ic[0, 0])
        a = android_preview(fgl, bgl, "circle")
        bg.paste(a, (x, 380), a)
        fgl.save(os.path.join(outdir, f"{name}_android_fg_432.png"))
        bgl.save(os.path.join(outdir, f"{name}_android_bg_432.png"))
    g.text((gap, 350), "Android adaptive icon, round launcher (safe zone only)", fill=(255, 255, 255))
    g.text((gap, 575), "settings / notification size (60 px)", fill=(255, 255, 255))
    bg.save(os.path.join(outdir, "home_screen.png"))


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    for name, (label, fn) in LOGOS.items():
        lg = fn()
        to_img(lg, 12, bg=K).save(os.path.join(outdir, f"{name}.png"))
        title_with(fn, os.path.join(outdir, f"{name}_title.png"))
    ics = icons()
    lst = []
    for name, (label, ic) in ics.items():
        icon_sheet(name, label, ic, outdir)
        lst.append((name, label, ic))
    home_screen(lst, outdir)
    os.rename(os.path.join(outdir, "home_screen.png"), os.path.join(outdir, "home_screen_all.png"))
    home_screen([x for x in lst if x[0].startswith(("I4", "I5"))], outdir)


if __name__ == "__main__":
    main(sys.argv[1])
