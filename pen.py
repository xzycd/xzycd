"""Lettering drawn with a broad nib, then rasterised to pixels.

Every theme shares these skeletons. The nib decides the voice: its width, edge, angle and
slant, and whether curves flow or break into the straight strokes of a blackletter hand.
"""

from functools import lru_cache
from math import atan2, ceil, cos, hypot, radians, sin
from typing import NamedTuple

BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
FINE = 4  # samples per pixel, each way
STEPS = 400


class Nib(NamedTuple):
    size: float  # pixels per x-height
    width: float = 2.4  # nib length, in tenths of an x-height
    edge: float = 0.7  # nib thickness, same unit
    angle: float = 35
    slant: float = 0
    broken: bool = False
    tracking: float = 1.6


# Baseline 0, x-height 10, ascender 15, descender -5. A repeated point is a corner.
GLYPHS = {
    "a": (7.4, "1 8.4,3.6 10,6.4 8.6,6.4 8.6,6.4 1.2,6.4 1.2,7.6 0", "6.4 6,2.4 5,0.9 2.6,2.6 0.1,6.4 2"),
    "b": (7.6, "1 15,1 0.6", "1 7.4,4 10,7 7.6,7 2.4,4 0,1 1.4"),
    "c": (6.6, "6.4 8.6,3.8 10,0.9 7.4,0.9 2.6,3.6 0,6.4 1.4"),
    "d": (7.6, "7 7.4,4 10,1 7.6,1 2.4,4 0,7 2.2", "7 15,7 15,7 1,7 1,8 0"),
    "e": (7, "1 5.2,6.6 6.2,6.4 8.8,4 10,0.9 7.4,0.9 2.6,3.8 0,6.6 1.6"),
    "g": (7.6, "7 7.6,4 10,1 7.6,1 3,4 0.6,7 3", "7 10,7 10,7 -2.4,4 -5,1.2 -3.8"),
    "h": (7.8, "1 15,1 0", "1 7,4.2 10,7 7.8,7 7.8,7 1,7 1,8 0"),
    "i": (2.8, "1 10,1 10,1 1,1 1,2 0", "0.9 13.7,1.3 13.3"),
    "k": (7.4, "1 15,1 0", "6.4 10,1.2 4.8", "2.8 6.2,5.8 1.2,7.4 0"),
    "l": (2.8, "1 15,1 15,1 1,1 1,2 0"),
    "m": (12.4, "1 10,1 0", "1 7.4,3.8 10,6.3 7.8,6.3 7.8,6.3 0", "6.3 7.4,9.1 10,11.6 7.8,11.6 7.8,11.6 1,11.6 1,12.6 0"),
    "n": (7.8, "1 10,1 0", "1 7,4.2 10,7 7.8,7 7.8,7 1,7 1,8 0"),
    "o": (7.8, "4 10,0.9 7.4,0.9 2.6,4 0,7.1 2.6,7.1 7.4,4 10"),
    "p": (7.6, "1 10,1 -5", "1 7.4,4 10,7 7.6,7 2.4,4 0,1 1.4"),
    "r": (5.6, "1 10,1 0", "1 7,3.6 10,5.8 9"),
    "s": (6.4, "5.9 8.8,3.6 10,1.2 8.2,3.6 5.2,5.9 2.4,3.4 0,0.8 1.3"),
    "t": (5.2, "2.2 13,2.2 13,2.2 1.4,3.6 0,5.2 1", "0 9.8,4.8 9.8"),
    "u": (7.8, "1 10,1 10,1 2.4,3.8 0,7 2.6", "7 10,7 10,7 1,7 1,8 0"),
    "x": (7.4, "0.8 10,2 9.4,5.8 0.8,7.2 0", "6.9 10,0.6 0"),
    "y": (7.6, "1 10,1 10,1 3,3.8 0.6,7 3", "7 10,7 10,7 -1.6,4.6 -5,1.4 -4.2"),
    "z": (7, "0.8 9.8,6.6 9.8", "6.6 9.8,0.6 0.2", "0.6 0.2,6.8 0.2"),
    "q": (7.6, "7 7.6,4 10,1 7.6,1 3,4 0.6,7 3", "7 10,7 10,7 -5,7 -5,8.6 -4.2"),
    "C": (9, "8.4 11.8,5.6 14,2.4 12.4,1 7,2.4 1.6,5.4 0,8.6 2"),
    "I": (3, "1.4 14,1.4 0"),
    "P": (8, "1 0,1 14,1 14,4.8 14,7.4 12,7.4 9.6,4.8 7.4,1.2 7.4"),
    "R": (8.4, "1 0,1 14,1 14,4.8 14,7.4 12,7.4 9.8,4.8 7.6,1.2 7.6", "4.4 7.6,7.8 0"),
    "0": (8.4, "4.2 14,1 10.8,1 3.2,4.2 0,7.4 3.2,7.4 10.8,4.2 14"),
    "1": (5, "0.8 11.4,3 14,3 14,3 0"),
    "2": (8, "1 11.4,4 14,7 11.2,5.6 6.6,0.8 0.3", "0.8 0.3,7.4 0.3"),
    "3": (7.8, "1.2 12.4,4 14,6.6 11.2,3.6 7.6", "3.6 7.6,7 4.2,4 0,0.8 1.6"),
    "4": (8.4, "5.4 14,0.6 4.2", "0.6 4.2,7.8 4.2", "5.9 8.4,5.9 0"),
    "5": (7.8, "6.6 13.8,1.6 13.8", "1.6 13.8,1.3 7.8", "1.3 7.8,4 8.8,7 5.4,5.6 1,3 0,0.8 1.2"),
    "6": (8, "6.4 13,3.6 12.4,1 6.6,1 3,4 0,7 3,6.8 6.6,4 8.4,1.2 5.6"),
    "7": (7.4, "0.8 13.7,6.8 13.7", "6.8 13.7,2.6 0"),
    "8": (8, "4 7.6,1.4 9.6,1.4 12.2,4 14,6.6 12.2,6.6 9.6,4 7.6,1 5.6,1 2,4 0,7 2,7 5.6,4 7.6"),
    "9": (8, "6.8 8.4,4 5.6,1 8.4,1 11,4 14,7 11,7 7.4,4.4 1.6,1.6 1"),
    ",": (2.8, "1.4 0.8,0.6 -2.4"),
    ".": (2.6, "0.9 0.5,1.3 0.2"),
    " ": (3.6,),
    "↗": (9.4, "0 0,8.4 8.4", "3 8.4,8.4 8.4", "8.4 8.4,8.4 3"),
}


