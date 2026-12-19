"""A four-layer pixel skyline and a hand-drawn running cycle."""

from random import Random

INK = "#000000"
EMBER = "#ff521b"
SILVER = "#f1f5fb"
SLATE = "#95a2b3"
FUR = "#455264"

HEAD = """
..##..........##
..#w#........#w#
..#wa##.####.#aw#
..#wss#ggsgg#ssw#
..#wsggggsggggsw#
..#gggsgsswsgsgg#
.#ssgggsswwwssggg#
.#gsswwwwwwwwwwsw#
.#sswww##wwwww##w#
.#wwwww##wwwww##w#
##wwwwwwwwww#wwww##
.#swwwwwwww#w#www#
#.#sswwwwwwwwwws#.#
...###ssssssss##
......########
"""
BODY = """
.....############
...##ssggssggssgg##
..#wsssgsssgsssgssw##
.#wssssssssssssssswww#
.#wsswwwwwwwwwwwwwwww#
#wswwwwwwwwwwwwwwwww#
#swwwwwwwwwwwwwwwww#
#swwwwwwwssssssssw#
.#swwsss##########
..######
"""


def sprite(pattern):
    colors = {"#": INK, "w": SILVER, "s": SLATE, "g": FUR, "a": EMBER}
    return "".join(
        f'<path fill="{color}" d="'
        + "".join(
            f"M{x} {y}h1v1h-1Z"
            for y, row in enumerate(pattern.strip().splitlines())
            for x, ch in enumerate(row)
            if ch == key
        )
        + '"/>'
        for key, color in colors.items()
    )


def cat():
    # Foot paths start at the hip or shoulder and end at the toes.
    poses = [
        (3, "h-2v1h-3v1h-3v1h2", "h3v1h3v1h3v1h2"),
        (2, "h-2v2h-2v2h-2v1h2", "h2v2h2v2h2v1h2"),
        (1, "v2h-2v2h-1v1h2", "v2h2v3h2"),
        (1, "h1v3h-1v2h2", "h-1v5h2"),
        (1, "h2v2h1v3h2", "h-2v2h-2v2h2"),
        (2, "h2v1h2v2h2v1h2", "h-2v2h-1v2h2"),
        (3, "v2h2v1h2", "h2v2h2v1h2"),
        (4, "h-2v1h-2v1h2", "h2v1h2v1h3"),
    ]
    frames = []
    for i, (lift, hind, fore) in enumerate(poses):
        _, far_hind, far_fore = poses[(i + 1) % len(poses)]
        near = f"M4 6{hind}M18 6{fore}"
        far = f"M6 6{far_hind}M20 6{far_fore}"
        frames.append(f"""<g class="pose p{i}" style="animation-delay:-{(8-i)*70}ms">
<g transform="translate(0 {-lift})">
<path d="{far}" stroke="{INK}" stroke-width="4"/><path d="{far}" stroke="{FUR}" stroke-width="2"/>
<path d="{near}" stroke="{INK}" stroke-width="4"/>
<use xlink:href="#body"/>
<path d="{near}" stroke="{SILVER}" stroke-width="2"/>
<use xlink:href="#face" x="14" y="-8"/>
<path fill="{EMBER}" d="M15 -2h2v5h2v2h4v2h-5V6h-2V4h-1Z"/>
</g></g>""")
    return f"""
<defs>
<g id="face">{sprite(HEAD)}</g>
<g id="body">{sprite(BODY)}</g>
</defs>
<g class="dash">
<g transform="translate(390 314) scale(11)" shape-rendering="crispEdges" fill="none" stroke-linecap="square" stroke-linejoin="miter">
<g class="tail">
<path stroke="{INK}" stroke-width="6" d="M3 2H-2V1H-5V-2H-8V-4H-13V-3H-15"/>
<path stroke="{SLATE}" stroke-width="4" d="M3 2H-2V1H-5V-2H-8V-4H-13V-3H-15"/>
<path fill="{FUR}" d="M-12 -6h2v4h-2ZM-7 -4h3v2h-3ZM-3 -1h2v4h-2Z"/>
<path fill="{SILVER}" d="M-17 -5h4v4h-4Z"/>
</g>
<path class="scarf" fill="{EMBER}" d="M16 -1h-6v-2H6v-2H0v-1h-6v-2h6v1h7v1h4v2h5ZM14 -2h-5v-1H3v1h6v1h5Z"/>
{"".join(frames)}
</g>
</g>"""


