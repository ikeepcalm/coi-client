"""Fortune: the Snake of Mercury (Lord of the Mysteries, ch. 388, 1006, 1197). A giant scaleless serpent of liquid silver,
engraved from end to end with linked wheels, no two neighbours alike; some of them turn. On its brow and on the tip of its tail sits one
half of a wheel each: when it bites its tail (air, appear) the halves close, the wheel lights up and the whole snake turns.

The snake is one line in space (`LINE`, from tail tip to skull). A pose is that line pushed about; `play` cuts it into segments
of fixed length and turns them into bone tracks, so the body can never tear. Places on the snake are told by `s`,
units along the body from the root of the neck (+ to the head), and an angle round it from the back."""
import math

import numpy as np

from kit import Form, Mat, degrees, ease, matrix, wave

SILVER = ['#1f2334', '#3b4358', '#5f6d89', '#8a9cb8', '#afbed3', '#cedaea', '#e6eff8', '#fafdff']
INK, CUT = '#11131c', '#3b4358'  # engraved lines: rims, spokes
RUBY = ['#2a0210', '#8a0a1c', '#dc1428', '#ff4a4a', '#ffd9d2']
COLD = ['#e2f2ff', '#ffffff']  # the little light there is

STEEL = Mat(SILVER, 'plain', soft=.05, lit=.7, contrast=.35, edge=.9)
CORE_SKIN = Mat(SILVER[2:5], 'plain', soft=0, lit=.5, contrast=.2, edge=0)
MAW = Mat(['#0b0d15', '#191d2a', '#2c3344', '#475166', '#6b778b'], 'plain', soft=.1, lit=.4, contrast=.5, edge=.6)
FANG = Mat(['#7d8a9c', '#b6c1cc', '#dfe6ea', '#ffffff'], 'plain', soft=.05, lit=.8, contrast=.2)

f = Form('fortune', scale=.8, stride=2.6)
SIDES = ((1, 'r'), (-1, 'l'))
TAU = 2 * math.pi

# ---------------------------------------------------------------- the line of the body


UP, BACK = (0, 1, 0), (0, 0, 1)
REST = [  # (place, where its back faces, never along the line itself), from the tail tip to the back of the skull
    # the tail, its flat end aimed at the mouth
    ((-11.4, 59, -34), (.5, 0, -.85)), ((-16.6, 51, -34.4), (.65, 0, -.7)), ((-22.8, 43, -31.8), (.85, -.2, -.4)), ((-29, 33, -24.6), (.95, -.3, .1)),
    ((-33.4, 23.4, -15.6), (1, .2, .1)), ((-31.6, 13.6, -8.6), (.8, .8, .2)), ((-24.4, 7.2, -7), (.2, 1, .05)), ((-15.6, 5.9, -10.6), UP),
    # the lower turn: wide, flat on the ground
    ((-6, 6, -14.6), UP), ((4, 6, -16), UP), ((13, 6, -12), UP), ((18, 6, -3), UP), ((17, 6, 7), UP), ((9.6, 6, 14), UP), ((-.6, 6, 15.6), UP), ((-10.4, 7, 11.8), UP),
    # it climbs over the root of the tail, lifts off at the front and leans down into the lower turn behind
    ((-16.4, 11, 4.6), UP), ((-15.6, 17.4, -4), UP), ((-8.6, 21, -11.4), UP), ((1, 21, -13.4), UP), ((9.4, 19, -9), UP), ((12.4, 17, -.6), UP), ((9.2, 16.2, 7.4), UP), ((2.6, 17.4, 11.6), (0, 1, .3)),
    # the neck
    ((-4, 20.8, 11), (.1, .8, .8)), ((-7.2, 26.8, 7), (.2, .4, 1)), ((-5.6, 34, 3), BACK), ((-1.8, 41.4, 1.6), BACK), ((0, 48.8, 4.2), BACK), ((0, 56.4, 4.8), BACK), ((0, 61.8, .6), (0, 1, 1)),
    ((0, 63.4, -6), UP), ((0, 63, -13), UP)]
ROOT = 23  # the point where the neck begins
FINE = 12  # samples between two points