def curve(points, broken):
    """Walk a stroke in small steps: Catmull-Rom through its points, or straight between them."""
    if broken or len(points) == 2:
        return [
            (a[0] + (b[0] - a[0]) * i / STEPS, a[1] + (b[1] - a[1]) * i / STEPS)
            for a, b in zip(points, points[1:])
            for i in range(STEPS + 1)
        ]
    closed = points[0] == points[-1]
    ends = (points[-2], points[1]) if closed else (points[0], points[-1])
    p, walk = [ends[0], *points, ends[1]], []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        if b == c:
            continue
        for k in range(STEPS + 1):
            t = k / STEPS
            walk.append(
                tuple(
                    0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t**3)
                    for o, q, r, s in zip(a, b, c, d)
                )
            )
    return walk


@lru_cache(None)
def ink(char, nib):
    """Pixels covered by one letter, with y growing downwards from the baseline."""
    width, *strokes = GLYPHS[char]
    return trace(tuple(strokes), nib), width * nib.size / 10


@lru_cache(None)
def trace(strokes, nib):
    """Pixels covered by any skeleton written in the GLYPHS notation."""
    unit = nib.size / 10
    grid = unit * FINE
    ax, ay = cos(radians(nib.angle)), sin(radians(nib.angle))
    lean = sin(radians(nib.slant))
    long, short = nib.width * grid / 2, max(0.75, nib.edge * grid / 2)
    reach = ceil(long + short)
    tip = [
        (i, j)
        for i in range(-reach, reach + 1)
        for j in range(-reach, reach + 1)
        if abs(i * ax - j * ay) <= long and abs(i * ay + j * ax) <= short
    ]
    centres = set()
    for stroke in strokes:
        points = [tuple(map(float, p.split())) for p in stroke.split(",")]
        for x, y in curve(points, nib.broken):
            centres.add((round((x + y * lean) * grid), round(-y * grid)))
    cover = {}
    for i, j in {(x + i, y + j) for x, y in centres for i, j in tip}:
        key = i // FINE, j // FINE
        cover[key] = cover.get(key, 0) + 1
    return frozenset(p for p, n in cover.items() if n * 2 >= FINE * FINE)


def bayer(x, y):
    """Ordered dither threshold for a pixel, from 0 up to but not including 1."""
    return BAYER[(y % 4) * 4 + x % 4] / 16


def runs(points):
    """Merge horizontal neighbours so the path stays small."""
    path, points, i = [], sorted(points, key=lambda p: (p[1], p[0])), 0
    while i < len(points):
        (x, y), n = points[i], 1
        while i + n < len(points) and points[i + n] == (x + n, y):
            n += 1
        path.append(f"M{x} {y}h{n}v1h-{n}Z")
        i += n
    return "".join(path)


def strokes(points):
    """The same runs as one relative path to be stroked, about half the size of runs."""
    path, at, points, i = [], None, sorted(points, key=lambda p: (p[1], p[0])), 0
    while i < len(points):
        (x, y), n = points[i], 1
        while i + n < len(points) and points[i + n] == (x + n, y):
            n += 1
        path.append(f"M{x} {y + 0.5}h{n}" if at is None else f"m{x - at[0]} {y - at[1]}h{n}")
        at, i = (x + n, y), i + n
    return "".join(path)


