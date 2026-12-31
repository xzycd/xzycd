"""Sakura: the painted cat asleep on its computer, a lettered handle, and petals on the wind."""

from base64 import b64encode
from math import ceil, cos, pi, radians, sin
from pathlib import Path
from random import Random

from pen import POSE, Nib, bayer, cycle, letters, runs, trace

PINK = "#ff91b5"
CREAM = "#ffeedc"
DUSK = "#b48d9d"
ASH = "#d7bfc6"
INK = {"rim": PINK, "core": CREAM, "shade": "#c7a6b1", "deep": "#7e5b6c"}
ATLAS = (1004, 1039)

# Atlas cell x, y, width, height, then where it sits on the painting. From art/cut.py.
PARTS = {
    "ear": (0, 682, 109, 72, 486, 106),
    "ear1": (111, 682, 108, 78, 488, 105),
    "ear2": (221, 682, 105, 84, 491, 105),
    "tip": (328, 682, 93, 71, 714, 340),
    "tip1": (423, 682, 97, 78, 716, 337),
    "tip2": (522, 682, 102, 86, 717, 333),
    "lids": (626, 682, 116, 14, 396, 221),
    "hump": (744, 682, 219, 159, 594, 112),
    "screen": (0, 843, 272, 160, 330, 342),
    "screen2": (274, 843, 275, 196, 330, 306),
    "fur": (551, 843, 261, 59, 340, 240),
}

# One joined line for the handle; the y's descender swings back under the word.
HANDLE = (
    "0.4 8.2,1.6 9.8,3.4 9.4,4.4 6,4 2.4,2.4 0.2,0.4 1.2",
    "8.6 8.6,7.2 10,5.6 9.2,4.4 5.6,4.8 1.8,6.6 0,9.4 1.6,11.6 6,12.6 9.4",
    "12.6 9.4,14.8 10,17.4 9.6,19 10,19 10,13.8 0.6,13.8 0.6,15.6 1.2,17.6 0.4,19.6 2.4,21 7,21.6 10",
    "21.6 10,21.6 10,21 3.6,22.6 0.4,26 2.6,27.4 10",
    "27.4 10,27.4 10,26.6 -1.4,24.4 -4.8,21.2 -5.2,19.8 -3.4,22.6 -1.6,30 -2,40 -2.8,47 -2.2,50.6 -0.6",
    "34.2 8.2,32.8 10,30.4 9,29.2 5,30 1,32.4 0,35.6 1.8,37.6 5.2",
    "43.8 7.4,41.4 10,38.8 8.4,38 3.6,39.4 0.4,42 0.6,44.2 3",
    "45.6 15.6,43.8 17,43 15,44.4 9.6,44.6 3,45.8 0.2,48.6 1.4",
)


def hand(size, tracking=1.3):
    return Nib(size=size, width=2.0, edge=1.2, angle=32, slant=16, tracking=tracking)


def lit(cells, at=(0, 0)):
    """Light lettering from the upper right: pink rim, cream body, a cooler lower edge."""
    tones = {}
    for x, y in cells:
        if (x + 1, y - 1) not in cells and ((x + 1, y) not in cells or (x, y - 1) not in cells):
            tone = "rim"
        elif (x - 1, y + 1) not in cells and ((x - 1, y) not in cells or (x, y + 1) not in cells):
            tone = "shade"
        else:
            tone = "core"
        tones.setdefault(tone, []).append((x + at[0], y + at[1]))
    return "".join(f'<path fill="{INK[t]}" d="{runs(p)}"/>' for t, p in tones.items())


def mono(cells, fill, at=(0, 0)):
    return f'<path fill="{fill}" d="{runs({(x + at[0], y + at[1]) for x, y in cells})}"/>'


