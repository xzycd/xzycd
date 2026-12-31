"""A skeleton key cut from the last year, one notch a week, held in the teeth of a skull.

The skull is engraved by art/engrave.py. The lock is a real pin tumbler: each pin rides the
key's own profile as it slides in, and only this year's key brings every split to the shear line.
"""

from datetime import datetime, timedelta
from functools import lru_cache
from itertools import groupby
import json
from math import cos, pi, sin
from pathlib import Path
from random import Random
from zoneinfo import ZoneInfo

from pen import Nib, letters, strokes

BONE = "#fff4e6"
BLUE = "#4f7dff"
SILVER = "#c4b8a8"
STEEL = "#6f6a66"
ASH = "#80766a"
DUSK = "#4a4440"
TODAY = datetime.now(ZoneInfo("Europe/Vilnius")).date()  # GitHub builds in UTC, hours behind a new year here

WAIT = 0.06  # share of the entry the empty lock is seen alone


def weeks(days, merge):
    """Consecutive calendar weeks, two at a time on the narrow lock: first day, last day, count."""
    first = min(days) - timedelta(days=(min(days).weekday() + 1) % 7)
    spans = groupby(sorted(days), lambda day: (day - first).days // 7)
    spans = [list(span) for _, span in spans]
    odd = len(spans) % merge
    spans = ([spans[0]] if odd else []) + [
        sum(spans[i : i + merge], []) for i in range(odd, len(spans), merge)
    ]
    return [(span[0], span[-1], sum(days[day] for day in span)) for span in spans]


def ease(t):
    """Slow at the mouth of the lock, slow again as the shoulder meets it."""
    return t * t * (3 - 2 * t)


def when(share):
    """The moment the key has covered this share of its travel, as a keyframe percentage."""
    low, high = 0.0, 1.0
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if ease(middle) < share else (low, middle)
    return 100 * (WAIT + (1 - WAIT) * low)


class Lock:
    """Every measurement of one layout, in the units of its canvas."""

    def __init__(self, spans, left, pitch, top, shear, bar, travel, detail):
        self.spans, self.left, self.pitch, self.top, self.shear = spans, left, pitch, top, shear
        self.bar, self.travel, self.detail = bar, travel, detail
        self.right = left + pitch * len(spans)
        self.floor = bar + 13
        self.face = self.right + pitch * 0.4 + 38
        peak = max(count for *_, count in spans) or 1
        deep, high = bar - 7, shear + 21
        self.cuts = [deep - (deep - high) * (count / peak) ** 0.62 for *_, count in spans]
        self.rest = bar + 4  # where a pin hangs with no key under it

    def x(self, i):
        return self.left + self.pitch * (i + 0.5)

    def profile(self):
        """The key's upper edge as corners: a short flat under each pin, straight ramps between."""
        flat = self.pitch * 0.2
        edge = [(self.left - self.pitch * 0.9, self.floor - 7), (self.left - self.pitch * 0.2, self.bar - 5)]
        for i, y in enumerate(self.cuts):
            edge += [(self.x(i) - flat, y), (self.x(i) + flat, y)]
        return edge + [(self.right + 2, self.shear + 12), (self.face, self.shear + 12)]

    def ride(self, i):
        """Keyframes for one pin: its height above the seat at every corner that passes under it."""
        seat, x = self.cuts[i], self.x(i)
        steps = [(0, self.rest - seat)]
        for u, y in self.profile():
            if u < x + 1e-6:
                steps.append((when(1 - (x - u) / self.travel), y - seat))
        return steps


def number(value, places=1):
    text = f"{value:.{places}f}"
    text = text.rstrip("0").rstrip(".") if "." in text else text
    return "0" if text in ("-0", "") else text.replace("0.", ".", 1) if text.lstrip("-").startswith("0.") else text


def thin(steps, slack=0.35):
    """Drop the keyframes a straight line between their neighbours already covers."""
    kept, k = [steps[0]], 0
    while k < len(steps) - 1:
        far = k + 1
        while far + 1 < len(steps):
            (t0, y0), (t1, y1) = steps[k], steps[far + 1]
            if any(abs(y0 + (y1 - y0) * (t - t0) / max(1e-9, t1 - t0) - y) > slack for t, y in steps[k + 1 : far + 1]):
                break
            far += 1
        kept.append(steps[far])
        k = far
    return kept


def pins(lock):
    """The pins, drivers and springs, and the keyframes that make them ride the key."""
    out, css = [], []
    half = lock.pitch * 0.34
    driver = (lock.shear - lock.top) * 0.4
    coil = lock.shear - driver - lock.top
    turns = max(6, round(coil / 13))
    turn = coil / turns
    front = "".join(f"M{1 - half:.1f} {k * turn:.1f}L{half - 1:.1f} {(k + 0.62) * turn:.1f}" for k in range(turns))
    back = "".join(f"M{half - 1:.1f} {(k + 0.62) * turn:.1f}L{1 - half:.1f} {(k + 1) * turn:.1f}" for k in range(turns))
    # Four burin strokes turn a flat bar into a cylinder: heavy where it catches the light.
    strokes = ((-0.62, 0.34, BONE), (-0.08, 0.2, SILVER), (0.36, 0.13, ASH), (0.8, 0.12, STEEL))
    waist = driver * 0.3
    spool = (
        f"M{-half:.1f} {-driver:.1f}H{half:.1f}V{-driver + waist:.1f}H{half * 0.55:.1f}V{-waist:.1f}H{half:.1f}V0"
        f"H{-half:.1f}V{-waist:.1f}H{-half * 0.55:.1f}V{-driver + waist:.1f}H{-half:.1f}Z"
    )
    shading = "".join(
        f'<path stroke="{color}" stroke-width="{2 * half * w:.1f}" d="M{half * x:.1f} {-driver + 1.5:.1f}V-1.5"/>'
        for x, w, color in strokes
    )
    defs = (
        f'<clipPath id="waist"><path d="{spool}"/></clipPath>'
        f'<g id="driver"><path fill="#000" d="{spool}"/><g clip-path="url(#waist)">{shading}</g></g>'
        f'<g id="coil"><path stroke="{STEEL}" stroke-width="1.2" d="{back}"/><path stroke="{ASH}" stroke-width="2.2" d="{front}"/></g>'
    )
    for i, (start, end, count) in enumerate(lock.spans):
        tip = lock.cuts[i] - lock.shear
        body = f"M{-half:.1f} 1.6H{half:.1f}V{tip - half:.1f}L{half * 0.3:.1f} {tip:.1f}H{-half * 0.3:.1f}L{-half:.1f} {tip - half:.1f}Z"
        lines = "".join(
            f'<path stroke="{color}" stroke-width="{2 * half * w:.1f}" d="M{half * x:.1f} 3V{tip - 1 - max(0, abs(x) - 0.3) * half:.1f}"/>'
            for x, w, color in strokes
        )
        out.append(
            f'<g class="pin" data-from="{start}" data-to="{end}" data-count="{count}" data-x="{lock.x(i):.1f}"'
            f' transform="translate({lock.x(i):.1f} {lock.shear})">'
            f'<g transform="translate(0 {-driver - coil:.1f})"><use class="s s{i}" xlink:href="#coil"/></g>'
            f'<g class="p p{i}"><use xlink:href="#driver"/><path class="key-pin" d="{body}"/>{lines}</g></g>'
        )
        steps = thin(lock.ride(i))
        css.append(f"@keyframes p{i}{{" + "".join(
            f"{number(t, 2)}%{{translate:0 {number(y)}px}}" for t, y in steps) + "}")
        css.append(f"@keyframes s{i}{{" + "".join(
            f"{number(t, 2)}%{{scale:1 {number(1 + y / coil, 3)}}}" for t, y in steps) + "}")
        css.append(f".p{i}{{animation-name:p{i}}}.s{i}{{animation-name:s{i}}}")
    return defs, "".join(out), "".join(css)


def hatch(x0, y0, x1, y1, step, rising):
    """Section lining, the way an engineer marks cut metal: one slope for each part."""
    path = []
    span = y1 - y0
    k = x0 - span
    while k < x1:
        a, b = max(k, x0), min(k + span, x1)
        if b - a > 2:
            ya, yb = (y1 - (a - k), y1 - (b - k)) if rising else (y0 + (a - k), y0 + (b - k))
            path.append(f"M{a:.0f} {ya:.0f}L{b:.0f} {yb:.0f}")
        k += step
    return "".join(path)


def swell(x0, x1, y, weight, rng):
    """One ruled line on turned metal, thick where the light runs along the cylinder."""
    stops = ((0, 0.1), (0.03, 0.55), (0.16, 1), (0.34, 0.72), (0.6, 0.86), (0.8, 1.05), (0.95, 0.7), (1, 0.3))
    points = [(x0 + (x1 - x0) * at, weight * w * rng.uniform(0.94, 1.06) / 2) for at, w in stops]
    return (
        "M" + "L".join(f"{x:.0f} {y - w:.1f}" for x, w in points)
        + "L" + "L".join(f"{x:.0f} {y + w:.1f}" for x, w in reversed(points)) + "Z"
    )


def torn(x0, y0, x1, y1, rng):
    """The edge of the cutaway, broken by hand the way draughtsmen show it."""
    walk = []
    for (ax, ay), (bx, by) in zip(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), ((x1, y0), (x1, y1), (x0, y1), (x0, y0))):
        parts = max(3, round((abs(bx - ax) + abs(by - ay)) / 34))
        for k in range(parts):
            x, y = ax + (bx - ax) * k / parts, ay + (by - ay) * k / parts
            walk.append(f"{x + rng.uniform(-3.4, 3.4) * (ax == bx or k == 0):.1f} {y + rng.uniform(-3.4, 3.4) * (ay == by):.1f}")
    return "M" + "L".join(walk) + "Z"


