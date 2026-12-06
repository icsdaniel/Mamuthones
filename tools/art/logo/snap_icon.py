"""Snap a painted icon onto the five Woodcut inks and an N x N cell grid, without stretching: each cell
takes the most common ink among the painted pixels inside it (the picture must already be square).

usage: python3 snap_icon.py IN.png N OUT.npy
"""
import sys

import numpy as np
from PIL import Image

INKS = np.array([(0x14, 0x10, 0x14), (0xEF, 0xE6, 0xD2), (0xC8, 0x35, 0x2A), (0xC9, 0xBB, 0xA0), (0x4A, 0x3C, 0x38)], float)


def snap(path, n):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    assert w == h, "the picture must be square (no stretching)"
    a = np.asarray(im, float)
    # nearest ink per pixel (painted browns are warmer than #4a3c38; distance in plain RGB is enough)
    d = ((a[:, :, None, :] - INKS[None, None]) ** 2).sum(-1)
    ink = d.argmin(-1)
    out = np.zeros((n, n), np.uint8)
    edges = np.linspace(0, w, n + 1).round().astype(int)
    for y in range(n):
        for x in range(n):
            blk = ink[edges[y] + 1:edges[y + 1] - 1, edges[x] + 1:edges[x + 1] - 1]   # skip seam pixels
            out[y, x] = np.bincount(blk.ravel(), minlength=5).argmax()
    return out


if __name__ == "__main__":
    np.save(sys.argv[3], snap(sys.argv[1], int(sys.argv[2])))
