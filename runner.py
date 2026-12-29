"""A Baltic harbor and a hand-drawn running cycle."""

from random import Random

INK = "#000000"
EMBER = "#ff521b"
SILVER = "#f1f5fb"
SLATE = "#95a2b3"
FUR = "#455264"

TINT = [
    ("#ff91b5", EMBER),
    ("#ffeedc", SILVER),
    ("#ffd7d9", "#ffad82"),
    ("#ead5da", "#bbc5d4"),
    ("#ecd7da", "#bbc5d4"),
    ("#c37a95", "#bd431b"),
    ("#523444", "#2e3138"),
]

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
<g transform="translate(342 314) scale(11)" shape-rendering="crispEdges" fill="none" stroke-linecap="square" stroke-linejoin="miter">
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


def water(rng):
    layers = []
    for i, color in enumerate(("#101c2a", "#243345", "#465970", "#859bb6", "#d0e3ff")):
        paths = []
        for _ in range((64, 39, 50, 29, 13)[i]):
            y = rng.randrange(252, 438, 4)
            spread = (y - 245) // 2 + 38
            x = (
                rng.randrange(80, 980)
                if i < 2
                else 735 + rng.randrange(-spread, spread)
            )
            w = rng.randrange(2, 15 if i < 3 else 8) * 5
            paths.append(f"M{x} {y}h{w}v{rng.choice((3,4,5))}h-{w}Z")
        layers.append(
            f'<path class="tide" fill="{color}" style="animation-delay:-{i*1.7}s" d="{"".join(paths)}"/>'
        )
    return "".join(layers)


def coast():
    rng = Random(999)
    sky = "".join(
        f'<path transform="translate({rng.randrange(110,975)} {rng.randrange(24,192)}) scale({rng.choice([.35,.55,1])})" fill="#9aafca" d="M-2 -8H2V-2H8V2H2V8H-2V2H-8V-2H-2Z"/>'
        for _ in range(17)
    )
    return f"""
<defs>
<clipPath id="sea"><path d="M92 0H1000V568H90V435H142V345H113V296H148V239H92Z"/></clipPath>
<pattern id="track" width="160" height="56" patternUnits="userSpaceOnUse">
<path fill="#26313d" d="M0 0h150v7H0ZM14 13h58v4H14Zm92 9h37v6h-37Z"/>
<path fill="#121921" d="M0 21h49v9h24v10H36v6H8v-9H0ZM86 10h14v22h37v9H94v-4h-8Z"/>
</pattern>
<g id="crane">
<path fill="#273342" d="M0 0v-7h4v-22h-6v-8h14v-7h7v7h7v9h-5V0h-6v-20h-5V0Z"/>
<path d="M-9 -40h31l42 -24M3 -38l14 -25 4 25M17 -62l47 -2M58 -60v31" stroke="#33465b" stroke-width="3" fill="none"/>
<path fill="{EMBER}" d="M14 -66h6v5h-6ZM55 -30h5v5h-5Z"/>
</g>
</defs>
<g clip-path="url(#sea)">
{sky}
<path class="meteor" stroke="{EMBER}" stroke-width="5" d="M390 46l-80 42"/>
<g transform="translate(639 34) scale(7)">
<path fill="#dae5f4" d="M10 0h10v1h3v1h2v2h2v2h1v2h1v3h1v8h-1v3h-1v2h-2v2h-2v2h-3v1h-3v1h-7v-1H8v-1H6v-2H4v-2H2v-3H1v-3H0v-7h1V8h1V6h2V4h2V2h2V1h2Z"/>
<path fill="#b0c3d8" d="M1 12h2V8h2V6h3V4h5V3h6V2h-8v1H8v1H6v2H4v2H3v3H1ZM23 7h3v2h-3ZM15 5h4v1h-4ZM25 12h3v4h-3ZM9 8h2v2H9Z"/>
</g>
<path fill="#192532" d="M480 204h242v5H480Zm310-25h141v5H790Zm-30 41h93v5h-93Z"/>
<path fill="#060d15" d="M0 242H1000V438H0Z"/>
<path fill="#39495c" d="M0 242H1000v4H0Z"/>
{water(rng)}
<g class="harbor">
<use xlink:href="#crane" transform="translate(194 238) scale(1.38)"/>
<use xlink:href="#crane" transform="translate(289 238) scale(1.1)"/>
<use xlink:href="#crane" transform="translate(365 238) scale(.8)"/>
<path fill="#161f2b" d="M120 226h57v-6h49v12h130v-8h41v8h64v5h55v11H120Z"/>
<path fill="{EMBER}" d="M176 234h20v4h-20Zm53 0h9v4h-9Zm41 0h27v4h-27Zm64 0h9v4h-9Zm69 0h11v4h-11Z"/>
</g>
<path fill="#202c39" d="M833 253v-5h28v-6h24v-6h23v-6h55v8h37v15Z"/>
<g transform="translate(920 131)">
<path fill="#abb9ca" d="M4 23h21v39h4v39H0V61h4Z"/>
<path fill="#cc3b17" d="M4 41h21v20H4ZM0 81h29v20H0Z"/>
<path fill="#465769" d="M-4 18h37v7H-4ZM0 -4h5v-6h6v-7h7v7h6v6h5v6H0Z"/>
<path fill="{EMBER}" d="M3 3h22v13H3Z"/>
<path fill="#ffcf9f" d="M10 5h9v9h-9Z"/>
</g>
<path class="tide" fill="#c94b22" d="M921 265h25v4h-25Zm-12 17h17v4h-17Zm12 8h36v4h-36Zm4 19h12v5h-12Zm-6 28h23v4h-23Z"/>
<path d="M0 438H1000v11H0Z" fill="#455162"/>
<path class="track" d="M0 448H1200v51H0Z" fill="url(#track)"/>
{cat()}
</g>"""