def walls(lock):
    return lock.top - 73, lock.floor + 48


def face(lock):
    """The turned plate the key enters through. It covers the blade on its way to the first pin."""
    crown, foot = walls(lock)
    x, rim = lock.face - 34, []
    for k, w in enumerate((1.2, 3.6, 4.2, 3.2, 2, 1.2)):
        bow = (k - 1.6) ** 2 * 1.7
        rim.append(f'<path stroke-width="{w}" d="M{x + 4 + k * 5.4:.1f} {crown - 12 + bow:.0f}V{foot + 12 - bow:.0f}"/>')
    return f'<path d="M{x:.0f} {crown - 12}h34v{foot - crown + 24:.0f}h-34z"/><g stroke="{BONE}">{"".join(rim)}</g>'


def housing(lock, narrow):
    """A turned cylinder, ruled like the skull and cut open to show a bore for every pin."""
    rng = Random(11)
    x0, x1 = lock.left - lock.pitch * 0.9, lock.right + lock.pitch * 0.4
    y0, y1 = lock.top - 9, lock.floor + 6
    tail, (crown, foot) = x0 - (12 if narrow else 40), walls(lock)
    middle, radius = (crown + foot) / 2, (foot - crown) / 2
    pitch, lines, y = 7.0 if narrow else 5.2, [], crown + 2.0
    while y < foot - 1:
        t = (y - middle) / radius
        inset = (1 - max(0, 1 - abs(t) ** 5) ** 0.5) * 34
        # A band of light above the axis, a thin one of bounce below, dark at both rims.
        tone = 0.16 + 0.68 * max(0, 1 - ((t + 0.62) / 0.34) ** 2) + 0.22 * max(0, 1 - ((t - 0.86) / 0.12) ** 2)
        lines.append(swell(tail + inset, x1 + 14, y, pitch * tone, rng))
        y += pitch
    half = lock.pitch * 0.34 + 1.6
    bores = "".join(
        f"M{lock.x(i) - half:.1f} {lock.top - 3}h{2 * half:.1f}V{lock.floor}h{-2 * half:.1f}Z" for i in range(len(lock.spans))
    )
    year = str(TODAY.year)
    nib = NAME._replace(size=28 if narrow else 25, tracking=1.8)
    points, _ = letters(year, nib)
    stamp = f"translate({x0 + 10:.0f} {y0 - 14})"
    window = torn(x0, y0, x1, y1, rng)
    return (
        f'<path fill="{BONE}" d="{"".join(lines)}"/>'
        f'<g fill="none" transform="{stamp}"><path stroke="#000" stroke-width="7" stroke-linejoin="round" d="{strokes(points)}"/>'
        f'<path stroke="{BONE}" d="{strokes(points)}"/></g>'
        f'<clipPath id="window"><path d="{window}"/></clipPath><path fill="#000" d="{window}"/><g clip-path="url(#window)">'
        f'<path fill="none" stroke="{DUSK}" stroke-width="1.8" d="{hatch(x0, y0, x1, lock.shear - 1, 8, True)}"/>'
        f'<path fill="none" stroke="{DUSK}" stroke-width="2.8" d="{hatch(x0, lock.shear + 1, x1, y1, 8, False)}"/>'
        f'<path d="{bores}M{x0 - 5:.0f} {lock.bar - 9}H{x1 + 5:.0f}V{lock.floor + 1}H{x0 - 5:.0f}Z"/>'
        f'<path stroke="{ASH}" stroke-width="1.6" d="M{x0 - 5:.0f} {lock.shear}H{x1 + 5:.0f}"/></g>'
        f'<path fill="none" stroke="{BONE}" stroke-width="2.4" stroke-linejoin="round" d="{window}"/>'
    )


