"""Build the profile SVGs and the full-screen clock with Python 3.10+."""

from base64 import b64encode
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo
import re
import sys
import xml.etree.ElementTree as ET

import runner

OUT = Path("public")
PINK = "#ff91b5"
CREAM = "#ffeedc"
PROJECTS = {
    "hemlock": "Check npm and PyPI packages.",
    "gatecrash": "Replay requests across accounts.",
}


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.total = ""
        self.field = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a:
            self.days[date.fromisoformat(a["data-date"])] = a["id"]
        elif tag == "tool-tip" and a.get("for", "").startswith("contribution-day-"):
            self.field = a["for"]
        elif a.get("id") == "js-contribution-activity-description":
            self.field = "total"

    def handle_data(self, text):
        if self.field == "total":
            self.total += text
        elif self.field:
            match = re.match(r"\s*(No|[\d,]+) contributions?\b", text)
            if match:
                self.counts[self.field] = int(
                    match[1].replace(",", "").replace("No", "0")
                )

    def handle_endtag(self, tag):
        if tag in ("tool-tip", "h2"):
            self.field = None

    def read(self, source):
        self.feed(source)
        dates = sorted(self.days)
        counts = [self.counts[self.days[d]] for d in dates]
        total = int(self.total.strip().split()[0].replace(",", ""))
        if (
            len(dates) < 365
            or dates[-1] - dates[0] != timedelta(days=len(dates) - 1)
            or sum(counts) != total
        ):
            raise ValueError(
                f"GitHub reports {total} contributions, found {sum(counts)} in {len(dates)} days"
            )
        return total, counts[-28:]


