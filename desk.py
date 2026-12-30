"""Build the profile SVGs and the interactive page with Python 3.10+."""

from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import moth
import oni
import runner
import sakura

OUT = Path("public")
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
        return total, dict(zip(dates, counts))


def svg(width, height, title, scene, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="100%" height="100%" fill="black"/>
{scene}
</svg>"""


def build(source):
    total, days = Calendar().read(source)
    print(f"{total:,} contributions in {len(days)} days")
    for narrow in (False, True):
        suffix = "-small" if narrow else ""
        write_images(OUT / "oni", suffix, oni.render(svg, total, narrow))
        write_images(OUT / "moth", suffix, moth.render(svg, total, days, PROJECTS, narrow))
        write_images(OUT / "runner", suffix, runner.render(svg, total, PROJECTS, narrow))
        write_images(OUT, suffix, sakura.render(svg, total, PROJECTS, narrow))
    for page in ("index.html", "switch.html"):
        (OUT / page).write_text(Path(page).read_text())


def write_images(dest, suffix, files):
    dest.mkdir(parents=True, exist_ok=True)
    for name, image in files.items():
        ET.fromstring(image)
        (dest / f"{name}{suffix}.svg").write_text(image)
        still = re.sub(
            r'<g class="intro">[^<]*(?:<path [^>]+/>)+</g>', "", image
        ).replace(
            "</style>",
            "*{animation:none!important}.intro{display:none!important}</style>",
        )
        (dest / f"{name}{suffix}-still.svg").write_text(still)


if __name__ == "__main__":
    build(Path(sys.argv[1]).read_text())