def curve(points):
    """Smooth line through the points, `FINE` samples per span."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    k = (np.arange(FINE) / FINE)[:, None]
    rows = [.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.vstack([*rows, p[-2:-1]])


BIGGER = 1.125  # the places above were set at another scale
LINE, FACING = curve([p for p, _ in REST]) * BIGGER, curve([d for _, d in REST])
START = ROOT * FINE
reach = lambda line: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
STEP = reach(LINE) - reach(LINE)[START]  # units along the body, 0 at the root of the neck, minus towards the tail


def march(line, start, lengths, way):
    """Joints along the line from sample `start`, each `lengths[i]` from the last one."""
    out, at, k = [line[start]], [float(start)], start
    for long in lengths:
        p = out[-1]
        while 0 <= k + way < len(line) and np.linalg.norm(line[k + way] - p) < long:
            k += way
        a = line[k]
        d = line[k + way] - a if 0 <= k + way < len(line) else a - line[k - way]
        d = d / np.linalg.norm(d)
        q = (a - p) @ d
        s = -q + math.sqrt(max(0, q * q - (a - p) @ (a - p) + long * long))  # where the line leaves the ball of that radius
        out.append(a + d * s)
        at.append(k)
    return out, at


def around(v, y, a):
    """`v` turned by `a` round the unit vector `y`."""
    return v * math.cos(a) + np.cross(y, v) * math.sin(a) + y * (y @ v) * (1 - math.cos(a))


def frames(line, facing=None):
    """(lower joint, upper joint, turn matrix) of every body segment and every neck segment: +y runs to the head, +z is the back.
    Where the back looks: as `facing` says, sample by sample; or, for poses near rest, carried along the line from the root
    without twisting, so that it can never flip over, plus the twist each segment has in the rest line."""
    done = []
    for lengths, way in ((BODY, -1), (NECK, 1)):
        fin = way < 0
        joints, at = march(line, START, [*lengths[:-PADDLE], sum(lengths[-PADDLE:])] if fin else lengths, way)
        if fin:  # the flat end is stiff
            joints[-1:] = [joints[-2] + (joints[-1] - joints[-2]) * (k + 1) / PADDLE for k in range(PADDLE)]
            at[-1:] = [(at[-2] + at[-1]) / 2] * PADDLE
        row, last, back = [], None, FACING[START]
        for i in range(len(lengths)):
            lo, hi = (joints[i + 1], joints[i]) if way < 0 else (joints[i], joints[i + 1])
            y = (hi - lo) / np.linalg.norm(hi - lo)
            k = int((at[i] + at[i + 1]) / 2)
            if last is not None:
                axis = np.cross(last, y)
                back = back * (last @ y) + np.cross(axis, back) + axis * (axis @ back) / (1 + last @ y)
            back = back - (back @ y) * y
            back, last = back / np.linalg.norm(back), y
            if (way, i) not in TWIST:
                TWIST[way, i] = math.atan2(np.cross(back, FACING[k]) @ y, back @ FACING[k] - (back @ y) * (FACING[k] @ y))
            z = around(back, y, TWIST[way, i])
            if facing is not None:
                z = facing[k] - (facing[k] @ y) * y
                z = z / np.linalg.norm(z)
            row.append((lo, hi, np.stack([np.cross(y, z), y, z], 1)))
        done.append(row)
    return done


TWIST = {}
NECK = [4] * 4 + [7] * 5 + [6] * 2
FAT_NECK = [14, 14, 14, 14, 13, 13, 12, 12, 11, 11, 10]
TAPER = [13, 13, 12, 12, 11, 11, 10, 10, 9, 9, 8, 8, 7, 6, 5, 6, 8, 11, 15]
PADDLE = 4  # the last pieces are flat: the tail widens into the half wheel, its end
BODY = [6] * round(-STEP[0] / 6)
FAT_BODY = [14] * (len(BODY) - len(TAPER)) + TAPER
COILED = 6 * (len(BODY) - len(TAPER) - 1)  # how much of the body lies on the ground
FLAT = {14: 7, 13: 7, 12: 5, 11: 5, 10: 5, 9: 3, 8: 3, 7: 3, 6: 2, 5: 2}  # width of the body -> of its four flat sides: such that the corner boxes meet them in whole pixels


def corner(wide):
    """The box that cuts the corners off: (across, side, grow)."""
    across = (wide + FLAT[wide]) * .70711
    grow = (across - int(across)) / 2
    return int(across), max(1, round((wide - FLAT[wide]) * .70711 - 2 * grow)), grow


# ---------------------------------------------------------------- the engraving


ROUND = {1: .5, 2: .3, 3: .2, 4: .35, 5: .4, 6: .3, 7: .3}  # what makes the roundest circle of so many pixels


def disc(r):
    """(offsets x and y from the hub, inside?, on the rim?) of a wheel of 2 r + 1 pixels."""
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(float)
    inside = np.hypot(x, y) < r + ROUND[r]
    pad = np.pad(inside, 1)
    return x, y, inside, inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])


def spokes(x, y, n, phase=0., swirl=0.):
    d, a = np.hypot(x, y), np.arctan2(y, x) + math.radians(phase)
    turn = (a + swirl * d) % (TAU / n)
    return np.minimum(turn, TAU / n - turn) * d < .55


# what is inside the rim: spokes n, a second ring, dots on a circle; all of them the same from every side, so that they read as wheels
STILL = {5: [dict(n=8, hub=1), dict(n=4, ring=2), dict(n=6, hub=1), dict(ring=3, dot=1), dict(n=4, phase=45, hub=1), dict(n=4, hub=1), dict(n=6, phase=30, ring=2)],
         4: [dict(n=4), dict(ring=2, dot=1), dict(n=4, phase=45), dict(n=4, ring=2), dict(n=6, phase=30)],
         3: [dict(n=4), dict(dot=1), dict(n=4, phase=45), dict(ring=1)], 2: [dict(dot=1), dict(n=4), dict()]}
TURNING = [dict(n=3, phase=90, hub=1), dict(n=5, phase=18, hub=1), dict(n=4, hub=1), dict(n=6, phase=30, hub=1), dict(n=4, swirl=.25, hub=1), dict(n=3, swirl=-.3, hub=1)]


def works(x, y, n=0, phase=0., swirl=0., ring=0, dots=0, hub=0, dot=0):
    """The pixels of what is inside the rim."""
    d = np.hypot(x, y)
    out = spokes(x, y, n, phase, swirl) if n else np.zeros(x.shape, bool)
    if ring:
        _, _, _, rim = disc(ring)
        k = (len(x) - len(rim)) // 2
        out[k:-k, k:-k] = np.where(disc(ring)[2], rim, out[k:-k, k:-k])
    if dots:
        r = len(x) // 2
        out |= spokes(x, y, dots) & (np.abs(np.maximum(abs(x), abs(y)) - (r - 2 if dots == 4 else 3)) < .5) & (d < r - .9)
        out &= ~((dots == 8) & (np.abs(np.abs(x) - np.abs(y)) == 1))
    return out | (hub > 0) & (abs(x) <= hub) & (abs(y) <= hub) & (d < 1.2) | (dot > 0) & (d < .5)


def still(r, kind, back):
    """Picture of a wheel cut into the skin: black rim, dark silver works; on the flanks its field is a polished dish."""
    x, y, inside, rim = disc(r)
    px = STEEL.ink(np.where(x + y < -r * .2, .8, .62) + .1 * (x + y < -r), *x.shape)
    px[works(x, y, **kind) & inside, :3] = rgb(CUT)
    px[rim, :3] = rgb(CUT if back and r < 4 else INK)
    px[~inside] = 0
    return px


def cast(r, kind):
    """Picture of a turning wheel: bright rim and spokes over dark silver, in a black ring."""
    x, y, inside, rim = disc(r)
    inner = np.pad(disc(r - 1)[3], 1)
    px = STEEL.ink(np.where(works(x, y, **kind) | inner, .86 - .3 * (x + 1.6 * y) / (2.6 * r), .06 + .14 * ((x + y) > 0)), *x.shape)
    px[rim, :3] = rgb(INK)
    px[~inside] = 0
    return px


JOINTS = np.concatenate([-np.cumsum(BODY)[::-1], [0], np.cumsum(NECK)]).astype(float)
WIDTHS = FAT_BODY[::-1] + FAT_NECK
rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def segment(s):
    return int(np.clip(np.searchsorted(JOINTS, s, 'right') - 1, 0, len(WIDTHS) - 1))


def hollow(s):
    """Towards the middle of the bend of the rest line at `s`, as long as 1 / radius."""
    k = int(np.searchsorted(STEP, s))
    p, q, r = (LINE[np.clip(k + j, 0, len(LINE) - 1)] for j in (-8, 0, 8))
    u, v = q - p, r - q
    a, b = np.linalg.norm(u), np.linalg.norm(v)
    return (v / b - u / a) * 2 / (a + b) if a and b else np.zeros(3)


_along = np.gradient(LINE, axis=0)
_along = _along / np.linalg.norm(_along, axis=1)[:, None]
_back = FACING - (FACING * _along).sum(1)[:, None] * _along
_back = _back / np.linalg.norm(_back, axis=1)[:, None]
_right = np.cross(_along, _back)
lies = lambda axis, s: np.stack([np.interp(s, STEP, axis[:, j]) for j in range(3)])  # that axis of the body at `s`
outward = lambda s, a: lies(_right, s) * math.sin(math.radians(a)) + lies(_back, s) * math.cos(math.radians(a))
longer = lambda s, a: float(np.clip(1 - hollow(s) @ outward(s, a) * WIDTHS[segment(s)] / 2, .5, 1.6))  # than the middle line, on the outside of a bend

WHEELS = []  # (s, angle round the body: 0 back, 90 right, -90 left, radius, kind, turns?)
LARGEST = {14: 5, 13: 5, 12: 4, 11: 4, 10: 3, 9: 3, 8: 2, 7: 2}  # radius on a body so thick


def link(low, high, a, sizes, turning=()):
    """A chain of wheels along the body at the angle `a`, joined like clockwork: `turning` sit in the middle of these segments,
    `sizes` fill up; what is left over is shared among the rods between them."""
    fixed = [((JOINTS[k] + JOINTS[k + 1]) / 2, 5) for k in sorted(segment(s) for s in turning)]
    n = 0
    for (start, r0), (goal, rim) in zip([(low, 0), *fixed], [*fixed, (high, 0)]):
        s, row = start + (r0 + .5) / longer(start, a), []
        while True:
            r = min(sizes[n % len(sizes)], LARGEST[WIDTHS[segment(s + 3)]])
            room = (goal - s) * longer((s + goal) / 2, a) - rim
            r = r if room >= 2 * r + 2 else int((room - 2) / 2)
            if r < 2:
                break
            long = (2 * r + 2) / longer(s + r, a)
            row.append((s + long / 2, r))
            s, n = s + long, n + 1
        spare = goal - (rim + .5) / longer(goal, a) - s
        for k, (at, r) in enumerate(row):
            kinds = STILL[r]
            WHEELS.append((at + spare * (k + 1) / (len(row) + 1), a, r, kinds[sum(w[2] == r for w in WHEELS) % len(kinds)], False))
        if rim:
            WHEELS.append((goal, a, rim, TURNING[sum(w[4] for w in WHEELS) % len(TURNING)], True))


FLATS = 6 * (PADDLE + 2) - sum(BODY)  # from here on the tail is thick enough for wheels
link(-COILED, -4, -90, (4, 5, 3, 4), (-22, -52, -88, -118, -148))  # the outer side of the coils
link(-COILED, -4, 90, (5, 4, 5, 3))
link(FLATS, -COILED, -90, (5, 4, 3))
link(FLATS, -COILED, 90, (5, 3, 4))
link(FLATS, 2, 0, (4, 3))  # along the back
link(2, sum(NECK) - 7, 0, (4, 3))
link(4, sum(NECK) - 2, 90, (4, 3, 5), (30,))
link(3, sum(NECK) - 2, -90, (4, 3, 5))

# ---------------------------------------------------------------- mercury

LYING = ((-1, -.78, -.58, -.44, -.32, -.1, .15, .32, .48, .56, .7, .76, .9, 1), (.3, .45, .3, .16, .42, .6, .56, .7, .9, .99, .99, .74, .72, .76))
UPRIGHT = ((-180, -165, -150, -132, -118, -100, -80, -62, -50, -40, -24, 24, 34, 46, 60, 80, 100, 116, 128, 142, 160, 180),
           (.78, .74, .5, .3, .62, .8, .8, .74, .99, .99, .76, .8, .62, .3, .42, .76, .8, .7, .99, .99, .84, .78))


def reflect(a, s):
    """Tone of polished liquid metal at rest: the sky above a dark horizon where the body lies, long streaks of light where it
    stands. `a`: angle round the body in degrees, `s`: units along it. Worked out from the line itself, so it runs through all joints."""
    a = (a + 180) % 360 - 180
    a = a + 6 * np.sin(s * .16 + np.radians(a)) + 3 * np.sin(s * .37 - 2 * np.radians(a))
    r = np.radians(a)
    up = lies(_right, s)[1] * np.sin(r) + lies(_back, s)[1] * np.cos(r)
    flat = np.clip(1.35 - 1.35 * np.abs(lies(_along, s)[1]), 0, 1)
    lying = np.interp(up, *LYING) - .3 * (np.abs(a + 24) < 5) * (up > .7)  # the dark band beside the wheels on its back
    return flat * lying + (1 - flat) * np.interp(a, *UPRIGHT)


RINGLET = ['.ccc.', 'c...c', 'c.k.c', 'c...c', '.ccc.']


def skin(wide, size, turned, along, long):
    """Paints one box of a segment of length `long`: `along` is the s of its lower end, `size` how wide and deep it is."""
    middle, half = along + long / 2, np.array(size) / 2

    def draw(face, c):
        k = {'back': 0, 'right': 1, 'front': 2, 'left': 3}[face]
        col = np.arange(c.w) - (c.w - 1) / 2
        a, s = np.broadcast_arrays(((k + .5 * turned) * 90 + np.degrees(np.arctan(col / half[1 if face in ('front', 'back') else 0])))[None, :], (middle + c.h / 2 - np.arange(c.h) - .5)[:, None])
        c.px[:] = STEEL.ink(reflect(a, s), c.w, c.h)
        if turned or c.w != FLAT[wide]:
            return
        x, y = c.w // 2, c.h // 2
        c.rect(x, 0, 1, c.h, CUT)  # the rod from wheel to wheel, on the belly a thin line with small rings
        if face != 'front':
            c.rect(x - (c.w % 2 == 0), 0, 1, c.h, INK)
        elif c.w > 3 and int(middle // 6) % 2:
            c.rect(x - 1, y - 1, 3, 3, STEEL.ramp[4])
            c.art(RINGLET, dict(c=CUT, k=INK), x - 2, y - 2)
    return draw


def tube(bone, foot, long, wide, along, bend, puff):
    """One piece standing on `foot` (un-turned, +y), square with its corners cut off, `bend` px longer at both ends to fill the joints.
    Its ends stay open: where one sticks out a hair the next piece's skin shows under it, and no line runs round the joint."""
    mid, rows = np.array(foot) + [0, long / 2, 0], long + 2 * bend
    flat, (across, side, grow) = FLAT[wide], corner(wide)
    paint = lambda w, d, turned: skin(wide, (w, d), turned, along, long)
    walls = dict(only='front back right left')
    if wide > 7:
        f.box(bone, mid, (wide - 5, long, wide - 5), CORE_SKIN)  # what shows inside while the coils turn into the ring
    f.box(bone, mid, (wide, rows, flat), STEEL, draw=paint(wide, flat, False), grow=puff, **walls)
    f.box(bone, mid, (flat, rows, wide), STEEL, draw=paint(flat, wide, False), grow=puff + .01, **walls)
    edge = f.bone(bone + '_e', bone, foot, (0, 45, 0))
    f.box(edge, mid, (across, rows, side), STEEL, draw=paint(across, side, True), grow=puff + grow - .02, **walls)
    f.box(edge, mid, (side, rows, across), STEEL, draw=paint(side, across, True), grow=puff + grow - .01, **walls)


