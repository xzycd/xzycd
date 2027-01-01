"""Change the preview link, artwork URLs and alt text in the profile README."""

from hashlib import sha256
from pathlib import Path
import re
import sys

SITE = "https://xzycd.github.io/xzycd/"


def version():
    """Changes with the artwork, so phones and GitHub's image cache drop the old picture."""
    sources = sorted([*Path().glob("*.py"), *Path("art").glob("*.[jw]*")])
    return sha256(b"".join(path.read_bytes() for path in sources)).hexdigest()[:8]


def select(readme, theme):
    if theme not in ("moth", "oni", "sakura", "seasonal", "skeleton", "source", "spiral"):
        raise ValueError(f"Unknown profile theme {theme!r}")
    readme = re.sub(r'\.svg\?v=\w+"', '.svg"', readme)
    prefix = "" if theme == "sakura" else theme + "/"
    text, links = re.subn(
        rf'href="{re.escape(SITE)}(?:#(?:moth|oni|sakura|seasonal|skeleton|source|spiral))?"',
        f'href="{SITE}#{theme}"',
        readme,
    )
    text, images = re.subn(
        rf'{re.escape(SITE)}(?:(?:moth|oni|seasonal|skeleton|source|spiral)/)?(?=(?:cat|gatecrash|hemlock)[a-z-]*\.svg")',
        SITE + prefix,
        text,
    )
    if links != 1 or images != 12:
        raise ValueError(
            f"Expected one preview link and 12 image URLs, found {links} and {images}"
        )
    label = {
        "moth": "A death's-head moth. Each wing scale is a day of contributions.",
        "oni": "Contributions in the past year and a pixel portrait with an oni mask.",
        "sakura": "A tabby asleep on its computer under falling petals.",
        "seasonal": "Seasonal artwork and contributions in the past year.",
        "skeleton": "A skeleton key cut from the last year of contributions, held in a skull's teeth.",
        "source": "Contributions in the past year and a portrait typed in code.",
        "spiral": "Contributions in the past year and a portrait engraved as one spiral line.",
    }[theme]
    projects = (
        ("hemlock", "gatecrash")
        if theme == "oni"
        else (
            "Hemlock. Check npm and PyPI packages.",
            "Gatecrash. Replay requests across accounts.",
        )
    )
    labels = ("xzycd. " + label, *projects)
    for name, label in zip(("cat", "hemlock", "gatecrash"), labels):
        text = re.sub(rf'({name}\.svg"[^>]*alt=")[^"]*', lambda m: m[1] + label, text)
    return text.replace('.svg"', f'.svg?v={version()}"')


if __name__ == "__main__":
    path = Path("README.md")
    path.write_text(select(path.read_text(), sys.argv[1]))
