"""The menus' small pixel type: the Controluce menu's 3x5 capitals (menu_alt/font.py F3) with the
punctuation and Italian accents the game's strings need, written as a BMFont the Godot importer reads
(fonts/woodcut3.fnt + .png). Drawn one type px per menu cell (PxInk), like the agreed main screen
(menu-direction-2 r23). Lower case is drawn as the capitals.

    python3 export_font3.py <game>/fonts
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'menu_alt'))
from font import F3_SRC

G = dict(F3_SRC)
G.update({
    "!": ["#", "#", "#", ".", "#"],
    "?": ["##.", "..#", ".#.", "...", ".#."],
    ",": [".", ".", ".", ".", "#", "#"],
    ":": [".", "#", ".", "#", "."],
    ";": [".", "#", ".", ".", "#", "#"],
    "(": [".#", "#.", "#.", "#.", ".#"],
    ")": ["#.", ".#", ".#", ".#", "#."],
    "+": ["...", ".#.", "###", ".#.", "..."],
    "%": ["#.#", "..#", ".#.", "#..", "#.#"],
    "×": ["...", "#.#", ".#.", "#.#", "..."],
    "·": [".", ".", "#", ".", "."],
    "’": ["#", "#", ".", ".", "."],
    "\"": ["#.#", "#.#", "...", "...", "..."],
    "…": [".....", ".....", ".....", ".....", "#.#.#"],
    "&": [".#.", "#.#", ".#.", "#.#", ".##"],
    "<": ["..#", ".#.", "#..", ".#.", "..#"],
    ">": ["#..", ".#.", "..#", ".#.", "#.."],
    "=": ["...", "###", "...", "###", "..."],
    "_": ["...", "...", "...", "...", "###"],
})
ACC = {c: (b, k) for c, (b, k) in {
    "À": ("A", "grave"), "Á": ("A", "acute"), "È": ("E", "grave"), "É": ("E", "acute"),
    "Ì": ("I", "grave"), "Í": ("I", "acute"), "Ò": ("O", "grave"), "Ó": ("O", "acute"),
    "Ù": ("U", "grave"), "Ú": ("U", "acute")}.items()}
TOP = 2                 # rows above the capitals, for the accents
LINE = TOP + 5 + 2      # 9: one row under the baseline for , ; and one of leading
BASE = TOP + 5


def glyph(ch):
    if ch in G:
        a = np.array([[c == "#" for c in r] for r in G[ch]], bool)
        out = np.zeros((TOP + 6, a.shape[1]), bool)
        out[TOP:TOP + a.shape[0]] = a
        return out
    if ch in ACC:
        base, kind = ACC[ch]
        g = glyph(base).copy()
        if kind == "grave":
            g[0, 0] = True; g[1, 1] = True
        else:
            g[0, 2] = True; g[1, 1] = True
        return g
    return None


def main(out):
    chars = sorted(set(G) | set(ACC))
    lower = {c.lower(): c for c in chars if c.lower() != c}
    cells = [(ch, glyph(ch)) for ch in chars]
    pad = 1
    W = sum(g.shape[1] + pad for _, g in cells) + pad
    H = LINE + 2
    img = np.zeros((H, W, 4), np.uint8)
    x = pad
    info = {}
    for ch, g in cells:
        h, w = g.shape
        img[1:1 + h, x:x + w][g] = (255, 255, 255, 255)
        info[ch] = (x, 1, w, h)
        x += w + pad
    Image.fromarray(img, 'RGBA').save(os.path.join(out, 'woodcut3.png'))
    lines = ['info face="Woodcut3" size=%d bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1' % LINE,
             'common lineHeight=%d base=%d scaleW=%d scaleH=%d pages=1 packed=0' % (LINE, BASE, W, H),
             'page id=0 file="woodcut3.png"']
    entries = [(ord(ch), *info[ch]) for ch in info]
    entries += [(ord(lo), *info[up]) for lo, up in lower.items()]
    lines.append('chars count=%d' % len(entries))
    for cid, x, y, w, h in sorted(entries):
        lines.append('char id=%d x=%d y=%d width=%d height=%d xoffset=0 yoffset=0 xadvance=%d page=0 chnl=15' % (cid, x, y, w, h, w + 1))
    with open(os.path.join(out, 'woodcut3.fnt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(len(entries), 'glyphs')


if __name__ == '__main__':
    main(sys.argv[1])