# ---------------------------------------------------------------- the wheels lie just above the skin

discs = []


def leaf(bone, at, face, picture):
    """A flat picture round `at` that looks to `face`, and is lit from there: a sheet's light would come from its front."""
    n = len(picture)
    way = np.array({'back': (0, 0, 1), 'front': (0, 0, -1), 'right': (1, 0, 0), 'left': (-1, 0, 0)}[face])
    f.box(bone, np.array(at) - way / 2, np.where(way, 1, n), STEEL, only=face, draw=lambda _, c: c.px.__setitem__(slice(None), picture))


def plate(bone, foot, along, wide, n):
    s, a, r, kind, turns = WHEELS[n]
    lift = wide / 2 + .3 + .15 * (n % 2) + .9 * (a == 0 and -14 < s < 40)  # more where the neck rises: the bend there opens the other way in the ring
    at = np.array(foot) + [math.sin(math.radians(a)) * lift, s - along, math.cos(math.radians(a)) * lift]
    if turns:
        bone = f.bone(f'disc{len(discs)}', bone, at)
        discs.append((bone, 1 if a > 0 else -1))
    leaf(bone, at, 'back' if a == 0 else 'right' if a > 0 else 'left', cast(r, kind) if turns else still(r, kind, a == 0))


# ---------------------------------------------------------------- body and neck

REST_BODY, REST_NECK = frames(LINE)
CORE = np.array([0, 45, 0.])  # the middle of the ring it makes in the air
f.bone('gyre', None, CORE)
f.bone('body', 'gyre', CORE)


def slack(row, i, wide):
    """How far a piece must reach past its joints so that the outside of the bend stays closed."""
    turns = [math.acos(np.clip(row[i][2][:, 1] @ row[j][2][:, 1], -1, 1)) for j in (i - 1, i + 1) if 0 <= j < len(row)]
    return max(1, math.ceil(wide / 2 * math.tan(max(turns) / 2) - .2))


