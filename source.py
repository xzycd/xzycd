"""The profile picture written in code, one line at a time.

art/portrait.py bakes the finished page into a picture. Here a cursor writes it like an editor: a black cover
hides what is still to come and steps along each line, slowly at first.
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
# The page: how many lines, their height, the size of their letters, and where they start and end.
LINES = {False: (20, 38, 23, 84, 1560), True: (22, 44.5, 29, 48, 990)}
ROWS = {False: (7, 0.96), True: (5, 1.13)}  # fine rows over the figure in each line, and the width of their letters
FADE = {False: ((84, 700, 1000, 1400, 1640), (0.92, 0.72, 0.42, 0.3, 0)), True: ((48, 500, 1000), (0.9, 0.62, 0.25))}
DENSITY = {False: 1, True: 1}  # pixels baked per canvas unit: phones show the small picture about 930 pixels wide
SERIF = Nib(70, 0.9, 0.22, 0, 0, False, 1.6)
# Seconds: the cursor waits, the first lines are written slowly enough to read, and the rest at the last pace.
WAIT, PACE, STEPS = 0.35, (0.75, 0.6, 0.48, 0.38, 0.3, 0.24), 50
EVERY, TIMES, CLEAR = 60, 30, 0.8  # it deletes the page and writes it again each minute, for half an hour


def listing(count):
    """The readable lines: the script's own account of how the light falls, without its comments."""
    text = (ART / "portrait.py").read_text().split("def light():")[1]
    return ["def light():", *(row for row in text.split("\n") if row.strip() and row.strip()[0] not in "#\"")][:count]


@lru_cache(None)
def picture(name):
    return "data:image/webp;base64," + b64encode((ART / f"source-{name}.webp").read_bytes()).decode()


def title(text, size, x, y, color, right=False):
    path, width = engrave(text, SERIF._replace(size=size), False)
    return f'<path fill="{color}" transform="translate({x - width if right else x:.1f} {y}) scale({1 / SCALE})" d="{path}"/>', width


def plain(text, size, x, y, color=SMOKE):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}">{escape(text)}</text>'


def writing(narrow):
    """The cover, a cursor at its corner and the light it trails, moved along every line by one animation.

    Safari repaints the whole picture at every step and pays for every animation still running, so there is
    one, and it ends. Safari also skips the writing when the page is refreshed, so copies wait to run later. A
    copy that hasn't started costs next to nothing, where a single endless animation would be paid for all the time.
    """
    width, height = SIZE[narrow]
    count, line, size, left, right = LINES[narrow]
    paces = [PACE[min(k, len(PACE) - 1)] for k in range(count)]
    step, end, at, frames = size * ADVANCE, WAIT + sum(paces), WAIT, ""
    for k, (pace, text) in enumerate(zip(paces, listing(count))):
        # The cursor writes to the end of the text, then hurries across the rest of the line.
        stop = min(right - left, len(text) * step)
        for x, share, steps in ((0, 0.75, min(len(text), round(pace * STEPS))), (stop, 0.25, 4)):
            frames += f"{at / end * 100:.2f}%{{transform:translate({x:.1f}px,{k * line:g}px);animation-timing-function:steps({steps},end)}}"
            at += pace * share
        frames += f"{at / end * 100 - 0.01:.2f}%{{transform:translate({right - left}px,{k * line:g}px);animation-timing-function:steps(1,end)}}"
    # Each deletion overlaps the writing after it, or the finished picture would flash between them.
    runs = [f"write {end:.2f}s backwards"]
    for start in range(EVERY, EVERY * (TIMES + 1), EVERY):
        runs += [f"clear {CLEAR}s steps({count},end) {start - CLEAR + 0.04:g}s", f"write {end:.2f}s {start}s"]
    css = (
        f".pen{{transform:translateY({2 * height}px);animation:{','.join(runs)}}}"
        f"@keyframes clear{{0%{{transform:translateY({(count - 1) * line:g}px)}}to{{transform:translateY({-line:g}px)}}}}"
        f"@keyframes write{{0%{{transform:none;animation-timing-function:steps(1,end)}}{frames}}}"
    )
    return (
        f'<linearGradient id="wake"><stop stop-color="{ROSE}" stop-opacity="0"/><stop offset="1" stop-color="{ROSE}" stop-opacity=".22"/></linearGradient>'
        f'<g class="pen"><path d="M{-2 * width} {line:g}H{left}V0H{3 * width}V{2 * height}H{-2 * width}Z"/>'
        f'<rect x="{left - 320}" y="{line * 0.12:.1f}" width="320" height="{line * 0.8:.1f}" fill="url(#wake)"/>'
        f'<rect x="{left}" y="{line * 0.12:.1f}" width="{step:.1f}" height="{line * 0.8:.1f}" fill="{ROSE}"/></g>'
    ), css


def scene(svg, total, narrow):
    width, height = SIZE[narrow]
    left, base, size, small = (48, 1114, 92, 29) if narrow else (84, 606, 84, 21)
    pen, moves = writing(narrow)
    count = f"{total:,} contributions in the past year"
    return svg(
        width,
        height,
        f"xzycd. {total:,} contributions in the past year, and a portrait typed in code.",
        f'<image width="{width}" height="{height}" href="{picture("narrow" if narrow else "wide")}"/>{pen}'
        f'<g class="handle">{title("xzycd", size, left, base, CREAM)[0]}</g>'
        f'<g class="year">{plain(count, small, left + 2, base + size * 1.02)}</g>',
        CSS + moves,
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