def petal(size, frame, spin, tones):
    """One tumbling sakura petal as colour -> cells, lit from the upper right and dithered."""
    turn = radians(spin + frame * 47)
    flip = (1, 0.55, -0.75, 0.5)[frame % 4]
    squash, half = abs(flip), size / 2
    reach = ceil(half) + 1
    cells = {}
    for y in range(-reach, reach + 1):
        for x in range(-reach, reach + 1):
            cx, cy = x + 0.5, y + 0.5
            u = (cx * cos(turn) + cy * sin(turn)) / half
            v = (cy * cos(turn) - cx * sin(turn)) / half / squash
            if abs(u) >= 1:
                continue
            t = (u + 1) / 2
            width = 0.85 * t**0.5 * (1 - t**7) ** 0.5
            if abs(v) > width or (t > 0.84 and abs(v) < (t - 0.84) * 1.3):
                continue
            light = 0.55 + 0.42 * (cx - cy) / (half * 1.4) - (0.22 if flip < 0 else 0) - 0.18 * max(0, -u - 0.5)
            if abs(v) > width * 0.7 and cx - cy > 0:
                light += 0.25
            step = int(light * len(tones) + bayer(x, y) - 0.5)
            cells.setdefault(tones[max(0, min(len(tones) - 1, step))], []).append((x, y))
    return cells


SIZES = {
    "far": (3.6, ("#5c3247", "#8a5470", "#b77a95")),
    "mid": (7.5, ("#b65a82", "#e57fa5", PINK, "#ffd0de")),
    "rest": (12, ("#b65a82", "#e57fa5", PINK, "#ffd0de")),
    "near": (13, ("#a84873", "#e2719b", PINK, "#ffe0ea")),
}
FRAMES = 4
STEAM = 8


def petal_defs(spin=20):
    out = []
    for name, (size, tones) in SIZES.items():
        for k in range(FRAMES):
            paths = "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in petal(size, k, spin, tones).items())
            out.append(f'<g id="{name}{k}">{paths}</g>')
    return "".join(out)


def tumble(kind, animation):
    uses = "".join(f'<use class="f" style="--i:{k}" xlink:href="#{kind}{k}"/>' for k in range(FRAMES))
    return f'<g style="animation:{animation} step-end infinite">{uses}</g>'


def drift(rng, start, end, sway):
    turns, phase = rng.uniform(1.2, 2.4), rng.uniform(0, 2 * pi)
    points = []
    for i in range(15):
        t = i / 14
        x = start[0] + (end[0] - start[0]) * t + sway * sin(t * 2 * pi * turns + phase) * (0.25 + 0.75 * t)
        y = start[1] + (end[1] - start[1]) * t**1.2
        points.append((x, y))
    return points


def falling(rng, count, kind, sources, area, sway, speed, name, startle=False):
    """Petals that leave the blossoms and ride the wind left and down, each frozen mid-air at rest."""
    width, height = area
    css, art = [], []
    for i in range(count):
        sx, sy = sources[i % len(sources)]
        start = (sx + rng.uniform(-6, 6), sy + rng.uniform(-4, 4))
        end = (rng.uniform(-0.1, 0.55) * width, height + 12)
        points = drift(rng, start, end, sway)
        rx, ry = points[rng.randrange(4, 11)]
        frames = " ".join(
            f"{i * 100 / 14:.1f}%{{transform:translate({x - rx:.1f}px,{y - ry:.1f}px)}}" for i, (x, y) in enumerate(points)
        )
        label = f"{name}{i}"
        duration = speed * rng.uniform(0.85, 1.25)
        css.append(f"@keyframes {label}{{{frames}}}")
        if startle:
            css.append(f".purr .{label}{{animation:{label} {duration:.1f}s {i * 0.08:.2f}s linear both}}")
        else:
            css.append(f".{label}{{animation:{label} {duration:.1f}s {-rng.uniform(0, duration):.1f}s linear infinite}}")
        petal = tumble(kind, f"spin {rng.uniform(0.9, 1.6):.2f}s")
        art.append(f'<g transform="translate({rx:.0f} {ry:.0f})"><g class="{label}">{petal}</g></g>')
    return "".join(art), "".join(css)


