"""A sighthound at full gallop: a jointed rig, lit from behind, rasterised frame by frame."""

from math import atan2, cos, exp, hypot, log, pi, radians, sin
from functools import lru_cache
from random import Random

from pen import POSE, Nib, bayer, cycle, strokes, write

FRAMES = 24
SPEED = 400
RING = 0.62
SCALE = 1.8
BONE = "#efe5d3"
TONES = ("#302a24", "#61574d", "#b2a797", BONE)
EMBER = ("#5c1a04", "#b4380a", "#ff521b", "#ffb27a")
LIGHT = (-0.68, -0.73)


def turn(v, deg):
    a = radians(deg)
    return v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)


def add(p, v, k=1):
    return p[0] + v[0] * k, p[1] + v[1] * k


def unit(v):
    n = hypot(*v) or 1
    return v[0] / n, v[1] / n


def ray(deg, k=1):
    return cos(radians(deg)) * k, sin(radians(deg)) * k


def wave(keys, t):
    """Periodic Catmull-Rom through (phase, value) keys."""
    n = len(keys)
    t %= 1
    i = max(j for j in range(n) if keys[j][0] <= t) if t >= keys[0][0] else n - 1
    get = lambda j: (keys[j % n][0] + (j // n), keys[j % n][1])
    (t0, a), (t1, b), (t2, c), (t3, d) = (get(i + k) for k in (-1, 0, 1, 2))
    if t < t1:
        t += 1
    s = (t - t1) / (t2 - t1)
    m1 = (c - a) / (t2 - t0) * (t2 - t1)
    m2 = (d - b) / (t3 - t1) * (t2 - t1)
    return (2 * s**3 - 3 * s * s + 1) * b + (s**3 - 2 * s * s + s) * m1 + (-2 * s**3 + 3 * s * s) * c + (s**3 - s * s) * m2


def reach(base, target, a, b, bend):
    """Two-bone IK: the middle joint, bending to the side of `bend`."""
    dx, dy = target[0] - base[0], target[1] - base[1]
    d = min(max(hypot(dx, dy), abs(a - b) + 1e-3), a + b - 1e-3)
    cosine = (a * a + d * d - b * b) / (2 * a * d)
    angle = bend * atan2((1 - cosine * cosine) ** 0.5, cosine)
    return add(base, turn(unit((dx, dy)), angle * 180 / pi), a)


def spline(points, knots, s):
    """Catmull-Rom through points placed at knots, s in 0..1."""
    k = max(i for i in range(len(knots) - 1) if knots[i] <= s)
    u = (s - knots[k]) / (knots[k + 1] - knots[k])
    p = [points[max(k - 1, 0)], points[k], points[k + 1], points[min(k + 2, len(points) - 1)]]
    return tuple(
        0.5 * (2 * q + (r - o) * u + (2 * o - 5 * q + 4 * r - z) * u * u + (3 * q - o - 3 * r + z) * u**3)
        for o, q, r, z in zip(*p)
    )


LIMBS = {
    # touchdown, liftoff, near side
    "fore_near": (0.10, 0.29, True),
    "fore_far": (0.17, 0.36, False),
    "hind_far": (0.56, 0.77, False),
    "hind_near": (0.63, 0.84, True),
}


def phase(t, td, lo):
    t, lo = (t - td) % 1, (lo - td) % 1
    return ("stance", t / lo) if t < lo else ("swing", (t - lo) / (1 - lo))


def thorax(t):
    bob = wave([(0, 2), (0.2, -2.5), (0.46, 3), (0.7, -2)], t)
    pitch = wave([(0, -1), (0.2, -5), (0.4, 2), (0.6, 3), (0.78, 1), (0.92, -2)], t)
    flex = wave([(0, -6), (0.15, 6), (0.3, 30), (0.46, 48), (0.62, 32), (0.78, 8), (0.9, -6)], t)
    return (0, 70 + bob), pitch, flex


def spine(t):
    w, pitch, flex = thorax(t)
    local = lambda x, y: add(w, turn((x, y), pitch))
    back = local(-36, -3)
    d, p, loin = turn((-1, 0), pitch), back, [back]
    for _ in range(4):
        d = turn(d, flex / 4)
        p = add(p, d, 6.5)
        loin.append(p)
    croup = turn(d, 22 + 0.25 * flex)
    belly = turn(croup, 90)
    hip = add(add(p, croup, 7), belly, 7)
    return w, pitch, flex, local, loin, croup, belly, hip


def girdles(t):
    w, pitch, flex, local, loin, croup, belly, hip = spine(t)
    return hip, local


def shoulder(t, near):
    _, local = girdles(t)
    lag = 0 if near else 0.07
    alpha = wave([(0, 62), (0.1, 55), (0.2, 42), (0.3, 30), (0.46, 38), (0.75, 55)], t - lag)
    top = local(-2, -4)
    return top, add(top, (sin(radians(alpha)), -cos(radians(alpha))), 17)


def joint(name, t):
    return girdles(t)[0] if name.startswith("hind") else shoulder(t, LIMBS[name][2])[1]


def planted(name, s):
    td, lo, _ = LIMBS[name]
    land = joint(name, td)[0] + 33 - SPEED * ((lo - td) % 1) * s
    a = -70 * max(0, (s - 0.55) / 0.45) ** 1.4
    return add((land, 1.7), ray(a), -5), a


SWING = {
    "hind": ([(0.22, (-52, -45)), (0.48, (-18, -36)), (0.76, (24, -34))],
             [(0, -70), (0.22, -95), (0.48, -120), (0.76, -40), (1, 0)]),
    "fore": ([(0.1, (-34, -38)), (0.24, (-6, -32)), (0.55, (20, -32)), (0.86, (34, -34))],
             [(0, -70), (0.1, 150), (0.24, 120), (0.55, -60), (0.86, -20), (1, 0)]),
}


def foot(name, t):
    """Fetlock position and paw angle for one limb."""
    td, lo, _ = LIMBS[name]
    kind, s = phase(t, td, lo)
    if kind == "stance":
        return planted(name, s)
    duty = (lo - td) % 1
    marks, angles = SWING[name[:4]]
    pts = [planted(name, 1)[0]]
    pts += [add(joint(name, lo + u * (1 - duty)), off) for u, off in marks]
    pts.append(planted(name, 0)[0])
    return spline(pts, [0] + [u for u, _ in marks] + [1], s), interp(angles, s)


def interp(keys, s):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= s <= b:
            u = (s - a) / (b - a)
            u = u * u * (3 - 2 * u)
            d = (y - x + 180) % 360 - 180
            return x + d * u
    return keys[-1][1]


def cap(a, b, ra, rb):
    return ("c", a, b, ra, rb)


def oval(c, rx, ry, deg):
    return ("e", c, rx, ry, deg)


def leg(name, t):
    fet, paw = foot(name, t)
    toe = add(fet, ray(paw), 5)
    if name.startswith("hind"):
        hip = joint(name, t)
        v = reach(hip, fet, 30.5, 23, 1)
        u = unit((v[0] - hip[0], v[1] - hip[1]))
        knee = add(hip, u, 20)
        hock = add(fet, u, -10.5)
        _, pitch, _, _, _, croup, belly, _ = spine(t)
        back = add(add(hip, croup, 5), belly, -4)
        return [
            cap(back, knee, 8, 4.4),
            cap(hip, knee, 7, 4.2),
            cap(knee, hock, 4.4, 1.9),
            cap(add(hock, unit((hock[0] - knee[0], hock[1] - knee[1])), 1.5), hock, 1.4, 1.6),
            cap(hock, fet, 1.7, 1.5),
            cap(fet, toe, 2.0, 1.6),
        ]
    top, sj = shoulder(t, LIMBS[name][2])
    kind, s = phase(t, *LIMBS[name][:2])
    fold = 0 if kind == "stance" else interp([(0, 20), (0.1, 120), (0.24, 115), (0.55, 30), (0.86, 0), (1, 0)], s)
    stance_angle = interp([(0, -72), (0.5, -55), (1, -38)], s) if kind == "stance" else None
    fore = (0, -1)
    for _ in range(4):
        pas = ray(stance_angle) if stance_angle is not None else turn(fore, -fold)
        wrist = add(fet, pas, -7)
        elbow = reach(sj, wrist, 16, 21, -1)
        fore = unit((wrist[0] - elbow[0], wrist[1] - elbow[1]))
    return [
        cap(top, sj, 5.6, 4.8),
        cap(sj, elbow, 5.2, 3.9),
        cap(add(elbow, fore, -1.5), wrist, 3.2, 1.6),
        cap(wrist, fet, 1.5, 1.6),
        cap(fet, toe, 1.9, 1.6),
    ]


def body(t):
    w, pitch, flex, local, loin, croup, belly, hip = spine(t)
    nu = wave([(0, 22), (0.2, 17), (0.46, 28), (0.7, 25)], t)
    base = local(2, -4)
    nape = add(base, ray(nu + pitch * 0.4), 25)
    eta = wave([(0, -24), (0.2, -20), (0.46, -27), (0.7, -24)], t)
    head = ray(eta)
    stop = add(nape, head, 10)
    nose = add(add(stop, head, 13), turn(head, -90), 0.6)
    parts = [
        oval(local(4, -17), 10, 14, 15),
        oval(local(-11, -17), 21, 14, -10),
        oval(local(-27, -10), 10, 8, -22),
        cap(w, local(-36, -3), 5, 5),
        cap(base, nape, 7.5, 4.4),
        cap(local(9, -14), add(nape, turn(head, -90), 2), 5, 3.4),
        cap(add(nape, head, -1), stop, 5.3, 3.8),
        cap(stop, nose, 3.4, 1.7),
        cap(add(nape, turn(head, -90), 3), add(nose, turn(head, -90), 1.4), 2.4, 1.0),
    ]
    for a, b in zip(loin, loin[1:]):
        parts.append(cap(a, b, 7, 6.2))
    end = loin[-1]
    parts.append(oval(add(end, croup, 9), 11, 8, atan2(croup[1], croup[0]) * 180 / pi + 180))
    root = add(add(end, croup, 17), belly, -1.5)
    base_angle = atan2(croup[1], croup[0]) * 180 / pi
    p, prev = root, None
    for i in range(9):
        a = 0.35 * (base_angle % 360) + 130 + 24 * sin(2 * pi * (t - 0.12 * i) + 1.1) * (0.3 + i / 9) - i * 5
        q = add(p, ray(a), 5.2)
        parts.append(cap(p, q, 1.9 - i * 0.14, 1.75 - i * 0.14))
        p = q
    ear = wave([(0, 168), (0.3, 160), (0.55, 172), (0.8, 164)], t - 0.1)
    root_ear = add(add(nape, head, 2), turn(head, 90), 3)
    fold = add(root_ear, ray(ear - 66 + eta * 0.3), 4.8)
    tip = add(fold, ray(ear + 12 + eta * 0.3), 5)
    parts += [cap(root_ear, fold, 2.5, 1.3), cap(fold, tip, 1.3, 0.4)]
    eye = add(add(nape, head, 6.5), turn(head, 90), 1.6)
    return parts, (base, nape, eye)


def rig(t):
    parts, neck = body(t)
    return {
        "far": leg("fore_far", t) + leg("hind_far", t),
        "body": parts,
        "near": leg("fore_near", t) + leg("hind_near", t),
    }, neck


SMOOTH = 0.55


def field(prims, ox, oy):
    """Smooth union of the parts as a signed distance per pixel, in pixels."""
    acc = {}
    for kind, c, *rest in prims:
        if kind == "c":
            b, ra, rb = rest
            ax, ay, bx, by = ox + c[0] * SCALE, oy - c[1] * SCALE, ox + b[0] * SCALE, oy - b[1] * SCALE
            ra, rb = ra * SCALE, rb * SCALE
            dx, dy = bx - ax, by - ay
            span = dx * dx + dy * dy or 1e-9
            r = max(ra, rb) + 5
            box = min(ax, bx) - r, max(ax, bx) + r, min(ay, by) - r, max(ay, by) + r

            def dist(x, y):
                h = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / span))
                return hypot(x - ax - dx * h, y - ay - dy * h) - ra - (rb - ra) * h
        else:
            rx, ry, deg = rest[0] * SCALE, rest[1] * SCALE, radians(rest[2])
            cx, cy, ca, sa = ox + c[0] * SCALE, oy - c[1] * SCALE, cos(deg), -sin(deg)
            r = max(rx, ry) + 5
            box = cx - r, cx + r, cy - r, cy + r

            def dist(x, y):
                u = ((x - cx) * ca + (y - cy) * sa) / rx
                v = (-(x - cx) * sa + (y - cy) * ca) / ry
                k0 = hypot(u, v)
                k1 = hypot(u / rx, v / ry) or 1e-9
                return k0 * (k0 - 1) / k1
        for y in range(int(box[2]), int(box[3]) + 1):
            for x in range(int(box[0]), int(box[1]) + 1):
                acc[x, y] = acc.get((x, y), 0) + exp(-SMOOTH * dist(x + 0.5, y + 0.5))
    return {p: -log(v) / SMOOTH for p, v in acc.items() if v > 1e-12}


