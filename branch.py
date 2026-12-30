"""A flowering plum branch, lit from the upper left and drawn pixel by pixel."""

from math import atan2, cos, floor, hypot, pi, sin, sqrt
from random import Random

from pen import bayer

BARK = ("#0b0605", "#1f140d", "#3e2a1d", "#6e5140", "#b48a6a")
PETAL = ("#000000", "#5c1208", "#a8220f", "#ef3920", "#f4937a", "#f4dcc0")
LIGHT = (-0.55, -0.6, 0.58)


def noise(grid, x, y):
    """Smooth value noise over a square lattice that wraps."""
    size = len(grid)
    i, j = floor(x), floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    g = lambda a, b: grid[b % size][a % size]
    top = g(i, j) + (g(i + 1, j) - g(i, j)) * fx
    low = g(i, j + 1) + (g(i + 1, j + 1) - g(i, j + 1)) * fx
    return top + (low - top) * fy


def lattice(seed, size=16):
    rng = Random(seed)
    return [[rng.random() for _ in range(size)] for _ in range(size)]


CRACKS = lattice(7)


def limb(rng, start, end, thick, thin, step, wander, taper=1.0):
    """Straight segments from start to end, bending at knots as they thin."""
    points, (x, y) = [start], start
    while hypot(end[0] - x, end[1] - y) > step[1]:
        a = atan2(end[1] - y, end[0] - x) + rng.uniform(-wander, wander)
        n = rng.uniform(*step)
        x, y = x + n * cos(a), y + n * sin(a)
        points.append((x, y))
    points.append(end)
    lengths = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    total, run, out = sum(lengths), 0, []
    width = lambda run: thin + (thick - thin) * max(0, 1 - run / total) ** taper
    for a, b, n in zip(points, points[1:], lengths):
        out.append((a, b, width(run), width(run + n)))
        run += n
    return out


def bark(out, segments):
    """Rounded segments lit across their width, with cracks running along the grain."""
    best = {}
    for k, (a, b, ra, rb) in enumerate(segments):
        dx, dy = b[0] - a[0], b[1] - a[1]
        reach = ra + 1
        for y in range(floor(min(a[1], b[1]) - reach), floor(max(a[1], b[1]) + reach) + 1):
            for x in range(floor(min(a[0], b[0]) - reach), floor(max(a[0], b[0]) + reach) + 1):
                px, py = x + 0.5 - a[0], y + 0.5 - a[1]
                t = max(0, min(1, (px * dx + py * dy) / (dx * dx + dy * dy)))
                r = max(0.55, ra + (rb - ra) * t)
                inside = hypot(px - t * dx, py - t * dy) - r
                if inside < 0 and inside < best.get((x, y), (0,))[0]:
                    best[x, y] = inside, k, t, r
    for (x, y), (_, k, t, r) in best.items():
        out[x, y] = BARK[grain(segments[k], k, t, r, x, y)]


def grain(segment, k, t, r, x, y):
    (ax, ay), (bx, by), _, _ = segment
    n = hypot(bx - ax, by - ay)
    nx, ny = (ay - by) / n, (bx - ax) / n
    side = max(-1, min(1, ((x + 0.5 - ax) * nx + (y + 0.5 - ay) * ny) / r))
    lit = side * (nx * LIGHT[0] + ny * LIGHT[1]) + sqrt(1 - side * side) * LIGHT[2]
    along = (ax + (bx - ax) * t + ay + (by - ay) * t) * 0.2
    if r > 1.6 and noise(CRACKS, along, side * 2.6 + k * 3.1) > 0.68:
        lit -= 0.3
    if side < -0.62 and lit > 0.55:
        lit += 0.25
    level = lit * 4.2 - 0.2 + (bayer(x, y) - 0.5) * 0.45
    if r < 1.2:
        level = min(level + 0.8, 3.4)
    return max(0, min(4, int(level)))


def blossom(out, cx, cy, radius, turn):
    """Five petals creased where they meet, with anthers on the large flowers."""
    big = radius > 7
    centres = []
    for i in range(5):
        a = turn + i * 2 * pi / 5
        centres.append((0.56 * radius * cos(a), 0.56 * radius * sin(a), 0.46 * radius * (1 + 0.06 * sin(i * 2.3))))
    for y in range(int(cy - radius - 2), int(cy + radius + 3)):
        for x in range(int(cx - radius - 2), int(cx + radius + 3)):
            px, py = x + 0.5 - cx, y + 0.5 - cy
            d = hypot(px, py)
            (q, ox, oy, r), (following, *_) = sorted(
                (hypot(px - ox, py - oy) / r, ox, oy, r) for ox, oy, r in centres
            )[:2]
            if d < 0.24 * radius:
                out[x, y] = PETAL[1] if d > 0.1 * radius or not big else PETAL[4]
            elif q >= 1:
                continue
            elif following - q < 0.12 and d > 0.25 * radius:
                out[x, y] = PETAL[1 if big else 2]
            else:
                lit = (-0.62 * (px - ox) - 0.72 * (py - oy)) / r
                level = 2.6 + 0.6 * lit - (0.56 * px + 0.65 * py) / radius
                level += (bayer(x, y) - 0.5) * 0.45 - 1.2 * max(0, 0.42 - d / radius)
                level += 1.0 if q > 0.74 and lit > 0.15 else 0
                out[x, y] = PETAL[max(1, min(5 if big else 4, int(level)))]
    for i in range(10 if big else 0):
        a = turn + pi / 5 + i * pi / 5
        reach = (0.4 + 0.09 * (i % 2)) * radius
        for r, color in ((reach - 1, PETAL[1]), (reach - 2, PETAL[1]), (reach, PETAL[5])):
            out[floor(cx + r * cos(a)), floor(cy + r * sin(a))] = color


def bud(out, cx, cy, r):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            px, py = x + 0.5 - cx, y + 0.5 - cy
            if hypot(px, py) < r:
                lit = (-px - py) / r
                out[x, y] = PETAL[4 if lit > 0.6 else 3 if lit > -0.5 else 2]


def grow(seed, limbs, flowers, buds):
    """The whole branch as pixel -> colour."""
    rng, out = Random(seed), {}
    bark(out, [s for spec in limbs for s in limb(rng, *spec)])
    for flower in flowers:
        blossom(out, *flower)
    for spec in buds:
        bud(out, *spec)
    return out