def landing(rng, spots, sources, name):
    """Petals that glide in, settle on the lettering, rest, then are lifted off by the wind."""
    css, art = [], []
    size, tones = SIZES["rest"]
    sink = max(y for cells in petal(size, 0, 20, tones).values() for _, y in cells)
    for i, (x, y) in enumerate(spots):
        y -= sink
        sx, sy = sources[i % len(sources)]
        label, duration = f"{name}{i}", rng.uniform(15, 21)
        path = drift(rng, (sx - x, sy - y), (0, -2), 10)
        lands = 34 + i * 4
        steps = [f"{k * lands / 14:.1f}%{{transform:translate({px:.1f}px,{py:.1f}px);opacity:{1 if k else 0}}}" for k, (px, py) in enumerate(path)]
        steps += [
            f"{lands + 2}%{{transform:translate(0,0);opacity:1}}",
            "84%{transform:translate(0,0);opacity:1}",
            "87%{transform:translate(2px,-1px);opacity:1}",
            "100%{transform:translate(-140px,90px);opacity:0}",
        ]
        css.append(f"@keyframes {label}{{{''.join(steps)}}}")
        marks = []
        for start, stop in ((0, lands), (86, 100)):
            t = start
            while t < stop:
                marks.append(f"{t:.1f}%{{--pose:{round(t * 7) % FRAMES}}}")
                t += 2.2
            marks.append(f"{stop}%{{--pose:0}}")
        css.append(f"@keyframes {label}spin{{{''.join(marks)}}}")
        sprite = tumble("rest", f"{label}spin {duration:.1f}s")
        art.append(
            f'<g transform="translate({x} {y})"><g style="animation:{label} {duration:.1f}s linear infinite">'
            f'{sprite}</g></g>'
        )
    return "".join(art), "".join(css)


def tops(cells, columns):
    """Where a petal can rest: the highest inked pixel in each column asked for."""
    found = []
    for x in columns:
        ys = [y for cx, y in cells if cx in (x - 1, x, x + 1)]
        if ys:
            found.append((x, min(ys) - 1))
    return found


def piece(name, cls=""):
    ax, ay, w, h, dx, dy = PARTS[name]
    attr = f' class="{cls}"' if cls else ""
    return f'<g{attr} transform="translate({dx - ax} {dy - ay})"><use xlink:href="#atlas" clip-path="url(#c{name})"/></g>'


def pivot(x, y, cls, inner):
    return f'<g transform="translate({x} {y})"><g class="{cls}"><g transform="translate({-x} {-y})">{inner}</g></g></g>'


def steam():
    """Eight frames of two ribbons of steam, drawn on the painting's own pixel scale."""
    cell, frames, out = 2.4, STEAM, []
    for k in range(frames):
        groups = {}
        for base, rise, lag in ((0, 38, 0), (11, 24, 0.4)):
            for i in range(rise):
                h = i / rise
                cx = base + (1.5 + 5 * h) * sin(2 * pi * (h * 1.2 - (k + lag * frames) / frames)) + 3 * h
                half = 1.5 - 0.8 * h
                if h > 0.55 and bayer(k, i) < (h - 0.55) * 2.2:
                    continue
                for x in range(round(cx - half), round(cx + half) + 1):
                    tone = "#a48a9c" if x == round(cx - half) else "#77606f"
                    groups.setdefault(tone, []).append((x, -i))
        paths = "".join(f'<path fill="{c}" d="{runs(p)}"/>' for c, p in groups.items())
        out.append(f'<g class="f" style="--i:{k}">{paths}</g>')
    return f'<g transform="translate(222 436) scale({cell})" style="animation:steam 2.8s step-end infinite">{"".join(out)}</g>'


def dream():
    sprite = (
        "  #       #",
        "  ##     ##",
        "  # ##### #  ######",
        " #         ##      ##",
        " #                  #",
        " # ##   ##          #",
        " #    +      #######",
        "  #        ##       ##",
        "   ########  ######  #",
        "                  ###",
    )
    cells = {(x, y) for y, row in enumerate(sprite) for x, ch in enumerate(row) if ch == "#"}
    return (
        '<g class="dream" transform="translate(405 370) scale(5.5)" shape-rendering="crispEdges">'
        f'{mono(cells, PINK)}<rect x="6" y="6" width="1" height="1" fill="{CREAM}"/>'
        f'<path class="sleep" fill="{CREAM}" d="M13-1h3v1h-1v1h-1v1h2v1h-3V1h1V0h-1z"/></g>'
    )


def screen_words():
    small = Nib(size=12, width=1.6, edge=1.0, angle=32, slant=16, tracking=1.3)
    cat, cat_w = letters("cat", small)
    purr, purr_w = letters("purr", small)
    caret = trace(("0 0,5 0.3",), small)
    return (
        f'<g transform="translate({468 - cat_w * 1.2:.0f} 420) scale(2.4)">'
        f'<g class="calm">{mono(cat, PINK)}<g class="caret">{mono(caret, PINK, (cat_w + 3, 0))}</g></g>'
        f'<clipPath id="pen"><rect class="nibbed" x="-4" y="-30" width="{purr_w + 8}" height="44"/></clipPath>'
        f'<g class="said" clip-path="url(#pen)">{mono(purr, "#ffc3d5")}</g></g>'
    )