def skyline(rng, distant):
    x, buildings, lights = 0, [], []
    color, window = ("#101319", "#303b4b") if distant else ("#030406", "#3e4c5d")
    while x < 1000:
        width = min(rng.randrange(6, 15) * 8, 1000 - x)
        y = rng.randrange(19 if distant else 31, 47) * 8
        buildings.append(f"M{x} 450V{y}h{width}V450Z")
        if rng.random() < 0.55:
            buildings.append(f"M{x+8} {y}v-20h24v20ZM{x+12} {y-20}v-40h4v40Z")
        for floor in range(y + 16, 429, 22):
            for col in range(x + 10, x + width - 11, 16):
                if rng.random() < 0.36:
                    lights.append(f"M{col} {floor}h7v10h-7Z")
        x += width
    layer = "far" if distant else "near"
    return f"""<g class="{layer}"><g id="{layer}">
<path fill="{color}" d="{"".join(buildings)}"/>
<path fill="{window}" d="{"".join(lights)}"/>
</g><use xlink:href="#{layer}" x="1000"/></g>"""


def rooftop(clock):
    rng = Random(999)
    sky = "".join(
        f'<path transform="translate({rng.randrange(85,975)} {rng.randrange(30,305)}) scale({rng.choice([.35,.55,1])})" fill="#9aafca" d="M-2 -8H2V-2H8V2H2V8H-2V2H-8V-2H-2Z"/>'
        for _ in range(31)
    )
    return f"""
<defs>
<clipPath id="city"><path d="M92 0H1000V650H120V600H96V454H116V440H138V349H110V232H92Z"/></clipPath>
<pattern id="track" width="100" height="14" patternUnits="userSpaceOnUse">
<path fill="#546378" d="M0 0h60v6H0ZM75 0h12v6H75Z"/></pattern>
</defs>
<g clip-path="url(#city)">
{sky}
<path class="meteor" stroke="{EMBER}" stroke-width="5" d="M390 46l-80 42"/>
<g transform="translate(532 51) scale(10)">
<path fill="#dae5f4" d="M10 0h10v1h3v1h2v2h2v2h1v2h1v3h1v8h-1v3h-1v2h-2v2h-2v2h-3v1h-3v1h-7v-1H8v-1H6v-2H4v-2H2v-3H1v-3H0v-7h1V8h1V6h2V4h2V2h2V1h2Z"/>
<path fill="#b0c3d8" d="M1 12h2V8h2V6h3V4h5V3h6V2h-8v1H8v1H6v2H4v2H3v3H1ZM23 7h3v2h-3ZM15 5h4v1h-4ZM25 12h3v4h-3ZM9 8h2v2H9Z"/>
</g>
{skyline(rng,True)}
{skyline(rng,False)}
<path d="M0 438H1000v17H0Z" fill="#303a47"/>
<path class="track" d="M0 447H1200v12H0Z" fill="url(#track)"/>
<path d="M0 465H1000v172H0Z" fill="#000000"/>
<path d="M0 472H335M760 472H1000M0 617H335M760 617H1000" stroke="#13171c" stroke-width="6"/>
<path fill="#242c37" d="M173 503h104v8H173Zm0 20h104v8H173Zm0 20h104v8H173Zm0 20h104v8H173Zm0 20h104v8H173ZM808 501h13v88h-13Zm26 0h13v88h-13Zm26 0h13v88h-13Z"/>
<path d="M335 469H760V630H335Z" stroke="#344052" stroke-width="6"/>
<g transform="translate(-595 143)">{clock}</g>
{cat()}
</g>"""
