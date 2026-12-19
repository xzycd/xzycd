"""Render the profile with fontTools and Cormorant Garamond Italic.

Run python3 bloom.py "/path/to/CormorantGaramond-Italic[wght].ttf"
Font source https://github.com/google/fonts/tree/main/ofl/cormorantgaramond
"""

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont
from random import Random
from math import sin, cos, sqrt
from pathlib import Path
import html
import sys

font = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": 495})
glyphs = font.getGlyphSet()


def typepath(word, x, y, width):
    coords = []
    offset = 0
    for ch in word:
        glyph = glyphs[font.getBestCmap()[ord(ch)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        coords.append(f'<path transform="translate({offset})" d="{pen.getCommands()}"/>')
        offset += glyph.width - 29
    scale = round(width / offset, 5)
    return (
        f'<g transform="translate({x} {y}) scale({scale} -{scale})">' + "\n".join(coords) + "</g>"
    )


r = Random(48)


def rnd(a, b):
    return round(r.uniform(a, b), 1)


def svg(name, w, h, title, content, css):
    Path(name + ".svg").write_text(
        f"""<svg id="still" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<title>{title}</title>
<style>
text {{font-family:Menlo,Consolas,monospace}}
#still:target *{{animation:none!important}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="100%" height="100%" fill="#000"/>
{content}
</svg>
"""
    )


def symbol(name, d):
    return f'<g id="{name}">{d}</g>'


def use(name, attrs=""):
    return f'<use xlink:href="#{name}" {attrs}/>'


def branch(x, y, angle, length, width, depth, weight):
    a = angle + rnd(-0.3, 0.3)
    endx = round(x + cos(a) * length, 1)
    endy = round(y + sin(a) * length, 1)
    midx = round(x + cos(angle) * length * 0.56, 1)
    midy = round(y + sin(angle) * length * 0.56, 1)
    cut = f"M{x} {y}Q{midx} {midy} {endx} {endy}"
    wood.append(f'<path d="{cut}" stroke-width="{round(width,2)}"/>')
    if width > 2.7:
        grain.append(
            f'<path d="{cut}" transform="translate(0 {round(width*.3,1)})" stroke-width="{round(width*.075,1)}"/>'
        )
    if depth < 3 and r.random() < weight:
        for i in range(r.choice([1, 1, 2, 3])):
            s = rnd(0.29, 0.93) * (1 if depth else 0.7)
            petals.append(
                use(
                    r.choice(["sakura", "sakura", "bud", "bud", "bud"]),
                    f'transform="translate({round(endx+rnd(-9,9),1)} {round(endy+rnd(-9,9),1)}) rotate({r.randrange(360)}) scale({s:.2f} {s*rnd(.54,1):.2f})" color="{r.choice(colors)}"',
                )
            )
    if depth:
        branch(
            endx, endy, a + rnd(-0.4, 0.4), length * rnd(0.7, 0.93), width * 0.77, depth - 1, weight
        )
        branch(
            endx,
            endy,
            a + r.choice([-1, 1]) * rnd(0.45, 1.14),
            length * rnd(0.5, 0.8),
            width * 0.59,
            depth - 1,
            weight,
        )


colors = ["#fa95a7", "#bc4969", "#ffb9bc", "#f57991", "#e05778", "#ffe1d9"]
wood = []
grain = []
petals = []
for params in [
    (1220, 41, 2.95, 107, 21, 5, 0.65),
    (1103, 65, 2.35, 76, 12, 5, 0.82),
    (1130, 64, 3.8, 66, 8, 4, 0.78),
    (1222, 10, 3.16, 101, 12, 5, 0.62),
    (1231, 93, 2.14, 74, 14, 5, 0.72),
    (1127, 198, 2.83, 65, 6, 4, 0.95),
    (1218, 241, 2.36, 51, 7, 4, 0.69),
    (905, 80, 2.91, 60, 4, 4, 0.56),
    (833, 67, 3.56, 50, 3, 3, 0.9),
]:
    branch(*params)
bud = '<path fill="currentColor" d="M0 0C-7-8-4-15-1-16L1-13L4-15Q10-6 0 0"/>'
flower = "".join(use("bud", f'transform="rotate({i*72})"') for i in range(5))
flower += '<path stroke="#902439" stroke-width="1" d="M-1 -8L1 7M-7 0L8 -2M-5 -6L5 5M-5 5L4 -7"/><circle fill="#fff1cd" r="2"/>'
tree = (
    '<g fill="none" stroke="#291e23" stroke-linecap="round">'
    + "\n".join(wood)
    + '</g><g stroke="#aa6670" opacity=".8" fill="none">'
    + "\n".join(grain)
    + "</g>\n"
    + "\n".join(petals)
)
name = """<g transform="translate(82 146) skewX(-8)" fill-rule="evenodd">
<path d="M0 0H34L48 35L66 0H97L65 56L94 111H60L46 78L29 111H-3L29 55Z"/>
<path d="M102 0H182V23L134 85H181V111H98V87L146 26H102Z"/>
<path d="M191 0H221V80L227 86H244V0H274V124L246 152H155L176 126H238L244 120V111H213L191 89Z"/>
<path d="M307 0H349L370 21V44H340V32L334 26H321L315 32V79L321 85H334L340 79V68H370V90L349 111H307L285 89V22Z"/>
<path d="M435 -46H465V111H403L381 89V22L403 0H435ZM435 26H417L411 32V79L417 85H435Z"/>
</g>"""

defs = "<defs>" + symbol("bud", bud) + symbol("sakura", flower) + symbol("word", name) + "</defs>"
css = """
@keyframes settle{0%{opacity:0;transform:translateX(-22px)}45%{opacity:1;transform:translateX(6px)}100%{opacity:1;transform:none}}
@keyframes breeze{0%,100%{transform:rotate(-.35deg)}55%{transform:rotate(.8deg)}}
@keyframes drift{0%{transform:translate(0,-20px) rotate(0)}35%{transform:translate(-152px,134px) rotate(135deg)}66%{transform:translate(-321px,300px) rotate(246deg)}100%{transform:translate(-560px,510px) rotate(400deg)}}
@keyframes turn{0%,100%{transform:scaleX(1)}50%{transform:scaleX(-.8)}}
@keyframes ripple{0%,100%{transform:translateX(-7px)}50%{transform:translateX(12px)}}
@keyframes enter{from{transform:translateY(17px);opacity:0}to{transform:none;opacity:1}}
.tree{animation:breeze 8s ease-in-out infinite;transform-origin:1200px 50px}
.petal{animation:drift 10s linear infinite}
.flip{animation:turn 2.8s ease-in-out infinite}
.water{animation:ripple 5s ease-in-out infinite}
.line{animation:settle .19s steps(4) both}
"""
code = "for(petal of blossoms){petal.x+=wind(t);petal.y+=gravity;}const sky=0x000000;let moon=orbit(time);requestAnimationFrame(draw);"
moon = []
for i in range(-19, 20):
    dx = int(sqrt(1 - (i / 19.6) ** 2) * 166)
    amount = int(dx * 2 / 5.6)
    row = html.escape((code * 2)[(i * 51) % len(code) :][:amount])
    moon.append(
        f'<text x="{855-dx}" y="{218+i*8}" font-size="9.5" font-weight="bold" textLength="{dx*2}" lengthAdjust="spacingAndGlyphs" class="line" style="animation-delay:{(i+19)*.052:.2f}s">{row}</text>'
    )
moon = (
    '<circle cx="855" cy="216" r="158" fill="#564347" style="animation:enter 1.3s 1.8s both"/>'
    + '<g fill="#ffede1">'
    + "\n".join(moon)
    + "</g>"
)


def ridge(vertices, color):
    points = []
    for (x, y), (xx, yy) in zip(vertices, vertices[1:]):
        for t in range(x, xx, 3):
            height = round(y + (yy - y) * (t - x) / (xx - x) + rnd(-3, 3))
            points.append(f"{t},{height}")
    path = f'<path fill="{color}" d="M' + " ".join(points) + 'V382H540Z"/>'
    detail = []
    for i, pt in enumerate(points):
        x, y = map(int, pt.split(","))
        if y >= 378:
            continue
        if color == "#0e0b10":
            ht = int(rnd(2, 15))
            detail.append(f"M{x-2} {y+4}l2 -{ht} 3 {ht}z")
        elif color == "#57464e" and i % 2 == 0:
            length = min(378 - y, round(rnd(2, 32)))
            detail.append(f"M{x} {y}l-{length} {length} {length-3} -{length//2}z")
    return (
        path
        + '<path d="'
        + " ".join(detail)
        + '" fill="'
        + ("#a98686" if color == "#57464e" else color)
        + '" opacity=".58"/>'
    )


hills = ridge(
    [
        (540, 382),
        (624, 349),
        (691, 315),
        (740, 343),
        (785, 317),
        (803, 315),
        (843, 271),
        (860, 268),
        (899, 311),
        (914, 303),
        (987, 337),
        (1070, 265),
        (1122, 305),
        (1200, 259),
    ],
    "#57464e",
)
hills += ridge(
    [
        (540, 382),
        (664, 323),
        (736, 361),
        (802, 343),
        (852, 362),
        (971, 280),
        (993, 282),
        (1057, 318),
        (1105, 264),
        (1200, 221),
    ],
    "#261e26",
)
hills += ridge(
    [
        (540, 382),
        (582, 361),
        (657, 345),
        (756, 379),
        (954, 355),
        (1072, 320),
        (1109, 326),
        (1200, 266),
    ],
    "#0e0b10",
)
lake = []
for i in range(109):
    y = int(rnd(384, 500))
    x = int(850 + rnd(-1, 1) * (205 - (y - 384) * 1.48))
    length = round(rnd(8, 78) * (1 - (y - 384) / 158))
    color = r.choice(["#f19fa7", "#bb6f88", "#ffede1", "#d498a9"])
    lake.append(
        f'<path class="water" style="animation-delay:-{rnd(0,5)}s" stroke="{color}" opacity="{(.88-(y-384)/144)*rnd(.4,1):.2f}" d="M{x-length//2} {y}h{length}"/>'
    )
drift = []
for i in range(27):
    x = r.randrange(520, 1510)
    drift.append(
        f'<g transform="translate({x} -15)"><g class="petal" style="animation-delay:-{rnd(0,14)}s;animation-duration:{rnd(7,15)}s"><g class="flip" style="animation-delay:-{rnd(0,3)}s">'
        + use("bud", f'color="{r.choice(colors)}" transform="scale({rnd(.3,.9)})"')
        + "</g></g></g>"
    )
css += """
@keyframes type{0%{opacity:0;transform:translateX(-22px)}35%{opacity:.6;transform:translateX(12px)}60%{opacity:1;transform:translateX(-3px)}100%{opacity:1;transform:none}}
@keyframes fly{0%,100%{transform:translate(-5px,0)}50%{transform:translate(8px,-9px)}}
@keyframes flap{0%,100%{transform:scaleY(1)}45%{transform:scaleY(.28)}}

@keyframes ink{from{visibility:hidden}to{visibility:visible}}
.slices{visibility:hidden;animation:vanish .01s 1.05s both}
@keyframes vanish{from{visibility:visible}to{visibility:hidden}}
.ink{animation:ink .01s 1.05s both}
.slice{animation:type .35s steps(6) both}
.birds{animation:fly 7s ease-in-out infinite}
.wing{animation:flap 2.4s ease-in-out infinite}
.small{display:none}
@media(max-width:620px){.wide{display:none}.small{display:inline}}
"""
intro = '<g class="slices" fill="#fff2e8">'
for i in range(16):
    y = 60 + i * 16
    defs = defs.replace(
        "</defs>",
        f'<clipPath id="strip{i}"><rect x="22" y="{y}" width="555" height="16.15"/></clipPath></defs>',
    )
    intro += (
        f'<g clip-path="url(#strip{i})"><g class="slice" style="animation-delay:{.045*i:.2f}s">'
        + use("word")
        + "</g></g>\n"
    )
intro += """</g>
<use xlink:href="#word" class="ink" fill="#fff2e8"/>
<g fill="#e1ccd0" style="animation:enter .8s .8s both">
<text class="wide" x="80" y="357" font-size="23">Security tools for the terminal.</text>
<text class="small" x="78" y="365" font-size="42">Security tools<tspan x="78" dy="52">for the terminal.</tspan></text>
</g>"""
birds = '<g class="birds" fill="#edc0b9">'
for i, (x, y, size) in enumerate([(607, 205, 1), (641, 181, 0.65), (655, 219, 0.44)]):
    birds += f'<g transform="translate({x} {y}) rotate(-17) scale({size})"><path class="wing" style="animation-delay:-{.52*i}s" d="M-23 -9Q-9 -9 0 0Q9 -12 23 -11Q8 -7 0 5Q-10 -5 -23 -9"/></g>'
birds += "</g>"
hills += '<path stroke="#62474e" fill="none" d="M575 382H1190M666 393h112m172 0h90M578 415h136m278 3h83m-458 17h50"/>'
svg(
    "bloom",
    1200,
    510,
    "xzycd — Night bloom",
    defs
    + moon
    + hills
    + "\n".join(lake)
    + intro
    + birds
    + '<g class="tree">'
    + tree
    + "</g>"
    + "\n".join(drift),
    css,
)
strip_css = """
@keyframes rise{from{transform:translateY(25px);opacity:0}to{transform:none;opacity:1}}
@keyframes show{0%{clip-path:inset(0 100% 0 0)}100%{clip-path:inset(0 0 0 0)}}
@keyframes draw{0%{stroke-dashoffset:1}100%{stroke-dashoffset:0}}
@keyframes nod{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}
@keyframes door{0%,90%,100%{transform:scaleX(1)}38%,58%{transform:scaleX(.16)}}
@keyframes point{0%,70%,100%{transform:none}80%{transform:translate(5px,-5px)}}
.label{animation:rise .75s both}
.detail{animation:show 1s .75s steps(32) both}
.arrow{animation:point 7s infinite}
.flower{transform-origin:88px 99px;animation:nod 7s ease-in-out infinite}
.trace{stroke-dasharray:1;animation:draw 1.7s ease-in-out both}
.door{animation:door 9s ease-in-out infinite;transform-origin:61px 65px}
.compact{display:none}
@media(max-width:620px){
.full{display:none}.compact{display:inline}

.word{transform:scale(1.14);transform-origin:147px 65px}
}
"""
hemlock = """<g class="flower" fill="none" stroke="#f59ba7" stroke-width="2.2" stroke-linecap="round">
<path class="trace" pathLength="1" d="M88 103Q80 66 66 48M84 84Q90 62 106 54M82 79L54 68M77 67L91 41M92 70L112 70"/>
<path fill="#f590a3" stroke="none" d="M84 89Q69 78 52 85Q66 96 84 89M86 89Q105 76 116 83Q103 94 86 89"/>
"""
for x, y, s in [(66, 48, 1), (91, 41, 0.85), (106, 54, 0.74), (54, 68, 0.59), (112, 70, 0.5)]:
    hemlock += f'<g transform="translate({x} {y}) scale({s})">'
    for a in range(-65, 75, 22):
        hemlock += f'<g transform="rotate({a})"><path d="M0 0V-13"/><circle fill="#ffc9cb" cy="-14" r="2.2"/></g>'
    hemlock += "</g>"
hemlock += "</g>"
gate = """<g fill="none" stroke="#f59ba7" stroke-width="3">
<path class="trace" pathLength="1" d="M49 103H118M55 103V58A29 29 0 0 1 113 58V103M61 103V58A23 23 0 0 1 107 58V103"/>
<g class="door" stroke-width="2.5"><path d="M61 59Q84 12 107 59M61 59H107M70 44V102M79 37V102M89 37V102M98 44V102M61 92H107M107 59V103"/></g>
</g>"""
for title, desc, compact, icon in [
    (
        "hemlock",
        "Inspect npm and PyPI packages before installing.",
        "Inspect npm and PyPI|packages before install.",
        hemlock,
    ),
    (
        "gatecrash",
        "Replay one request across different accounts.",
        "Replay requests across|different accounts.",
        gate,
    ),
]:
    word = typepath(title, 147, 80, 183 if title == "hemlock" else 212)
    graphic = f"""{icon}
<g class="label" fill="#fff2e8"><g class="word">{word}</g></g>
<g class="detail" fill="#dfd0d2">
<text class="full" x="416" y="74" font-size="23" textLength="{len(desc)*13.7:.1f}" lengthAdjust="spacingAndGlyphs">{desc}</text>
<text class="compact" x="420" y="53" font-size="42">{compact.split("|")[0]}<tspan x="420" dy="48">{compact.split("|")[1]}</tspan></text>
</g>
<path class="arrow" stroke="#f59ba7" fill="none" stroke-width="3" d="M1120 79l25 -25h-23m23 0v23"/>"""
    svg(title, 1200, 128, title + " — " + desc, graphic, strip_css)