def paddle(bone, foot, wide, wider):
    """A flat piece of the tail, `wide` at its upper joint and `wider` at the lower one, nearer to the tip; the engraving runs on to the half wheel."""
    r = min(3, wide // 2 - 1)

    def draw(face, c):
        if face in ('front', 'back'):
            x = np.abs(np.arange(c.w) - (c.w - 1) / 2) / (c.w / 2)
            c.px[:] = STEEL.ink(np.broadcast_to(np.interp(x, (0, .25, .5, .8, 1), (.99, .9, .8, .68, .6)), (c.h, c.w)), c.w, c.h)
    f.box(bone, np.array(foot) + [0, 3, 0], (wide, 7, 3), STEEL, draw=draw)
    for s, _ in SIDES:  # the slanting edges
        f.beam(bone, np.array(foot) + [s * (wider / 2 - 1), -.6, 0], np.array(foot) + [s * (wide / 2 - 1), 6.6, 0], 2, 3, STEEL.but(lit=.62, contrast=.1, edge=.3), grow=.04)
    leaf(bone, np.array(foot) + [0, 3, 1.75], 'back', still(r, STILL[r][1], False))
    leaf(bone, np.array(foot) + [0, 3, -1.75], 'front', still(r, STILL[r][0], False))


trunk, neck = [], []
for row, lengths, fat, names, way in ((REST_BODY, BODY, FAT_BODY, trunk, -1), (REST_NECK, NECK, FAT_NECK, neck, 1)):
    along = 0
    foot = REST_NECK[0][0]
    for i, ((lo, hi, turn), long, wide) in enumerate(zip(row, lengths, fat)):
        if way < 0:
            along, foot = along - long, lo
            f.bone(f'at{i}', 'body', lo, degrees(turn))
            names.append(f.bone(f'body{i}', f'at{i}', lo))
        else:
            if i == 0:
                f.bone('root', 'body', foot, degrees(turn))
            names.append(f.bone(f'neck{i}', names[-1] if names else 'root', foot, degrees(row[i - 1][2].T @ turn) if i else (0, 0, 0)))
        if way < 0 and i == len(BODY) - 1:
            continue  # the half wheel is its end
        if way < 0 and i >= len(BODY) - PADDLE:
            paddle(names[-1], foot, wide, fat[i + 1])
        else:
            tube(names[-1], foot, long, wide, along, slack(row, i, wide), .03 * (i % 2))
        for n, (s, *_) in enumerate(WHEELS):
            if along <= s < along + long:
                plate(names[-1], foot, along, wide, n)
        if way > 0:
            foot, along = foot + [0, long, 0], along + long

HANDS = ((1, 'right'), (-1, 'left'))
for s, n in HANDS:
    f.bone('float_' + n, None, (s * 19, 36, -14))
    f.item(n, 'float_' + n, (s * 19, 36, -14), size=1.4)
f.look = {neck[8]: .3}

# ---------------------------------------------------------------- light worked out where a texel really lies


def texels(world, bone, c):
    """face -> (place, outward direction) of every texel of a cube, for bone matrices `world`."""
    m, lo, (w, h, d) = world[bone], c['at'] - f.bones[bone]['at'], c['size']
    hi = lo + c['size']
    for face, p in c['pictures'].items():
        j, i = np.mgrid[0:p.h, 0:p.w] + .5
        one = np.ones(i.shape)
        v, n = {'front': ((hi[0] - i, hi[1] - j, lo[2] * one), (0, 0, -1)), 'back': ((lo[0] + i, hi[1] - j, hi[2] * one), (0, 0, 1)),
                'right': ((hi[0] * one, hi[1] - j, hi[2] - i), (1, 0, 0)), 'left': ((lo[0] * one, hi[1] - j, lo[2] + i), (-1, 0, 0)),
                'top': ((hi[0] - i, hi[1] * one, hi[2] - j), (0, 1, 0)), 'bottom': ((hi[0] - i, lo[1] * one, hi[2] - j), (0, -1, 0))}[face]
        yield p, np.stack(v, -1) @ m[:3, :3].T + m[:3, 3], m[:3, :3] @ n


def contact():
    """Where one turn lies on another, and on the ground, the metal is a step or two darker."""
    world, ramp = f.world(), np.array([rgb(c) for c in SILVER])
    at, thick = LINE[::4], np.array([WIDTHS[segment(s)] / 2 for s in STEP[::4]])
    for i, bone in [*enumerate(trunk[:-PADDLE])] + [(-1 - i, b) for i, b in enumerate(neck[:6])]:
        here = -6 * i - 3 if i >= 0 else 4 * -i
        far = np.abs(STEP[::4] - here) > 26
        for name in (bone, bone + '_e'):
            for c in f.bones[name]['cubes']:
                for p, place, _ in texels(world, name, c):
                    gap = (np.linalg.norm(place[:, :, None] - at[far], axis=3) - thick[far]).min(2)
                    dark = (gap < 1.6) * 2 + (gap < 3.2) * 1 + (place[..., 1] < 1.2)
                    tone = np.abs(p.px[..., None, :3].astype(int) - ramp).sum(3)
                    known = tone.min(2) == 0
                    p.px[known, :3] = ramp[np.maximum(0, tone.argmin(2) - dark)][known]


contact()

# ---------------------------------------------------------------- the wheel that is halved: brow and tail tip


def halved():
    """(colours, which of them shine) of the wheel that is halved: six white spokes from a full hub, a white rim in a black one."""
    x, y, inside, rim = disc(7)
    white = np.pad(disc(6)[3], 1) | spokes(x, y, 6) | (np.abs(x) <= 1) & (np.abs(y) <= 1)
    px = np.zeros((15, 15, 4), np.uint8)
    px[inside] = (*rgb(INK), 255)
    px[inside & ~rim & white] = (*rgb(COLD[0]), 255)
    px[7, 1:14] = (*rgb(COLD[0]), 255)
    return px, inside & ~rim & white


HALF, SHINES = halved()


def brow(c):
    c.px[:], c.lit[:] = HALF[:8], SHINES[:8]


tip = f.bones[trunk[-1]]['at']  # the hub, the very end of the snake
f.bone('half', trunk[-1], tip)
for low, high, wide in ((0, 3, 15), (3, 5, 13), (5, 6, 11), (6, 7, 9), (7, 8, 5)):  # a half disc, 2 px thick, its straight edge at the end

    def tail(face, c, low=low, wide=wide):
        if face in ('front', 'back'):
            x = 7 - wide // 2
            rows = slice(high - 1, low - 1 if low else None, -1)
            c.px[:], c.lit[:] = HALF[7:][rows, x:x + wide], SHINES[7:][rows, x:x + wide]
        else:
            c.rect(0, 0, c.w, c.h, SILVER[5] if face == 'bottom' else SILVER[3])
    f.box('half', tip + [0, (low + high) / 2, 0], (wide, high - low, 2), STEEL, draw=tail, grow=.06 + .01 * low)

# ---------------------------------------------------------------- head: built upright, looking along -z

f.bone('poise', neck[-1], foot, degrees(REST_NECK[-1][2].T))
H = foot  # the joint behind the skull
f.bone('head', 'poise', H, (-13, 0, 0))
at = lambda x, y, z: H + np.array([x, y, z], float)
SLOPE = 17  # from the nose to the crown runs one plane, and the wheel lies flat on it
plane = lambda z: 7.8 + (z + 5) * math.tan(math.radians(SLOPE))
LIFT = np.array([0, math.cos(math.radians(SLOPE)), -math.sin(math.radians(SLOPE))])
later = []


def cast_box(make, *args, draw=None, **more):
    """A box of the head: its metal is painted by `polish` when all of them stand, then `draw` puts the details on."""
    bone = make(*args, STEEL, **more)
    later.append((bone, f.bones[bone]['cubes'][-1], draw))


def polish():
    """One reflection over the whole head, whatever box a texel belongs to: a long white band under the brow, a dark one below."""
    world = f.world()
    back = np.linalg.inv(world['head'])
    for bone, c, draw in later:
        faces = list(c['pictures'])
        for face, (p, place, n) in zip(faces, texels(world, bone, c)):
            q, n = place @ back[:3, :3].T + back[:3, 3], back[:3, :3] @ n
            y, z = q[..., 1], q[..., 2]
            crown = np.where(z < -5, plane(z), 7.8 - (z + 5) * .32) + .3
            v = (y + 1.2) / (crown + 1.2) + .035 * np.sin(z * .55)
            side = np.interp(v, (-1.2, -.6, -.3, 0, .1, .3, .36, .5, .56, .68, .86, .95), (.12, .5, .8, .6, .6, .8, .2, .2, .7, .99, .99, .8))
            top = np.interp(np.abs(q[..., 0]), (0, 1.5, 2.5, 4.5, 7), (.99, .99, .82, .66, .7)) - .05 * np.sin(z * .5)
            if n[2] > .8:  # the ends of the beams
                side = np.interp(y, (-2, 6), (.5, .8))
            k = np.clip(n[1] * 1.6 - .3, 0, 1)
            t = side * (1 - k) + top * k if n[1] > -.5 else np.interp(np.abs(q[..., 0]), (0, 1.5, 3, 5, 7), (.72, .8, .62, .45, .35))
            p.px[:] = STEEL.ink(t, p.w, p.h)
            if draw:
                draw(face, p)


def outer(s, rows, pal, glow=''):
    """Pixel art on the outer side of a beam that runs from front to back: columns from its front end, rows from its top."""
    def draw(face, c):
        if face == ('right' if s == 1 else 'left'):
            for v, row in enumerate(rows):
                for u, k in enumerate(row):
                    if k in pal:
                        c.set(c.w - 1 - v if s == 1 else v, c.h - 1 - u, pal[k], k in glow)
    return draw


def eye(s):
    """One cold red almond with a thin slit, under a lid that falls to the nose."""
    def draw(face, c):
        if face == 'front':
            c.art(['...kkkk', '.kkRRRk', 'krRkRhR', '..RkRR.', '...rr..'], dict(k=INK, r=RUBY[1], R=RUBY[2], h=RUBY[4]), 0, 0, glow='rRh', flip=s == 1)
    return draw


head = lambda middle, size, **more: cast_box(f.box, 'head', middle, size, **more)
ray = lambda a, b, wide, deep, bone='head', **more: cast_box(f.beam, bone, a, b, wide, deep, **more)
on = lambda z, deep, x=0: at(x, plane(z), z) - LIFT * deep  # `deep` under the plane

CHEEK = ['', '...kkk', '..kfcfk', '.kffcffk', '.kccccckccc', '.kffcffk', '..kfcfk', '...kkk']
head(at(0, 2.2, -5), (11, 7, 13))
ray(on(-14.4, 1.5), on(-5.4, 1.5), 14, 3)  # the brow
ray(on(-25.4, 1.5), on(-12, 1.5), 7, 3)  # the bridge of the nose
ray(at(0, 6, -6.4), at(0, 3.2, 3), 14, 4)  # the crown, falling to the neck
ray(at(0, 3.6, 1), at(0, 1.4, 7), 10, 4)
head(at(0, .7, -16), (9, 4, 9))
head(at(0, .1, -22.9), (5, 2, 5), draw=lambda face, c: c.art({'front': ['k...k', '.....']}.get(face, []), dict(k=INK)))
for s, n in SIDES:
    ray(at(s * 5.4, 1.4, -11), at(s * 6, 1.4, 0), 5, 8, draw=outer(s, CHEEK, dict(k=INK, c=CUT, f=SILVER[5])))
    ray(at(s * 6.15, 1.2, -1), at(s * 3.2, .8, 6.4), 5, 7)
    ray(at(s * 2, .1, -24.7), at(s * 4.4, .6, -11), 3, 3, draw=outer(s, ['', '', 'kkkkkkkkkkkkkk'], dict(k=INK)))
    ray(at(s * 1.7, .2, -24.4), at(s * 4, 3.3, -11), 3, 3)  # from the lip up to the bridge
    head(at(s * 5.5, 2.7, -13.8), (7, 5, 4), turn=(14, s * -50, 0), draw=eye(s))
f.bone('jaw', 'head', at(0, -1.6, -2))
f.box('jaw', at(0, -2, -7), (9, 0, 10), MAW)
f.box('jaw', at(0, -.9, -2.2), (9, 5, 5), MAW)  # the angle of the jaw and the throat, seen when the mouth is open
f.box('head', at(0, -1.2, -12), (8, 1, 14), MAW)
maw = lambda face, c: face == 'top' and c.fill(MAW)
cast_box(f.box, 'jaw', at(0, -3.4, -6), (11, 3, 10), draw=maw)
cast_box(f.box, 'jaw', at(0, -2.9, -15.5), (7, 2, 11), draw=maw, grow=.02)
cast_box(f.box, 'jaw', at(0, -2.5, -22.6), (5, 2, 3))  # the lip closes round its tip
fangs = []
for s, n in SIDES:
    ray(at(s * 5.4, -3.4, -10.6), at(s * 6, -3.2, .8), 4, 3, 'jaw')
    ray(at(s * 2, -2.6, -21.6), at(s * 4.6, -2.7, -9.6), 3, 2, 'jaw')
    f.sheet('jaw', at(s * 5, .5, -6), (10, 7), lambda c: c.shape([(0, 7), (3, 2), (6, 0), (10, 0), (10, 7)], MAW), axis='x')  # skin between the jaws, inside the cheek while the mouth is shut
    fangs.append(f.bone('fang_' + n, 'head', at(s * 2.9, -1, -21), (-80, 0, 0)))
    f.box(fangs[-1], at(s * 2.9, -3.4, -21), (1, 5, 1), FANG)
f.bone('tongue', 'jaw', at(0, -1.8, -14))
f.bone('fork', 'tongue', at(0, -1.8, -24))
f.sheet('tongue', at(0, -1.7, -19), (1, 10), lambda c: c.rect(0, 0, 1, 10, INK), axis='y')
f.sheet('fork', at(0, -1.7, -27), (5, 6), lambda c: c.art(['..k..', '..k..', '.k.k.', '.k.k.', 'k...k', 'k...k'], dict(k=INK)), axis='y')
polish()
hub = at(0, plane(-12.4), -12.4)
f.sheet('head', hub + [0, .1, 3.5], (15, 8), brow, turn=(-SLOPE, 0, 0), axis='y', pivot=hub)


def whole(c):
    """Both halves closed: the fields light up as well."""
    c.px[:] = HALF
    inner = disc(7)[2] & ~disc(7)[3]
    c.px[inner & ~SHINES, :3] = rgb('#9fbdd6')
    c.lit[:] = inner


f.bone('lit', 'head', hub, (-SLOPE, 0, 0))
f.bone('whole', 'lit', hub)
f.sheet('whole', hub + [0, .8, 0], (15, 15), whole, axis='y')
f.look['head'] = .7


def laid(c):
    """The flat end of the tail from above, the tip at the upper edge."""
    x = np.abs(np.arange(15) - 7)
    for y in range(c.h):
        w = np.interp(y, (6, 12, 18, 24), (15, 11, 8, 6)) / 2
        c.px[y] = STEEL.ink(np.interp(x / w, (0, .25, .5, .8, 1), (.99, .9, .8, .68, .5))[None], 15, 1)[0]
        c.px[y, x > w] = 0
    for y, r in ((9, 3), (15, 3), (21, 2)):
        wheel = still(r, STILL[r][0], False)
        c.px[y - r:y + r + 1, 7 - r:8 + r][wheel[..., 3] > 0] = wheel[wheel[..., 3] > 0]
    disc_ = HALF[7:, :, 3] > 0
    c.px[:8][disc_] = HALF[7:][disc_]
    c.px[:6][~disc_[:6]] = 0
    c.lit[:8] = SHINES[7:]


# while it is bitten the flat end lies over the nose, held by the head: the sway of `idle`, which never stops, would pull the halves apart
f.bone('seam', 'head', hub, (-SLOPE, 0, 0))
f.bone('seal', 'seam', hub)
f.sheet('seal', hub + [0, .55, -12.5], (15, 26), laid, axis='y')
f.box('seal', hub + [0, -.5, -15], (5, 2, 22), STEEL)

# ---------------------------------------------------------------- motion

DOWN = np.maximum(0, -STEP)  # units from the root of the neck towards the tail tip
RISE = np.clip(STEP / sum(NECK), 0, 1.2)  # 0 at the root of the neck, 1 at the skull
TAIL = np.clip((DOWN - COILED) / (sum(BODY) - COILED), 0, 1)  # 0 on the ground, 1 at the tip
FLOOR = np.clip(DOWN / 40, 0, 1) * np.clip((COILED + 14 - DOWN) / 24, 0, 1)  # 1 in the lower coil
AWAY = LINE * [1, 0, 1] / np.maximum(1, np.linalg.norm(LINE * [1, 0, 1], axis=1))[:, None]  # out of the coil
bulge = lambda v: np.sin(TAU * v)
ALONG = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])  # the head looks where the neck runs, its crown where the back looks


