"""Daniele's second ChatGPT icon sheet (2026-12-05, sources/chatgpt_icon_sheet.png): its pixels are
not on one even grid (about 13.5 px wide and 12.7 px tall), so the 64 panel's art is cut out, padded
with black to a square (never stretched) and sampled at N cells, each taking its most common ink.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
INKS = np.array([(0x14, 0x10, 0x14), (0xEF, 0xE6, 0xD2), (0xC8, 0x35, 0x2A), (0xC9, 0xBB, 0xA0), (0x4A, 0x3C, 0x38)], float)
PANELS = {"p64": (14, 80, 620, 725), "p48": (637, 80, 1240, 725), "p32": (14, 835, 620, 1240), "p24": (637, 835, 1240, 1240)}


def inks(a):
    d = ((a[:, :, None, :] - INKS[None, None]) ** 2).sum(-1)
    return d.argmin(-1)


def art(panel="p64", pad=0.04):
    a = np.asarray(Image.open(os.path.join(HERE, "sources", "chatgpt_icon_sheet.png")).convert("RGB"), float)
    x0, y0, x1, y1 = PANELS[panel]
    p = inks(a[y0:y1, x0:x1])
    ys, xs = np.where(p != 0)
    p = p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = p.shape
    s = int(round(max(h, w) * (1 + pad)))
    sq = np.zeros((s, s), int)
    sq[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = p
    return sq


def snap(n, panel="p64", pad=0.04):
    sq = art(panel, pad)
    s = sq.shape[0]
    e = np.linspace(0, s, n + 1)
    out = np.zeros((n, n), np.uint8)
    for y in range(n):
        for x in range(n):
            ya, yb = int(e[y]), int(e[y + 1])
            xa, xb = int(e[x]), int(e[x + 1])
            m = max(1, int((yb - ya) * 0.2))
            blk = sq[ya + m:yb - m, xa + m:xb - m]
            out[y, x] = np.bincount(blk.ravel(), minlength=5).argmax()
    return out


N = 44   # cells across: the sheet's pixels come out crisp and whole at 44 (46 and 48 split them)


def to_img(a, s):
    pal = INKS.astype(np.uint8)
    return Image.fromarray(pal[a], "RGB").resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)


def place(a, size, scale, bg=0):
    """The cells at a whole scale, centred on a square of the black ground (black margins, no stretch)."""
    canvas = Image.new("RGB", (size, size), tuple(INKS[bg].astype(int)))
    im = to_img(a, scale)
    o = (size - im.width) // 2
    canvas.paste(im, (o, o))
    return canvas


def export(outdir):
    a = snap(N)
    os.makedirs(outdir, exist_ok=True)
    place(a, 1024, 23).save(os.path.join(outdir, "icon.png"))              # iOS / store master, 23 px a cell
    place(a, 192, 4).save(os.path.join(outdir, "icon_192.png"))            # Android legacy launcher
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))                       # Android adaptive: 6 px a cell,
    im = to_img(a, 6).convert("RGBA")                                       # inside the 288 px safe circle
    fg.paste(im, ((432 - im.width) // 2, (432 - im.height) // 2))
    fg.save(os.path.join(outdir, "icon_fg_432.png"))
    Image.new("RGB", (432, 432), tuple(INKS[0].astype(int))).save(os.path.join(outdir, "icon_bg_432.png"))
    mono = Image.new("RGBA", (432, 432), (0, 0, 0, 0))                      # Android 13 themed icon: every
    lit = (a != 0).astype(np.uint8) * 255                                   # figure and fire, black lines cut
    mi = Image.fromarray(lit, "L").resize((a.shape[1] * 6, a.shape[0] * 6), Image.NEAREST)
    mono.paste(Image.new("RGBA", mi.size, (255, 255, 255, 255)), ((432 - mi.width) // 2,) * 2, mi)
    mono.save(os.path.join(outdir, "icon_mono_432.png"))
    np.save(os.path.join(outdir, "cells.npy"), a)
    return a


if __name__ == "__main__":
    export(sys.argv[1])