def svg(width, height, title, scene, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
text {{font-family:Menlo,Consolas,'Liberation Mono',monospace}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="100%" height="100%" fill="black"/>
{scene}
</svg>"""


# Each byte is one row of a five-column glyph.
GLYPHS = {
    "0": "0e11111111110e",
    "1": "040c040404040e",
    "2": "0e11010204081f",
    "3": "1e01010e01011e",
    "4": "02060a121f0202",
    "5": "1f10101e01011e",
    "6": "0708101e11110e",
    "7": "1f010204080808",
    "8": "0e11110e11110e",
    "9": "0e11110f01021c",
    "h": "10101e11111111",
    "e": "00000e111f100e",
    "m": "00001a15151515",
    "l": "0c040404040406",
    "o": "00000e1111110e",
    "c": "00000f1010100f",
    "k": "101011121c1211",
    "g": "00000f11110f010e",
    "a": "00000e010f110f",
    "t": "08081e08080806",
    "r": "00001619101010",
    "s": "00000f100e011e",
    "x": "0000110a040a11",
    "z": "00001f0204081f",
    "y": "00001111110f010e",
    "d": "01010f1111110f",
    "♥": "000a1f1f0e0400",
}


def pixels(word, unit, weight=0):
    cells = []
    for i, char in enumerate(word):
        for y, row in enumerate(bytes.fromhex(GLYPHS[char])):
            for x in range(5):
                if row & (16 >> x):
                    cells.append(
                        f"M{(i*6+x)*unit} {y*unit}h{unit+weight}v{unit+weight}h-{unit+weight}Z"
                    )
    return f'<path d="{"".join(cells)}"/>'


def project(name, narrow, running):
    width, height = (1000, 200) if narrow else (1672, 128)
    desc_x, desc_y = (148, 154) if narrow else (638, 81)
    icon = (
        """<path fill="#ed729e" d="M4 1h3v2h2V2h3v4h-2v2h1v3H8V9H6v3H3V9h1V7H0V4h3v1h2V3H4Z"/>
    <path fill="#ffb5c5" d="M3 0h3v3H3ZM0 3h3v3H0Zm8-2h3v3H8Zm0 6h3v3H8ZM2 8h3v3H2Z"/>
    <path fill="#fff1cd" d="M5 4h2v1h1v2H6v1H5V6H4V5h1Z"/>"""
        if name == "hemlock"
        else """<path fill-rule="evenodd" d="M0 4h1V3h1V2h4v1h1v2h6v2h-1v3h-2V7H9v2H7V8H6v1H2V8H1V7H0ZM2 4v3h3V4Z"/>
    <path fill="#ffd7d9" d="M2 2h3v1H2ZM7 5h6v1H7Z"/>"""
    )
    if running and name == "hemlock":
        icon = '<path fill-rule="evenodd" d="M1 3h2V2h2V1h3v1h2v1h2v7h-2v1H8v1H5v-1H3v-1H1ZM3 5v4h2v1h1V6ZM8 6v4h1V9h1V5ZM4 3v1h5V3Z"/>'
    x, y = (45, 62) if narrow else (86, 28)
    return svg(
        width,
        height,
        f"{name}. {PROJECTS[name]}",
        f"""
<g fill="{PINK}" transform="translate({x} {y}) scale(6)"><g class="sprite">{icon}</g></g>
<g fill="{CREAM}" transform="translate({'148 25' if narrow else '204 35'})">{pixels(name, 9 if narrow else 7, 2)}</g>
<text fill="#ead5da" font-size="{'40' if narrow else '42'}" x="{desc_x}" y="{desc_y}">{PROJECTS[name]}</text>
<path fill="{PINK}" transform="translate({width-136} {66 if narrow else 43})" d="M0 36H9V27H18V18H27V9H9V0H45V36H36V18H35V27H26V36H17V45H0Z"/>""",
        """.sprite{animation:hop 9s steps(3) infinite}
    @keyframes hop{0%,90%,100%{transform:none}95%{transform:translateY(-1px)}}""",
    )


def activity(total, days):
    peak = max(1, max(days))
    bars = []
    for i, count in enumerate(days):
        h = round(53 * count / peak) + 5
        color = PINK if i == 27 else ("#c37a95" if count else "#523444")
        bars.append(
            f'<rect class="bar" x="{i*22}" y="0" width="15" height="{h}" fill="{color}" style="animation-delay:{700+i*27}ms"/>'
        )
    size = min(37, 1080 // (len(f"{total:,}") + 26))
    return f"""
<text fill="#ecd7da" font-size="{size}" y="0"><tspan fill="{PINK}" font-weight="bold">{total:,}</tspan> contributions in 12 months</text>
<g transform="translate(0 78) scale(1 -1)">{"".join(bars)}</g>"""


def lettering(running):
    source = "#word" if running else "#art"
    word = (
        (
            f'<defs><g id="word" transform="translate(90 231) scale(.96 1)" fill="{runner.SILVER}">'
            f'{pixels("xzycd", 21, 6)}<path fill="{runner.EMBER}" d="M635 139h59v15h-59Z"/></g></defs>'
        )
        if running
        else ""
    )

    strips = []
    for j in range(10):
        y = 235 + j * 20
        strips.append(
            f"""<clipPath id="strip{j}"><rect x="80" y="{y}" width="690" height="20"/></clipPath>
<g class="strip" style="animation-delay:{j*55}ms"><use xlink:href="{source}" clip-path="url(#strip{j})"/></g>"""
        )
    return (
        word
        + '<clipPath id="mark"><rect x="80" y="235" width="690" height="201"/></clipPath>'
        f'<use class="settled" xlink:href="{source}" clip-path="url(#mark)"/>'
        '<g class="intro">' + "".join(strips) + "</g>"
    )


def monitor(now):
    digits = "".join(f'<g id="digit{i}">{pixels(str(i), 8)}</g>' for i in range(10))
    stamp = now.strftime("%H:%M")
    reading = "".join(
        f'<use class="digit" x="{x}" xlink:href="#digit{v}"/>'
        for x, v in zip([1033, 1084, 1162, 1213], stamp.replace(":", ""))
    )
    return f"""
<defs>{digits}</defs>
<path d="M1045 342H1264V435H1240V477H1068V436H1030V368H1045Z"/>
<g fill="{PINK}" transform="translate(0 373)">
{reading}
<path d="M1138 12h10v10h-10ZM1138 36h10v10h-10Z"/>
</g>
<g fill="#ffc1d2" text-anchor="middle" font-size="25" letter-spacing="3">
<text id="sync" x="1147" y="357">SYNCED</text>
<text x="1147" y="465">VILNIUS</text></g>"""


def scene(total, days, now, narrow, running):
    width, height = (1000, 1130) if narrow else (1672, 680)
    title = f"xzycd. {total:,} contributions in the past year. Synced at {now:%H:%M} in Vilnius."
    mark = "translate(-40 -155)" if narrow else "translate(0 -61)"
    desk = "translate(-672 451)" if narrow else ""
    stats = "translate(48 355) scale(1.22)" if narrow else "translate(91 431)"
    css = Path("motion.css").read_text()
    if running:
        return svg(
            width,
            height,
            title,
            f"""
<g transform="{mark}">{lettering(True)}</g>
<g transform="{desk} translate(672 0)">{runner.rooftop(monitor(now))}</g>
<g transform="{stats}">{activity(total, days)}</g>""",
            css + Path("runner.css").read_text(),
        )
    data = b64encode(Path("art/desk.webp").read_bytes()).decode()
    corner = (
        '<use xlink:href="#art" clip-path="url(#sprig)" transform="translate(-171 0) scale(.7)"/>'
        if narrow
        else ""
    )
    edge = "H1270V135H1344L1411 218H1672" if narrow else "H1672"
    return svg(
        width,
        height,
        title,
        f"""
<defs>
<image id="art" width="1672" height="941" xlink:href="data:image/webp;base64,{data}"/>
<clipPath id="desk"><path d="M668 505H799V0{edge}V678H668Z"/></clipPath>
<clipPath id="sprig"><path d="M1280 0H1672V214H1480V175H1396V135H1280Z"/></clipPath>
<path id="petal" fill="#ff99b9" d="M0 0h9v-5h10v8h-5v5H4v-3H0Z"/>
</defs>
<g transform="{mark}">{lettering(False)}</g>

{corner}
<g transform="{desk}">
<use xlink:href="#art" clip-path="url(#desk)"/>
<path d="M851 347h92v96h-92ZM1480 211h54v36h-54ZM1540 291h50v51h-50Z"/>
<g stroke="#94687c" stroke-width="10" fill="none">
<path class="vapor" d="M896 438v-9h7v-12h-9v-7h-9v-12h10v-8h8v-9"/>
<path class="vapor second" d="M921 442v-8h8v-9h-7v-7h-6v-8h5"/>
</g>
{monitor(now)}
<g class="nap" fill="#fbead7">
<path d="M1064 220h32v18h-32ZM1143 220h38v18h-38Z"/>
<path fill="#30202a" d="M1066 225h5v4h18v-4h5v7h-5v2h-18v-2h-5ZM1146 225h5v4h21v-4h5v7h-5v2h-21v-2h-5Z"/>
</g>
<g transform="translate(1500 220)"><use class="fall" xlink:href="#petal"/></g>
<g transform="translate(1557 315)"><use class="fall late" xlink:href="#petal"/></g>
<g transform="translate(1124 100)" fill="{PINK}"><g id="love">{pixels("♥",8)}</g></g>
</g>
<g transform="{stats}">{activity(total,days)}</g>""",
        css,
    )


def build(source, now):
    total, days = Calendar().read(source)
    print(f"{total:,} contributions, last 28 days {days}, {now.isoformat()}")
    for running in (False, True):
        render(total, days, now, running)
    (OUT / "index.html").write_text(Path("index.html").read_text())


def render(total, days, now, running):
    dest = OUT / "runner" if running else OUT
    dest.mkdir(parents=True, exist_ok=True)
    for narrow in (False, True):
        suffix = "-small" if narrow else ""
        files = {"cat": scene(total, days, now, narrow, running)}
        files.update({name: project(name, narrow, running) for name in PROJECTS})
        for name, image in files.items():
            if running:
                for before, after in [
                    (PINK, runner.EMBER),
                    (CREAM, runner.SILVER),
                    ("#ffd7d9", "#ffad82"),
                    ("#ead5da", "#bbc5d4"),
                    ("#ecd7da", "#bbc5d4"),
                    ("#ffc1d2", "#ffad82"),
                    ("#c37a95", "#bd431b"),
                    ("#523444", "#2e3138"),
                ]:
                    image = image.replace(before, after)
            ET.fromstring(image)
            (dest / f"{name}{suffix}.svg").write_text(image)
            still = image.replace(
                "</style>",
                "*{animation:none!important}.intro{display:none!important}</style>",
            )
            (dest / f"{name}{suffix}-still.svg").write_text(still)


if __name__ == "__main__":
    build(Path(sys.argv[1]).read_text(), datetime.now(ZoneInfo("Europe/Vilnius")))
