"""Change only the preview link and artwork URLs in the profile README."""

from pathlib import Path
import re
import sys

SITE = "https://xzycd.github.io/xzycd/"


def select(readme, theme):
    if theme not in ("runner", "sakura"):
        raise ValueError(f"Unknown profile theme {theme!r}")
    prefix = "runner/" if theme == "runner" else ""
    text, links = re.subn(
        rf'href="{re.escape(SITE)}(?:#(?:runner|sakura))?"',
        f'href="{SITE}#{theme}"',
        readme,
    )
    text, images = re.subn(
        rf'{re.escape(SITE)}(?:runner/)?(?=(?:cat|gatecrash|hemlock)[a-z-]*\.svg")',
        SITE + prefix,
        text,
    )
    if links != 1 or images != 12:
        raise ValueError(
            f"Expected one preview link and 12 image URLs, found {links} and {images}"
        )
    return text


if __name__ == "__main__":
    path = Path("README.md")
    path.write_text(select(path.read_text(), sys.argv[1]))