def key(lock, mouth):
    """The blade, ruled along its length, then the shoulder and the shaft that runs into the teeth."""
    edge = lock.profile()
    blade = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in edge)
    end = lock.face
    blade += f"V{lock.floor}H{edge[0][0] + 8:.1f}Z"
    rules, y, weight = [], lock.shear + 14.0, 1.0
    while y < lock.floor - 1:
        depth = (y - lock.shear) / (lock.floor - lock.shear)
        rules.append(f'<path stroke-width="{3.6 - 2.4 * depth:.1f}" d="M{edge[0][0]:.0f} {y:.1f}H{end:.0f}"/>')
        y += 4.6
    collar = [
        f'<path stroke-width="{w}" d="M{end + 3 + k * 5:.1f} {lock.shear + 6 + abs(k - 2) * 3}V{lock.floor + 12 - abs(k - 2) * 3}"/>'
        for k, w in enumerate((3.8, 3.2, 2.4, 1.8, 1.2))
    ]
    shaft = [
        f'<path stroke-width="{w}" d="M{end + 26:.0f} {lock.bar + dy}H{mouth:.0f}"/>'
        for dy, w in ((-11, 3.4), (-6.4, 2.6), (-2, 1.8), (2.4, 1.4), (6.8, 1.1), (11, 2))
    ]
    return (
        f'<clipPath id="cut"><path d="{blade}"/></clipPath>'
        f'<path fill="#000" d="{blade}"/><g stroke="{SILVER}" clip-path="url(#cut)">{"".join(rules)}</g>'
        f'<path fill="none" stroke="{BONE}" stroke-width="2.2" stroke-linejoin="round" d="{blade}"/>'
        f'<path fill="#000" d="M{end} {lock.shear + 4}h26v{lock.floor - lock.shear + 10}h-26z"/>'
        f'<g stroke="{BONE}">{"".join(collar)}{"".join(shaft)}</g>'
    )


