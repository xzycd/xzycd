"""The oni portrait burns into view, holds, and burns away beside a blackletter hand."""

from base64 import b64encode
from functools import lru_cache
from math import hypot
from pathlib import Path
from random import Random

from branch import grow, lattice, noise
from pen import Nib, bayer, letters, runs, strokes

PAPER = "#f4dcc0"
BRIGHT = "#fff3e3"
SHADE = "#9c7f68"
RED = "#ef3920"
FIRE = ("#2c0904", "#8e1a0b", RED, PAPER)
CELL = 4
SIDE = 184
STEP = 0.08  # seconds between two bands of the front

HAND = Nib(29, 3.8, 0.6, 40, 0, True, 1.6)
SMALL = Nib(7, 2.3, 0.7, 40, 0, True, 2)
NAME = Nib(9, 2.9, 0.6, 40, 0, True, 1.9)
FIGURE = Nib(10, 3, 0.7, 40, 0, True, 1.4)

# GitHub's image proxy sends SVG uncompressed, so each desktop slice carries only its own rows.
# Cut from art/oni.jpg with jpegtran -copy all -crop, on 16 px blocks to stay lossless.
CROPS = {
    "cat": ("oni-cat", 0, 496),
    "hemlock": ("oni-hemlock", 480, 144),
    "gatecrash": ("oni-gatecrash", 608, 128),
}
SLICES = {"cat": (0, 488), "hemlock": (488, 132), "gatecrash": (620, 116), "scene": (0, 736)}

# Limbs, large and small flowers, and buds, in 4 px units. Each large flower marks a project.
DESK = (
    5,
    [
        ((2, 194), (12, 152), 6.5, 5, (10, 16), 0.45),
        ((12, 152), (20, 126), 5, 3.4, (9, 14), 0.7),
        ((20, 126), (80, 118), 3.4, 1.8, (9, 15), 0.3),
        ((80, 118), (142, 116), 2, 0.6, (7, 12), 0.3),
        ((9, 158), (33, 138), 2.8, 1.0, (4, 7), 0.35),
        ((3, 180), (33, 169), 2.6, 1.0, (4, 7), 0.35),
    ],
    [(33, 138, 10, 0.3), (33, 169, 10, 1.1), (142, 116, 5, 0.7)],
    [(52, 119, 1.6), (122, 116, 1.4), (92, 119, 1.5)],
)
PHONE = (
    9,
    [
        ((-6, 74), (12, 44), 6, 4.5, (7, 11), 0.5),
        ((12, 44), (18, 16), 4.5, 2, (6, 9), 0.5),
        ((18, 16), (26, 5), 2, 0.6, (4, 6), 0.3),
        ((15, 30), (34, 19), 2.2, 1.0, (4, 6), 0.3),
        ((10, 50), (34, 56), 2.4, 1.0, (4, 6), 0.3),
        ((18, 12), (44, 6), 1.0, 0.5, (8, 10), 0.1),
    ],
    [(34, 19, 10, 0.3), (34, 56, 10, 1.1), (26, 5, 4, 0.5), (44, 6, 3.5, 1.3)],
    [],
)


@lru_cache(None)
def ignition():
    """Flames catch at the two eyes of the mask and spread out through the grain."""
    octaves = [(lattice(736 + k), 2**k / 22, 0.5**k) for k in range(4)]
    heat = {}
    for y in range(SIDE):
        for x in range(SIDE):
            n = sum(w * noise(g, x * f, y * f) for g, f, w in octaves) / 1.875
            distance = min(abs(x - 37), abs(x - 72))
            radius = hypot(max(0, distance - 12), (y - 74) * 1.15) + 0.1 * distance
            heat[x, y] = radius + min(12 + radius, 42) * (n - 0.5) + bayer(x, y) * 2
    low, high = min(heat.values()), max(heat.values())
    return {p: round((0.3 + 2.9 * (t - low) / (high - low)) / STEP) for p, t in heat.items()}


