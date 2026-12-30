"""Cut desk.webp into the Sakura atlas: a cleaned painting plus the parts that move.

Needs Pillow, so it runs by hand when the painting changes, never during the build:
python3 art/cut.py  (writes art/sakura.webp and prints the PARTS table for sakura.py)
"""

from math import cos, hypot, pi, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
LEFT, WIDTH, HEIGHT = 668, 1004, 680
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def nearest(palette, rgb):
    return min(palette, key=lambda p: sum((a - b) ** 2 for a, b in zip(p, rgb)))


def blank(im, box):
    ImageDraw.Draw(im).rectangle(box, fill=(0, 0, 0))


def move(im, box, dx, dy):
    """Copy the pixels that sit dx, dy away into box."""
    x0, y0, x1, y1 = box
    im.paste(im.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy)), (x0, y0))


def seam(im):
    """Redraw the ragged join between head and body as one clean outline."""
    px = im.load()
    edge = px[590, 256]
    for y in range(166, 241):
        line = 575 + 4 * sin(pi * (y - 166) / 80)
        for x in range(568, 592):
            if abs(x - line) < 1.2:
                px[x, y] = edge
            elif max(px[x, y]) < 85:
                px[x, y] = px[x + 7, y] if x > line else px[x - 7, y]


def clean(im):
    blank(im, (0, 0, 139, 509))
    blank(im, (198, 340, 262, 442))
    blank(im, (372, 352, 594, 472))
    blank(im, (822, 208, 858, 240))
    blank(im, (892, 296, 924, 332))
    seam(im)
    move(im, (575, 452, 602, 500), 0, -56)
    move(im, (602, 452, 643, 518), 0, -64)
    move(im, (575, 500, 602, 518), -40, 0)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if max(px[x, y]) < 26:
                px[x, y] = (0, 0, 0)


def inpaint(im, mask):
    """Fill masked pixels row by row from the nearest unmasked pixel on either side."""
    px = im.load()
    for y in sorted({y for _, y in mask}):
        row = sorted(x for x, yy in mask if yy == y)
        left, right = px[row[0] - 1, y], px[row[-1] + 1, y]
        middle = (row[0] + row[-1]) / 2
        for x in row:
            px[x, y] = left if x < middle else right


