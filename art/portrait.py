"""Prepare the portrait: the light that falls on the code, and the rows of code that bend over the body.

Needs Pillow and NumPy, so it runs by hand when the picture or the code changes, never during the build.
python3 art/portrait.py  (reads art/self.webp, fetches FILES at their commits, writes art/self-light.jpg and art/self.json)
"""

import json
from pathlib import Path
from random import Random
import re
from urllib.request import urlopen

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
FILES = (
    ("hemlock", "ad9f5ae9b1cf40afe5538aede4e6b681095a4194", "hemlock/fingerprint.py"),
    ("gatecrash", "b2d8d7bb1601c783cecb032005e2c6453dbb5951", "src/core/classify.ts"),
    ("xzycd", "35876c0260c0d5c2e3ada0290ed19b28db0a5830", "skeleton.py"),
)
SIDE = 900  # the picture's side while it is being worked on


def lines(repo, commit, path):
    """The file's lines of code with their numbers, without comments, imports or blank lines."""
    text = urlopen(f"https://raw.githubusercontent.com/xzycd/{repo}/{commit}/{path}").read().decode()
    text = re.sub(r'""".*?"""|/\*.*?\*/', lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    for number, line in enumerate(text.split("\n"), 1):
        line = " ".join(re.sub(r"(^|\s)(#|//)\s.*", "", line).split())
        if len(line) > 3 and line.isascii() and not line.startswith(("import ", "from ", "export {")):
            yield number, line


def grab(image, blur=0):
    return np.asarray(image.filter(ImageFilter.GaussianBlur(blur)) if blur else image, dtype=float) / 255


def light():
    """How brightly the code is lit at each point, with the folds and the face brought forward."""
    source = Image.open(HERE / "self.webp").resize((SIDE, SIDE), Image.LANCZOS)
    grey, alpha = source.convert("L"), source.getchannel("A")
    tone = lambda blur: np.clip(grab(grey, blur) / 0.68, 0, 1)
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    face = np.exp(-((((x - 0.545) / 0.13) ** 2 + ((y - 0.285) / 0.125) ** 2) ** 2))
    sharp, soft = tone(1.4), tone(9)
    # Three scales of local contrast: lashes and seams, folds, then the turn of the whole body.
    level = sharp**1.25 * (0.96 + 0.36 * face)
    level += (1.1 + 0.7 * face) * (sharp - tone(6)) + (0.75 + 0.5 * face) * (soft - tone(34)) + 0.35 * (tone(20) - tone(120))
    solid = np.clip((grab(alpha, 2) - 0.25) / 0.35, 0, 1)
    fade = np.clip((SIDE - np.arange(SIDE)[:, None]) / 90, 0, 1)
    # Hair is nearly black, so its own strands are stretched until they catch some light.
    dark = np.clip(1.15 - tone(5) / 0.3, 0, 1)
    inner = np.clip((grab(alpha, 16) - 0.55) / 0.3, 0, 1)  # leaves shine through at the hairline
    strands = inner * np.clip(0.1 + 2.1 * tone(2) + 5.5 * (tone(2) - tone(12)), 0.05, 0.75)
    level = np.clip(np.maximum(level, dark * strands), 0.05, 1) * solid
    # Black hair on black would look like a cap, so all of it glows a little, more towards its edge. The cutout is
    # faint where it falls past the cheek, and leaves show through on the other side, so only that side reaches out.
    past = np.clip((x - 0.56) / 0.04, 0, 1)
    body = np.clip((grab(alpha, 5) - 0.62 + 0.46 * past) / 0.2, 0, 1)
    above = np.clip((0.49 - y) / 0.05, 0, 1)
    # The photo keeps no strands in the shadow, so fine streaks follow the way it falls from the parting.
    fall = (x - 0.545) / np.sqrt(y / 0.3 + 0.06)
    knots = np.linspace(-1.2, 1.2, 220)
    streak = np.interp(fall, knots, np.random.default_rng(4).random(220)) * 0.6
    streak += np.interp(fall, knots[::5], np.random.default_rng(9).random(44)) * 0.6
    glow = 0.02 + 0.36 * streak**3.2 + 0.1 * np.clip(1.25 - grab(alpha, 22), 0, 1)
    level = np.maximum(level, dark * body * above * glow) * fade
    relief = grab(alpha, 60) * 0.75 + grab(grey, 26) * 0.7
    return level, relief


def setting(relief, count, letter, reach, bend, seed):
    """Rows of code in picture units (0 to 225), each with the curve it follows."""
    rng, rows, cursor = Random(seed), [], [0] * len(FILES)
    code = [list(lines(*file)) for file in FILES]
    lead = 225 / count
    for r in range(count):
        k = r * len(FILES) // count
        base = (r + 0.8) * lead
        start = -reach * rng.uniform(0.55, 1)
        text, first, last = "", None, None
        while len(text) * letter < 226 - start:
            n, line = code[k][cursor[k] % len(code[k])]
            cursor[k] += 1
            if last and n < last:  # back at the top of the file, so the row starts over there
                first, text = None, ""
            first, last, text = first or n, n, text + line + " "
        points = [f"{start:.0f} {base:.1f}"]
        for x in range(0, 226, 15):
            px, py = min(SIDE - 1, x * SIDE // 225), min(SIDE - 1, int(base * SIDE / 225))
            points.append(f"{x} {base - bend * relief[py, px]:.1f}")
        rows.append([k, first, last, text.strip()[: int((226 - start) / letter)], points])
    return {"lead": round(lead, 3), "letter": letter, "rows": rows}


def main():
    level, relief = light()
    image = Image.fromarray((level * 255).astype("uint8")).resize((640, 640), Image.LANCZOS)
    image.save(HERE / "self-light.jpg", quality=80, optimize=True)
    data = {
        "files": FILES,
        "wide": setting(relief, 140, 0.98, 150, 6, 3),
        "narrow": setting(relief, 112, 1.22, 0, 6, 3),
        "code": [" ".join(line for _, line in lines(*file))[2000:9000] for file in FILES],
    }
    (HERE / "self.json").write_text(json.dumps(data, separators=(",", ":")))
    print({key: len(data[key]["rows"]) for key in ("wide", "narrow")}, "rows")


if __name__ == "__main__":
    main()