def between(a, b, share):
    """The turn matrix that lies `share` of the way from `a` to `b`."""
    m = a.T @ b
    angle = math.acos(np.clip((np.trace(m) - 1) / 2, -1, 1))
    if angle < 1e-4:
        return a
    axis = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]])
    axis = axis / max(1e-9, np.linalg.norm(axis))
    return a @ np.stack([around(e, axis, angle * share) for e in np.eye(3)], 1)


def steady(turns, rest, loop):
    """Matrices as degrees added to the turn `rest`, each written the way that lies nearest to its neighbour, starting where the
    snake is at rest: between two keys a bone must not take the long way round."""
    rest, last, rows = np.array(rest), np.zeros(3), []
    for m in turns if loop else turns[::-1]:
        x, y, z = degrees(m)
        ways = [last + (np.array(w) - rest - last + 180) % 360 - 180 for w in ((x, y, z), (x + 180, 180 - y, z + 180))]
        last = min(ways, key=lambda w: np.abs(w - last).sum())
        rows.append(last)
    return rows if loop else rows[::-1]


def seat():
    """Where the flat end of the tail lies while it is bitten, in the space of the head: over the nose, its half wheel closing the one
    on the brow."""
    up = matrix((-SLOPE, 0, 0))
    turn = np.stack([up @ (1, 0, 0), up @ (0, 0, -1), up @ (0, 1, 0)], 1)
    end = hub - H + up @ (0, -.4, 0)
    row = [end + turn[:, 1] * 6 * k for k in range(PADDLE + 1)]
    return [(row[k], row[k + 1], turn) for k in range(PADDLE)][::-1]


