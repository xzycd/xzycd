"""Write the profile picture as code: readable lines around the figure, which turn into fine rows across it.

Needs Pillow and NumPy, so it runs by hand when the picture changes, never during the build.
python3 art/portrait.py  (reads art/self.webp and its own text, writes art/source-*.webp)
"""

import keyword
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import source  # noqa: E402

MENLO = "/System/Library/Fonts/Menlo.ttc"
SIDE = 900  # the picture's side while it is being worked on
POLISH = 2.5, 0.12, 0.9  # blur radius, the contrast that counts as a feature, and the lift
FINE = 4  # samples per output pixel, each way, because Menlo's hinted advances drift over a long row
WEIGHT, QUALITY = 30, 48
GAP = 0.46  # how brightly the spaces between letters glow, against full light on the letters
WARM = np.array([1, 0.92, 0.85])
TINT = 1.3  # how much of the photo's own colour the code takes on


def grab(image, blur=0):
    return np.asarray(image.filter(ImageFilter.GaussianBlur(blur)) if blur else image, dtype=float) / 255


def soften(level):
    """Roll the highlights off instead of cutting them, so the lit side of the face keeps its shape."""
    return level / (1 + np.clip(level, 0, None) ** 4) ** 0.25 * 1.06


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
    level = np.clip(soften(np.maximum(level, dark * strands)), 0.05, 1) * solid
    # Black hair on black would look like a cap, so all of it glows a little, more towards its edge. The cutout is
    # faint where it falls past the cheek, and leaves show through on the other side, so only that side reaches out.
    past = np.clip((x - 0.56) / 0.04, 0, 1)
    body = np.clip((grab(alpha, 5) - 0.62 + 0.46 * past) / 0.2, 0, 1)
    above = np.clip((0.49 - y) / 0.05, 0, 1)
    # The photo keeps no strands in the shadow, so fine streaks follow the way it falls from the parting.
    fall = (x - 0.545) / np.sqrt(y / 0.3 + 0.06)
    knots = np.linspace(-1.2, 1.2, 360)
    streak = np.interp(fall, knots, np.random.default_rng(4).random(360)) * 0.6
    streak += np.interp(fall, knots[::5], np.random.default_rng(9).random(72)) * 0.6
    sheen = np.exp(-(((y - 0.13 - 1.3 * (x - 0.55) ** 2) / 0.07) ** 2)) + 0.6 * past * np.clip((y - 0.2) / 0.1, 0, 1)
    glow = 0.045 + (0.08 + 0.3 * sheen) * streak**2.4 + 0.07 * np.clip(1.25 - grab(alpha, 22), 0, 1)
    level = np.maximum(level, dark * body * above * glow) * fade
    return polish(level)


def blur(plane, radius):
    return grab(Image.fromarray((np.clip(plane, 0, 1) * 255).astype("uint8")), radius)


def polish(level):
    """Skin smoothed where its light is even, lashes, lips and seams kept sharp, and the body lifted a little."""
    soft = blur(level, POLISH[0])
    detail = level - soft
    edge = np.clip(np.abs(detail) / POLISH[1], 0, 1)
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    face = np.exp(-((((x - 0.545) / 0.11) ** 2 + ((y - 0.27) / 0.1) ** 2) ** 2))
    return np.clip(soft + detail * (0.3 + 0.7 * edge + 0.6 * face * edge), 0, 1) ** POLISH[2]


class Type:
    """Menlo at one size, one bitmap per character, placed at exact fractional advances."""

    def __init__(self, size, weight, bold=True):
        self.font = ImageFont.truetype(MENLO, size, index=int(bold))
        self.weight, self.cache = weight, {}
        self.ascent, self.descent = self.font.getmetrics()

    def glyph(self, char):
        if char not in self.cache:
            pad = self.weight + 2
            box = self.font.getbbox(char, anchor="ls", stroke_width=self.weight)
            image = Image.new("L", (box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad))
            ImageDraw.Draw(image).text((pad - box[0], pad - box[1]), char, font=self.font, fill=255,
                                       anchor="ls", stroke_width=self.weight, stroke_fill=255)
            self.cache[char] = np.asarray(image, np.float32) / 255, box[0] - pad, box[1] - pad
        return self.cache[char]

    def write(self, canvas, text, x, y, advance, strength=1.0):
        height, width = canvas.shape
        for i, char in enumerate(text):
            if char == " ":
                continue
            ink, dx, dy = self.glyph(char)
            left, top = round(x + i * advance) + dx, round(y) + dy
            a, b = max(0, -top), max(0, -left)
            c, d = min(ink.shape[0], height - top), min(ink.shape[1], width - left)
            if a >= c or b >= d:
                continue
            spot = canvas[top + a : top + c, left + b : left + d]
            spot += strength * ink[a:c, b:d] * (1 - spot)