def glow(d, x, y, ambient=0.3):
    gx = d.get((x + 1, y), 6) - d.get((x - 1, y), 6)
    gy = d.get((x, y + 1), 6) - d.get((x, y - 1), 6)
    n = hypot(gx, gy) or 1
    facing = max(0, ((gx * LIGHT[0] + gy * LIGHT[1]) / n + 0.22) / 1.22)
    depth = -d[x, y]
    edge = ambient if depth < 1.1 else 0
    if facing < 0.12:
        return edge
    return max(edge, min(1, facing * 1.25) * exp(-max(0, depth - 1.2 - facing) / (0.35 + 1.6 * facing)))


def tone(level, x, y, scale=5.0):
    k = int(level * scale + (bayer(x, y) - 0.5) * 1.1)
    return min(k, 4)


def frame(t, ox, oy, cloth):
    """Pixels of one frame, grouped by colour."""
    layers, (base, nape, eye) = rig(t)
    far, mid, near = (field(layers[k], ox, oy) for k in ("far", "body", "near"))
    front, back = (field(part, ox, oy) for part in cloth)
    axis = unit((nape[0] - base[0], nape[1] - base[1]))
    ring = add(base, (nape[0] - base[0], nape[1] - base[1]), RING)
    out = {}
    for p in set(far) | set(mid) | set(near) | set(front) | set(back):
        x, y = p
        if front.get(p, 1) < 0:
            color = EMBER[2 + (glow(front, x, y) > 0.45)]
        elif back.get(p, 1) < 0:
            color = EMBER[1 + (glow(back, x, y) > 0.45)]
        elif near.get(p, 1) < 0:
            inside = mid.get(p, 1) < 0
            k = tone(glow(near, x, y, 0 if inside else 0.42) * (0.6 if inside else 1), x, y)
            color = TONES[k - 1] if k else None
        elif mid.get(p, 1) < 0:
            level = glow(mid, x, y)
            cm = ((x + 0.5 - ox) / SCALE, (oy - y - 0.5) / SCALE)
            dx, dy = cm[0] - ring[0], cm[1] - ring[1]
            if abs(dx * axis[0] + dy * axis[1]) < 0.95 and abs(dx * axis[1] - dy * axis[0]) < 6:
                color = EMBER[min(3, tone(level, x, y, 3.6))]
            else:
                ahead = cm[0] - nape[0]
                if ahead > 2 and hypot(ahead, cm[1] - nape[1]) < 27:
                    level = max(level * 1.4, 0.34 - 0.02 * hypot(cm[0] - eye[0], cm[1] - eye[1]) + 0.2 * (mid[p] > -1.6))
                k = tone(level, x, y)
                color = TONES[k - 1] if k else None
        elif far.get(p, 1) < 0:
            k = tone(glow(far, x, y, 0.35) * 0.67, x, y)
            color = TONES[k - 1] if k else None
        else:
            continue
        if color:
            out.setdefault(color, set()).add(p)
    glint = (int(ox + eye[0] * SCALE), int(oy - eye[1] * SCALE))
    for group in out.values():
        group.discard(glint)
    out.setdefault(TONES[2], set()).add(glint)
    return out


