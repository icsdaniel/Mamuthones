"""The 'Controluce' app icon: the title's Mamuthone mask in profile, backlit by the bonfire, redrawn
by hand on a 32 x 32 grid (an automatic shrink of the title picture turned to mud)."""
import numpy as np

from motifs import K, C, R, G, B, NONE

N = 32
# per row: (hood's left edge, the face's front edge) - the profile faces right
PROFILE = {
    2: (10, 18), 3: (8, 20), 4: (7, 21), 5: (6, 22), 6: (5, 23), 7: (5, 23), 8: (4, 24),
    9: (4, 25), 10: (4, 23), 11: (4, 22), 12: (4, 22), 13: (4, 23), 14: (4, 24), 15: (4, 25),
    16: (4, 26), 17: (4, 27), 18: (4, 26), 19: (4, 23), 20: (4, 24), 21: (4, 22), 22: (4, 23),
    23: (4, 22), 24: (4, 21), 25: (4, 20), 26: (4, 19),
}
# the scarf's front edge: the mask's plane starts here
MASK_FROM = {5: 15, 6: 13, 7: 12, 8: 12, 9: 12, 10: 11, 11: 11, 12: 11, 13: 11, 14: 11, 15: 11,
             16: 11, 17: 11, 18: 11, 19: 11, 20: 12, 21: 12, 22: 12, 23: 13, 24: 13, 25: 14}

FLAMES = [  # (x, base y, height, half width, lean)
    (30, 31, 17, 3, 1.5), (26, 31, 24, 4, -2.0), (22, 31, 12, 3, 1.0),
]


def draw(fire=True):
    cv = np.full((N, N), K, np.uint8)
    yy, xx = np.mgrid[0:N, 0:N]
    if fire:
        import math
        def tongue(fx, by, h, w, lean, ink, shrink=0):
            for y in range(by - h, by + 1):
                t = (by - y) / h
                cx = fx + lean * math.sin(t * math.pi * 0.9) * t
                half = w * math.sin(min(1.0, (1 - t) * 1.6) * math.pi / 2) * (1 - t) ** 0.35 - shrink
                if half < 0:
                    continue
                cv[y, max(0, round(cx - half)):min(N, round(cx + half) + 1)] = ink
        for f in FLAMES:
            tongue(*f, ink=R)
        fx, by, h, w, lean = FLAMES[1]
        tongue(fx, by, int(h * 0.55), w - 1.5, lean * 0.5, C)
        # sparks
        for (x, y) in [(29, 4), (25, 6), (31, 9), (21, 3)]:
            cv[y, x] = R
    # hood + face
    for y, (l, f) in PROFILE.items():
        cv[y, l:f + 1] = B
        cv[y, l] = K                         # outer hood edge stays dark
    # hood folds
    for (x0, y0, y1) in [(6, 8, 25), (8, 5, 26)]:
        cv[y0:y1, x0] = K
    # groove between scarf and mask
    for y, x in MASK_FROM.items():
        cv[y, x] = K
    # rim light along the profile (the fire behind)
    for y, (l, f) in PROFILE.items():
        if y >= 3:
            cv[y, f] = C if y not in (10, 11, 19, 21) else G
    for y in (2,):
        cv[y, PROFILE[y][1]] = R
    # brow: a bright carved line, then the eye's black hollow under it
    cv[8, 14:24] = G
    cv[9, 21:25] = G
    cv[10, 15:22] = K
    cv[11, 17:22] = K
    cv[12, 19:21] = K
    cv[11, 16] = K
    # cheek / nose ridge light
    cv[13:17, 20] = G
    cv[17, 21:26] = G
    # nostril
    cv[18, 22:24] = K
    # mouth: an open dark slit with a lit lower lip
    cv[21, 15:22] = K
    cv[20, 16:21] = B
    cv[22, 16:21] = G
    # chin underside shadow and knot
    cv[25, 14:20] = K
    cv[26, 9:16] = B
    cv[27, 8:16] = K
    # red forehead mark (title picture)
    cv[5, 19] = R
    # fleece shoulders
    for y in range(27, N):
        cv[y, 0:max(0, 22 - (31 - y))] = K
    rng = np.random.default_rng(3)
    for y in range(27, N):
        for x in range(0, 22 - (31 - y)):
            if (x + y) % 3 == 0 and rng.random() < 0.6:
                cv[y, x] = B
    for (x, y) in [(2, 28), (5, 29), (9, 30), (13, 28), (16, 30), (19, 29)]:
        cv[y, x] = G
    return cv
