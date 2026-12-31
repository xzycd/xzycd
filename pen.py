"""Lettering drawn with a broad nib, then rasterised to pixels.

Every theme shares these skeletons. The nib decides the voice: its width, edge, angle and
slant, and whether curves flow or break into the straight strokes of a blackletter hand.
"""

from functools import lru_cache
from math import ceil, cos, radians, sin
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