def knot(t):
    base, nape, _ = body(t)[1]
    axis = unit((nape[0] - base[0], nape[1] - base[1]))
    ring = add(base, (nape[0] - base[0], nape[1] - base[1]), RING)
    return add(ring, turn(axis, 90), 5.4)


def ribbon(links=17, length=4.0, sub=12, laps=4):
    """Verlet cloth trailing from the collar knot, run until it settles into the stride."""
    dt = 1 / (FRAMES * sub)
    start = knot(0)
    pts = [add(start, (-length * i, 0)) for i in range(links)]
    old = list(pts)
    shots = []
    for step in range(FRAMES * sub * laps):
        t = step * dt
        pts[0] = old[0] = knot(t)
        for i in range(1, links):
            x, y = pts[i]
            vx, vy = (x - old[i][0]) / dt, (y - old[i][1]) / dt
            gust = 120 + 300 * sin(2 * pi * (2 * t - 0.13 * i)) + 120 * sin(2 * pi * (5 * t - 0.3 * i) + 1)
            ax = 5 * (-SPEED - vx)
            ay = 5 * (gust - vy) - 160
            old[i] = pts[i]
            pts[i] = (x + vx * dt + ax * dt * dt, y + vy * dt + ay * dt * dt)
        for _ in range(6):
            for i in range(1, links):
                a, b = pts[i - 1], pts[i]
                d = hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
                k = (d - length) / d
                if i == 1:
                    pts[i] = (b[0] - (b[0] - a[0]) * k, b[1] - (b[1] - a[1]) * k)
                else:
                    pts[i - 1] = (a[0] + (b[0] - a[0]) * k / 2, a[1] + (b[1] - a[1]) * k / 2)
                    pts[i] = (b[0] - (b[0] - a[0]) * k / 2, b[1] - (b[1] - a[1]) * k / 2)
        if step >= FRAMES * sub * (laps - 1) and step % sub == 0:
            shots.append(list(pts))
    return shots


