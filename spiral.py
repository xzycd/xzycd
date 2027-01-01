"""The portrait engraved as one spiral line, after Claude Mellan's 1649 Sudarium.

art/spiral-cut.py winds the line out from the nose and lets its width carry the light. Here it draws itself
outward once and rests. The lettering is cut the same way: one swelling line per word, joined up like copperplate.
"""

from functools import lru_cache
import json
from pathlib import Path

from pen import SCALE, Nib, engrave

BONE = "#fff4e6"
GOLD = "#e8b64c"
SILVER = "#b9ad9d"
ART = Path(__file__).parent / "art"
ENTRY = ((0, 2), (0.3, 40), (1.5, 125), (3, 320), (5.2, 780))  # seconds, and the radius drawn by then

SCRIPT = Nib(34, 1.75, 0.2, 4, 16, False, 0.7)


@lru_cache(None)
def art():
    return json.loads((ART / "spiral.json").read_text())


def timing(radius):
    """When the entrance reaches a radius, in seconds."""
    for (t0, r0), (t1, r1) in zip(ENTRY, ENTRY[1:]):
        if radius <= r1:
            return t0 + (t1 - t0) * max(0, radius - r0) / (r1 - r0)
    return ENTRY[-1][0]


def portrait():
    pieces = [piece for piece in art()["pieces"] if piece["d"]]
    times = [timing(piece["r"]) for piece in pieces] + [ENTRY[-1][0] + 0.4]
    return "".join(
        f'<path class="k" style="--d:{t:.2f}s;--t:{after - t:.2f}s;--n:{n}" d="{piece["d"]}"/>'
        for n, (piece, t, after) in enumerate(zip(pieces, times, times[1:]))
    )


def label(text, size, x, y, color, right=False, joined=True):
    path, width = engrave(text, SCRIPT._replace(size=size, width=1.5, tracking=1.1), joined)
    return f'<path fill="{color}" transform="translate({x - width if right else x:g} {y}) scale({1 / SCALE})" d="{path}"/>', width


def scene(svg, total, narrow):
    figure = portrait()
    side = art()["side"] * SCALE
    if narrow:
        width, height, place, left, base = 1000, 1270, f"translate(20 0) scale({960 / side})", 56, 1108
        name, count, small = 80, 54, 24
    else:
        width, height, place, left, base = 1672, 760, f"translate(880 0) scale({760 / side})", 86, 612
        name, count, small = 62, 40, 14.5
    handle = engrave("xzycd", SCRIPT._replace(size=name))[0]
    number, figures = label(f"{total:,}", count, left, base + count * 2.3, GOLD, joined=False)
    words = label("contributions in the past year", small, left + figures + small, base + count * 2.3, SILVER)[0]
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, and a portrait engraved as one spiral line.",
        f'<g id="figure" transform="{place}" fill="{BONE}">{figure}</g>'
        f'<g class="handle"><path fill="{BONE}" transform="translate({left} {base}) scale({1 / SCALE})" d="{handle}"/></g>'
        f'<g class="year">{number}{words}</g>',
        CSS,
    )


def row(svg, name, text, narrow):
    width, height = (1000, 200) if narrow else (1672, 128)
    if narrow:
        parts = label(name, 50, 56, 98, BONE)[0] + label(text, 24, 56, 170, SILVER)[0] + label("↗", 34, 944, 98, GOLD, True)[0]
    else:
        parts = label(name, 34, 86, 78, BONE)[0] + label(text, 15, 640, 78, SILVER)[0] + label("↗", 26, 1586, 78, GOLD, True)[0]
    return svg(width, height, f"{name}. {text}", parts)


def render(svg, total, projects, narrow):
    files = {"cat": scene(svg, total, narrow)}
    files.update({name: row(svg, name, text, narrow) for name, text in projects.items()})
    return files


# Every animation ends, and each only switches a piece on or its colour, which Safari redraws once per switch.
# The newest piece shines gold until the next one appears.
CSS = f"""
.k{{animation:in var(--t) steps(1,start) var(--d) backwards}}
.purr .k{{animation:in var(--t) steps(1,start) var(--d) backwards,glint .09s steps(1,start) calc(var(--n)*22ms)}}
@keyframes in{{from{{visibility:hidden}}to{{fill:{GOLD}}}}}
@keyframes glint{{to{{fill:{GOLD}}}}}
"""
