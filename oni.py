from base64 import b64encode
from pathlib import Path
from random import Random

PAPER = "#f4dcc0"
RED = "#ef3920"
LINES = ("i write software.", "i pick locks.")
BIO = " ".join(LINES)


def reveal():
    rng = Random(736)
    groups = [[] for _ in range(40)]
    for y in range(92):
        for x in range(92):
            frame = int(21 * (x + y) / 182 + rng.random() * 19)
            groups[frame].append(f"M{x*8} {y*8}h9v9h-9Z")
    return (
        '<g class="intro">'
        + "".join(
            f'<path style="animation-delay:{i*50}ms" d="{"".join(parts)}"/>'
            for i, parts in enumerate(groups)
        )
        + "</g>"
    )


def portrait(narrow):
    data = b64encode(Path("art/oni.jpg").read_bytes()).decode()
    mark = Path("art/wordmark.path").read_text().strip()
    x, y = (0, 0) if narrow else (864, 0)
    label = (
        "translate(32 890) scale(.56)" if narrow else "translate(78 378) scale(1.19)"
    )
    left, top, gap = (370, 842, 50) if narrow else (85, 545, 55)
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
<g fill="{PAPER}" font-size="{32 if narrow else 40}">{bio}</g>
<svg x="{x}" y="{y}" width="736" height="736">
<image width="736" height="736" xlink:href="data:image/jpeg;base64,{data}"/>
{reveal()}
</svg>"""


def project(name, narrow):
    width = 736 if narrow else 1600
    pad = 50 if narrow else 80
    return f"""
<path stroke="#51352a" stroke-width="2" d="M{pad} 1H{width-pad}"/>
<text x="{pad}" y="73" font-size="46" fill="{PAPER}">{name}</text>
<path transform="translate({width-pad-34} 40)" d="M0 32L32 0M3 0H32V29" stroke="{RED}" stroke-width="5" fill="none"/>"""


CSS = """
.intro path{animation:uncover 50ms step-end both}
@keyframes uncover{from{opacity:1}to{opacity:0}}
@media(prefers-reduced-motion:reduce){.intro{display:none}}
"""