def cloth(pts, t):
    """Split the ribbon into the face turned to us and the face turned away."""
    front, back = [], []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        twist = cos(2 * pi * (2 * t - 0.07 * i) + 0.6)
        r = (1.15 - 0.035 * i) * (0.3 + 0.7 * abs(twist))
        (front if twist > 0 else back).append(cap(a, b, r, r * 0.95))
    return front, back


def grains(t):
    """Grit thrown back from each foot as it leaves the ground."""
    rng, out = Random(14), []
    for name, (td, lo, near) in LIMBS.items():
        start = planted(name, 1)[0]
        for g in range(6 if name.startswith("hind") else 3):
            vx, vy = rng.uniform(-160, -40), rng.uniform(40, 140)
            age = (t - lo) % 1
            if age > 0.33:
                continue
            x = start[0] + 6 + (vx - SPEED) * age
            y = 0.5 + vy * age - 900 * age * age
            if y > 0:
                out.append(((x, y), near, g))
    return out


def ground():
    """Ruts and stones, one repeat of the scrolling floor."""
    rng = Random(3)
    out = {}
    span = round(SPEED * SCALE / 3)
    for _ in range(14):
        x, n = rng.randrange(span), rng.choice((1, 1, 2, 3, 5, 8))
        color = TONES[rng.choice((0, 0, 1, 1, 2))]
        out.setdefault(color, set()).update(((x + i) % span, rng.choice((0, 0, 0, 1))) for i in range(n))
    return out, span