def play(a, pose, keys, middle=None, facing=None, free=lambda t: 0., nod=lambda t: (0, 0, 0), grip=lambda t: 0.):
    """`pose(t)`: the line of the body. Every segment is laid on it exactly at every key. `middle`: a line far from rest about
    which the pose swings; the segments' outer bones take that way, so that the swing itself stays small. `facing(t)`: where the
    back looks, see `frames`. `free(t)`: 0 the head stays level, 1 it points where the neck runs;
    `nod(t)`: degrees it turns on top. `grip(t)`: how far the tail's flat end is laid on the brow."""
    looks = facing or (lambda t: None)
    shots = [frames(pose(k / keys), looks(k / keys)) for k in range(keys + 1)]
    for k, (body, up) in enumerate(shots):
        v = k / keys
        if grip(v) > 0:
            _, joint, turn = up[-1]
            skull = turn @ between(turn.T, ALONG, free(v)) @ matrix(np.array(f.bones['head']['turn']) + nod(v))
            for i, (lo, hi, lies_) in zip(range(-PADDLE, 0), seat()):
                own = body[i]
                body[i] = (*(p + (joint + skull @ q - p) * grip(v) for p, q in zip(own, (lo, hi))), between(own[2], skull @ lies_, grip(v)))
    track = lambda kind, bone, rows: getattr(a, kind)(bone, *[lambda t, j=j: rows[round(t * keys)][j] for j in range(3)], keys=keys)
    home = [turn for _, _, turn in (REST_BODY if middle is None else shots[0][0])]
    for i, bone in enumerate(trunk):
        track('move', f'at{i}', [body[i][0] - REST_BODY[i][0] for body, _ in shots])
        track('turn', bone, steady([home[i].T @ body[i][2] for body, _ in shots], (0, 0, 0), a.loop))
        if middle is not None:
            a.turn(f'at{i}', *steady([home[i]], degrees(REST_BODY[i][2]), True)[0], keys=1)
    track('move', 'root', [up[0][0] - REST_NECK[0][0] for _, up in shots])
    track('turn', neck[0], steady([REST_NECK[0][2].T @ up[0][2] for _, up in shots], (0, 0, 0), a.loop))
    for i in range(1, len(neck)):
        track('turn', neck[i], steady([up[i - 1][2].T @ up[i][2] for _, up in shots], degrees(REST_NECK[i - 1][2].T @ REST_NECK[i][2]), a.loop))
    track('turn', 'poise', steady([between(up[-1][2].T, ALONG, free(k / keys)) for k, (_, up) in enumerate(shots)], degrees(REST_NECK[-1][2].T), a.loop))
    return shots


def spin(a, bone, start, whole, axis, keys=24):
    """Turns for ever: `whole` degrees (full turns) in a loop from `start` on, then back within one millisecond."""
    ms = a.seconds * 1000
    rows = [((ms - 2) / ms * k / keys, start + whole * k / keys) for k in range(keys + 1)] + [((ms - 1) / ms, start + whole), (1., start)]
    a.tracks['turn', bone] = [(t, *(v if j == axis else 0. for j in range(3))) for t, v in rows]


# idle: a slow sway, the tail tip hunts the mouth, the wheels never stop
a = f.anim('idle', 8, keys=16)
HIDDEN = .01


