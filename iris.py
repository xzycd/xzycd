"""Run python3 iris.py [monospace-font.ttf] with Pillow installed.

The default font is Menlo on macOS. The eye reads its own source for ink.
"""

from math import atan2, cos, exp, hypot, sin
from pathlib import Path
from random import Random
import sys

from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 192, 46
CW, CH = 8, 12
SIZE = COLS * CW, ROWS * CH
FONT = ImageFont.truetype(sys.argv[1] if len(sys.argv) > 1 else "/System/Library/Fonts/Menlo.ttc", 13)
SOURCE = "".join(Path(__file__).read_text().split())
PALETTE = [v for i in range(16) for v in (i*17, i*17, i*17)]
tiles = {}


def tile(char, level):
    key = char, level
    if key not in tiles:
        glyph = Image.new("L", (CW, CH))
        ImageDraw.Draw(glyph).text((0, -2), char, fill=255, font=FONT)
        tiles[key] = glyph.point(lambda x: round(x * level / 255))
    return tiles[key]


def bell(x):
    return exp(-x*x)


def clamp(x):
    return max(0, min(1, x))


def light(x, y, gaze, grain):
    # The upper and lower lids meet at the corners, below the centre of the iris.
    x /= 1.16
    u = min(1, abs(x))
    top = .08 - .429 * (1-u**1.78) - .07*x + .04*sin(x*5)
    lower = .08 + .255 * (1-u**1.65) - .07*x + .016*sin(x*8)
    d, e = y-top, lower-y
    fade = clamp((1.04-abs(x))*7)
    if d > 0 and e > 0 and abs(x) < 1:
        dx, dy = x*1.16-gaze, y+.025
        radius = hypot(dx, dy)
        r = radius / .345
        angle = atan2(dy, dx)
        if r < 1:
            a = angle + .022*sin(14*r + 7*angle)
            fiber = .18*sin(63*a) + .13*sin(113*a+2) + .11*cos(31*a+6*r)
            pupil = .39+.012*sin(13*a)
            shade = (.35+1.52*fiber+.11*grain+.65*dy) * clamp((1-r)*9)
            shade += .45*bell((r-pupil-.105)*18)
            shade *= clamp((r-pupil)*33)
            shade *= clamp((.91-r)*11)
            shade += .095*bell((r-.869)*54)
        else:
            shade = (1.65-.91*abs(x)+.08*grain) * clamp((r-.98)*9)
        shade *= clamp((d-.02)*5.5)
        shade *= clamp((e-.01)*14)
        if ((dx+.095)/.052)**2+((dy+.12)/.058)**2 < 1 or hypot(dx-.003,dy+.16)<.022:
            shade = 1.65
        return shade*fade

    crease = d+.114+.045*cos(x*4)
    brow = crease+.114+.085*sin(x*3.4)
    bag = e+.112+.027*cos(x*7)
    value = 0
    if d <= 0:
        value = 1.16*bell((d+.059)*55)+.51*bell(crease*40)
        value += (.13+grain*.125)*bell(brow*12)*(.45+.55*u)
        value += .19*bell((d+.077)*16)*clamp(2*u)
        value += .33*bell(sin(72*x-25*y)*4)*bell((d+.115)*13)*u
    if e <= 0:
        value += 1.25*bell((e+.028)*56)+.24*bell(bag*29)
        value += .095*bell((e+.23+.028*sin(x*5))*24)
        value += .3*bell(sin(65*x+18*y)*5)*bell((e+.074)*19)*u
    return clamp((.575-abs(y)) * 12) * value * fade * (.95+.24*grain)


def portrait(gaze=0):
    canvas = Image.new("L", SIZE)
    noise = Random(94250736)
    for row in range(ROWS):
        for col in range(COLS):
            x = (col+.5-COLS/2)/54
            y = (row+.5-ROWS/2)*1.5/54
            grain = noise.uniform(-1, 1)
            value = light(x, y, gaze, grain)
            if value < .09:
                continue
            char = SOURCE[(row*137+col) % len(SOURCE)]
            if value > .81:
                char = "@" if value>1.3 else "M0%#"[int(grain*70)%4]
            elif value < .135:
                char = ".,:"[(col+row)%3]
            canvas.paste(tile(char, min(15, round(2+value*17))), (col*CW, row*CH))
    return canvas


def scan(eye, row, reverse=False):
    image = Image.new("L", SIZE)
    noise = Random(31*row)
    for j in range(ROWS):
        distance = row-j
        if reverse:
            distance = -distance
        if distance < -1:
            continue
        band = eye.crop((0, j*CH, SIZE[0], (j+1)*CH))
        if distance > 1:
            image.paste(band, (0, j*CH))
            continue
        bounds = band.getbbox()
        if not bounds:
            continue
        if distance == 1:
            image.paste(band, (CW*noise.choice([-1, 1]), j*CH))
        else:
            start = bounds[0]//CW
            length = bounds[2]//CW-start
            for i in range(start, start+int(length*(.86 if distance==0 else .25))):
                if noise.random() < .14:
                    continue
                char = SOURCE[(57*j+i) % len(SOURCE)]
                image.paste(tile(char, noise.randint(4, 15)), (CW*i, j*CH))
    return image


def animate():
    frames, delays = [], []

    def add(image, ms):
        frame = image.copy()
        frame.putpalette(PALETTE)
        frames.append(frame)
        delays.append(ms)

    eye = portrait()
    eye.point(lambda v: v * 17).save("still.png", optimize=True)
    for row in range(11, 44):
        add(scan(eye, row), 130 if row in (12, 21, 33) else 70)
    add(eye, 1900)
    for offset in (-.023, -.079, -.132, -.155):
        add(portrait(offset), 50)
    add(portrait(-.158), 950)
    for offset in (-.13, -.061, -.009):
        add(portrait(offset), 50)
    add(eye, 3700)
    for row in range(2, 45, 2):
        add(scan(eye, row, reverse=True), 40)
    add(Image.new("L", SIZE), 240)
    frames[0].save("iris.gif", save_all=True, append_images=frames[1:],
                   duration=delays, loop=0, disposal=1, optimize=True)


if __name__ == "__main__":
    animate()