def paint(groups):
    return "".join(f'<path stroke="{c}" d="{strokes(p)}"/>' for c, p in sorted(groups.items()))


ORIGIN = (240, 200)


@lru_cache(None)
def hound():
    shots = ribbon()
    frames = []
    for i in range(FRAMES):
        t = i / FRAMES
        groups = frame(t, *ORIGIN, cloth(shots[i], t))
        for (x, y), near, g in grains(t):
            p = (int(ORIGIN[0] + x * SCALE), int(ORIGIN[1] - y * SCALE))
            groups.setdefault(TONES[2 if near else 1] if g % 3 else BONE, set()).add(p)
        frames.append(f'<g class="f" style="--i:{i}">{paint(groups)}</g>')
    return "".join(frames)


def floor(width):
    marks, span = ground()
    tiles = "".join(f'<use xlink:href="#rut" x="{k * span}"/>' for k in range(-1, width // span + 3))
    fade = {(x, y) for x in range(width) for y in range(2)
            if min(x, width - x) < 64 and bayer(x, y) > min(x, width - x) / 64}
    return (f'<defs><g id="rut">{paint(marks)}</g></defs>'
            f'<g class="floor">{tiles}</g><path stroke="#000" d="{strokes(fade)}"/>')


HAND = Nib(17, 3.6, 0.3, 20, 22, tracking=2)
NOTE = Nib(7, 1.7, 1.15, 20, 14, tracking=2.2)
ARROW = Nib(12, 1.8, 0.9, 20)


def letters(text, nib, color, x, y, unit, anchor=0):
    path, width = write(text, nib)
    x -= anchor * width * unit
    return f'<path fill="{color}" transform="translate({x:g} {y:g}) scale({unit:g})" d="{path}"/>', width * unit


def breakwater(narrow):
    x, y = (292, 34) if narrow else (465, 59)
    return (
        f'<g transform="translate({x} {y})" shape-rendering="crispEdges">'
        '<path fill="#302a24" d="M-45 0h62v1h-62zM-24 3h7v1h-7zM-11 5h14v1h-14zM10 3h18v1h-18z'
        'M-13 0v-2h10v-9h-1v-1h8v1H3v10h4v1zM-3-15v-1h2v-2h2v2h2v1z"/>'
        '<path fill="#61574d" d="M-3-11h2v9h-2zM-4-12h6v1h-6z"/>'
        '<path fill="#efe5d3" d="M-2-15h4v2h-4zM-4 2h3v1h-3z"/>'
        '</g>'
    )


def scene(svg, total, narrow):
    unit = 3 if narrow else 3.2
    width, height = (1000, 980) if narrow else (1672, 640)
    stride = 2.68 if narrow else unit
    place = (16, 214) if narrow else (60, -20)
    base = place[1] + ORIGIN[1] * stride
    count = f"{total:,}"
    if narrow:
        hand, _ = letters("xzycd", HAND._replace(size=18), BONE, 70, 132, unit)
        big, _ = letters(count, HAND._replace(size=16), BONE, 930, base + 130, unit, 1)
        words, _ = letters("contributions in the past year", NOTE._replace(size=7.4), TONES[2], 930, base + 200, unit, 1)
    else:
        hand, _ = letters("xzycd", HAND, BONE, 92, 150, unit)
        big, _ = letters(count, HAND._replace(size=15), BONE, 1590, 446, unit, 1)
        words = "".join(
            letters(text, NOTE, TONES[2], 1590, y, unit, 1)[0]
            for text, y in (("contributions", 500), ("in the past year", 542))
        )
    run = (
        f'<g transform="scale({unit:g})">{breakwater(narrow)}</g>'
        f'<g transform="translate(0 {base:g}) scale({stride:g})" shape-rendering="crispEdges" fill="none">'
        f"{floor(round(width / stride))}</g>"
        f'<g class="hound"><g transform="translate({place[0]:g} {place[1]:g}) scale({stride:g})" '
        f'shape-rendering="crispEdges" fill="none">{hound()}</g></g>'
    )
    return svg(width, height, f"xzycd. {total:,} contributions in the past year.",
               f'<g class="handle">{hand}</g>' + run + big + words, CSS.replace("SPAN", f"{-ground()[1]}"))


def project(svg, name, note, narrow):
    unit = 3 if narrow else 3.2
    width, height = (1000, 200) if narrow else (1672, 128)
    if narrow:
        title, _ = letters(name, HAND._replace(size=12), BONE, 70, 92, unit)
        line, _ = letters(note, NOTE._replace(size=7.4), TONES[2], 70, 152, unit)
        mark = (930, 118)
    else:
        title, _ = letters(name, HAND._replace(size=10), BONE, 92, 78, unit)
        line, _ = letters(note, NOTE, TONES[2], 640, 78, unit)
        mark = (1590, 78)
    arrow, _ = letters("↗", ARROW, EMBER[2], *mark, unit, 1)
    return svg(width, height, f"{name}. {note}", title + line + arrow)


def render(svg, total, projects, narrow):
    files = {"cat": scene(svg, total, narrow)}
    files.update({name: project(svg, name, note, narrow) for name, note in projects.items()})
    return files


CSS = POSE + cycle("gallop", FRAMES) + """
svg{--T:1.2s}
.hound{animation:gallop var(--T) step-end infinite}
.floor{animation:slide calc(var(--T) / 3) steps(STEPS) infinite}
@keyframes slide{to{transform:translateX(SPANpx)}}
.purr{--T:.6s}
.purr .hound{animation:gallop var(--T) step-end infinite,surge 1.4s cubic-bezier(.2,.7,.3,1)}
@keyframes surge{0%{transform:none}22%{transform:translateX(64px)}55%{transform:translateX(70px)}100%{transform:none}}
""".replace("STEPS", str(FRAMES // 3))
