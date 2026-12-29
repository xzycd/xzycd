"""A death's-head moth whose wing scales are the last year of contributions."""

from math import cos, hypot, pi, sin

BONE = "#fff4e6"
EMBER = "#ff8700"
DUSK = ("#1b1612", "#2a2119", "#3b2e21")
LIT = ("#80766a", "#c4b8a8", BONE, EMBER)
SPLIT = 26

SKULL = """
...sssssss...
..swwwwwwws..
.swwwwwwwwws.
.wwwwwwwwwww.
.ww###w###ww.
.ww###w###ww.
.sw###w###ws.
..wwww#wwww..
...swwwwws...
...w#w#w#w...
....w#w#w....
"""


def bend(a, b, c, t):
    k = 1 - t
    return tuple(k * k * p + 2 * k * t * q + t * t * r for p, q, r in zip(a, b, c))


# Root line, outer margin (as a quadratic) and how far the leading edge bows.
FORE = (((5, 25), (6, 31)), ((108, 6), (101, 34), (76, 53)), 9)
HIND = (((5, 33), (5, 41)), ((74, 50), (72, 82), (28, 90)), 5)


def surface(shape, u, v):
    (top, bottom), margin, bow = shape
    ox, oy = bend(*margin, v)
    scallop = 1 - 0.022 * (1 - abs(sin(7 * pi * v)))
    rx, ry = top[0] + (bottom[0] - top[0]) * v, top[1] + (bottom[1] - top[1]) * v
    lift = bow * sin(pi * u) * (1 - 1.5 * v)
    return rx + (ox - rx) * u * scallop, ry + (oy - ry) * u * scallop - lift


def raster(shape, weeks):
    """Give every wing pixel the week and weekday that owns it."""
    hits = {}
    fine = 420
    for i in range(fine):
        u = (i + 0.5) / fine
        for j in range(fine):
            v = (j + 0.5) / fine
            x, y = surface(shape, u, v)
            cell = int(x), int(y)
            miss = hypot(x - cell[0] - 0.5, y - cell[1] - 0.5)
            if cell not in hits or miss < hits[cell][0]:
                hits[cell] = miss, u, v
    pixels = {}
    for (x, y), (_, u, v) in hits.items():
        chord = hypot(*(a - b for a, b in zip(surface(shape, u, 0), surface(shape, u, 1))))
        rib = abs(v * 7 - round(v * 7)) / 7 * chord
        if chord > 16 and rib < 0.5 and 0.03 < v < 0.97:
            continue
        pixels[x, y] = min(weeks - 1, int(u**0.86 * weeks)), min(6, int(v * 7)), u, v
    return pixels


def shade(count, x, y, u, v):
    if count:
        return LIT[(count > 2) + (count > 6) + (count > 14)]
    wave = sin(u * 17 + 2.2 * sin(v * 5)) + 0.5 * sin(v * 9 - u * 6)
    if u > 0.93:
        return DUSK[2]
    return DUSK[1 + (wave > 1.0) if wave > 0.35 else 0 if (x + y) % 2 or wave < -0.4 else 1]


def rows(points):
    """Merge horizontal runs so the path stays small."""
    path, points = [], sorted(points, key=lambda p: (p[1], p[0]))
    i = 0
    while i < len(points):
        x, y = points[i]
        n = 1
        while i + n < len(points) and points[i + n] == (x + n, y):
            n += 1
        path.append(f"M{x} {y}h{n}v1h-{n}Z")
        i += n
    return "".join(path)


