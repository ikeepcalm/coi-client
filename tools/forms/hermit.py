"""Hermit: the Hidden Sage. A giant serpent of pure information: rings of invented script turn around a see-through violet
stream; lidless eyeballs sit all along it, and two large ones in a head drawn only by light.

The body is a chain that stands straight up (+y) in the un-turned model; every pose is a line through space, and `play` turns
the line into the turns of the chain. So idle, walk, air and attack are all drawn as lines, too."""
import math
import random

import numpy as np

from kit import Canvas, Form, Mat, degrees, ease, matrix

INK = ['#0f0a26', '#171038', '#21184d', '#2e2267', '#3f3184', '#5546a3']      # the backing of the bands
VIOLET, LILAC, ICE, WHITE = '#7c4dff', '#b69bff', '#c3dcff', '#f2f8ff'        # the light, dark to bright
DARK = '#120b2c'
L = 8.                                                                        # one joint of the body

f = Form('hermit', scale=.95, look={'neck': .3, 'head': .7})


# ---------------------------------------------------------------- script: every sign is invented

# loops, forks, bars and dots. Every sign is its own mirror image, so none can ever show two opposite hooks round a bar
SMALL = ['.#. #.# .#. .#. ###', '#.# #.# ### ... .#.', '### ... ### #.# ###', '.#. ... #.# .#. #.#', '### #.# ### .#. .#.', '#.# .#. #.# ... ###',
         '### #.# #.# ... ###', '.#. #.# .#. ... ###', '#.# ... ### #.# .#.', '### ... #.# ... ###']
TINY = ['### #.# ###', '#.# ... ###', '.#. #.# .#.', '#.# ... .#.', '.#. ... #.#', '### ... .#.']
assert all(row == row[::-1] for sign in SMALL + TINY for row in sign.split()), 'a sign has hooks'
TALLY = ['#.#.#...#.#.', '#.#.#.#.#...', '#...#.#.#.#.', '............', '#.#...#.#.#.', '#.#.#.#...#.', '..#.#.#.#.#.']
COUNT = ['#.#.#...', '#.#...#.', '#...#.#.']


def lay(c, back, plate, fray, seed):
    """The backing behind what is written: a clear tint, denser only round the writing, its upper and lower edge frayed like lines of
    text. `back(y)`: the colour of a row; `plate`: alpha far from and next to the writing."""
    ink = c.px[..., 3] > 0
    wide = np.pad(np.concatenate([ink[:, -1:], ink, ink[:, :1]], 1), ((1, 1), (0, 0)))         # the strip runs round, so its ends meet
    near = np.zeros_like(ink)
    for i in range(3):
        for j in range(3):
            near |= wide[i:i + c.h, j:j + c.w]
    rnd = random.Random(seed)
    for edge, deeper in ((0, 1), (c.h - 1, c.h - 2)):
        x = rnd.randrange(3)
        while x < c.w:
            gap = rnd.choice((1, 2, 2, 3))
            for i in range(x, min(c.w, x + gap)):
                near[edge, i], ink[edge, i] = False, True
                if gap == 3 and i == x + 1 and c.h > 5 and not near[deeper, i]:
                    ink[deeper, i] = True
            x += gap + rnd.randrange(*fray)
    for y in range(c.h):
        for x in range(c.w):
            if not ink[y, x]:
                c.set(x, y, back(y), glow=True, alpha=plate[int(near[y, x])])  # dark, but in one layer with the eyes: the game sorts only within a layer


def dark(y):
    return INK[2 if y < 3 else 1]


