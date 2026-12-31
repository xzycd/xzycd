"""The profile picture written in its owner's own code, line by line.

art/portrait.py prepares the light and the rows. Every stroke here is a character of real source.
The photo only decides how brightly each point of it shines.
"""

from base64 import b64encode
from functools import lru_cache
from html import escape
from itertools import count as naturals
import json
from pathlib import Path

from pen import Nib, letters, runs

BONE = "#fff4e6"
GREEN = "#39d353"  # the brightest square on GitHub's own calendar
SILVER = "#c4b8a8"
ART = Path(__file__).parent / "art"
ADVANCE = 0.602  # width of a monospaced letter, in ems
MONO = "ui-monospace,Menlo,Consolas,'DejaVu Sans Mono',monospace"
# The flowers embroidered on the jacket: centre and radius in picture units.
BUDS = ((59, 117.6, 5.2), (51.4, 121.6, 3.4), (55.4, 133.4, 4.2), (62.2, 141.4, 4), (149.4, 134.6, 4.6))


@lru_cache(None)
def art():
    return json.loads((ART / "self.json").read_text()), b64encode((ART / "self-light.jpg").read_bytes()).decode()


def curve(points):
    """A smooth line through the points of one row."""
    first, *rest = [tuple(map(float, point.split())) for point in points]
    path, (x, y) = f"M{first[0]:g} {first[1]:g}L{rest[0][0]:g} {rest[0][1]:g}", rest[0]
    for u, v in rest[1:]:
        path += f"C{(x + u) / 2:g} {y:g} {(x + u) / 2:g} {v:g} {u:g} {v:g}"
        x, y = u, v
    return path


def portrait(narrow):
    """The rows on their curves, lit through the picture, over a dimmer half-step of themselves."""
    data, light = art()
    layout = data["narrow" if narrow else "wide"]
    lead, paths, rows = layout["lead"], [], []
    for i, (file, start, end, text, points) in enumerate(layout["rows"]):
        repo, commit, path = data["files"][file]
        paths.append(f'<path id="l{i}" d="{curve(points)}"/>')
        rows.append(
            f'<text class="r" style="--r:{i}" data-code="{repo}/{path}"'
            f' data-at="{commit}" data-from="{start}" data-to="{end}">'
            f'<textPath xlink:href="#l{i}">{escape(text)}</textPath></text>'
        )
    stream = "" if narrow else '<rect x="-160" y="-6" width="400" height="236" fill="url(#stream)"/>'
    buds = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in BUDS)
    defs = (
        "".join(paths)
        + '<radialGradient id="stream" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(34 92) scale(186 84)"><stop stop-color="#565656"/><stop offset=".5" stop-color="#383838"/><stop offset="1"/></radialGradient>'
        + '<mask id="light" maskUnits="userSpaceOnUse" x="-160" y="-6" width="400" height="236">'
        + f'{stream}<image width="225" height="225" style="mix-blend-mode:lighten" xlink:href="data:image/jpeg;base64,{light}"/></mask>'
        + f'<clipPath id="buds">{buds}</clipPath>'
    )
    size = layout["letter"] / ADVANCE
    figure = (
        f'<g class="code" font-size="{size:.3f}" stroke-width="{size / 10:.2f}"><g mask="url(#light)" fill="{BONE}" stroke="{BONE}">'
        f'<use xlink:href="#rows" y="{lead / 2:.2f}" x="1.7" opacity=".5"/><g id="rows">{"".join(rows)}</g></g>'
        f'<g clip-path="url(#buds)" fill="{GREEN}" stroke="{GREEN}"><use xlink:href="#rows"/></g></g>'
    )
    return defs, figure


BLOCK = Nib(56, 2.5, 2.3, 0, 0, False, 2.6)
serial = naturals()


