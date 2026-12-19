"""Hit tones (Daniele, 2026-12-06: "not loud music fx could be on everything that is hit by the
player"): a soft kalimba-like pluck at the lane's pitch in the song's key, played on every step and
hold the player hits, quiet enough to sit under the music.

  * steps/hit_{lane}_{pc}.wav for the even pitch classes 0, 2, .. 10 of the song's key_root (an odd
    key plays the one a semitone below at pitch_scale 2^(1/12), like the step tones).
Lanes are root, fifth and octave, an octave and a half above the step tones (D5 to C#6 for the
root), so they ring over the song's bass and drums instead of in them.

Run:  python3 tools/audio/sfx/hits.py
"""
from __future__ import annotations

import numpy as np

from dsp import SR, convolve_ir, db, fade, highpass, lowpass, make_ir, write_wav

LANE_INTERVALS = (0, 7, 12)


def base_midi(pc: int) -> int:
    """Lane-0 pitch for a key: D5 (74) up to C#6 (85)."""
    return 74 + (pc - 2) % 12


def mtof(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(lane: int, pc: int) -> np.ndarray:
    f = mtof(base_midi(pc) + LANE_INTERVALS[lane])
    dur = 0.42
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng([77, lane, pc])
    # a tine: a strong fundamental, a faint octave and the tine's inharmonic ping, all short
    out = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 0.16), (2.0, 0.18, 0.06), (5.4, 0.10, 0.012), (8.9, 0.04, 0.006)):
        fr = f * r
        if fr > 15000:
            continue
        out += a * np.sin(2 * np.pi * fr * t + rng.uniform(0, 6.28)) * np.exp(-t / d)
    out *= np.clip(t / 0.0025, 0, 1)   # a soft thumb, no click
    out = lowpass(out, 6500, 2)
    out = highpass(out, 180, 2)
    ir = make_ir(0.5, 0.5, np.random.default_rng(8), stereo=False,
                 early=[(0.011, 0.25), (0.019, 0.15)], bright=4500)
    out = out + convolve_ir(out, ir)[:n] * db(-14)
    return fade(out, 0.0005, 0.08)


def main() -> None:
    for lane in range(3):
        for pc in range(0, 12, 2):
            x = pluck(lane, pc)
            rms = np.sqrt(np.mean(x[: int(0.12 * SR)] ** 2))
            y = x * db(-20 - 1.5 * lane) / rms
            assert np.max(np.abs(y)) < db(-3), np.max(np.abs(y))
            write_wav(f"steps/hit_{lane}_{pc:02d}.wav", y)


if __name__ == "__main__":
    main()