def burn(band):
    start = STEP * band
    end = 12 - start - 0.2
    steps = [(start, FIRE[0]), (start + 0.07, FIRE[1]), (start + 0.12, FIRE[2]),
             (start + 0.16, FIRE[3]), (start + 0.2, "transparent"),
             (end, FIRE[3]), (end + 0.04, FIRE[2]), (end + 0.08, FIRE[1]),
             (end + 0.13, FIRE[0]), (end + 0.2, "#000")]
    keys = "".join(f"{t * 100 / 12:.2f}%{{stroke:{color}}}" for t, color in steps)
    return f"@keyframes burn{band}{{0%{{stroke:#000}}{keys}}}"


def cover(top, bottom):
    bands = {}
    for (x, y), band in ignition().items():
        if top - CELL < y * CELL < bottom:
            bands.setdefault(band, []).append((x, y))
    paths = "".join(
        f'<path style="animation-name:burn{band}" d="{strokes(cells)}"/>'
        for band, cells in sorted(bands.items())
    )
    keys = "".join(burn(band) for band in sorted(bands))
    return f'<g transform="scale({CELL})"><style>{keys}</style><g class="intro">{paths}</g></g>'


def embers(left, top, bottom):
    rng, sparks = Random(12), []
    cells = sorted(ignition())
    for k in range(120):
        x, y = rng.choice(cells)
        delay = ignition()[x, y] * STEP
        start = (11.8 - delay if k >= 24 else delay + 0.2) + rng.random() * 0.12
        heavy = rng.random() < 0.3
        rise = rng.randrange(24, 60) if heavy else rng.randrange(70, 230)
        size = 8 if heavy else 4
        px, py = left + x * CELL, y * CELL
        drift, sway = rng.randrange(-60, 30), rng.randrange(-14, 15)
        if py - rise > bottom or py < top - size:
            continue
        sparks.append(
            f'<rect x="{px}" y="{py}" width="{size}" height="{size}" style="animation-delay:{start:.2f}s;'
            f'--x:{drift}px;--y:-{rise}px;--s:{sway}px"/>'
        )
    return f'<g class="ember">{"".join(sparks)}</g>'


def portrait(crop, y, tall, top, bottom, x):
    data = b64encode(Path(f"art/{crop}.jpg").read_bytes()).decode()
    return (
        f'<image class="face" x="{x}" y="{y}" width="736" height="{tall}" xlink:href="data:image/jpeg;base64,{data}"/>'
        f'<svg x="{x - CELL}" y="-{CELL}" width="{736 + 2 * CELL}" height="{736 + 2 * CELL}">'
        f'<g transform="translate({CELL} {CELL})">{cover(top, bottom)}</g></svg>{embers(x, top, bottom)}'
    )


def carved(cells, light):
    """Handle cells split into the edge facing the fire, the body and a dithered far side."""
    lx, ly = light
    tones = {BRIGHT: [], PAPER: [], SHADE: []}
    for x, y in cells:
        depth = next((d for d in (1, 2, 3) if (x - d * lx, y - d * ly) not in cells), 4)
        if (x + lx, y + ly) not in cells:
            tones[BRIGHT].append((x, y))
        elif bayer(x, y) < (0, 1, 0.5, 0.25, 0)[depth]:
            tones[SHADE].append((x, y))
        else:
            tones[PAPER].append((x, y))
    return "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in tones.items())


def seal(total):
    """A worn red stamp with the yearly count cut out of it, and its width."""
    count = f"{total:,}"
    nib = FIGURE._replace(size=min(10, 50 / len(count)))
    digits, width = letters(count, nib)
    pad, tall = 5, round(nib.size * 1.4)
    w, h = width + 2 * pad, tall + 2 * pad
    wear, cells = lattice(875), set()
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            n = noise(wear, x / 2.3, y / 2.3)
            rubbed = n < (0.42, 0.12, 1)[edge] if edge < 3 else n > 0.93 and bayer(x, y) < 0.4
            if not rubbed:
                cells.add((x, y))
    cells -= {(x + pad, y + pad + tall) for x, y in digits}
    return f'<path fill="{RED}" d="{runs(cells)}"/>', w