def carve(text, nib, x, y, color, code, right=False):
    """Lettering cut out of dense rows of code, over a faint slab that keeps it readable."""
    points, width = letters(text, nib)
    left, top, low = x - width if right else x, min(q for _, q in points), max(q for _, q in points) + 1
    size, name, rows, at = nib.size / 7.6, f"cut{next(serial)}", [], 0
    step, fit = size * 0.86, int((width + 12) / size / ADVANCE)
    for k in range(int((low - top) / step) + 2):
        rows.append(f'<text x="-4" y="{top + k * step:.1f}">{escape(code[at : at + fit])}</text>')
        at += fit
    shape = runs(points)
    return (
        f'<g transform="translate({left:g} {y:g})"><clipPath id="{name}"><path d="{shape}"/></clipPath>'
        f'<path fill="{color}" opacity=".42" d="{shape}"/>'
        f'<g class="code" clip-path="url(#{name})" font-size="{size:.1f}" fill="{color}" stroke="{color}" stroke-width="{size / 12:.2f}">{"".join(rows)}</g></g>'
    ), width


def plain(text, size, x, y, color=SILVER, right=False):
    anchor = ' text-anchor="end"' if right else ""
    return f'<text class="plain" x="{x}" y="{y}" font-size="{size}" fill="{color}"{anchor}>{escape(text)}</text>'


def scene(svg, total, narrow):
    codes = art()[0]["code"]
    defs, figure = portrait(narrow)
    if narrow:
        width, height, place, left, right, base = 1000, 1190, "translate(10 6) scale(4.35)", 46, 954, 1088
    else:
        width, height, place, left, right, base = 1672, 760, "translate(872 0) scale(3.4)", 78, 800, 686
    name, reach = carve("xzycd", BLOCK, left, base, BONE, codes[2])
    number, _ = carve(f"{total:,}", BLOCK, right, base, GREEN, codes[1], True)
    label = plain("contributions in the past year", 37 if narrow else 27, right, base + (68 if narrow else 52), right=True)
    cursor = f'<rect class="cursor" x="{left + reach + 12}" y="{base - 56}" width="26" height="56" fill="{GREEN}"/>'
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, and a portrait written in real code.",
        f'<defs>{defs}</defs><g id="figure" transform="{place}">{figure}</g><g class="handle">{name}</g>{cursor}{number}<g class="year">{label}</g>',
        CSS,
    )


def row(svg, name, text, code, narrow):
    width, height = (1000, 200) if narrow else (1672, 128)
    if narrow:
        parts = carve(name, BLOCK._replace(size=42), 46, 84, BONE, code)[0] + plain(text, 36, 46, 160)
        parts += plain("↗", 60, 954, 86, GREEN, True)
    else:
        parts = carve(name, BLOCK._replace(size=36), 78, 80, BONE, code)[0] + plain(text, 31, 640, 80)
        parts += plain("↗", 46, 1588, 82, GREEN, True)
    return svg(width, height, f"{name}. {text}", parts, CSS)


def render(svg, total, projects, narrow):
    codes = art()[0]["code"]
    files = {"cat": scene(svg, total, narrow)}
    files.update({name: row(svg, name, text, code, narrow) for (name, text), code in zip(projects.items(), codes)})
    return files


TYPE = "type .8s calc(var(--r)*30ms) steps(28) backwards"
CSS = f"""
text{{font-family:{MONO};white-space:pre}}
.code{{font-weight:700}}
.plain{{letter-spacing:-.02em}}
use{{pointer-events:none}}
.r{{animation:{TYPE}}}
.purr .r{{animation:{TYPE},glint .5s calc(var(--r)*7ms)}}
@keyframes glint{{40%{{fill:{GREEN};stroke:{GREEN}}}}}
@keyframes type{{from{{clip-path:inset(-9px 100% -9px 0)}}to{{clip-path:inset(-9px 0 -9px 0)}}}}
.cursor{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.r.chosen{{fill:{GREEN};stroke:{GREEN}}}
.reading .year{{visibility:hidden}}
"""
