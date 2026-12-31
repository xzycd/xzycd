"""Engrave the skull: ruled lines that bend over its depth and swell with its light.

Needs Pillow and NumPy, so it runs by hand when the picture changes, never during the build.
python3 art/engrave.py  (reads art/skull.webp and art/skull-depth.webp, writes art/skull.json)
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
HEIGHT = 700  # units, before a layout scales it
FINE = 4  # samples per unit down a column
STEP = 1  # units between samples along a line
BEND = 46  # units a line climbs from the background to the highest bone
SOCKET = (158, 288, 50, 48)  # centre and radii of the eye socket


def load(name, blur=0):
    image = Image.open(HERE / name).convert("L")
    width = round(image.width * HEIGHT / image.height)
    if blur:
        image = image.filter(ImageFilter.GaussianBlur(blur))
    image = image.resize((width // STEP, HEIGHT * FINE), Image.LANCZOS)
    return np.asarray(image, dtype=float) / 255


def simplify(points, slack):
    """Ramer-Douglas-Peucker without recursion."""
    keep, stack = {0, len(points) - 1}, [(0, len(points) - 1)]
    p = np.asarray(points)
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        along = p[b] - p[a]
        off = np.abs(np.cross(np.append(along, 0), np.c_[p[a + 1 : b] - p[a], np.zeros(b - a - 1)])[:, 2])
        k = int(off.argmax())
        if off[k] > slack * max(1e-9, np.hypot(*along)):
            keep.add(a + 1 + k)
            stack += [(a, a + 1 + k), (a + 1 + k, b)]
    return [points[i] for i in sorted(keep)]


def number(value):
    return f"{value:.1f}".rstrip("0").rstrip(".").replace("-0.", "-.") if abs(value) >= 0.05 else "0"


def outline(top, bottom):
    """A swelling line as one closed shape, in relative coordinates."""
    points = simplify(top, 0.24) + simplify(bottom, 0.24)[::-1]
    points = [(round(x, 1), round(y, 1)) for x, y in points]
    path, at = f"M{number(points[0][0])} {number(points[0][1])}l", points[0]
    steps = []
    for x, y in points[1:]:
        steps.append(f"{number(x - at[0])} {number(y - at[1])}")
        at = x, y
    return path + " ".join(steps).replace(" -", "-") + "z"


def rule(tone, depth, inside, pitch):
    """Follow each line across the relief, broken wherever the picture is too dark to hold ink."""
    rows, columns = tone.shape
    y = np.arange(rows)[:, None] / FINE
    level = np.maximum.accumulate(y + BEND * depth, axis=0) / pitch
    paths = []
    for n in range(1, int(level.max()) + 1):
        row = (level >= n).argmax(axis=0)
        reached = level[-1] >= n
        top, bottom = [], []

        def finish():
            if len(top) > 4:
                (x0, a0), (x1, a1) = top[0], top[-1]
                m0, m1 = (a0 + bottom[0][1]) / 2, (a1 + bottom[-1][1]) / 2
                paths.append(outline([(x0 - 2, m0), *top, (x1 + 2, m1)], bottom))
            top.clear()
            bottom.clear()

        for i in range(columns + 1):
            weight = 0
            if i < columns and reached[i] and inside[row[i], i]:
                j = row[i]
                near = level[min(rows - 1, j + 6), i] - level[max(0, j - 6), i]
                gap = min(pitch * 1.5, 12 / FINE / max(near, 1e-6))
                weight = gap * tone[j, i]
            if top and i < columns and abs(row[i] - row[i - 1]) > 2.6 * FINE * STEP:
                finish()
            if weight > 0.45:
                x, at = i * STEP, row[i] / FINE
                top.append((x, at - weight / 2))
                bottom.append((x, at + weight / 2))
            elif top:
                finish()
    return paths


def main():
    light, depth = load("skull.webp", 1.6), load("skull-depth.webp", 5)
    solid = load("skull-depth.webp") > 0.07
    shine = lambda image, power: np.clip((image - 0.1) / 0.76, 0, 1) ** power
    # Local contrast at two scales, so sutures and tooth edges survive the ruling.
    fine, broad = (shine(light, 1.3) - shine(load("skull.webp", blur), 1.3) for blur in (5, 18))
    rows, columns = light.shape
    y, x = np.mgrid[0:rows, 0:columns]
    away = np.clip((x * STEP - 330) / 270, 0, 1) ** 1.4 * 0.34  # the back of the head turns from the light
    tone = np.clip(shine(light, 2) * (0.84 - away) + 1.4 * fine + 0.6 * broad + 0.02, 0, 0.84)
    tone = sum(np.roll(tone, k, axis=1) for k in range(-3, 4)) / 7  # a burin can't twitch
    cx, cy, rx, ry = SOCKET
    reach = np.hypot((x * STEP - cx) / rx, (y / FINE - cy) / ry)
    glow = np.clip(1.05 - reach, 0, 1) ** 0.8 * 0.95
    data = {"width": columns * STEP}
    for name, pitch in (("wide", 5.2), ("narrow", 7.4)):
        bone = rule(tone, depth, solid, pitch)
        eye = rule(glow, depth, (reach < 1) & solid, pitch)
        data[name] = {"bone": "".join(bone), "eye": "".join(eye)}
        print(f"{name}: {len(bone)} lines, {len(data[name]['bone']) // 1000} KB, {data['width']} x {HEIGHT}")
    (HERE / "skull.json").write_text(json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    main()
