from base64 import b64encode
from math import sin
from pathlib import Path
from random import Random

PAPER = "#f4dcc0"
RED = "#ef3920"
MASK = [
    "  #             #  ",
    " ##             ## ",
    " ##             ## ",
    " ###   #####   ### ",
    "  ### ####### ###  ",
    "  # ## ## ## ## #  ",
    "   ### # # # ###   ",
    "  ##  #######  ##  ",
    "  ####  ###  ####  ",
    " #    ##   ##    # ",
    " ## #  #####  # ## ",
    "  #### # # # ####  ",
    "   ## ## # ## ##   ",
    "   #  #######  #   ",
    "    ##  ###  ##    ",
    "    # #     # #    ",
    "    # ####### #    ",
    "     #       #     ",
    "      #######      ",
    "        ###        ",
]


# GitHub's image proxy sends SVG uncompressed, so each desktop slice carries only its own rows.
# Cut from art/oni.jpg with jpegtran -copy all -crop, on 16 px blocks to stay lossless.
CROPS = {
    "cat": ("oni-cat", 0, 496),
    "hemlock": ("oni-hemlock", 480, 144),
    "gatecrash": ("oni-gatecrash", 608, 128),
}


def reveal(top, bottom):
    rng = Random(736)
    groups = [[] for _ in range(70)]
    sparks = [[] for _ in groups]
    for y in range(92):
        for x in range(92):
            rise = (91 - y + x * 0.38 + 6 * sin(x / 8)) / 130
            frame = min(69, max(0, int(53 * rise + rng.random() * 17)))
            if top - 9 <= y * 8 < bottom:
                groups[frame].append(f"M{x*8} {y*8}h9v9h-9Z")
            if rng.random() < 0.14 and top - 16 <= y * 8 < bottom + 144:
                sparks[frame].append(f"M{x*8} {y*8}h7v7h-7Z")
    paths, dust, css = [], [], []
    for i, parts in enumerate(groups):
        start = (i + 1) * 4.2 / 70
        end = 9.2 + (69 - i) * 2.4 / 69
        if parts:
            paths.append(f'<path style="animation-name:p{i}" d="{"".join(parts)}"/>')
            css.append(
                f"@keyframes p{i}{{0%,100%{{opacity:1}}{start/12:.5%}{{opacity:0}}{end/12:.5%}{{opacity:1}}}}"
            )
        dx, dy = rng.randrange(-8, 9) * 8, rng.randrange(6, 19) * 8
        if sparks[i]:
            color = PAPER if i % 5 == 0 else RED
            dust.append(
                f'<path class="spark" fill="{color}" style="animation-name:s{i};--x:{dx}px;--y:-{dy}px" d="{"".join(sparks[i])}"/>'
            )
            key = ""
            for t in (start - 0.36, end):
                if t >= 0:
                    key += f"{t/12:.5%}{{opacity:0;transform:none}}{(t+.04)/12:.5%}{{opacity:1;transform:none}}{(t+.36)/12:.5%}{{opacity:0;transform:translate(var(--x),var(--y))}}"
            css.append(f"@keyframes s{i}{{0%,100%{{opacity:0}}{key}}}")
    return '<g class="intro">' + "".join(paths + dust) + "</g>", CSS + "".join(css)


def signature(pixels, total):
    mask = "".join(
        f"M{x} {y}h1v1h-1Z"
        for y, row in enumerate(MASK)
        for x, v in enumerate(row)
        if v == "#"
    )
    count = f"{total:,}"
    scale = min(1, 504 / (24 * (len(count) + 14)))
    return f"""
<path fill="{RED}" transform="scale(4)" d="{mask}"/>
<g transform="translate(104 6)" fill="{PAPER}">{pixels('xzycd',8,1)}</g>
<path fill="{RED}" d="M354 8h26v58h-26Z"/>
<g transform="translate(0 136) scale({scale})">
<g fill="#ff5436">{pixels(count,4,1)}</g>
<g fill="{PAPER}" transform="translate({24*(len(count)+1)} 0)">{pixels('contributions',4)}</g>
<g fill="#ccaa90" transform="translate(0 48)">{pixels('in the past year',4)}</g>
</g>"""


def branch(pixels):
    bloom = '<path fill="#dc2516" d="M-5 -16h10v10h-10ZM-16 -5h10v10h-10ZM6 -5h10v10H6ZM-5 6h10v10h-10Z"/><path fill="#ffb88c" d="M-2 -2h4v4h-4Z"/>'
    flowers = "".join(
        f'<g transform="translate({x} {y}) scale({k})">{bloom}</g>'
        for x, y, k in [
            (108, 28, 1),
            (82, 50, 0.48),
            (34, 63, 0.56),
            (149, 68, 0.4),
            (98, 179, 1.05),
            (56, 200, 0.38),
        ]
    )
    links = ""
    for i, name in enumerate(("hemlock", "gatecrash")):
        links += f'<g transform="translate(210 {72+94*i})" fill="{PAPER}">{pixels(name,5)}<path transform="translate({len(name)*30+15} 10)" fill="{RED}" d="M0 20h5v-5h5v-5h5V5H5V0H25V20H20V10H15V15H10V20H5V25H0Z"/></g>'
    return f"""
<g fill="none" stroke="#99765d" stroke-width="5">
<path d="M0 244L40 204V147L68 119V74L104 38M68 100L34 66"/>
<path stroke="#e5bc93" stroke-width="3" d="M67 119H120L151 88H196M40 204L65 179H145L156 182H196M122 116L148 71"/>
</g>{flowers}{links}"""


def render(svg, pixels, narrow, total):
    files = {}
    rows = [
        ("cat", 0, 488),
        ("hemlock", 488, 132),
        ("gatecrash", 620, 116),
    ]
    if not narrow:
        rows.append(("scene", 0, 736))
    for name, top, height in rows:
        body, css = "", ""
        if narrow:
            width = 736
            height = 1024 if name == "cat" else 150
            x = 0
        else:
            width = 1376
            x = 640
        if not narrow or name == "cat":
            cover, css = reveal(top, top + height)
            crop, y, tall = CROPS.get(name if not narrow else "", ("oni", 0, 736))
            data = b64encode(Path(f"art/{crop}.jpg").read_bytes()).decode()
            body = f'<svg x="{x}" width="736" height="736"><image y="{y}" width="736" height="{tall}" xlink:href="data:image/jpeg;base64,{data}"/>{cover}</svg>'
        if name in ("cat", "scene"):
            pos = "48 778" if narrow else "76 127"
            body += f'<g transform="translate({pos})">{signature(pixels, total)}</g>'
        if name != "cat":
            pos = (
                f"translate(38 {top+(0 if name=='hemlock' else -150)}) scale(1.24)"
                if narrow
                else "translate(32 488)"
            )
            body += f'<g transform="{pos}">{branch(pixels)}</g>'
        title = (
            f"xzycd. {total:,} contributions in the past year."
            if name in ("cat", "scene")
            else name
        )
        files[name] = svg(
            width, height, title, f'<g transform="translate(0 -{top})">{body}</g>', css
        )
    return files


CSS = """
.intro path{animation:12s step-end infinite}
.intro .spark{animation-timing-function:steps(8)}
@media(prefers-reduced-motion:reduce){.intro{display:none}}
"""