def pose(t):
    p = LINE.copy()
    p[:, 0] += 3 * RISE ** 1.4 * bulge(t - .16 * RISE) + 2.4 * TAIL * bulge(t - .1 - .22 * TAIL)
    p[:, 1] += .8 * RISE * bulge(2 * t) + 1.4 * TAIL * bulge(2 * t - .1 - .3 * TAIL)
    p[:, 2] += 1.4 * RISE * bulge(2 * t + .2 - .3 * RISE) + 1.4 * TAIL * bulge(t + .25 - .3 * TAIL)
    return p + AWAY * (.5 * FLOOR * bulge(2 * DOWN / COILED - 2 * t))[:, None]


play(a, pose, 16)
a.turn('head', x=wave(1.6, .1, times=2), y=wave(5, .82), z=wave(3, .05))
a.turn('jaw', x=ease([(0, 0), (.1, 0), (.13, -5), (.22, -4), (.26, 0), (.6, 0), (.63, -5), (.74, -4), (.78, 0), (1, 0)]), keys=48)
flick = ease([(0, 11), (.11, 11), (.14, 0), (.21, 0), (.24, 11), (.61, 11), (.64, 0), (.73, 0), (.76, 11), (1, 11)])
a.move('tongue', z=flick, keys=64).turn('fork', x=lambda t: 17 * bulge(24 * t) * (1 - flick(t) / 11), keys=96)
for k, (bone, s) in enumerate(discs):
    spin(a, bone, 0, s * (360, -360, 720)[k % 3], 0)
for bone in ('lit', 'seam'):
    a.size(bone, HIDDEN, HIDDEN, HIDDEN, keys=1)
for s, n in HANDS:
    a.move('float_' + n, y=wave(1.2, .25 * s, times=2)).turn('float_' + n, y=wave(6, .3 * s), z=wave(3, .1 * s, times=2))

# walk: waves run down the coils and push them on, the neck leans into the way and swings against them
a = f.anim('walk', 1.2, keys=12)


def pose(t):
    p = LINE.copy()
    push = 2 * DOWN / COILED - t
    p += AWAY * ((3.3 * FLOOR + 1.1 * (DOWN > 0) * (1 - FLOOR) * (1 - TAIL)) * bulge(push))[:, None]
    p[:, 2] += FLOOR * LINE[:, 2] * (.1 + .07 * bulge(2 * t)) + 1.2 * np.clip(DOWN / 20, 0, 1) * (1 - TAIL)
    p[:, 0] += 3 * np.sin(np.pi * np.clip(RISE, 0, 1)) * bulge(t - .3 * RISE) - 1.2 * np.clip(RISE, 0, 1) * bulge(t) + 4 * TAIL * bulge(t - .2 - .4 * TAIL) - 5 * np.sin(np.pi * TAIL)
    p[:, 1] += -2.4 * RISE ** 1.5 + .9 * RISE * bulge(2 * t) + 2 * TAIL * bulge(t + .1 - .3 * TAIL) - 3 * TAIL
    p[:, 2] += -8 * RISE ** 1.3 + 1.3 * RISE * bulge(2 * t - .2) + 7 * np.sin(np.pi * TAIL * .8) + 1.5 * TAIL * bulge(t + .3)
    return p


play(a, pose, 12)
a.turn('head', x=wave(2, .1, times=2, mid=4), y=wave(-4, .02), z=wave(-3, .1))

# air: it bites its tail. The body lies in one great wheel: the thick half of it is the rim, the thin half winds inside, against it,
# and both cross once in front of the mouth, where the tail is thin. The jaws hold the tail, its flat end lies over the nose
HOLD = 14.  # how far before the joint behind the skull the jaws hold the tail
CROSS, OVER = 1.25, 1.9  # radians from the skull on to where the two change places, and how long that takes
LEAN = math.radians(40)  # the crown looks between out of the ring and to the side: eyes, mouth and wheel show together
ASIDE, BOW = math.radians(15), math.radians(5)  # and the nose turns out of the ring a little, towards whoever looks at it, and down along the rim


def ring():
    """(line, backs) of the closed snake round CORE, the mouth at the top, looking to its left."""
    a = np.linspace(-.4, 2 * TAU + 1, 2400)
    closed = a <= 2 * TAU
    soft = lambda v: (3 - 2 * np.clip(v, 0, 1)) * np.clip(v, 0, 1) ** 2
    hump = lambda v: np.sin(np.pi * np.clip(v, 0, 1)) ** 1.3
    thick = np.interp(a, np.linspace(0, TAU, 12), np.interp(np.linspace(0, 1, 12), (0, .12, .55, 1), (5, 6, 13, 14)))
    inside = soft((a - CROSS) / OVER) * (1 - soft((a - TAU - CROSS) / OVER))
    apart = inside * (7.3 + thick / 2) + 6 * hump((a - TAU + .3) / 2)  # room for the jaw
    aside = -8.5 * hump((a - CROSS + .3) / (OVER + .6)) + 3.5 * hump((a - TAU - CROSS + .3) / (OVER + .6))
    out, side = np.stack([-np.sin(a), np.cos(a), 0 * a], 1), np.array([0, 0, -1.])
    low, high = 15., 60.
    long = sum(BODY) + sum(NECK) + HOLD - 6 * PADDLE
    for _ in range(30):  # the radius at which the snake just reaches its tail
        radius = (low + high) / 2
        line = out * (radius - apart)[:, None] - side * aside[:, None]
        low, high = (low, radius) if reach(line[closed & (a >= 0)])[-1] > long else (radius, high)
    way = reach(line) - reach(line[closed])[-1] + sum(NECK) + HOLD - 6 * PADDLE
    lay = lambda v: np.stack([np.interp(STEP, way, v[:, j]) for j in range(3)], 1)
    return CORE + lay(line), lay(out * math.cos(LEAN) + side * math.sin(LEAN))


RING, RINGBACK = ring()
# turned so that every part starts as near as it can to its place in the coils: the game mixes the two poses on every jump
_turns = [matrix((0, 0, k)) for k in range(0, 360, 5)]
_turn = min(_turns, key=lambda m: np.linalg.norm((RING - CORE) @ m.T + CORE - LINE, axis=1).sum())
RING, RINGBACK = (RING - CORE) @ _turn.T + CORE, RINGBACK @ _turn.T
_, END, UPPER = frames(RING, RINGBACK)[1][-1]
_a = math.atan2(CORE[0] - END[0], END[1] - CORE[1]) + math.asin(12.8 / np.linalg.norm((END - CORE)[:2]))  # where the middle of the head sits on the ring
_go, _out = np.array([-math.cos(_a), -math.sin(_a), 0]), np.array([-math.sin(_a), math.cos(_a), 0])
_go, _out = _go * math.cos(BOW) - _out * math.sin(BOW), _out * math.cos(BOW) + _go * math.sin(BOW)
_go = _go * math.cos(ASIDE) - np.array([0, 0, math.sin(ASIDE)])
_crown = math.cos(LEAN) * _out - np.array([0, 0, math.sin(LEAN)])
_crown = _crown - (_crown @ _go) * _go
_crown = _crown / np.linalg.norm(_crown)
SKULL = np.stack([np.cross(_crown, -_go), _crown, -_go], 1)  # the head as it lies on the ring
_deep = STEP + sum(BODY)  # from the tail's end on: straight out between the fangs, then onto the ring
_mouth = END + np.stack([0 * _deep, -3.4 + 0 * _deep, 6 * PADDLE - HOLD - _deep], 1) @ SKULL.T
_held = np.clip((100 - _deep) / 62, 0, 1)
_held = (_held * _held * (3 - 2 * _held))[:, None]
RING = RING + (_mouth - RING) * _held
_soft = np.pad(RING, ((20, 20), (0, 0)), 'edge')
for _ in range(2):  # no corner where it leaves the mouth
    _soft = np.stack([np.convolve(_soft[:, j], np.ones(21) / 21, 'same') for j in range(3)], 1)