def painting(data):
    clips = "".join(f'<clipPath id="c{n}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>' for n, (x, y, w, h, _, _) in PARTS.items())
    defs = (
        f'<image id="atlas" width="{ATLAS[0]}" height="{ATLAS[1]}" style="image-rendering:pixelated" xlink:href="data:image/webp;base64,{data}"/>'
        '<clipPath id="paw"><path d="M364 268L382 245H403L430 266 412 301H372Z"/></clipPath>'
        f'<clipPath id="cbase"><rect width="1004" height="680"/></clipPath>{clips}'
    )
    cat = (
        '<use xlink:href="#atlas" clip-path="url(#cbase)"/>'
        + piece("screen")
        + piece("screen2", "bright")
        + screen_words()
        + dream()
        + steam()
        + pivot(700, 270, "breath", piece("hump"))
        + piece("ear", "e0") + piece("ear1", "e1") + piece("ear2", "e2")
        + piece("tip", "t0") + piece("tip1", "t1") + piece("tip2", "t2")
        + '<path class="look" fill="#ffeedc" d="M410 224h5v5h-5zM491 224h5v5h-5z"/>'
        + piece("lids", "lids")
        + piece("fur", "fur")
        + pivot(395, 245, "knead", '<use xlink:href="#atlas" clip-path="url(#paw)"/>')
    )
    return defs, cat


BLOSSOMS = [(760, 45), (818, 100), (955, 130), (895, 180), (940, 12), (700, 85)]


def scene(svg, total, narrow):
    width, height = (1000, 1170) if narrow else (1672, 680)
    unit = 4 if narrow else 3
    art_at = (-4, 488) if narrow else (668, 0)
    origin = (14, 76) if narrow else (30, 100)
    size = 40 if narrow else 44
    data = b64encode(Path("art/sakura.webp").read_bytes()).decode()
    defs, cat = painting(data)
    rng = Random(875)

    handle = {(x + origin[0], y + origin[1]) for x, y in trace(HANDLE, hand(size))}
    count = f"{total:,}"
    digits, digits_w = letters(count, hand(min(19, 76 / len(count)) if narrow else 22))
    label = hand(7.2 if narrow else 8.5, 1.9)
    top_line, top_w = letters("contributions", label)
    low_line, low_w = letters("in the past year", label)
    base = 127 if narrow else 170
    left = origin[0] + 2
    words_x = left + digits_w + 9
    ink = (
        f'<g class="handle">{lit(handle)}</g>'
        + lit(digits, (left, base))
        + mono(top_line, ASH, (words_x, base - (13 if narrow else 16)))
        + mono(low_line, DUSK, (words_x, base))
    )

    sources = [((art_at[0] + x) / unit, (art_at[1] + y) / unit) for x, y in BLOSSOMS]
    area = (width / unit, height / unit)
    far, far_css = falling(rng, 14, "far", sources, area, 7, 17, "pf")
    mid, mid_css = falling(rng, 9, "mid", sources, area, 12, 12, "pm")
    near, near_css = falling(rng, 2, "near", sources[:3], area, 20, 7.5, "pn")
    columns = [origin[0] + round(c * size / 10 * 1.0) for c in (16.5, 33, 41.5, 53)]
    rest, rest_css = landing(rng, tops(handle, columns), sources, "pl")
    gust, gust_css = falling(Random(3), 5, "mid", sources[:4], area, 6, 1.6, "pg", True)

    title = f"xzycd. {total:,} contributions in the past year."
    return svg(
        width,
        height,
        title,
        f"""
<defs>{defs}{petal_defs()}</defs>
<g transform="scale({unit})">{far}</g>
<g transform="translate({art_at[0]} {art_at[1]})">{cat}</g>
<g transform="scale({unit})">{mid}
<clipPath id="write"><rect class="writing" x="0" y="0" width="{width / unit}" height="{height / unit}"/></clipPath>
<g clip-path="url(#write)">{ink}</g>
{rest}<g class="gust">{gust}</g>{near}</g>""",
        CSS + far_css + mid_css + near_css + rest_css + gust_css,
    )


