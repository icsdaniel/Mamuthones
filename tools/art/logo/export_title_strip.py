"""Write game/art/woodcut/title_strip.png: the main menu's picture (menu_alt/render_c.py, Controluce)
as 60 frames of its two-second loop side by side, 135 x 174 art px each, with the full-width logo
(drafts.logo_band, Daniele 2026-12-06) in place of the old word mark.

usage: python3 export_title_strip.py [OUT.png] [--old]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "menu_alt"))
import render_c as rc  # noqa: E402
import drafts as D  # noqa: E402
from motifs import put  # noqa: E402

FRAMES = 60
FRAME_H = 174


def draw_logo_band(hv):
    lg = D.logo_band("SONbZZOS", width=hv.shape[1])
    lh = lg.shape[0]
    put(hv, lg, 0, rc.SHEET_Y // 2 - lh - 2)


def frames(old=False):
    if not old:
        rc.draw_logo_lo = draw_logo_band
    pal = np.array(rc.PAL, np.uint8)
    out = []
    for i in range(FRAMES):
        cv = rc.render(i / rc.FPS)[:FRAME_H]
        out.append(pal[cv])
    return np.concatenate(out, 1)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = args[0] if args else os.path.join(HERE, "..", "..", "..", "game", "art", "woodcut", "title_strip.png")
    Image.fromarray(frames("--old" in sys.argv), "RGB").save(out)
