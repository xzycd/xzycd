from base64 import b64encode
from pathlib import Path
from random import Random
from math import sin

PAPER = "#f4dcc0"
RED = "#ef3920"
LINES = ("i write software.", "i pick locks.")
BIO = " ".join(LINES)


def reveal():
    rng = Random(736)
    groups = [[] for _ in range(40)]
    sparks = [[] for _ in groups]
    for y in range(92):
        for x in range(92):
            rise = (91 - y + x * 0.38 + 6 * sin(x / 8)) / 130
            frame = min(39, max(0, int(29 * rise + rng.random() * 11)))
            groups[frame].append(f"M{x*8} {y*8}h9v9h-9Z")
            if rng.random() < 0.18:
                sparks[frame].append(f"M{x*8} {y*8}h8v8h-8Z")
    paths = []
    for i, parts in enumerate(groups):
        paths.append(f'<path style="animation-delay:{i*48}ms" d="{"".join(parts)}"/>')
    for i, parts in enumerate(sparks):
        color = PAPER if i % 5 == 0 else RED
        dx, dy = rng.randrange(-8, 9) * 8, rng.randrange(6, 23) * 8
        paths.append(
            f'<path class="spark" fill="{color}" style="animation-delay:{i*48}ms;--x:{dx}px;--y:-{dy}px" d="{"".join(parts)}"/>'
        )
    return '<g class="intro">' + "".join(paths) + "</g>"


def portrait(narrow):
    data = b64encode(Path("art/oni.jpg").read_bytes()).decode()
    mark = Path("art/wordmark.path").read_text().strip()
    x, y = (0, 0) if narrow else (864, 0)
    label = (
        "translate(32 890) scale(.56)" if narrow else "translate(78 378) scale(1.19)"
    )
    left, top, gap = (392, 842, 51) if narrow else (85, 545, 55)
    bio = "".join(
        f'<text x="{left}" y="{top+i*gap}">{line}</text>'
        for i, line in enumerate(LINES)
    )
    star = (
        ""
        if narrow
        else f'<path transform="translate(121 121)" fill="{RED}" d="M0 -52L7 -10L31 -31L10 -7L52 0L10 7L31 31L7 10L0 52L-7 10L-31 31L-10 7L-52 0L-10 -7L-31 -31L-7 -10Z"/>'
    )
    return f"""
{star}
<path transform="{label}" fill="{PAPER}" d="{mark}"/>
<g fill="{PAPER}" font-size="{38 if narrow else 44}">{bio}</g>
<svg x="{x}" y="{y}" width="736" height="736">
<image width="736" height="736" xlink:href="data:image/jpeg;base64,{data}"/>
{reveal()}
</svg>"""


def project(name, narrow):
    width = 736 if narrow else 1600
    pad = 50 if narrow else 80
    return f"""
<path stroke="#51352a" stroke-width="2" d="M{pad} 1H{width-pad}"/>
<text style="font-family:Georgia,'Times New Roman',serif;font-style:italic;letter-spacing:-1.6px" x="{pad}" y="74" font-size="56" fill="{PAPER}">{name}</text>
<path transform="translate({width-pad-34} 40)" d="M0 32L32 0M3 0H32V29" stroke="{RED}" stroke-width="5" fill="none"/>"""


CSS = """
text{font-family:"Helvetica Neue",Arial,sans-serif;letter-spacing:-1.4px}
.intro path{animation:uncover 48ms step-end both}
.intro .spark{animation:lift 384ms steps(8) both}
@keyframes lift{
  0%{opacity:0;transform:translateY(12px)}
  12%{opacity:1;transform:translateY(0)}
  55%{opacity:.85}
  100%{opacity:0;transform:translate(var(--x),var(--y))}
}
@keyframes uncover{from{opacity:1}to{opacity:0}}
@media(prefers-reduced-motion:reduce){.intro{display:none}}
"""