def letters(text, nib):
    """The pixels of a line of lettering and its width."""
    at, points = 0.0, set()
    for char in text:
        cells, width = ink(char, nib)
        points |= {(x + round(at), y) for x, y in cells}
        at += width + nib.tracking * nib.size / 10
    return points, round(at - nib.tracking * nib.size / 10)


def write(text, nib):
    """Return the path of a line of lettering and its width, both in pixels."""
    points, width = letters(text, nib)
    return runs(points), width


# One inherited frame index keeps poses exclusive even when a tap changes speed mid-stride.
POSE = ".f{opacity:calc(1 - max(var(--pose,0) - var(--i), var(--i) - var(--pose,0)))}"


def cycle(name, frames):
    keys = "".join(f"{i * 100 / frames:g}%{{--pose:{i}}}" for i in range(frames))
    return f"@keyframes {name}{{{keys}100%{{--pose:0}}}}"


SCALE = 4  # path units per pixel, so coordinates stay whole numbers


def simplify(points, tolerance):
    """Douglas-Peucker without recursion, splitting long stretches so each scan stays short."""
    keep, stack = {0, len(points) - 1}, [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        (ax, ay), (bx, by) = points[a], points[b]
        dx, dy = bx - ax, by - ay
        norm = hypot(dx, dy) or 1
        far, at = -1.0, a
        for i in range(a + 1, b):
            px, py = points[i]
            d = abs(dx * (py - ay) - dy * (px - ax))
            if d > far:
                far, at = d, i
        if far / norm <= tolerance:
            if b - a <= 400:
                continue
            at = (a + b) // 2
        keep.add(at)
        stack += [(a, at), (at, b)]
    return [points[i] for i in sorted(keep)]


def encode(points):
    """A closed relative path in whole path units."""
    q = [(round(x * SCALE), round(y * SCALE)) for x, y in points]
    out, (px, py) = f"M{q[0][0]} {q[0][1]}l", q[0]
    for x, y in q[1:]:
        if (x, y) != (px, py):
            for v in (x - px, y - py):
                out += str(v) if v < 0 or out[-1] == "l" else f" {v}"
            px, py = x, y
    return out + "z"


def ribbon(points, widths, tolerance):
    """The inked area of a line of varying width: out along one edge and back along the other."""
    left, right, n = [], [], len(points)
    for i, ((x, y), w) in enumerate(zip(points, widths)):
        (ax, ay), (bx, by) = points[max(i - 1, 0)], points[min(i + 1, n - 1)]
        dx, dy = bx - ax, by - ay
        norm = hypot(dx, dy) or 1
        nx, ny = dy / norm * w / 2, -dx / norm * w / 2
        left.append((x - nx, y - ny))
        right.append((x + nx, y + ny))
    return encode(simplify(left, tolerance) + simplify(right, tolerance)[::-1])


def engrave(text, nib, joined=True):
    """One swelling line through every letter, as a path in path units, and its width in pixels.

    Downstrokes swell and upstrokes stay hairlines, as a pointed pen or a graver would cut them.
    """
    unit, lean = nib.size / 10, sin(radians(nib.slant))
    axis, at, lines, line, last = radians(nib.angle), 0.0, [], [], None
    for char in text:
        width, *strokes = GLYPHS[char]
        for k, stroke in enumerate(strokes):
            skeleton = [tuple(map(float, p.split())) for p in stroke.split(",")]
            walk = curve(skeleton, nib.broken)
            walk = [((at + u + v * lean) * unit, -v * unit) for u, v in walk[:: max(1, len(walk) // 160)] + walk[-1:]]
            bridge = last is not None and k == 0 and skeleton[0][0] < 2.5
            if line and not bridge:
                lines.append(line)
                line = []
            if bridge:
                (ax, ay), (bx, by) = last, walk[0]
                cx = ax + (bx - ax) * 0.75
                steps = max(3, int(hypot(bx - ax, by - ay) / 2))
                for s in range(1, steps):
                    t = s / steps
                    point = ((1 - t) ** 2 * ax + 2 * t * (1 - t) * cx + t * t * bx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * ay + t * t * by)
                    line.append((point, nib.edge * unit))
            for i, (px, py) in enumerate(walk):
                qx, qy = walk[i + 1] if i < len(walk) - 1 else (2 * px - walk[i - 1][0], 2 * py - walk[i - 1][1])
                turn = atan2(qy - py, qx - px)
                down = 1 if qy > py else 0.38
                line.append(((px, py), unit * (nib.edge + nib.width * down * abs(sin(turn - axis)))))
        end = skeleton[-1]
        # A letter joins the next only when it leaves from the baseline on its right, as a written hand does.
        last = walk[-1] if joined and strokes and end[1] <= 2.5 and end[0] >= 0.55 * width and char != "c" else None
        at += width + nib.tracking
    lines.append(line)
    path = "".join(ribbon([p for p, _ in l], [w for _, w in l], 0.12) for l in lines if len(l) > 1)
    return path, (at - nib.tracking) * unit
