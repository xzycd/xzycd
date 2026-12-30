"""A death's-head moth whose wing patches are the last year of contributions."""

from functools import lru_cache
from math import atan2, cos, floor, hypot, pi, sin
from random import Random

from pen import Nib, letters, runs, write

BONE = "#fff4e6"
EMBER = "#ff8700"
ASH = "#80766a"
SILVER = "#c4b8a8"
RUST = "#a34f08"
DUSK = ("#14100d", "#1f1813", "#2d231b", "#433426")
LIT = (ASH, SILVER, BONE, EMBER)
DIM = {ASH: "#574d43", SILVER: "#968a7c", BONE: "#d9ccba", EMBER: RUST}
SPLIT = 26
COLUMNS = 80
VEINS = 42
FINE = 2  # pixels per unit of the wing outlines below

# Root line, outer margin (as a quadratic) and how far the leading edge bows.
FORE = (((4, 25), (5, 32)), ((109, 5), (103, 33), (76, 54)), 10)
HIND = (((4, 33), (4, 43)), ((76, 50), (74, 84), (26, 91)), 5)


def surface(shape, u, v):
    (top, bottom), (a, b, c), bow = shape
    k = 1 - v
    ox, oy = (k * k * p + 2 * k * v * q + v * v * r for p, q, r in zip(a, b, c))
    scallop = 1 - 0.022 * (1 - abs(sin(7 * pi * v)))
    rx, ry = top[0] + (bottom[0] - top[0]) * v, top[1] + (bottom[1] - top[1]) * v
    lift = bow * sin(pi * u) * (1 - 1.5 * v)
    return (rx + (ox - rx) * u * scallop) * FINE, (ry + (oy - ry) * u * scallop - lift) * FINE


def raster(shape):
    """Find where on the wing each pixel sits: u runs root to margin, v across the veins."""
    hits = {}
    for i in range(520):
        u = (i + 0.5) / 520
        for j in range(300):
            v = (j + 0.5) / 300
            x, y = surface(shape, u, v)
            cell = int(x), int(y)
            miss = abs(x - cell[0] - 0.5) + abs(y - cell[1] - 0.5)
            if cell not in hits or miss < hits[cell][0]:
                hits[cell] = miss, u, v
    return {cell: (u, v) for cell, (_, u, v) in hits.items()}


def shade(count, x, y, u, v, band, rib):
    """Colour one pixel. Rib is the distance to the nearest vein, band the place within a week."""
    checker = (x + y) % 2
    if rib < 0.55:
        return "#000000"
    if u > 0.972:
        return SILVER if int(v * 42) % 2 else DUSK[1]
    if count:
        tone = LIT[(count > 2) + (count > 6) + (count > 14)]
        worn = band < 0.16 or rib < 1.3 or (band < 0.36 and checker)
        return DIM[tone] if worn else tone
    if v < 0.025 and checker:
        return DUSK[3]
    wave = sin(u * 17 + 2.2 * sin(v * 5)) + 0.5 * sin(v * 9 - u * 6) + 0.25 * sin(v * 95)
    level = (wave + 1.75) * 0.95 + (0.5 if checker else 0) + (0.5 if u > 0.9 else 0)
    return DUSK[max(0, min(3, int(level)))]


def hidden():
    """How far down the hindwing the forewing reaches at each step of u, smoothed."""
    fore = {(int(x), int(y)) for i in range(400) for j in range(400) for x, y in [surface(FORE, i / 400, j / 400)]}
    reach = []
    for i in range(COLUMNS):
        v = 0
        while v < 0.5 and tuple(map(int, surface(HIND, i / COLUMNS, v))) in fore:
            v += 0.004
        reach.append(v)
    near = lambda i: reach[max(0, i - 4) : i + 5]
    return [sum(near(i)) / len(near(i)) for i in range(COLUMNS)]


def emerge(pixels):
    """Where each vein leaves the body, as a share of its length, smoothed from vein to vein."""
    trunk = {(x, y) for cells in body().values() for x, y in cells if abs(x) < 24}
    out = [0] * VEINS
    for (x, y), (u, v) in pixels.items():
        if (x, y) in trunk or (-x - 1, y) in trunk:
            k = min(VEINS - 1, int(v * VEINS))
            out[k] = max(out[k], u)
    near = lambda k: out[max(0, k - 2) : k + 3]
    return [sum(near(k)) / len(near(k)) for k in range(VEINS)]