def signature(total, light, x, y, unit):
    """The handle on baseline y, with the seal and its caption beneath."""
    hand, _ = letters("xzycd", HAND)
    stamp, wide = seal(total)
    words = "".join(
        f'<path fill="{color}" transform="translate({wide + 7} {line})" d="{runs(letters(text, SMALL)[0])}"/>'
        for text, line, color in (("contributions", 9, PAPER), ("in the past year", 22, SHADE))
    )
    return (
        f'<g transform="translate({x} {y}) scale({unit})"><g class="handle">{carved(hand, light)}</g></g>'
        f'<g transform="translate({x + 4} {y + 30 * unit:g}) scale(4)"><g class="seal">{stamp}</g>{words}</g>'
    )


def rows(plan, names, top, bottom):
    """The branch and the project names between two edges."""
    cells = grow(*plan)
    for name, (x, y) in names.items():
        cells.update({(x + i, y + j): PAPER for i, j in letters(name, NAME)[0]})
    tones = {}
    for (x, y), color in cells.items():
        if top - 4 < y * 4 < bottom:
            tones.setdefault(color, []).append((x, y))
    paths = "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in sorted(tones.items()))
    return f'<g transform="scale(4)" shape-rendering="crispEdges">{paths}</g>'


def render(svg, total, narrow):
    title = f"xzycd. {total:,} contributions in the past year."
    if narrow:
        body = portrait("oni", 0, 736, 0, 736, 0) + signature(total, (0, -1), 44, 956, 4)
        files = {"cat": svg(736, 1220, title, body, CSS)}
        for name, top in (("hemlock", 0), ("gatecrash", 150)):
            art = rows(PHONE, {"hemlock": (52, 23), "gatecrash": (52, 60)}, top, top + 150)
            files[name] = svg(736, 150, name, f'<g transform="translate(0 -{top})">{art}</g>')
        return files
    files = {}
    for name, (top, height) in SLICES.items():
        bottom = top + height
        body = portrait(*CROPS.get(name, ("oni", 0, 736)), top, bottom, 640)
        body += rows(DESK, {"hemlock": (50, 142), "gatecrash": (50, 173)}, top, bottom)
        if top == 0:
            body += signature(total, (1, 0), 56, 208, 3.5)
        label = title if top == 0 else name
        files[name] = svg(1376, height, label, f'<g transform="translate(0 -{top})">{body}</g>', CSS)
    return files


CSS = f"""
.intro path{{fill:none;stroke:#000;stroke-width:2.4;stroke-linecap:square;shape-rendering:crispEdges;
animation:12s step-end infinite backwards}}
.face{{animation:face 12s step-end infinite}}
@keyframes face{{0%,98%{{opacity:0}}2.4%{{opacity:1}}}}
.ember rect{{opacity:0;animation:rise 12s infinite backwards;animation-timing-function:steps(3)}}
@keyframes rise{{0%{{opacity:0}}.01%{{opacity:1;fill:{FIRE[3]};transform:none}}
2.5%{{fill:{FIRE[2]};transform:translate(var(--s),calc(var(--y)*.45))}}
5%{{fill:{FIRE[2]};transform:translate(calc(var(--x)*.5),calc(var(--y)*.75))}}
8%{{opacity:1;fill:{FIRE[1]};transform:translate(calc(var(--x)*.85),calc(var(--y)*.93))}}
10%,100%{{opacity:0;fill:{FIRE[0]};transform:translate(var(--x),var(--y))}}}}
.seal{{transform-box:fill-box;transform-origin:50% 100%}}
.purr .seal{{animation:stamp 1.4s steps(2)}}
@keyframes stamp{{0%,100%{{transform:none}}18%{{transform:translate(0,-2px) scale(.97,1.02)}}
34%{{transform:translate(0,.5px) scale(1.04,.96)}}46%{{transform:none}}}}
@media(prefers-reduced-motion:reduce){{.intro,.ember{{display:none}}}}
"""