def wing(days):
    grid = {}
    first = min(days)
    for day, count in days.items():
        grid[(day - first).days // 7, (day - first).days % 7] = count
    weeks = max(w for w, _ in grid) + 1
    fore = raster(FORE, weeks - SPLIT)
    hind = {p: q for p, q in raster(HIND, SPLIT).items() if p not in fore}
    groups = {}
    for pixels, start in ((hind, 0), (fore, SPLIT)):
        for (x, y), (week, weekday, u, v) in pixels.items():
            color = shade(grid.get((start + week, weekday), 0), x, y, u, v)
            groups.setdefault(start + week, {}).setdefault(color, []).append((x, y))
    parts = []
    for week in sorted(groups):
        paths = "".join(f'<path fill="{c}" d="{rows(p)}"/>' for c, p in sorted(groups[week].items()))
        parts.append(f'<g class="week" style="--w:{week}">{paths}</g>')
    return "".join(parts)


def body():
    tones = {}
    def dot(x, y, color):
        tones.setdefault(color, {})[x, y] = 1
    for y in range(44, 84):
        half = 6.4 * (1 - ((y - 44) / 41) ** 2.2) ** 0.6
        for x in range(-7, 7):
            if abs(x + 0.5) <= half:
                band = (y - 44) % 7
                dot(x, y, "#110d0a" if band < 2 else EMBER if band < 6 and abs(x + 0.5) > 1.2 else "#5c3a12")
    for y in range(20, 45):
        half = 9.5 * (1 - ((y - 32) / 13.5) ** 2) ** 0.5 if abs(y - 32) < 13.5 else 0
        for x in range(-10, 10):
            if abs(x + 0.5) <= half:
                edge = abs(x + 0.5) > half - 1.6
                dot(x, y, "#4a3a2a" if edge and (x + y) % 2 else "#1d1610")
    for y, row in enumerate(SKULL.strip().splitlines()):
        for x, ch in enumerate(row):
            if ch in "ws#":
                dot(x - 7, y + 25, {"w": BONE, "s": "#c4b8a8", "#": "#0c0907"}[ch])
    for side in (-1, 1):
        for k in range(26):
            t = k / 25
            x, y = 3 + 17 * t**0.8, 19 - 17 * t + 4 * t * t
            for thick in range(2 if t < 0.7 else 1):
                px = int(x) + thick
                dot(px if side > 0 else -px - 1, int(y), "#c4b8a8" if k % 3 else BONE)
        for x, y in ((3, 19), (4, 19), (3, 20), (4, 20)):
            dot(x if side > 0 else -x - 1, y, EMBER)
    seen, paths = set(), []
    for color, points in reversed(tones.items()):
        fresh = [p for p in points if p not in seen]
        seen.update(fresh)
        paths.append(f'<path fill="{color}" d="{rows(fresh)}"/>')
    return "".join(paths)


def moth(days):
    return (
        f'<defs><g id="wing">{wing(days)}</g></defs>'
        '<g class="beat"><use xlink:href="#wing"/></g>'
        '<g transform="scale(-1 1)"><g class="beat"><use xlink:href="#wing"/></g></g>'
        f"{body()}"
    )


# Colours the shared project rows are drawn in, and what they become here.
TINT = [
    ("#ff91b5", EMBER),
    ("#ffeedc", BONE),
    ("#ffd7d9", "#ffc88a"),
    ("#ead5da", "#c4b8a8"),
]


def scene(svg, pixels, total, days, narrow):
    width, height = (1000, 800) if narrow else (1672, 680)
    place = "translate(500 34) scale(4.3)" if narrow else "translate(836 8) scale(7)"
    count = f"{total:,}"
    small = 4.6 if narrow else 3.5
    big = min(17 if narrow else 9, (430 if narrow else 300) / (6 * len(count)))
    edge = 940 if narrow else 1582
    y = 530 if narrow else 520
    lines = [(big, count, EMBER, y), (small, "contributions", BONE, y + 9 * big)]
    lines.append((small, "in the past year", "#a89a88", y + 9 * big + 11 * small))
    figures = "".join(
        f'<g fill="{color}" transform="translate({edge-(len(word)*6-1)*unit:g} {top:g})">{pixels(word, unit)}</g>'
        for unit, word, color, top in lines
    )
    name = f'<g fill="{BONE}" transform="translate({60 if narrow else 90} {y})">{pixels("xzycd", 15 if narrow else 9, 1)}</g>'
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, one wing scale for each day.",
        f'<g transform="{place}" shape-rendering="crispEdges">{moth(days)}</g>{name}{figures}',
        CSS,
    )


CSS = """
.week{animation:settle .45s steps(4) backwards,shade 12s step-end infinite;
animation-delay:calc(var(--w)*32ms),calc(4s + var(--w)*48ms)}
@keyframes settle{from{opacity:.2;transform:translate(9px,-5px)}}
@keyframes shade{0%{opacity:.5}2.4%,100%{opacity:1}}
.beat{animation:beat 6s steps(5) infinite}
@keyframes beat{0%,62%,78%,94%,100%{transform:none}
70%{transform:scaleX(.84) skewY(-2deg)}86%{transform:scaleX(.9) skewY(-1deg)}}
.purr .beat{animation:flutter .23s steps(4) 6}
@keyframes flutter{50%{transform:scaleX(.66) skewY(-3deg)}}
"""