@lru_cache(None)
def skull():
    return json.loads((Path(__file__).parent / "art" / "skull.json").read_text())


# The blackletter of old banknotes, cut fine enough for its hairlines to show.
HAND = Nib(27, 1.7, 0.6, 38, 0, False, 1.9)
NAME = Nib(68, 3, 0.4, 42, 0, True, 1.1)
ROW = Nib(44, 2.9, 0.45, 42, 0, True, 1.2)
ARROW = Nib(36, 1.8, 0.8, 42)


def line(text, nib, x, y, color, right=False, ruled=False):
    points, width = letters(text, nib)
    left = x - width if right else x
    path = f'<path fill="none" stroke="{color}" transform="translate({left:g} {y:g})" d="{strokes(points)}"/>'
    if ruled:
        # The same ruling as the bone, growing heavier down the letter.
        top, low = min(y for _, y in points), max(y for _, y in points)
        rules = [(k, 0.5 + nib.size * 0.023 * (k - top) / (low - top)) for k in range(top + 5, low, 5)]
        path += f'<g stroke="#000" transform="translate({left:g} {y:g})">' + "".join(
            f'<path stroke-width="{w:.1f}" d="M-4 {k}H{width + 8}"/>' for k, w in rules
        ) + "</g>"
    return path


def burst(x, y, reach, color, seed):
    """A firework cut with a burin: strokes that swell and taper, thrown out from an empty centre."""
    rng, path = Random(seed), []
    for ring, (count, inner, outer) in enumerate(((26, 0.42, 1), (18, 0.24, 0.6))):
        for k in range(count):
            a = 2 * pi * (k + ring / 2) / count + rng.uniform(-0.05, 0.05)
            r0, r1 = reach * inner * rng.uniform(0.85, 1.1), reach * outer * rng.uniform(0.84, 1.04)
            wide, belly = reach * 0.021 * rng.uniform(0.7, 1.2), r0 + (r1 - r0) * 0.72
            c, d = cos(a), sin(a)
            path.append(
                f"M{r0 * c:.1f} {r0 * d:.1f}L{belly * c - wide * d:.1f} {belly * d + wide * c:.1f}"
                f"L{r1 * c:.1f} {r1 * d:.1f}L{belly * c + wide * d:.1f} {belly * d - wide * c:.1f}Z"
            )
    return f'<g transform="translate({x} {y})"><path class="burst" style="--n:{seed}" fill="{color}" d="{"".join(path)}"/></g>'


