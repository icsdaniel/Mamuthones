"""Finds each Suno song's key from its audio and writes key_root (and key_mode) into its chart file.

The bells, chimes and hit sounds are tuned to key_root (Sound.set_key). The Suno songs all still had
the placeholder D (62), so the bells only sounded right in the songs that happen to be in D
(Daniele, 2026-12-06: "sometimes the bells are nice ... sometimes they are just bad").

Krumhansl-Schmuckler key profiles on a CQT chromagram of the whole song.
    python3 tools/audio/detect_keys.py [--write]
"""
import glob
import json
import os
import sys

import librosa
import numpy as np

MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "game")


def key_of(path):
    y, sr = librosa.load(path, sr=22050, mono=True)
    y = librosa.effects.harmonic(y)
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr).sum(axis=1)
    chroma = chroma / chroma.max()
    best = []
    for pc in range(12):
        for mode, prof in (("major", MAJOR), ("minor", MINOR)):
            r = np.corrcoef(chroma, np.roll(prof, pc))[0, 1]
            best.append((r, pc, mode))
    best.sort(reverse=True)
    return best[0], best[1], chroma


def main():
    write = "--write" in sys.argv
    for chart in sorted(glob.glob(os.path.join(ROOT, "data", "songs", "suno_*.json"))):
        d = json.load(open(chart))
        audio = os.path.join(ROOT, d["audio"].replace("res://", ""))
        (r, pc, mode), (r2, pc2, mode2), chroma = key_of(audio)
        print("%-26s %-2s %-5s r=%.2f   (next %-2s %-5s r=%.2f)   was %s" % (
            os.path.basename(chart), NAMES[pc], mode, r, NAMES[pc2], mode2, r2, NAMES[d.get("key_root", 60) % 12]))
        if r < 0.5 or r - r2 < 0.03:
            print("    unsure: key kept")
            continue
        if write:
            d["key_root"] = 60 + pc
            d["key_mode"] = mode
            text = json.dumps(d, indent=1, ensure_ascii=False)
            open(chart, "w").write(text + "\n")


if __name__ == "__main__":
    main()