def polygon_mask(points, size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return m


def cutout(src, points, rotate=0, pivot=(0, 0)):
    """The painted pixels inside points, optionally swung about pivot, as an RGBA layer."""
    m = polygon_mask(points, src.size)
    layer = Image.new("RGBA", src.size, (0, 0, 0, 0))
    sp, mp, lp = src.load(), m.load(), layer.load()
    for y in range(src.height):
        for x in range(src.width):
            if mp[x, y] and max(sp[x, y]) > 0:
                lp[x, y] = sp[x, y] + (255,)
    if rotate:
        layer = layer.rotate(rotate, Image.NEAREST, center=pivot)
    return layer


def eyelids(src, palette):
    """Closed eyes: fur pulled over each slit, leaving a soft downward curve."""
    layer = Image.new("RGBA", src.size, (0, 0, 0, 0))
    sp, lp = src.load(), layer.load()
    dark = sp[412, 228]
    for x0, x1 in ((396, 428), (475, 512)):
        for x in range(x0, x1):
            y = 222
            while max(sp[x, y]) < 60:
                y -= 1
            fur = sp[x, y]
            for y in range(219, 237):
                if max(sp[x, y]) < 60:
                    lp[x, y] = fur + (255,)
            t = (x - x0) / (x1 - x0 - 1)
            y = round(229 + 3.2 * sin(t * 3.14159))
            for k in range(2):
                lp[x, y + k] = dark + (255,)
    return layer


def glow(src, palette, points, top, depth, tint):
    """Screen light on fur: lighter fur pixels pushed toward tint, dithered with distance."""
    m = polygon_mask(points, src.size).load()
    layer = Image.new("RGBA", src.size, (0, 0, 0, 0))
    sp, lp = src.load(), layer.load()
    for y in range(src.height):
        for x in range(src.width):
            r, g, b = sp[x, y]
            if not m[x, y] or r < 200 or g < 170:
                continue
            reach = 1 - (top - y) / depth
            if reach * 16 > BAYER[y % 4][x % 4]:
                mixed = tuple(round(c * 0.62 + t * 0.38) for c, t in zip((r, g, b), tint))
                lp[x, y] = nearest(palette, mixed) + (255,)
    return layer


def screen(src, strength, tones):
    """Phosphor light pooled low in the dark glass, in ordered dither steps."""
    px, seen, todo = src.load(), set(), [(468, 420)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (330 <= x <= 606 and 300 <= y <= 504) or max(px[x, y]) > 0:
            continue
        seen.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    layer = Image.new("RGBA", src.size, (0, 0, 0, 0))
    lp = layer.load()
    for x, y in seen:
        d = hypot((x - 468) / 170, (y - 480) / 150)
        level = max(0.0, strength - d) * len(tones) * 16
        step = min(len(tones), int((level + BAYER[(y // 2) % 4][(x // 2) % 4]) // 16))
        if step:
            lp[x, y] = tones[step - 1] + (255,)
    return layer


def open_sky(im):
    """The painting as RGBA, with the black that touches its border made transparent."""
    px, out = im.load(), im.convert("RGBA")
    op, todo, seen = out.load(), [(x, 0) for x in range(im.width)] + [(0, y) for y in range(im.height)], set()
    todo += [(x, im.height - 1) for x in range(im.width)] + [(im.width - 1, y) for y in range(im.height)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < im.width and 0 <= y < im.height) or max(px[x, y]) > 0:
            continue
        seen.add((x, y))
        op[x, y] = (0, 0, 0, 0)
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return out


def bbox(layer):
    return layer.getchannel("A").getbbox()


def main():
    painting = Image.open(HERE / "desk.webp").convert("RGB").crop((LEFT, 0, LEFT + WIDTH, HEIGHT))
    painting = painting.quantize(40, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    palette = sorted(set(c for _, c in painting.getcolors(256)))
    clean(painting)

    ear = [(486, 150), (512, 118), (536, 92), (572, 92), (594, 150), (594, 177)]
    tip = [(716, 344), (800, 340), (806, 408), (714, 410)]
    hump = [(594, 112), (812, 112), (812, 270), (594, 270)]
    blank(painting, (880, 300, 926, 336))
    source = painting.copy()

    hole = polygon_mask(ear, painting.size).load()
    for y in range(88, 182):
        for x in range(484, 596):
            line = 150 + (x - 486) * 0.25
            if hole[x, y] and y <= line:
                below = source.getpixel((x, round(line) + 2))
                painting.putpixel((x, y), below if y > line - 14 + (x - 486) * 0.08 else (0, 0, 0))
    inside = polygon_mask(tip, painting.size).load()
    inpaint(painting, [(x, y) for y in range(330, 415) for x in range(708, 812) if inside[x, y] and max(source.getpixel((x, y))) > 0])

    parts = {
        "ear": cutout(source, ear),
        "ear1": cutout(source, ear, -6, (544, 164)),
        "ear2": cutout(source, ear, -13, (544, 164)),
        "tip": cutout(source, tip),
        "tip1": cutout(source, tip, 5, (765, 342)),
        "tip2": cutout(source, tip, 11, (765, 342)),
        "lids": eyelids(source, palette),
        "hump": cutout(source, hump),
        "screen": screen(source, 0.95, [(26, 12, 22), (44, 18, 36), (66, 26, 52)]),
        "screen2": screen(source, 1.25, [(44, 18, 36), (74, 28, 58), (110, 40, 82), (150, 58, 104)]),
        "fur": glow(source, palette, [(340, 232), (600, 232), (600, 300), (340, 300)], 300, 62, (255, 150, 190)),
    }
    boxes = {name: bbox(layer) for name, layer in parts.items()}
    at, top, shelf, table = 0, HEIGHT + 2, 0, {}
    for name, (x0, y0, x1, y1) in boxes.items():
        if at + x1 - x0 > WIDTH:
            at, top, shelf = 0, top + shelf + 2, 0
        table[name] = (at, top, x1 - x0, y1 - y0, x0, y0)
        at, shelf = at + x1 - x0 + 2, max(shelf, y1 - y0)
    atlas = Image.new("RGBA", (WIDTH, top + shelf), (0, 0, 0, 0))
    atlas.paste(open_sky(painting), (0, 0))
    for name, (x, y, *_ ) in table.items():
        atlas.paste(parts[name].crop(boxes[name]), (x, y))
    atlas.save(HERE / "sakura.webp", "WEBP", lossless=True, quality=100, method=6)
    print(f"atlas {WIDTH}x{atlas.height}, {(HERE / 'sakura.webp').stat().st_size} bytes")
    print("PARTS = {")
    for name, row in table.items():
        print(f'    "{name}": {row},')
    print("}")


if __name__ == "__main__":
    main()