def shrink(canvas):
    h, w = canvas.shape
    return canvas[: h // FINE * FINE, : w // FINE * FINE].reshape(h // FINE, FINE, w // FINE, FINE).mean((1, 3))


def resample(level, width, height, x0, y0, scale):
    """The light map, in picture units, laid onto the canvas."""
    unit = SIDE / 225
    image = Image.fromarray(level.astype(np.float32), "F")
    box = (-x0 / scale * unit, -y0 / scale * unit, (width - x0) / scale * unit, (height - y0) / scale * unit)
    return np.asarray(image.transform((width, height), Image.EXTENT, box, Image.BICUBIC, fillcolor=0))


def film(image):
    """The photo's colour without its brightness, smoothed so that no JPEG block shows, around a warm white."""
    rgb = np.asarray(image.convert("RGB").filter(ImageFilter.GaussianBlur(7)), float) / 255
    hue = rgb / np.maximum(rgb.mean(2, keepdims=True), 0.02)
    hue[..., 1] = np.minimum(hue[..., 1], hue[..., ::2].mean(2))  # the night shot leaves green in the shadows
    trust = np.clip(rgb.mean(2, keepdims=True) / 0.25, 0, 1)
    return np.clip(WARM * (1 + trust * TINT * (hue - hue[300:800, 200:700].mean((0, 1)))), 0, 1.1)


def listing(narrow, width, height, d):
    """This script's own text, set like an editor, with its keywords and strings picked out in the photo's colours."""
    count, line, size, left, _ = source.LINES[narrow]
    advance = size * source.ADVANCE * d * FINE
    face, page = Type(size * d * FINE, 1, False), np.zeros((height, width, 3))
    layers = {color: np.zeros((height * FINE, width * FINE), np.float32) for color in (source.CREAM, source.ROSE, source.SMOKE)}
    for k, row in enumerate(source.listing(count)):
        for match in re.finditer(r'f?"[^"]*"|[A-Za-z_]\w*|\d[\d.]*|\S', row):
            word = match[0]
            if not (word[0].isalnum() or word[0] in '_"'):
                color = source.SMOKE
            else:
                color = source.ROSE if keyword.iskeyword(word) or word[0] == '"' else source.CREAM
            face.write(layers[color], word, left * d * FINE + match.start() * advance, (k + 0.76) * line * d * FINE, advance)
    for color, ink in layers.items():
        page += shrink(ink)[..., None] * [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return page


def figure(narrow, level, tint, matte):
    d, (count, line, *_), (rows, letter) = source.DENSITY[narrow], source.LINES[narrow], source.ROWS[narrow]
    width, height = (round(n * d) for n in source.SIZE[narrow])
    x0, y0, scale = (n * d for n in source.PLACE[narrow])
    lead, advance = line / rows * d * FINE, letter * scale * FINE
    size = advance / source.ADVANCE
    face, ink = Type(size, round(size / WEIGHT)), np.zeros((height * FINE, width * FINE), np.float32)
    code = " ".join(" ".join(path.read_text().split()) for path in sorted(HERE.parent.glob("*.py")))
    fit = int(225 / letter) + 1
    for i in range(count * rows):
        face.write(ink, code[i * fit : (i + 1) * fit], x0 * FINE, (i + 0.8) * lead, advance)
    ink = shrink(ink)
    lay = lambda plane: resample(plane, width, height, x0, y0, scale)
    lit = np.clip(lay(level), 0, 1)
    gap = GAP * lit**1.25
    body = (gap + ink * (lit - gap))[..., None] * np.dstack([lay(tint[..., k]) for k in range(3)])
    # The readable lines sink away as they reach the figure, which would otherwise lose its outline.
    near, over = lay(blur(matte, 26)), lay(blur(matte, 3))
    y, x = np.mgrid[0:height, 0:width] / d
    strength = np.interp(x, source.FADE[narrow][0], source.FADE[narrow][1]) * np.clip(1 - 1.5 * near, 0.12, 1) * np.clip(1 - 2.2 * over, 0, 1)
    if not narrow:
        strength *= 1 - np.clip((840 - x) / 240, 0, 1) * (y > 11 * line)
    color = body + listing(narrow, width, height, d) * strength[..., None]
    return Image.fromarray((np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8))


def main():
    photo = Image.open(HERE / "self.webp").resize((SIDE, SIDE), Image.LANCZOS)
    level, tint, matte = light(), film(photo), grab(photo.getchannel("A"))
    for narrow in (False, True):
        path = HERE / f"source-{'narrow' if narrow else 'wide'}.webp"
        figure(narrow, level, tint, matte).save(path, quality=QUALITY, method=6)
        print(path.name, path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