def scene(svg, total, days, narrow):
    if narrow:
        width, height, size, at, bar = 1000, 960, 0.92, 456, 494
        lock = Lock(weeks(days, 2), 46, 13.7, 232, 394, bar, 1000, "narrow")
        sparks = ((150, 78, 74, BONE, 0), (336, 66, 56, BLUE, 1), (882, 594, 76, BLUE, 2), (560, 742, 52, BONE, 3))
    else:
        width, height, size, at, bar = 1672, 760, 1, 1076, 520
        lock = Lock(weeks(days, 1), 118, 16.2, 166, 420, bar, 1500, "wide")
        sparks = ((1082, 100, 92, BONE, 0), (1420, 662, 92, BLUE, 1), (1582, 604, 68, BONE, 2), (1250, 710, 44, BLUE, 3))
    art = skull()
    top = bar - 522 * size
    defs, tumblers, ride = pins(lock)
    head = (
        f'<g transform="translate({at} {top:.0f}) scale({size})"><path fill="{BONE}" d="{art[lock.detail]["bone"]}"/>'
        f'<path class="eye" fill="{BLUE}" d="{art[lock.detail]["eye"]}"/></g>'
    )
    x0, x1 = lock.left - lock.pitch * 0.9, lock.right + lock.pitch * 0.4
    shear = f'<path class="shear" pathLength="1" d="M{x1:.0f} {lock.shear}H{x0:.0f}"/>'
    slide = "@keyframes slide{" + f"0%{{translate:{lock.travel}px}}" + "".join(
        f"{number(when(k / 40), 2)}%{{translate:{number(lock.travel * (1 - k / 40))}px}}" for k in range(41)
    ) + "}"
    label = "contributions in the past year"
    left, right, base = (46, 954, 800) if narrow else (78, 1000, 684)
    text = f'<g class="handle">{line("xzycd", NAME, left, base, BONE, ruled=True)}</g>'
    text += line(f"{total:,}", NAME, right, base, BLUE, True)
    text += f'<g class="year">{line(label, HAND._replace(size=34) if narrow else HAND, right, 900 if narrow else 736, SILVER, True)}</g>'
    # The key was cut from last year, so for a month it opens the new one with fireworks.
    sky = "".join(burst(*spark) for spark in sparks) if TODAY.month == 1 else ""
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, cut into a key one notch a {'fortnight' if narrow else 'week'}.",
        f'<defs>{defs}</defs>{sky}{housing(lock, narrow)}'
        f'<g id="key" class="key">{key(lock, at + 40 * size)}{head}</g>{face(lock)}<g id="lock">{tumblers}</g>{shear}{text}',
        CSS + slide + ride,
    )


def row(svg, name, text, narrow):
    width, height = (1000, 200) if narrow else (1672, 128)
    if narrow:
        parts = line(name, ROW._replace(size=48), 46, 82, BONE, ruled=True) + line(text, HAND._replace(size=34), 46, 166, SILVER)
        parts += line("↗", ARROW._replace(size=46), 954, 82, BLUE, True)
    else:
        parts = line(name, ROW, 78, 82, BONE, ruled=True) + line(text, HAND._replace(size=29), 640, 82, SILVER)
        parts += line("↗", ARROW, 1588, 82, BLUE, True)
    return svg(width, height, f"{name}. {text}", parts)


def render(svg, total, days, projects, narrow):
    files = {"cat": scene(svg, total, days, narrow)}
    files.update({name: row(svg, name, text, narrow) for name, text in projects.items()})
    return files


# Everything that rides the key ends with it, so a hundred pins cost nothing once they have settled.
CSS = """
.p,.s,.key{animation:3.5s linear backwards}
.key{animation-name:slide}
.key-pin{fill:#000}
.shear{stroke:#4f7dff;stroke-width:4;stroke-dasharray:1;animation:align .5s 3.5s backwards}
.eye{animation:wake .4s 3.7s steps(4) backwards,ember 5s 5s steps(4) infinite}
@keyframes align{from{stroke-dashoffset:1}}
@keyframes wake{from{opacity:0}}
@keyframes ember{0%,55%,100%{opacity:1}70%{opacity:.55}80%{opacity:.9}88%{opacity:.6}}
.burst{animation:burst 9s calc(4s + var(--n)*1.7s) steps(5) infinite backwards}
@keyframes burst{0%{scale:.1;opacity:0}.1%{scale:.1;opacity:1}7%{scale:.9;opacity:1}28%{scale:1;opacity:1}36%,99%{scale:1.04;opacity:0}100%{scale:.1;opacity:0}}
.pin.chosen path{stroke:#4f7dff}
.reading .year{visibility:hidden}
"""
