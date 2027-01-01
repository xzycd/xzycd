"""The profile picture written in code, one line at a time.

art/portrait.py bakes the lit rows into a picture. Here a cursor types three readable lines, then the portrait:
black covers hide what is still to come and step out of the way.
"""

from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path

from pen import SCALE, Nib, engrave

CREAM = "#f6e7d8"
ROSE = "#d9b3a2"  # the warmest tone in the photo
SMOKE = "#9c9088"
ART = Path(__file__).parent / "art"
ADVANCE = 0.602  # width of a monospaced letter, in ems
MONO = "ui-monospace,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SIZE = {False: (1672, 760), True: (1000, 1230)}
PLACE = {False: (868, 0, 3.4), True: (12, 0, 4.35)}  # where the 225-unit picture goes, and its scale
ROWS = {False: (150, 0.92), True: (124, 1.11)}  # lines of code over the picture, and the width of a letter
DENSITY = {False: 1, True: 0.9}  # pixels baked per canvas unit: phones show the small picture about 900 pixels wide
SERIF = Nib(70, 0.9, 0.22, 0, 0, False, 1.6)
OPENING = ("def portrait(me):", "    for line in me:", "        type(line)")
# Seconds: the cursor waits, the opening types slowly enough to read, then a row of the portrait lands every ROW.
WAIT, KEY, ROW = 0.35, 0.034, 0.034


@lru_cache(None)
def picture(name):
    return "data:image/webp;base64," + b64encode((ART / f"source-{name}.webp").read_bytes()).decode()


def title(text, size, x, y, color, right=False):
    path, width = engrave(text, SERIF._replace(size=size), False)
    return f'<path fill="{color}" transform="translate({x - width if right else x:.1f} {y}) scale({1 / SCALE})" d="{path}"/>', width


def plain(text, size, x, y, color=SMOKE, fit=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}"{fit}>{escape(text)}</text>'


def opening(narrow):
    """Three readable lines typed before the portrait, and the black cover that types them."""
    size, x, y = (27, 48, 74) if narrow else (23, 84, 92)
    step, line = size * ADVANCE, size * 1.6
    text, frames, at, end = "", "", WAIT, WAIT + sum(map(len, OPENING)) * KEY
    for k, full in enumerate(OPENING):
        code, down = full.lstrip(), k * line
        # A fixed length keeps the letters under the cover whatever font the reader has.
        fit = f' textLength="{len(code) * step:.1f}"'
        text += plain(code, size, x + (len(full) - len(code)) * step, y + down, ROSE if "type" in code else SMOKE, fit)
        frames += f"{at / end * 100:.2f}%{{transform:translate(0,{down:g}px);animation-timing-function:steps({len(full)},end)}}"
        at += len(full) * KEY
        frames += f"{at / end * 100 - 0.01:.2f}%{{transform:translate({len(full) * step:.1f}px,{down:g}px);animation-timing-function:steps(1,end)}}"
    top = y - size
    cover = (
        f'<g class="open"><path d="M-500 {top + line:g}H{x}V{top:g}H{x + 420}V{top + 6 * line:g}H-500Z"/>'
        f'<rect x="{x}" y="{top + size * 0.15:g}" width="{step:.1f}" height="{size * 1.1:.1f}" fill="{CREAM}"/></g>'
    )
    css = (
        f".open{{transform:translateY(3000px);animation:open {end:.2f}s backwards}}"
        f"@keyframes open{{0%{{transform:none;animation-timing-function:steps(1,end)}}{frames}}}"
    )
    return text, cover, css, end


def typing(narrow, start):
    """One black cover with a cursor at its corner. It steps down a row at a time while it sweeps along each.

    Safari repaints the whole picture at every step and pays for every animation still running, so all rows
    share these two, and both end.
    """
    width, height = SIZE[narrow]
    x0, y0, scale = PLACE[narrow]
    rows, reach = ROWS[narrow][0], 225 * scale
    line = reach / rows
    css = (
        f".down{{transform:translateY({2 * height}px);animation:down {rows * ROW:.2f}s steps({rows}) {start:.2f}s backwards}}"
        f"@keyframes down{{from{{transform:none}}to{{transform:translateY({reach:.1f}px)}}}}"
        f".along{{animation:along {ROW}s steps(4) {start:.2f}s {rows}}}@keyframes along{{to{{transform:translateX({reach:g}px)}}}}"
        f".head{{animation:wait {start:.2f}s steps(1)}}@keyframes wait{{from{{visibility:hidden}}}}"
    )
    return (
        f'<g class="down"><g class="along"><path d="M{-width} {y0 + line:.1f}H{x0}V{y0 - 20}H{3 * width}V{2 * height}H{-width}Z"/>'
        f'<rect class="head" x="{x0}" y="{y0 - 6}" width="9" height="18" fill="{CREAM}"/></g></g>'
    ), css


def scene(svg, total, narrow):
    width, height = SIZE[narrow]
    left, base, size, small = (48, 1114, 92, 29) if narrow else (84, 606, 84, 21)
    first, cover, slow, start = opening(narrow)
    covers, fast = typing(narrow, start)
    count = f"{total:,} contributions in the past year"
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, and a portrait typed in code.",
        f'<image width="{width}" height="{height}" href="{picture("narrow" if narrow else "wide")}"/>{covers}{first}{cover}'
        f'<g class="handle">{title("xzycd", size, left, base, CREAM)[0]}</g>'
        f'<g class="year">{plain(count, small, left + 2, base + size * 1.02)}</g>',
        CSS + slow + fast,
    )


def row(svg, name, text, narrow):
    width, height = (1000, 206) if narrow else (1672, 128)
    if narrow:
        parts = title(name, 60, 48, 98, CREAM)[0] + plain(text, 29, 50, 160) + title("↗", 40, 948, 92, ROSE, True)[0]
    else:
        parts = title(name, 48, 84, 80, CREAM)[0] + plain(text, 21, 640, 78) + title("↗", 32, 1588, 78, ROSE, True)[0]
    return svg(width, height, f"{name}. {text}", parts, CSS)


def render(svg, total, projects, narrow):
    return {"cat": scene(svg, total, narrow), **{name: row(svg, name, text, narrow) for name, text in projects.items()}}


CSS = f"text{{font-family:{MONO};white-space:pre;letter-spacing:.01em}}"