RING = RING + (_soft[20:-20] - RING) * (np.clip((_deep - 34) / 12, 0, 1) * np.clip((190 - _deep) / 40, 0, 1))[:, None]
BITE = steady([ALONG.T @ UPPER.T @ SKULL], f.bones['head']['turn'], True)[0]
GAPE = -19
a = f.anim('air', 3.6, keys=2)
play(a, lambda t: RING, 2, middle=RING, facing=lambda t: RINGBACK, free=lambda t: 1., nod=lambda t: BITE, grip=lambda t: 1.)
a.turn('head', *BITE, keys=1).turn('jaw', x=GAPE, keys=1)
for bone in fangs:
    a.turn(bone, x=76, keys=1)
spin(a, 'body', -180, 360, 2, 48)
a.turn('gyre', x=wave(4, .2, mid=-6), y=wave(9, 0, mid=22), keys=12)
SHOWN = 2 - HIDDEN  # sizes add up, and idle hides it
for bone in ('lit', 'seam'):
    a.size(bone, SHOWN, SHOWN, SHOWN, keys=1)
for bone in trunk[-PADDLE:]:
    a.size(bone, HIDDEN, HIDDEN, HIDDEN, keys=1)
spin(a, 'whole', 0, 360, 1, 24)
for s, n in HANDS:
    a.move('float_' + n, x=-s * 12, y=6, z=8, keys=1)

# attack: the neck folds back, then all of it shoots out with open jaws
BACKED = curve([*[p for p, _ in REST[:ROOT + 1]], (-3.6, 20.6, 11.4), (-6.6, 26, 9.6), (-5.6, 31.6, 10.6), (-3, 37, 13.6), (-1, 43, 16.4), (0, 50, 17), (0, 57, 13), (0, 61, 6.4), (0, 61.6, -1)]) * BIGGER
STRUCK = curve([*[p for p, _ in REST[:ROOT + 1]], (-3.6, 20.6, 9.6), (-5.6, 25.6, 4), (-3.8, 30, -3.4), (-1.6, 34.4, -10.6), (0, 38, -18), (0, 40.6, -26), (0, 41.8, -34), (0, 41.6, -42), (0, 41, -50)]) * BIGGER
a = f.anim('attack', .5, loop=False, keys=20)
wind, lash = ease([(0, 0), (.24, 1), (.42, 0), (1, 0)]), ease([(0, 0), (.24, 0), (.46, 1), (.6, .94), (.96, 0), (1, 0)])


def pose(t):
    p = LINE + (BACKED - LINE) * wind(t) + (STRUCK - LINE) * lash(t)
    swing = np.sin(np.pi * TAIL * .5) ** 2
    p[:, 0] -= swing * 7 * lash(t - .04)
    p[:, 1] -= swing * 7 * lash(t - .04) - 2 * swing * wind(t)
    p[:, 2] += swing * 16 * lash(t - .04)
    return p


play(a, pose, 20)
a.turn('jaw', x=ease([(0, 0), (.22, -12), (.4, -42), (.52, -40), (.64, 3), (.8, 0), (1, 0)])).turn('head', x=ease([(0, 0), (.24, -8), (.42, 30), (.56, 18), (.68, -4), (1, 0)]))
for bone in fangs:
    a.turn(bone, x=ease([(0, 0), (.24, 10), (.4, 72), (.54, 70), (.7, 0), (1, 0)]))

# appear: the halves slide together on the brow and close, the wheel lights up with a beat and turns once; then the ring tips over,
# opens and sinks into its coils, and the snake rears up
a = f.anim('appear', 1.6, loop=False, keys=32)
stand, shut, over = ease([(0, 1), (.46, 1), (.7, 0), (1, 0)]), ease([(0, 1), (.54, 1), (.86, 0), (1, 0)]), ease([(0, 0), (.7, 0), (.86, 1), (1, 0)])
grip = ease([(0, 1), (.54, 1), (.68, 0), (1, 0)])
_phase = min(range(0, 360, 5), key=lambda k: np.linalg.norm((((RING - CORE) @ matrix((0, 0, k)).T) @ matrix((90, 0, 0)).T + [0, 14, 0] - LINE)[DOWN > 0], axis=1).sum())


def tipped(v, t):
    """Points of the standing ring as they lie when it has tipped over by the time t."""
    return (v @ matrix((0, 0, _phase * (1 - stand(t)))).T) @ matrix((90 * (1 - stand(t)), 0, 0)).T


def pose(t):
    w = shut(t)
    p = LINE + (tipped(RING - CORE, t) + [0, 14.5 + (CORE[1] - 14.5) * stand(t), 0] - LINE) * w
    p = p[START] + (p - p[START]) * (reach(LINE)[-1] / reach(p)[-1])  # half-way lines are shorter
    p[:, 1] += np.maximum(0, 6.5 + 2.6 * min(1, 5 * w) - p[:, 1].min()) + 2 * RISE * over(t)
    p[:, 2] += 3 * RISE * over(t)
    return p


nod = lambda t: [BITE[j] * shut(t) + (9 * over(t) if j == 0 else 0) for j in range(3)]
play(a, pose, 32, facing=lambda t: FACING + (tipped(RINGBACK, t) - FACING) * shut(t), free=shut, nod=nod, grip=grip)
held = lambda t: float(t < .55)  # then the real end of the tail takes over, in the same place
a.size('seam', *[lambda t: 1 + (1 - HIDDEN) * held(t)] * 3).move('seal', z=ease([(0, -7), (.12, 0), (1, 0)]))
for bone in trunk[-PADDLE:]:
    a.size(bone, *[lambda t: 1 - (1 - HIDDEN) * held(t)] * 3)
a.turn('head', *[lambda t, j=j: nod(t)[j] for j in range(3)]).turn('jaw', x=ease([(0, GAPE), (.54, GAPE), (.62, -26), (.72, -8), (.8, -8), (.88, -36), (.96, -3), (1, 0)]))
for bone in fangs:
    a.turn(bone, x=ease([(0, 76), (.6, 76), (.72, 0), (1, 0)]))
a.turn('body', z=ease([(0, -360), (.3, -360), (.58, 0), (1, 0)])).turn('gyre', x=ease([(0, -38), (.36, -38), (.6, 0), (1, 0)]), y=lambda t: 10 * stand(t))  # the brow leans to whoever stands before it
lit = ease([(0, 0), (.24, 0), (.27, 1), (.54, 1), (.6, 0), (1, 0)])
a.size('lit', *[lambda t: 1 + (1 - HIDDEN) * lit(t)] * 3).size('whole', *[ease([(0, 1), (.24, 1), (.31, 1.25), (.38, 1), (1, 1)])] * 3).turn('whole', y=ease([(0, -360), (.36, -360), (.56, 0), (1, 0)]))
if __name__ == '__main__':
    f.export()