def script(kind, k, wide, high):
    """The writing of one dark ring as a strip that repeats after half a turn: 0 a formula over a long rule, 2 numbers."""
    c = Canvas('front', wide, high, random.Random(k))
    if kind == 0:
        rows, tall = (SMALL, 5) if high >= 7 else (TINY, 3)
        n = max(1, wide // 6)
        for i in range(n):
            c.art(rows[(k * 3 + i) % len(rows)].split(), {'#': ICE}, 1 + i * wide // n, 1, '#')
        if high >= 9:
            c.rect(0, 7, wide - 4, 1, LILAC, glow=True)
        if high >= 11:
            for x in range(1, wide - 6, 3):
                c.rect(x, 9, 1 + x % 2, 1, '#8c9cf5', glow=True)
    else:
        rows = (TALLY if high >= 9 else TALLY[4:] if high >= 7 else COUNT)[:high - 2]
        many = max(1, wide // len(rows[0]))
        for i in range(many):
            c.art(rows, {'#': '#8c9cf5'}, i * wide // many, (high - len(rows)) // 2, '#')
        if high == 7:
            c.rect(1, 5, wide - 5, 1, LILAC, glow=True)
    lay(c, dark, (104, 196), (4, 9), k)
    return c


# the four star charts, each round its whole ring: (share of the way round, share of the height) of its stars, the lines between them, the place of its one closed orbit
CHARTS = [([(.06, .2), (.17, .7), (.3, .35), (.62, .75), (.74, .2)], [(0, 1), (1, 2), (3, 4)], .46),
          ([(.05, .75), (.16, .2), (.24, .7), (.52, .25), (.66, .7)], [(0, 1), (1, 2), (3, 4)], .85),
          ([(.3, .2), (.4, .75), (.52, .4), (.63, .8), (.86, .2)], [(0, 1), (1, 2), (2, 3)], .12),
          ([(.1, .7), (.2, .25), (.55, .2), (.68, .75), (.8, .3)], [(0, 1), (2, 3), (3, 4)], .38)]


def chart(j, wide, high):
    """A pale ring with ink on it: one thin orbit that rises and falls once round the ring, and a constellation of its own."""
    c = Canvas('front', wide, high, random.Random(j))
    stars, lines, orbit = CHARTS[j]
    row = lambda x: round((high - 1) / 2 + (high / 4) * math.sin(math.tau * (x / wide + j * .3)))
    for x in range(wide):
        c.set(x, row(x), '#4a2fc0')
    spots = [(round(u * wide), 1 + round(v * (high - 3))) for u, v in stars]
    for a, b in lines:
        c.line(*spots[a], *spots[b], '#6a52c8')
    x, y = round(orbit * wide), high // 2
    for i, j_ in ((0, -2), (-1, -2), (1, -2), (2, -1), (2, 0), (2, 1), (1, 2), (0, 2), (-1, 2), (-2, 1), (-2, 0), (-2, -1)):
        c.set(x + i, y + j_, DARK)
    c.rect(x - 1, y - 1, 3, 3, '#dce8ff', glow=True, alpha=150)
    c.set(x, y, DARK)
    for n, (x, y) in enumerate(spots):
        if n % 2 == 0:                                       # every other star has rays
            for i, j_ in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.set(x + i, y + j_, '#4a2fc0')
        c.set(x, y, DARK)
    lay(c, lambda y: ('#dce8ff', '#ccd9ff', '#b9c4fb', '#a6a8f0')[min(3, y * 4 // high)], (112, 176), (4, 9), j + 50)
    return c


def tape(k, wide):
    """A narrow line of running text."""
    c = Canvas('front', wide, 3, random.Random(k))
    x = k % 3
    while x < wide - 1:
        n = (1, 3, 1, 2, 4)[(x + k) % 5]
        c.rect(x, 1, min(n, wide - x - 1), 1, ICE, glow=True)
        x += n + 2
    lay(c, dark, (150, 150), (3, 7), k + 90)
    return c


# ---------------------------------------------------------------- lines through space

def line(points, joints):
    """Directions of `joints` steps of length L along a soft curve through the points."""
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    fine = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in np.linspace(0, 1, 40, endpoint=False)]
    at, out = fine[0], []
    for q in fine:
        if np.linalg.norm(q - at) >= L:
            out.append((q - at) / np.linalg.norm(q - at))
            at = at + out[-1] * L
    last = p[-2] - p[-3]
    while len(out) < joints:
        out.append(last / np.linalg.norm(last))
    return np.array(out[:joints])


def least(a, b):
    """The smallest rotation that takes direction a to b."""
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def frames(first, dirs):
    """World turn of every joint: y along the body, never rolling. `first`: that of joint 0."""
    out = [first]
    for a, b in zip(dirs, dirs[1:]):
        out.append(least(a, b) @ out[-1])
    return out


UP, DOWN, NECK = 10, 18, 7                       # joints of the reared part, of coil and tail; the neck bone sits below joint NECK
ROOT = np.array([-15., 10., 13.])
rest_up = line([ROOT, (-8, 12.5, 20), (1, 18, 21), (6, 27, 17), (5, 35, 9), (2, 43, 3), (0, 51, 1), (0, 57, -4), (0, 60, -12), (0, 60, -20)], UP)
rest_down = line([ROOT, (-20.5, 9.5, 4), (-20, 9.3, -6), (-13, 9.3, -16), (-2, 9.3, -20), (9, 9.2, -18), (18, 9, -10), (21, 8.6, 1), (22, 8, 12), (28, 7, 20),
                  (37, 6, 19), (41, 5, 10), (42, 4, 1), (47, 3, -7), (54, 3, -8)], DOWN)


def start(d, x):
    x = x - (x @ d) * d
    x /= np.linalg.norm(x)
    return np.stack([x, d, np.cross(x, d)], 1)


F_UP = start(rest_up[0], np.array([0, 1., 0]))


def up_frames(dirs):
    """The reared part, rolled in every pose so that the neck only nods against it."""
    out = frames(least(rest_up[0], dirs[0]) @ F_UP, dirs)
    n = out[NECK - 1]
    roll = matrix((0, math.degrees(math.atan2(-n[0, 2], n[0, 0])), 0))
    return [w @ roll for w in out]


def down_frames(dirs):
    return frames(start(dirs[0], np.array([0, 1., 0])), dirs)


WIDTHS = {17: 7, 14: 6, 13: 5, 11: 5, 10: 4, 7: 3, 4: 2}     # widths at which an eight-sided tube has sides of whole pixels, and those sides


def thick(s):
    """The body's width, one of WIDTHS. s: 0 at the root, 1 at the head, -1 at the tip of the tail."""
    w = np.interp(s, (-1, -.85, -.7, -.5, -.2, .3, .7, 1), (4, 6, 9.5, 12.5, 15.5, 16, 13.6, 12.4))
    return min(WIDTHS, key=lambda v: abs(v - w))


# ---------------------------------------------------------------- bones

f.bone('base')
f.bone('core', 'base', ROOT)
W_UP, W_DOWN = up_frames(rest_up), down_frames(rest_down)
up, down, spot = [], [], {}
for i in range(UP):
    at = ROOT + [0, L * i, 0]
    if i == NECK:
        f.bone('neck_a', up[-1], at, degrees(W_UP[i - 1].T))
        f.bone('neck', 'neck_a', at)
    last = np.eye(3) if i in (0, NECK) else W_UP[i - 1]
    up.append(f.bone(f'up{i}', 'core' if i == 0 else 'neck' if i == NECK else up[-1], at, degrees(last.T @ W_UP[i])))
    spot[up[-1]] = at
for i in range(DOWN):
    at = ROOT + [0, L * i, 0]
    last = W_DOWN[i - 1] if i else np.eye(3)
    down.append(f.bone(f'down{i}', down[-1] if i else 'core', at, degrees(last.T @ W_DOWN[i])))
    spot[down[-1]] = at
HEAD = ROOT + [0, L * UP, 0]
f.bone('head_a', up[-1], HEAD, degrees(W_UP[-1].T))
f.bone('head', 'head_a', HEAD)


# ---------------------------------------------------------------- the body

def along(side, y):
    """Where the soft curve through the joints is at length y: the joint it belongs to, the place and the turn in that joint's frame."""
    bones, world = (up, W_UP) if side else (down, W_DOWN)
    i = min(int(y / L), len(bones) - 1)
    u = y / L - i - .5
    j = min(max(i + (1 if u > 0 else -1), 0), len(bones) - 1)
    here, there = world[i], world[i].T @ world[j]
    if i == j:
        return bones[i], spot[bones[i]] + [0, L * (u + .5), 0], np.eye(3)
    t = abs(u)                                               # a curve from the middle of one joint to the middle of the next
    way = 1 if u > 0 else -1
    a, b, c = np.array([0, 0, 0.]), np.array([0, way * L / 2, 0]), np.array([0, way * L / 2, 0]) + there @ [0, way * L / 2, 0]
    at = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
    d = (way * ((1 - t) * (b - a) + t * (c - b))) / (L / 2)
    d /= np.linalg.norm(d)
    return bones[i], spot[bones[i]] + [0, L / 2, 0] + at, least(np.array([0, 1., 0]), d)


def tube(bone, middle, w, high, turn, paint, plates=False, out=0):
    """An eight-sided see-through pipe out of two boxes; of each side only the pixels that belong to the pipe are drawn.
    `paint(canvas, x, y, n, point)`: n: how many pixels round the pipe, point: the pixel's place from the middle, in the frame of the bone. `plates`: eight single
    sheets instead, where the empty corners of the boxes would reach into the ground. `out`: how far it floats off the body."""
    side, w = WIDTHS[w], w + 2 * out
    edge = round(w - side) // 2
    if plates:
        for k in range(8):
            m = turn @ matrix((0, 45 * k, 0))

            def plate(c):
                for x in range(side):
                    for y in range(high):
                        paint(c, x, y, k * side + x, matrix((0, 45 * k, 0)) @ [side / 2 - x - .5, high / 2 - y - .5, -w / 2])
            f.sheet(bone, middle + m @ [0, 0, -w / 2], (side, high), plate, turn=degrees(m))
        return
    for odd in (0, 1):
        m = turn @ matrix((0, 45 * odd, 0))

        def draw(face, c):
            for x in range(side):
                u = edge + x + .5 - w / 2
                px, pz = {'front': (-u, -w / 2), 'left': (-w / 2, u), 'back': (u, w / 2), 'right': (w / 2, -u)}[face]
                n = (2 * ('front', 'left', 'back', 'right').index(face) + odd) * side + x
                for y in range(high):
                    paint(c, edge + x, y, n, m @ [px, high / 2 - y - .5, pz])
        f.box(bone, middle, (w, high, w), {}, turn=degrees(m), only='front back right left', draw=draw)


def stream(b, i, world, before, after, w, frayed=False):
    """The stream inside: clear violet with a few lines that run along it, mitred so that every joint of the coil closes."""
    ends = [(np.array([0, -L / 2, 0]), world[i].T @ before), (np.array([0, L / 2, 0]), world[i].T @ after)]
    ends = [(at, (d + [0, 1, 0]) / np.linalg.norm(d + [0, 1, 0]), s) for (at, d), s in zip(ends, (-1, 1))]
    side = WIDTHS[w]

    def paint(c, x, y, n, p):
        if any((p - at) @ d * s > .6 for at, d, s in ends):
            return
        if frayed and p[1] > -3 and random.Random(n * 5 // 2).random() * 11 < p[1] + 3:
            return
        run = n % side == (n // side * 2 + 1) % side and (n // side) % 2 == 0
        c.set(x, y, '#8f80f2' if run else '#4a31b8', glow=True, alpha=150 if run else 84)
    tube(b, spot[b] + [0, L / 2, 0], w, 14, np.eye(3), paint, plates=w > 13 and i < 9 and b[0] == 'd')


# ---------------------------------------------------------------- eyeballs

EYE = {3: (.9, 0, .4), 5: (1.5, 0, 1.1), 7: (2.3, 3.1, 2.6), 9: (3, 3.9, 2.6), 11: (3.9, 4.6, 3.6)}      # width: radius of iris and rim, half the slit


def ball(bone, middle, d, outer=1):
    """A round, hollow, almost clear eye that looks along -z of its bone: nested boxes, only the outermost skin is drawn. Opaque is
    only the slit, pointed at both ends; the two large sizes have a thin light on its `outer` side (1: +x)."""
    n = d - 2
    boxes = {3: [(3, 3, 3)], 9: [(9, 5, 5), (5, 9, 5), (5, 5, 9), (7, 7, 7)],
             11: [(11, 5, 5), (5, 11, 5), (5, 5, 11), (7, 7, 7), (9, 7, 5), (9, 5, 7), (7, 9, 5), (5, 9, 7), (7, 5, 9), (5, 7, 9)]}
    boxes = boxes.get(d) or [(d, n, n), (n, d, n), (n, n, d)]
    iris, rim, slit = EYE[d]

    def skin(size):
        w, h, l = size

        def draw(face, c):
            for y in range(c.h):
                for x in range(c.w):
                    u, v = x + .5 - c.w / 2, c.h / 2 - y - .5
                    p, out = {'front': ((-u, v, -l / 2), (0, 0, -1)), 'back': ((u, v, l / 2), (0, 0, 1)), 'right': ((w / 2, v, -u), (1, 0, 0)),
                              'left': ((-w / 2, v, u), (-1, 0, 0)), 'top': ((-u, h / 2, v), (0, 1, 0)), 'bottom': ((-u, -h / 2, v), (0, -1, 0))}[face]
                    p, out = np.array(p), np.array(out)
                    if any(all(abs(p + out * .5) < np.array(b) / 2) for b in boxes):
                        c.set(x, y, None)
                    else:
                        paint(c, x, y, p, out)
        return draw

    def paint(c, x, y, p, out):
        q, tall = p - out * .5, p[1] / d                 # the middle of the little cube this pixel belongs to
        m = math.hypot(q[0], q[1]) if q[2] < 0 else 99
        if m < 9 and abs(q[0]) < .6 and abs(q[1]) < slit:
            c.set(x, y, DARK if abs(q[1]) < slit - 1 or d < 9 else '#33248a')
        elif d > 7 and m < 9 and abs(q[0] - outer) < .6 and abs(q[1]) < slit - 1.5:
            c.set(x, y, WHITE, glow=True, alpha=200)
        elif m < iris:
            c.set(x, y, ICE if m < iris - 1.2 or d < 7 else '#79a4ff', glow=True, alpha=135 if d > 9 else 190)
        elif m < rim:
            c.set(x, y, LILAC if d > 9 else VIOLET, glow=True, alpha=150)
        else:
            c.set(x, y, ('#ffffff', '#d6e6ff', '#b4ccff', '#a7a6f2')[int(np.clip(.5 - tall, 0, .99) * 4)], glow=True, alpha=104 if d < 11 else 125 if tall > .3 else 58)
    for s in boxes:
        f.box(bone, middle, s, {}, only='back front right left top bottom', draw=skin(s))


RINGS = {1: [6 + 11.8 * j for j in range(6)], 0: [6 + 11.6 * j for j in range(12)]}      # where the rings sit, along the reared part and along the coil
# reared part or coil, between which two rings (of that list), the side of the body it sits on (as seen in the world), size
SPOTS = [(1, .5, (1, .7, .5), 7), (1, 1.5, (-.2, .1, -1), 9), (1, 2.7, (-1, .1, -.1), 9), (1, 2.5, (.6, .2, 1), 7), (1, 3.5, (1, 0, -.7), 7), (1, 4.5, (-1, 0, -.8), 5),
         (1, 4.5, (1, .2, .5), 5), (0, .5, (-1, .7, 0), 7), (0, 1.5, (-.8, .7, -.4), 5), (0, 2.5, (-.4, .7, -1), 7), (0, 3.5, (.1, .5, -1), 9), (0, 5.5, (.9, .6, -.6), 7),
         (0, 6.5, (-.6, 1, -.3), 5), (0, 7.5, (.2, 1, .5), 7), (0, 9.5, (1, 1, -.4), 5), (0, 10.6, (0, 1, .2), 3)]


def upright(z):
    """The turn that looks along -z without tipping its head."""
    z = z / np.linalg.norm(z)
    x = np.cross([0, 1., 0], z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


def width(side, y):
    return thick(y / L / UP if side else -y / L / DOWN)


eyes, facing = {}, {}
for j, (side, gap, out, d) in enumerate(SPOTS):
    y = np.interp(gap, range(len(RINGS[side])), RINGS[side])
    b, at, _ = along(side, y)
    world = (W_UP if side else W_DOWN)[int(b.strip('updown'))]
    out = np.array(out, float)
    out -= (out @ world[:, 1]) * world[:, 1]
    out /= np.linalg.norm(out)
    at = at + world.T @ out * (width(side, y) / 2 + .1 * d)
    socket = world.T @ upright(-(out + [0, 0, -.35]))              # a bone of its own, so that the eye's turns stay small
    n = f.bone(f'ball{j}', f.bone(f'socket{j}', b, at, degrees(socket)), at)
    ball(n, at, d)
    eyes[n], facing[n] = b, (world.T @ out, socket)


# ---------------------------------------------------------------- the stream and the rings of script around it

KINDS = {1: (0, 2, 0, 1, 2, 0), 0: (2, 1, 0, 2, 1, 0, 2, 1, 0, 2, 0, 0)}
PALE = {(1, 3): 0, (0, 1): 1, (0, 4): 2, (0, 7): 3}            # rings that are light with ink on them: the star charts
TALL = {1: (9, 5, 11, 9, 7, 9), 0: (7, 9, 11, 5, 9, 7, 11, 9, 5, 7, 5, 4)}
smaller = {17: 14, 14: 11, 13: 11, 11: 7, 10: 7, 7: 4, 4: 4}
rings = {1: [], 0: []}
for side, bones, world, dirs in ((1, up, W_UP, rest_up), (0, down, W_DOWN, rest_down)):
    ways = [-(rest_down if side else rest_up)[0], *dirs, dirs[-1]]
    for i, b in enumerate(bones):
        stream(b, i, world, ways[i], ways[i + 2], smaller[width(side, (i + .5) * L)], b == down[-1])
    for k, y in enumerate(RINGS[side]):
        b, at, turn = along(side, y)
        w = width(side, y)
        high, sky = TALL[side][k], PALE.get((side, k))
        n = f.bone(f'ring{side}_{k}', b, at, degrees(turn @ matrix((7, 0, 5))))        # a little aslant, like a wound tape
        rings[side].append(n)
        f.bone('spin' + n[4:], n, at)
        strip = script(KINDS[side][k], k * 2 + side, WIDTHS[w] * 4, high) if sky is None else chart(sky, WIDTHS[w] * 8, high)

        def paint(c, x, y, n, p, strip=strip):
            c.px[y, x], c.lit[y, x] = strip.px[y, n % strip.w], strip.lit[y, n % strip.w]
        tube('spin' + n[4:], at, w, high, np.eye(3), paint, plates=w > 13 and (not side or k == 0))
tapes = []
for k, (side, y, out) in enumerate(((1, 24, 1), (1, 35.5, 1), (1, 60, 1), (0, 23.5, .6), (0, 46, .6), (0, 70.5, .6))):       # narrow lines of text that float over the edges of the rings
    b, at, turn = along(side, y)
    w = width(side, y)
    n = f.bone(f'tape{k}', b, at, degrees(turn @ matrix((-8, 0, 6 if k % 2 else -6))))
    tapes.append(f.bone('spin' + n, n, at))
    strip = tape(k, WIDTHS[w] * 4)

    def paint(c, x, y, n, p, strip=strip):
        c.px[y, x], c.lit[y, x] = strip.px[y, n % strip.w], strip.lit[y, n % strip.w]
    tube(tapes[-1], at, w, 3, np.eye(3), paint, plates=not side, out=out)


drift = []
for j, (b, share, out) in enumerate([('up3', .2, (1.8, .3, .4)), ('up4', .9, (-1.8, .2, .3)), ('up6', .6, (1.9, .5, .4)), ('up7', .9, (-1.8, .5, .6)), ('up8', .8, (.3, .6, 1.9)),
                                     ('down13', .5, (.4, 2.2, .3)), ('down15', .3, (.2, 2.4, .6)), ('down16', .4, (-.8, 2.6, 0)),
                                     ('down17', 1., (0, .8, 0)), ('down17', 1.6, (.5, 1.9, .2)), ('down17', 2.2, (-.3, 1.2, 0))]):
    side, i = b[0] == 'u', int(b.strip('updown'))        # signs that have come loose from the stream
    world, r = (W_UP if side else W_DOWN)[i], max(2.4, width(side, min((i + share), DOWN) * L) / 2)
    at = spot[b] + [0, L * share, 0] + world.T @ np.array(out) * r
    drift.append(f.bone(f'loose{j}', b, at, degrees(world.T @ matrix((0, 25 * (j % 4 - 1.5), 0)))))
    f.sheet(drift[-1], at, (3, 5), lambda c, j=j: c.art(SMALL[(j * 3 + 2) % len(SMALL)].split(), {'#': (VIOLET, ICE, LILAC)[j % 3]}, glow='#'))


# ---------------------------------------------------------------- the head: lines of light

def wire(*points, deep=2, ridge=False):
    """Lines of light from star to star: bright on the outside, a violet shadow under them so that they show against the sky. `ridge`: strong from the side,
    a mere breath from the front."""
    def light(face, c):
        for y in range(c.h):
            for x in range(c.w):
                inner = deep > 1 and (face == 'front' or face == 'right' and x == c.w - 1 or face == 'left' and x == 0)
                c.set(x, y, VIOLET if inner else LILAC if ridge else ICE, glow=True, alpha=60 if ridge and face in ('front', 'back') else 255)
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        f.beam('head', HEAD + a, HEAD + b, 1, deep, {}, side=np.cross(b - a, (a + b) / 2 - [0, 1, -5]), draw=light)


def skull(points, stars=()):
    """A flat cut through the skull: a breath of ink as wide as its outline. `stars`: a star chart."""
    def draw(c):
        c.shape(points, SKULL)
        for a, b in zip(stars, stars[1:]):
            c.line(*a, *b, '#6d5cd0', glow=True)
        for a in stars:
            c.set(*a, ICE, glow=True)
    return draw


SKULL = Mat(INK[1:], 'plain', glow=True, veil=.55, lit=.36, edge=0, soft=.2)
HORN, BROW, TIP = (10, 8.4, -6), (0, 4.4, -14.2), (0, -6.4, -19.5)
SIDE = [(7, 7), (0, 9), (-6, 8.4), (-13, 4), (-13.6, -5.2), (-8, -5), (2, -4), (7, -3)]     # z, y: seen from the right
FRONT = [(0, 9), (7, 9), (10, 8.6), (13.3, 4), (13.4, -.5), (11.4, -4), (0, -6)]
TOP = [(0, 7), (8, 5), (13.2, -4), (9.4, -10), (4, -13.4), (0, -13.6)]
f.sheet('head', HEAD + [0, 1, -7], (30, 18), skull([(8 - z, 10 - y) for z, y in SIDE], [(3, 8), (6, 5), (10, 9), (7, 12), (3, 8)]), axis='x')
f.sheet('head', HEAD + [0, 1, -2.7], (30, 18), skull([(15 - x, 10 - y) for x, y in FRONT] + [(15 + x, 10 - y) for x, y in FRONT[-2:0:-1]]))
f.sheet('head', HEAD + [0, -3.6, -7], (30, 30), skull([(15 - x, 8 + z) for x, z in TOP] + [(15 + x, 8 + z) for x, z in TOP[-2:0:-1]]), axis='y')
wire(BROW, TIP, deep=1, ridge=True)                                                      # the ridge of the snout closes the profile
for s, n in ((1, 'r'), (-1, 'l')):
    m = lambda *rows: [(s * x, y, z) for x, y, z in rows]
    wire(*m(TIP, (4.6, -5.6, -16.6), (10, -4.6, -8.5), (12, -4, 2)))                        # snout and jaw: a flat V
    wire(*m(HORN, (13.3, 4, -5), (13.4, -.5, -3), (12, -4, 2)))                             # the cheek beside the eyes
    wire(*m(BROW, HORN))                                                                  # the brow falls towards the middle
    wire(*m(HORN, (0, 9, 0)))
    wire(*m(HORN, (8, 6.5, 6), (0, 7, 7)), deep=1)
    wire(*m((8, 6.5, 6), (7, -3, 7), (12, -4, 2)), deep=1)
    f.bone('eye_' + n, 'head', HEAD + [s * 5.8, 1, -8.8], (0, s * 3, s * -7))
    ball('eye_' + n, HEAD + [s * 5.8, 1, -8.8], 11, s)
    for p in m(HORN, (13.3, 4, -5), (12, -4, 2), (8, 6.5, 6)):
        f.box('head', HEAD + p, (2, 2, 2), {}, grow=-.25, draw=lambda face, c: c.rect(0, 0, 2, 2, WHITE, glow=True))
f.box('head', HEAD + TIP, (2, 2, 2), {}, grow=-.25, draw=lambda face, c: c.rect(0, 0, 2, 2, WHITE, glow=True))

# ---------------------------------------------------------------- the rings of signs that hold the items

HOLD = {}
for s, n in ((1, 'right'), (-1, 'left')):
    at = HOLD[n] = np.array([s * 26., 34, -6])
    f.bone('hold_' + n, 'base', at)
    f.bone('halo_' + n, 'hold_' + n, at, (-40, 0, s * -12))
    f.bone('wheel_' + n, 'halo_' + n, at)
    for k in range(8):
        turn = matrix((0, 45 * k, 0))
        f.sheet('wheel_' + n, at + turn @ [0, 0, -7], (3, 5), lambda c, k=k: c.art(SMALL[k % 4 * 2 + 1].split(), {'#': ICE if k % 4 else LILAC}, glow='#'), turn=degrees(turn))
    f.item(n, 'hold_' + n, at, (50, 0, s * -12), size=1.2)


# ---------------------------------------------------------------- motion: lines through space become turns of the chain

REST = {b: np.array(f.bones[b]['turn']) for b in f.bones}


def near(m, rest, last):
    """Degrees to add to `rest` to reach turn `m`, the reading that lies closest to the key before."""
    x, y, z = degrees(m)
    best = [np.array(e) - rest for e in ((x, y, z), (x + 180, 180 - y, z + 180))]
    best = [e - np.round((e - last) / 360) * 360 for e in best]
    return min(best, key=lambda e: np.abs(e - last).sum())


def play(a, pose):
    """`pose(t)`: up and down (directions of the joints), root (offset), neck and head (world turns), stare (0..1, how far all eyes
    look ahead). Everything is written as keys that are added to the rest pose."""
    tracks, moves, looks = {}, [], []

    def put(bone, m):
        rows = tracks.setdefault(bone, [])
        rows.append(near(m, REST[bone], rows[-1] if rows else np.zeros(3)))
    for k in range(a.keys + 1):
        p = pose(k / a.keys)
        moves.append(p.get('root', (0, 0, 0)))
        us, ds = p.get('up', rest_up), p.get('down', rest_down)
        neck, head = p.get('neck', np.eye(3)), p.get('head', np.eye(3))
        w_up, w_down = up_frames(us), down_frames(ds)
        for i in range(UP):
            put(up[i], (np.eye(3) if i == 0 else neck if i == NECK else w_up[i - 1]).T @ w_up[i])
        put('neck_a', w_up[NECK - 1].T @ neck)
        put('head_a', w_up[-1].T @ head)
        for i in range(DOWN):
            put(down[i], (w_down[i - 1] if i else np.eye(3)).T @ w_down[i])
        looks.append((w_up, w_down, p.get('stare')))
    if looks[0][2] is not None:
        for n, b in eyes.items():
            for more in (0, .1, -.1, .2, -.2, .3, -.3, -.4):     # a loop that comes back a full turn later is led round another way
                tracks.pop(n, None)
                for w_up, w_down, s in looks:
                    s += more * a.loop
                    out, socket = facing[n]
                    w = (w_up if b[0] == 'u' else w_down)[int(b.strip('updown'))]
                    gaze = (1 - s) * (w @ out + [0, 0, -.35]) + s * np.array([-.02, 0, -1])        # always upright, whatever the body does
                    put(n, socket.T @ w.T @ upright(-gaze))
                if np.abs(tracks[n][-1] - tracks[n][0]).max() < 1 and np.abs(np.diff(tracks[n], axis=0)).max() < 90:
                    break
            else:
                print('  !! hermit: eye', n, 'spins')
    at = lambda rows, j: lambda t: rows[round(t * a.keys)][j]
    for bone, rows in tracks.items():
        if np.abs(rows).max() > .01:
            a.turn(bone, *(at(rows, j) for j in range(3)))
    if np.abs(moves).max() > 0:
        a.move('core', *(at(moves, j) for j in range(3)))


def mix(*parts):
    """Directions between lines: (weight, directions) pairs."""
    d = sum(w * p for w, p in parts)
    return d / np.linalg.norm(d, axis=1)[:, None]


def uncoil(share, a, b):
    """Between two lines on the ground: every joint turns level from its one heading to the other, so that nothing dips into the ground."""
    way = [np.unwrap(np.arctan2(p[:, 0], p[:, 2])) for p in (a, b)]
    h, y = way[0] + (way[1] - way[0]) * share, a[:, 1] + (b[:, 1] - a[:, 1]) * share
    flat = np.sqrt(1 - y * y)
    return np.stack([np.sin(h) * flat, y, np.cos(h) * flat], 1)


def swing(dirs, *axes):
    """Every joint turned about world axes: (axis, degrees as a function of its place 0..1)."""
    out = []
    for i, d in enumerate(dirs):
        for axis, size in axes:
            v = np.radians(size(i / (len(dirs) - 1))) * np.array(axis, float)
            d = d + np.cross(v, d)
        out.append(d / np.linalg.norm(d))
    return np.array(out)


def sin(x):
    return math.sin(math.tau * x)


def keys(a, kind, bone, rows):
    """A track with its own times. A time in brackets is a jump: the value before it holds up to that moment."""
    out, tick = [], .003 / a.seconds
    for t, *v in rows:
        if isinstance(t, tuple):
            t = t[0]
            out += [(t - 2 * tick, *out[-1][1:]), (t - tick, *out[-1][1:]), (t, *v), (t + tick, *v)]
        else:
            out.append((t, *v))
    a.tracks[kind, bone] = out


def spin(a, bone, half):
    """A steady turn of `half` half turns; script and wheels repeat after one, so the jump back at the end cannot be seen."""
    n = 24
    tick = .003 / a.seconds
    rows = [(0, 0), (tick, tick)] + [(k / n, k / n) for k in range(1, n)] + [(1 - 2 * tick, 1 - 2 * tick), (1 - tick, 1), (1, 0)]
    a.tracks['turn', bone] = [(t, 0., 180. * half * v, 0.) for t, v in rows]


Y, X, Z = (0, 1, 0), (1, 0, 0), (0, 0, 1)

a = f.anim('idle', 6, keys=48)
play(a, lambda t: dict(
    up=swing(rest_up, (X, lambda i: 5 * i * sin(t - .3 * i)), (Z, lambda i: 6 * i * sin(t + .2 - .4 * i)), (Y, lambda i: 6 * sin(t - .5 * i) - 6 * sin(t))),
    down=swing(rest_down, (Y, lambda i: 7 * i * sin(t - .8 * i))),
    head=matrix((2.5 * sin(t + .1), 4 * sin(t - .2), 2 * sin(t + .4)))))
for side in (1, 0):
    for k, n in enumerate(rings[side]):
        spin(a, 'spin' + n[4:], (-2 if k % 2 else 2) if (side, k) in PALE else (1, -1, 2, 1, -2, 1, -1)[k % 7])      # a chart needs whole turns
for k, n in enumerate(tapes):
    spin(a, n, -3 if k % 2 else 3)
for n, s in (('right', 1), ('left', -1)):
    spin(a, 'wheel_' + n, s)
jumps = {}
for t, which, far in ((.17, (2, 3), 10), (.5, (3, 4), -10), (.79, (1, 2), 9)):          # the glitch: rings of the neck jump aside and snap back
    for j, k in enumerate(which):
        jumps.setdefault(k, []).append((t, far * (1 if j else .55)))
for k, rows in jumps.items():
    n = rings[1][k]
    aside = W_UP[int(f.bones[n]['parent'].strip('up'))].T @ [1., 0, .25]
    keys(a, 'move', n, [(0, 0., 0., 0.)] + [((t + dt,), *(aside * far * part)) for t, far in rows for dt, part in ((0, 1), (.045, -.3), (.065, 0))] + [(1, 0., 0., 0.)])
rnd = random.Random(5)
for n in eyes:                                     # cold eyes do not wander: they jump and hold
    jumps = sorted(rnd.sample(range(3, 46), 4))
    looks = [(0, 0)] + [(rnd.uniform(-16, 16), rnd.uniform(-26, 26)) for _ in jumps[1:]] + [(0, 0)]
    look = lambda t, j, js=jumps, ls=looks: ls[sum(round(t * 48) >= q for q in js)][j]
    a.turn(n, x=lambda t, g=look: g(t, 0), y=lambda t, g=look: g(t, 1))
for j, n in enumerate(drift):
    a.move(n, y=lambda t, j=j: 1.5 * sin(t + j * .37), x=lambda t, j=j: 1.2 * sin(t + j * .61)).turn(n, y=lambda t, j=j: 40 * sin(t + j * .23))
for n in 'rl':
    a.turn('eye_' + n, x=lambda t: 3 if 14 <= t * 48 < 30 else 0, y=lambda t: -7 if 14 <= t * 48 < 22 else 6 if 22 <= t * 48 < 30 else 0)
for n, s in (('right', .1), ('left', .6)):
    a.move('hold_' + n, y=lambda t, s=s: 1.2 * sin(t + s))
    a.turn('halo_' + n, x=lambda t, s=s: 6 * sin(t + s), z=lambda t, s=s: 6 * sin(t + s + .25))


def trail(t, axis, wide, lift, long, turn=.25, grow=16.):
    """The hind body as one wave behind the root, `wide` to the sides and `lift` up; it stands still in the world while the creature moves on."""
    axis = np.array(axis, float)
    points = []
    for z in np.arange(0, 150, 3.):
        k, q = min(1, z / grow) * (1 + z / 160), z / long - t           # the thin tail swings wider
        points.append(axis * z + [wide * k * sin(q), lift * k * (1 - math.cos(math.tau * (q + turn))), 0])
    return line(points, DOWN)


walk_up = line([(0, 9, 18), (0, 10, 9), (0, 16, 2), (0, 25, 0), (0, 33, 3), (0, 41, 6), (0, 49, 5), (0, 56, -1), (0, 60, -9), (0, 61, -18)], UP)
LONG = 42                                          # from one bend of the trailing body to the next on the same side
a = f.anim('walk', 1.2, keys=16)
play(a, lambda t: dict(
    root=np.array([0, 10 - .5 * sin(2 * t), 18]) - ROOT, down=trail(t, (0, -.05, 1), 17, 4, LONG), stare=.65,
    up=swing(walk_up, (Z, lambda i: 9 * i * sin(t - .35 * i)), (X, lambda i: 4 * sin(2 * t - .4 * i))),
    neck=matrix((0, 0, 3 * sin(t - .3))), head=matrix((-2 + 2 * sin(2 * t), 3 * sin(t - .4), 3 * sin(t - .5)))))
f.stride = round(LONG / 16 * f.scale, 2)          # the trailing wave stands still in the world
for n, s in (('right', 0), ('left', .5)):
    a.move('hold_' + n, z=lambda t, s=s: 3 * sin(t + s), y=lambda t, s=s: 1 * sin(2 * t + s))

air_up = line([(0, 28, 14), (0, 23, 7), (0, 22, -2), (0, 27, -9), (0, 35, -12), (0, 43, -15), (0, 48, -22), (0, 48, -31), (0, 45, -40), (0, 42, -49)], UP)
a = f.anim('air', 1.6, keys=16)
play(a, lambda t: dict(
    root=np.array([2 * sin(t), 28 + 1.5 * sin(t + .2), 14]) - ROOT, down=trail(t, (0, .12, 1), 12, 6, 44, 0), stare=.65,
    up=swing(air_up, (Z, lambda i: 10 * sin(t - .5 * i)), (X, lambda i: 7 * sin(t + .25 - .5 * i))),
    neck=matrix((-6, 0, 5 * sin(t - .4))), head=matrix((-4 + 3 * sin(t - .3), 0, 6 * sin(t - .5)))))
for n, s in (('right', 0), ('left', .5)):
    a.move('hold_' + n, y=lambda t, s=s: 6 + 2 * sin(t + s), z=6)

back_up = line([ROOT, (-10, 11, 22), (-1, 16, 27), (4, 24, 28), (5, 33, 24), (3, 42, 18), (1, 50, 14), (0, 58, 12), (0, 64, 7), (0, 65, -2)], UP)
bite_up = line([(-8, 10, 15), (-7, 15, 7), (-4, 23, 1), (-1, 31, -5), (0, 37, -13), (0, 38, -23), (0, 35, -33), (0, 31, -42), (0, 27, -50), (0, 25, -58)], UP)
bite_down = line([(-8, 10, 15), (-16, 9.6, 19), (-25, 9.4, 16), (-29, 9.3, 7), (-26, 9.3, -3), (-17, 9.3, -9), (-7, 9.2, -9), (3, 9, -5), (12, 8.6, 1), (20, 8, 9), (26, 7, 18), (34, 6, 24),
                  (43, 5, 23), (49, 4, 16), (57, 3, 13)], DOWN)
wind, bite = ease([(0, 0), (.3, 1), (.5, 0), (1, 0)]), ease([(0, 0), (.3, 0), (.5, 1), (.66, .94), (1, 0)])
a = f.anim('attack', .5, loop=False, keys=16)
play(a, lambda t: dict(
    root=bite(t) * (np.array([-8, 11, 15]) - ROOT), up=mix((1 - wind(t) - bite(t), rest_up), (wind(t), back_up), (bite(t), bite_up)),
    down=uncoil(bite(t), rest_down, bite_down),
    neck=matrix((-10 * bite(t), 0, 0)), head=matrix((14 * wind(t) - 6 * bite(t), 0, 0)), stare=ease([(0, 0), (.22, 1), (.7, 1), (1, 0)])(t)))
for n in eyes:
    big = ease([(0, 1), (.2, .8), (.5, 1.35), (.7, 1.3), (1, 1)])
    a.size(n, big, big, big)
a.move('hold_right', x=ease([(0, 0), (.3, 4), (.5, -8), (1, 0)]), y=ease([(0, 0), (.3, 10), (.5, -2), (1, 0)]), z=ease([(0, 0), (.3, 10), (.5, -26), (1, 0)]))
a.turn('hold_right', x=ease([(0, 0), (.3, 60), (.5, -28), (1, 0)]))
a.move('hold_left', z=ease([(0, 0), (.3, -4), (.5, 8), (1, 0)]))

a = f.anim('appear', 1.2, loop=False, keys=24)
for b, q in (('down0', 0), ('up0', .16)):          # the stream wells up out of the ground, the coil before the neck
    grow = ease([(q, 0), (q + .4, 1.06), (q + .55, 1)])
    a.size(b, grow, grow, grow)
order = rings[0][::-1] + rings[1]
for j, n in enumerate(order):                      # its rings come loose and draw tight, from the tail to the head
    q = .3 * j / len(order)
    grow = ease([(q, 0), (q + .16, 1.6), (q + .4, 1)])
    a.size(n, grow, 1, grow)
for n in tapes:
    grow = ease([(.4, 0), (.6, 1.5), (.8, 1)])
    a.size(n, grow, 1, grow)
for j, n in enumerate(eyes):                       # then the eyes open, the pair in the head last
    q = .3 + .4 * j / len(eyes)
    grow = ease([(q, 0), (q + .1, 1.3), (q + .2, 1)])
    a.size(n, grow, grow, grow)
for n in 'rl':
    a.size('eye_' + n, 1, ease([(.6, .06), (.8, 1.1), (.92, 1)]), 1)
for n in ('right', 'left'):
    grow = ease([(.5, 0), (.8, 1.1), (.95, 1)])
    a.size('hold_' + n, grow, grow, grow)

if __name__ == '__main__':
    f.export()