def wing(days):
    first = min(days)
    first = first.toordinal() - (first.weekday() + 1) % 7
    grid = {divmod(day.toordinal() - first, 7): count for day, count in days.items()}
    recent = max(week for week, _ in grid) + 1 - SPLIT
    fore, hind, covered = raster(FORE), raster(HIND), hidden()
    for cell, (u, v) in list(hind.items()):
        top = covered[int(u * COLUMNS)]
        hind[cell] = u, max(0, (v - top) / (1 - top))
        if cell in fore:
            del hind[cell]
    groups = {}
    for shape, pixels, start, weeks in ((HIND, hind, 0, SPLIT), (FORE, fore, SPLIT, recent)):
        roots = emerge(pixels)
        for (x, y), (u, v) in pixels.items():
            top, bottom = surface(shape, u, 0 if start else covered[int(u * COLUMNS)]), surface(shape, u, 1)
            chord = hypot(top[0] - bottom[0], top[1] - bottom[1])
            edge = v * 7 - round(v * 7)
            rib = abs(edge) / 7 * chord if chord > 24 and 0.05 < v < 0.95 else 9
            root = roots[min(VEINS - 1, int(v * VEINS))]
            along = min(0.9999, max(0, u - root) / (0.972 - root)) ** 0.86 * weeks
            week, weekday = start + int(along), min(6, int(v * 7))
            color = shade(grid.get((week, weekday), 0), x, y, u, v, along % 1, rib)
            groups.setdefault(week, {}).setdefault(color, []).append((x, y))
    return "".join(
        f'<g class="week" style="--w:{week}">{fill(tones)}</g>'
        for week, tones in sorted(groups.items())
    )


def fill(tones):
    return "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in sorted(tones.items()) if c != "#000000")


def skull(x, y):
    """Tone of the mark on the thorax at a point measured from its centre, or None outside it."""
    dome = (x / 9.6) ** 2 + ((y + 3.4) / 9) ** 2
    cheek = (x / 7.4) ** 2 + ((y - 3) / 5.6) ** 2
    jaw = abs(x) < 5.4 - max(0, y - 9) * 0.55 and 4 < y < 13.4
    if min(dome, cheek) > 1 and not jaw:
        return None
    side = abs(x)
    socket = ((side - 4.3) / 3.1) ** 2 + ((y - 0.2 + (side - 4.3) * 0.22) / 2.9) ** 2
    if socket < 1:
        return "#000000" if socket < 0.62 or x < 0 else "#2d231b"
    if y > 3.2 and side < (y - 2.6) * 0.62 and y < 6.4:
        return "#000000"
    if y > 8 and (int(side + 0.5) % 2 == 0 or 10 < y < 11):
        return "#1f1813"
    if x > 1 and abs(x - 3.4 - sin(y * 1.3)) < 0.5 and y < -6:
        return ASH
    fall = x * 0.075 + y * 0.03 + max(0, dome - 0.55) * (0.9 if x > 0 else 0.35)
    if fall > 0.72:
        return ASH
    if fall > 0.42:
        return SILVER
    return BONE


@lru_cache(None)
def body():
    """Every pixel of the thorax, abdomen, antennae and eyes, by colour."""
    rng = Random(7)
    points = {}

    def put(x, y, color):
        points[floor(x), floor(y)] = color

    for y in range(88, 172):
        t = (y - 88) / 84
        half = 13.4 * (1 - t**2.4) ** 0.62 + 0.8 * sin(y * 0.9)
        for x in range(-15, 15):
            side = abs(x + 0.5)
            if side > half:
                continue
            ring = (y - 88 + (side / 13) ** 2 * 5) % 13.5
            if ring < 3.6:
                color = DUSK[2] if ring > 2.6 and (x + y) % 2 else "#0d0a08"
            elif side < 2.2:
                color = "#3d4148" if (x + y) % 2 else "#23262b"
            else:
                worn = side / half + (0.25 if ring > 11 else 0) + (x > 0) * 0.12
                color = EMBER if worn < 0.72 or (worn < 0.95 and (x + y) % 2) else RUST
            put(x, y, color)
    # Fur: short hairs combed out from the middle of the thorax.
    for _ in range(2600):
        a, r = rng.uniform(-pi, pi), rng.random() ** 0.5
        x, y = 18.5 * r * cos(a), 63 + 25 * r * sin(a)
        lean = atan2(y - 40, x * 1.6)
        light = 1.6 - r * 0.9 + rng.uniform(-0.8, 0.8) - (0.5 if x > 0 else 0)
        color = DUSK[max(0, min(3, int(light * 1.6)))]
        if r > 0.86 and rng.random() < 0.3:
            color = ASH
        for k in range(5):
            put(x + cos(lean) * k, y + sin(lean) * k, color)
    for y in range(-14, 15):
        for x in range(-11, 11):
            tone = skull(x + 0.5, y + 0.5)
            if tone:
                put(x, y + 62, tone)
    for side in (-1, 1):
        for k in range(90):
            t = k / 89
            x, y = 5 + 37 * t**0.82, 38 - 34 * t + 9 * t * t
            put(side * x, y, BONE)
            if t < 0.85:
                put(side * x, y + 1, SILVER)
            if k % 4 == 0 and 0.1 < t < 0.92:
                for j in range(1, 4):
                    put(side * (x + j * 0.35), y + 1 + j, ASH)
        for i in range(-3, 4):
            for j in range(-3, 4):
                if i * i + j * j < 11:
                    put(side * 6.5 + i, 41 + j, BONE if (i, j) == (-1, -2) else EMBER if j < 1 else RUST)
    tones = {}
    for point, color in points.items():
        tones.setdefault(color, []).append(point)
    return tones