def row(svg, name, text, narrow):
    width, height = (1000, 200) if narrow else (1672, 128)
    unit = 4 if narrow else 3
    title_nib = hand(13 if narrow else 16)
    word, word_w = letters(name, title_nib)
    line, line_w = letters(text, hand(7 if narrow else 9, 2.2))
    arrow, _ = letters("↗", Nib(size=15, width=1.4, edge=0.9, angle=32))
    mark = petal(10, 0, 20 if name == "hemlock" else 80, SIZES["near"][1])
    if narrow:
        word_at, line_at, mark_at, arrow_at = (34, 23), (34, 44), (17, 16), (224, 24)
    else:
        word_at, line_at, mark_at, arrow_at = (46, 30), (186, 29), (27, 22), (522, 31)
    petals = "".join(f'<path fill="{c}" d="{runs({(x + mark_at[0], y + mark_at[1]) for x, y in p})}"/>' for c, p in mark.items())
    return svg(
        width,
        height,
        f"{name}. {text}",
        f"""<g transform="scale({unit})">{petals}{lit(word, word_at)}{mono(line, ASH, line_at)}{mono(arrow, PINK, arrow_at)}</g>""",
    )


def render(svg, total, projects, narrow):
    files = {"cat": scene(svg, total, narrow)}
    files.update({name: row(svg, name, text, narrow) for name, text in projects.items()})
    return files


CSS = POSE + cycle("spin", FRAMES) + cycle("steam", STEAM) + """
.writing{animation:write 1.9s steps(38) backwards;transform-origin:0 0}
@keyframes write{from{transform:scaleX(0)}}
.breath{animation:breathe 5.2s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:none}40%,52%{transform:scaleY(1.024)}}
.e0{animation:e0 11s step-end infinite}
@keyframes e0{86%{opacity:0}89.5%{opacity:1}91%{opacity:0}92%{opacity:1}}
.e1,.e2,.t1,.t2,.lids,.bright,.said,.gust{opacity:0}
.e1{animation:e1 11s step-end infinite}
@keyframes e1{0%,87%,89.5%,92%{opacity:0}86%,88.6%,91%{opacity:1}}
.e2{animation:e2 11s step-end infinite}
@keyframes e2{0%,88.6%{opacity:0}87%{opacity:1}}
.t0{animation:t0 7.4s step-end infinite}
@keyframes t0{30%{opacity:0}50%{opacity:1}70%{opacity:0}73%{opacity:1}}
.t1{animation:t1 7.4s step-end infinite}
@keyframes t1{0%,34%,50%,73%{opacity:0}30%,46%,70%{opacity:1}}
.t2{animation:t2 7.4s step-end infinite}
@keyframes t2{0%,46%{opacity:0}34%{opacity:1}}
.lids{animation:blink 13s 3s step-end infinite}
@keyframes blink{0%,79%{opacity:0}69%{opacity:1}}
.caret{animation:caret 1.1s step-end infinite}
@keyframes caret{50%{opacity:0}}
.purr .lids,.purr .bright,.purr .said{opacity:1;animation:none}
.look{transform:translateX(calc(var(--look,0) * 7px));opacity:max(var(--look,0),calc(-1 * var(--look,0)))}
.knead{animation:knead 32s steps(3) infinite}
@keyframes knead{0%,80%,81.5%,83%,100%{transform:none}81%,82%{transform:scaleY(1.14)}}
.calm{animation:nap 32s step-end infinite}
.dream{opacity:0;animation:dream 32s step-end infinite}
.sleep{animation:snore 32s steps(3) infinite}
@keyframes nap{0%,94%{opacity:1}82%{opacity:0}}
@keyframes dream{0%,94%{opacity:0}82%{opacity:1}}
@keyframes snore{0%,82%,88%{transform:none}87%,93%,100%{transform:translate(1px,-2px)}}
.purr .calm,.purr .dream{opacity:0;animation:none}
.purr .nibbed{animation:write .7s steps(12) backwards}
.purr .breath{animation:purr .14s steps(2) 10}
@keyframes purr{50%{transform:scaleY(1.018)}}
.purr .e0,.purr .e1,.purr .e2{animation-duration:1.4s;animation-delay:-1.2s}
.purr .t0,.purr .t1,.purr .t2{animation-duration:.9s;animation-delay:-.25s}
.purr .gust{opacity:1}
@media (prefers-reduced-motion:reduce){.gust{display:none}}
"""
