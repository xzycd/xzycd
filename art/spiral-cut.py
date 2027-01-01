"""Cut the portrait as one spiral line, after Claude Mellan's 1649 Sudarium: it starts at the nose and
winds out to the edge, and its width alone carries the light of art/self.webp.

Needs Pillow and NumPy, so it runs by hand when the picture changes, never during the build.
python3 art/spiral-cut.py  (reads art/self.webp, writes art/spiral.json)
"""

import json
from math import pi
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from spiral import SCALE, ribbon
SIDE = 900
NOSE = (486.0, 276.0)


def grab(image, blur=0):
    return np.asarray(image.filter(ImageFilter.GaussianBlur(blur)) if blur else image, dtype=float) / 255


def light():
    """How much of each point the line should cover: the photo, with the skin smoothed and the hair lifted."""
    source = Image.open(HERE / "self.webp").convert("RGBA")
    grey, alpha = source.convert("L"), source.getchannel("A")
    tone = lambda blur: np.clip(grab(grey, blur) / 0.66, 0, 1)
    y, x = np.mgrid[0:SIDE, 0:SIDE].astype(float)
    face = np.exp(-((((x - 500) / 120) ** 2 + ((y - 262) / 105) ** 2) ** 2))
    fine, soft = tone(1.0), tone(3.2)
    edges = np.abs(fine - soft)
    # Skin takes the soft tone where it is lit and even; features keep the fine one.
    smooth = np.clip((soft - 0.35) / 0.3, 0, 1) * np.clip(1 - edges / 0.08, 0, 1)
    level = fine * (1 - smooth) + soft * smooth
    level += (0.6 + 2.2 * face) * (level - tone(6)) + (0.35 + 0.5 * face) * (tone(12) - tone(50))
    level = np.clip(level, 0, 1) ** (1.1 + 0.45 * face)
    solid = np.clip((grab(alpha, 1.5) - 0.2) / 0.5, 0, 1)
    # The hair is nearly black on black, so its own strands are stretched until they show as a sheen.
    dark = np.clip(1 - tone(4) / 0.22, 0, 1) * np.clip((grab(alpha, 8) - 0.3) / 0.4, 0, 1)
    sheen = np.clip(0.14 + 3.6 * (tone(1.2) - tone(9)) + 1.6 * tone(2), 0.08, 0.5)
    level = np.maximum(level, dark * sheen) * solid
    # The jacket is the brightest thing in the photo, so it is dimmed a little to leave the face in front.
    near = np.exp(-(((x - 490) / 210) ** 2 + ((y - 270) / 190) ** 2))
    level *= (0.62 + 0.38 * near) * np.clip((SIDE - 4 - y) / 140, 0, 1)
    return level, grab(alpha, 5) > 0.04


def pitch(r):
    """Gap between neighbouring turns in picture pixels: finest on the face, opening out over the jacket."""
    return np.interp(r, (0, 30, 120, 260, 480, 800), (1.6, 1.9, 2.5, 4.0, 5.6, 6.6))


def walk(level, figure):
    """Points along the spiral, with the width of the line at each."""
    reach = max(np.hypot(cx - NOSE[0], cy - NOSE[1]) for cx in (0, SIDE) for cy in (0, SIDE)) + 8
    theta, r, out = 0.0, 0.6, []
    while r < reach:
        out.append((theta, r))
        step = 0.35 / max(r, 1.5)
        theta += step
        r += pitch(r) * step / (2 * pi)
    theta, r = np.array(out).T
    x, y = NOSE[0] + r * np.cos(theta), NOSE[1] + r * np.sin(theta)
    kernel = np.exp(-np.arange(-2, 3) ** 2 / (2 * 0.7**2))
    kernel /= kernel.sum()
    blurred = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, level, kernel, "same"), kernel, "same")
    xi, yi = np.clip(x, 0, SIDE - 1.001), np.clip(y, 0, SIDE - 1.001)
    x0, y0 = xi.astype(int), yi.astype(int)
    inside = (x >= 0) & (x <= SIDE - 1) & (y >= 0) & (y <= SIDE - 1) & figure[y0, x0]
    fx, fy = xi - x0, yi - y0
    value = (
        blurred[y0, x0] * (1 - fx) * (1 - fy)
        + blurred[y0, x0 + 1] * fx * (1 - fy)
        + blurred[y0 + 1, x0] * (1 - fx) * fy
        + blurred[y0 + 1, x0 + 1] * fx * fy
    )
    p = pitch(r)
    hair = np.minimum(0.32, 0.14 * p)
    width = np.clip(hair + (0.9 * p - hair) * value**0.9, hair, 0.9 * p)
    width = np.convolve(width, np.ones(5) / 5, "same")
    return x, y, theta, r, width, inside


def band(x, y, width, tolerance):
    return ribbon(list(zip(x.tolist(), y.tolist())), width.tolist(), tolerance)


def main():
    x, y, theta, r, width, inside = walk(*light())
    turn = theta / (2 * pi)
    pieces, start = [], 0
    # Each piece appears at once and every appearance redraws the whole picture, so the face gets three turns
    # at a time and the jacket five.
    while start < turn[-1]:
        step = 3 if np.interp(start, turn, r) < 125 else 5
        sel = (turn >= start) & (turn < start + step + 0.002)
        start += step
        runs, d = np.flatnonzero(np.diff(np.concatenate([[0], (sel & inside).astype(int), [0]]))).reshape(-1, 2), ""
        for a, b in runs:
            if b - a > 2:
                d += band(x[a:b], y[a:b], width[a:b], 0.16 if r[a] < 140 else 0.22 if r[a] < 320 else 0.3)
        pieces.append({"r": round(float(r[sel][0]), 1), "d": d})
    data = {"side": SIDE, "scale": SCALE, "nose": NOSE, "reach": round(float(r[-1]), 1), "pieces": pieces}
    (HERE / "spiral.json").write_text(json.dumps(data, separators=(",", ":")))
    print(len(pieces), "pieces", round(turn[-1]), "turns", sum(len(p["d"]) for p in pieces) // 1000, "kB")


if __name__ == "__main__":
    main()