def moth(days):
    trunk = "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in sorted(body().items()))
    return (
        f'<defs><g id="wing">{wing(days)}</g></defs>'
        '<g class="beat"><use xlink:href="#wing"/></g>'
        '<g transform="scale(-1 1)"><g class="beat"><use xlink:href="#wing"/></g></g>'
        f'<g class="breath">{trunk}</g>'
    )


TEXTURA = Nib(26, 2.9, 0.55, 42, 0, True, 1.0)
HAND = Nib(10, 1.9, 0.8, 35, 0, False, 1.7)
NAME = Nib(11, 3, 0.6, 42, 0, True, 1.2)
ARROW = Nib(12, 2, 0.9, 42)


def line(text, nib, unit, x, y, color, right=False):
    path, width = write(text, nib)
    left = x - width * unit if right else x
    return f'<path fill="{color}" transform="translate({left:g} {y:g}) scale({unit})" d="{path}"/>'


def scene(svg, total, days, narrow):
    width, height = (1000, 830) if narrow else (1672, 760)
    place = "translate(500 30) scale(2.15)" if narrow else "translate(836 6) scale(3.5)"
    count = f"{total:,}"
    if narrow:
        unit, left, right, base, small = 4.4, 56, 944, 630, 3.6
    else:
        unit, left, right, base, small = 3.5, 84, 1588, 704, 3
    label = "contributions in the past year"
    room = 82 if narrow else 72  # pixels between the count's right edge and the handle or wing
    numerals = TEXTURA._replace(size=26 * min(1, room / letters(count, TEXTURA)[1]))
    type_ = line("xzycd", TEXTURA._replace(size=26 if narrow else 22), unit, left, base, BONE)
    type_ += line(count, numerals, unit, right, base - (0 if narrow else 114 + 18 * (total > 999)), EMBER, True)
    if narrow:
        type_ += line(label, HAND, small, right, base + 140, SILVER, True)
    else:
        type_ += line("contributions", HAND, small, right, base - 50, SILVER, True)
        type_ += line("in the past year", HAND, small, right, base, ASH, True)
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, one wing patch for each day.",
        f'<g shape-rendering="crispEdges"><g transform="{place}">{moth(days)}</g>{type_}</g>',
        CSS,
    )


def row(svg, name, text, narrow):
    width, height = (1000, 200) if narrow else (1672, 128)
    if narrow:
        parts = line(name, NAME, 4.4, 56, 82, BONE) + line(text, HAND, 3, 56, 160, SILVER)
        parts += line("↗", ARROW, 4.4, 944, 82, EMBER, True)
    else:
        parts = line(name, NAME, 3.5, 84, 78, BONE) + line(text, HAND, 3, 640, 78, SILVER)
        parts += line("↗", ARROW, 3.5, 1588, 78, EMBER, True)
    return svg(width, height, f"{name}. {text}", f'<g shape-rendering="crispEdges">{parts}</g>')


def render(svg, total, days, projects, narrow):
    files = {"cat": scene(svg, total, days, narrow)}
    files.update({name: row(svg, name, text, narrow) for name, text in projects.items()})
    return files


CSS = """
.week{animation:settle .45s steps(4) backwards,shade 12s step-end infinite;
animation-delay:calc(var(--w)*32ms),calc(4s + var(--w)*48ms)}
@keyframes settle{from{opacity:.2;transform:translate(14px,-8px)}}
@keyframes shade{0%{opacity:.5}2.4%,100%{opacity:1}}
.beat{animation:beat 6s steps(6) infinite}
@keyframes beat{0%,62%,78%,94%,100%{transform:none}
70%{transform:scaleX(.84) skewY(-2deg)}86%{transform:scaleX(.9) skewY(-1deg)}}
.breath{animation:breath 6s steps(2) infinite}
@keyframes breath{0%,60%,100%{transform:none}72%{transform:translateY(1px)}}
.purr .beat{animation:flutter .23s steps(4) 6}
@keyframes flutter{50%{transform:scaleX(.66) skewY(-3deg)}}
"""
