"""Tower: a living spiral stack of thick old books, a brass eye on every one, pale at the foot and black at the top, where the
great lidless eye rests in an open book and turns with its beam like a lighthouse.

Storeys `t2`..`t8` are a spine that bends (never twisted at rest, so x is always forward); each carries `s<i>`, which holds the
books and the storey's own share of the spiral: every one is turned further than the last (TURN) and pushed OUT along its own +x,
so that one brass-cornered end climbs round the tower like a stair.

The great eye exists three times about one middle, because animations only add up and idle never stops: `gaze` looks round all
the time, `glare` holds forward and swells over it in walk and air, `strike` swells over both in the blow."""
import math
import random

import numpy as np

from kit import BAYER, Form, Mat, aim, ease, rgb, wave

DEEP = math.radians


def leather(*ramp):
    return Mat(ramp, 'plain', soft=.12, lit=.5, contrast=.8, edge=.7)


TAN = leather('#3d2519', '#5f3a22', '#825431', '#a27144', '#bf915c', '#d8b27c')
CALF = leather('#4d2f1f', '#74492b', '#9c6a3c', '#c08d54', '#dbb377', '#f0d6a0')
VELLUM = leather('#6b4f36', '#95744c', '#bd9862', '#dcb980', '#f1d7a2', '#fdedc6')
RUSSET = leather('#3a1c18', '#5d2c20', '#843f28', '#a95b35', '#c67d4b', '#e0a56e')
CHESTNUT = leather('#2a1516', '#45221d', '#653526', '#864c32', '#a66a44', '#c48c60')
OXBLOOD = leather('#200c15', '#38141d', '#561f27', '#752f31', '#94473f', '#b26853')
UMBER = leather('#170d12', '#28181b', '#3c2625', '#543731', '#6f4e42', '#8f6b59')
PLUM = leather('#0d0912', '#19121f', '#281d2f', '#3b2b41', '#533f57', '#735c74')
BLACK = leather('#08060d', '#110d18', '#1c1626', '#2b2338', '#41364f', '#61536f')
BRASS = Mat(['#2b1712', '#5a2f13', '#93561d', '#c98431', '#eeab44', '#ffd06c', '#fff0b8'], 'metal', soft=.1, lit=.6, contrast=.4, edge=.5)
INK = Mat(['#040308', '#0a0812', '#12101d', '#1f1b30', '#3a3553', '#6a668c'], 'plain', soft=.1, lit=.42, contrast=1.2, edge=.9)
VOID = Mat(['#050409', '#0a0710', '#120c18'], 'plain', edge=0, lit=.4)
PAPER = (['#7c5634', '#ad8350', '#d3ab6c', '#eecb8e', '#fbe0ab', '#ffefc8'],
         ['#5a4029', '#80603e', '#a68457', '#c4a474', '#dac095', '#ead7b3'],
         ['#35252a', '#523c36', '#735848', '#93765c', '#ae9273', '#c6ad8c'],
         ['#17111d', '#271d2b', '#3b2e3d', '#52434f', '#6b5a62', '#867478'])
GOLD = {TAN: '#6b3f1a', CALF: '#7a4a1c', VELLUM: '#8a5a24', RUSSET: '#f0c265', CHESTNUT: '#e0ad4f', OXBLOOD: '#d9a244', UMBER: '#b98838', PLUM: '#92692f', BLACK: '#80602f'}

f = Form('tower', scale=.83, stride=2., tag=4.6, look={'t8': .2, 'orb': .8})
rnd = random.Random(7)
EYES, PLACES, DRIPS, GHOSTS, LOOSE, TONGUES, BOOKS = [], [], [], [], [], [], []
WET, SHEEN = '#07050c', '#38314c'
VIOLET = '#7a63b8'  # what is only an illusion leans to it

# signs of no language, 3 x 5
SIGNS = [s.split() for s in ('x.x .x. x.x .x. .x.', '.x. x.x .x. xxx .x.', 'xx. ..x xxx x.. .xx', '.x. .x. xxx x.x .x.', 'x.. x.x .xx .x. xx.',
                             'xxx .x. x.x x.x .x.', '..x xx. .x. x.x ..x', '.x. xx. .xx .x. x.x')]


def spot(face, lo, hi, i, j):
    """The point of space under pixel (i, j) of a box's face."""
    if face in ('front', 'back'):
        return (hi[0] - i - .5 if face == 'front' else lo[0] + i + .5, hi[1] - j - .5, lo[2] if face == 'front' else hi[2])
    if face in ('right', 'left'):
        return (hi[0] if face == 'right' else lo[0], hi[1] - j - .5, hi[2] - i - .5 if face == 'right' else lo[2] + i + .5)
    return (hi[0] - i - .5, hi[1] if face == 'top' else lo[1], hi[2] - j - .5)


def solid(bone, middle, sizes, paint, grow=0.):
    """Boxes about one middle, painted by where each pixel lies: `paint(x, y, z) -> (colour, glow)`; so they shade as one body."""
    for size in sizes:
        half = np.array(size) / 2

        def draw(face, c, half=half):
            for j in range(c.h):
                for i in range(c.w):
                    c.set(i, j, *paint(*spot(face, -half, half, i, j)))
        f.box(bone, middle, size, VOID, draw=draw, grow=grow)


# ---------------------------------------------------------------- eyes

OPEN = {'L': (5, 9, 11, 13, 11, 9, 5), 'M': (5, 7, 9, 7, 5), 'S': (3, 5, 7, 5), 'G': (5, 7, 5)}  # rows of the almond
PUPILS = {'L': ('..oko..', '.oykyo.', 'oykkkyo', 'oykkkyo', 'oykkkyo', '.oykyo.', '..oko..'), 'M': ('..k..', '.oko.', 'oykyo', '.oko.', '..k..'),
          'S': ('.oko.', 'oykyo', '.ooo.'), 'G': ('.oko.', 'oykyo', '.ooo.'),  # the lowest row holds the two halves together from afar
          'M round': ('.oyo.', 'onkny', 'okkko', 'onkno', '.ooo.'), 'S round': ('.oyo.', 'okkyo', 'okkoo', '.ooo.'), 'G round': ('.oyo.', 'oykyo', '.ooo.')}


def almond(size, pad=0):
    rows = OPEN[size]
    w, h = max(rows) + 2 * pad, len(rows) + 2 * pad
    m = np.zeros((h, w), bool)
    for j, r in enumerate(rows):
        for dj in range(-pad, pad + 1):
            for i in range((w - r) // 2 - pad, (w + r) // 2 + pad):
                m[j + pad + dj, i] = True
    return m


def cut(mask, paint):
    """draw= for a thin plate of the shape `mask`: the front takes `paint(i, j)`: a colour, or (colour, glow); the narrow sides follow the outline."""
    def draw(face, c):
        h, w = mask.shape
        for j in range(c.h):
            for i in range(c.w):
                at = {'front': (i, j), 'back': (w - 1 - i, j), 'top': (i, 0), 'bottom': (i, h - 1), 'right': (0, j), 'left': (w - 1, j)}[face]
                got = paint(*at) if mask[at[1], at[0]] else None
                c.set(i, j, *(got if isinstance(got, tuple) and len(got) == 2 else (got,)))
    return draw


def eye(bone, at, yaw=0., size='M', skin=None, roll=0., pitch=0., round=False, weeps=False, lid=0., gaze=None):
    """A brass eye in a book, looking along -z of `yaw`: lids of the leather `skin`, ball, a pupil that rolls and a lid that
    falls (it is open only while idle plays). Without `skin` it looks out of a dark gap. `lid`: how far it is shut at rest, a
    minus slants it the other way. `gaze`: where the pupil rests, in pixels (to its right, up)."""
    n = len(EYES)
    b = f.bone(f'e{n}', bone, at, (pitch, yaw, roll))
    x, y, z = at
    hole, ring = almond(size), almond(size, 1)
    h, w = hole.shape
    hide = (skin or UMBER).ramp

    def flesh(i, j):
        if weeps and j >= h and i - w // 2 - 1 in (1, 2, -2):
            return WET
        if 0 < i <= w and 0 < j <= h and hole[j - 1, i - 1]:
            return '#0d0508'
        return hide[5 if j == 0 else 4 if j < h / 2 else 3 if j < h else 2]

    def ball(i, j):
        u, v = abs(i + .5 - w / 2) / (w / 2), j / (h - 1)
        if weeps and j == h - 1 and abs(i - w // 2) < 3 or weeps and h > 5 and j == h - 2 and i - w // 2 in (1, 2, -2):
            return WET
        if j == 0 or not hole[j - 1, i]:
            return '#5a2f13'  # the shade of the upper lid
        return ('#c07c2e', '#a5661f', '#8a4f18', '#6a3913', '#4f2810')[int(min(4, u * 4.2 + v * .7))], True
    if skin:
        f.box(b, (x, y, z - .5), (w + 2, h + 2, 1), skin, draw=cut(ring, flesh))
    f.box(b, (x, y, z - .85), (w, h, 2), BRASS, draw=cut(hole, ball))
    p = f.bone(f'p{n}', b, (x, y, z - 2))
    art = PUPILS[size + ' round' * round]
    gx, gy = gaze or (rnd.choice((-1, 0, 1)), 0 if round else rnd.choice((-.5, 0, .5)))
    fire = dict(o='#c26a1c', y='#e8a23e') if skin in (PLUM, BLACK) else dict(o='#ffa62e', y='#ffe08a')  # up there only the great eye is bright
    f.sheet(p, (x + gx, y + gy, z - 1.95), (len(art[0]), len(art)), lambda c: c.art(art, dict(k='#0b0508', n='#3d1a0b', **fire), glow='oy'))
    top = f.bone(f'l{n}', b, (x, y + h / 2 + .4, z - 1.6), (0, 0, 24 * lid))
    f.box(top, (x, y + .2, z - 1.6), (w, h, 1), BRASS, grow=.04, draw=cut(hole, lambda i, j: hide[1] if j == h - 1 else hide[4 if j < 2 else 3]))
    EYES.append((n, rnd.random(), max(0, w / 2 - 3.4), .2 + abs(lid)))
    PLACES.append((b, w, h))
    if weeps:
        weep(b, (x, y - h / 2 - .2, z), None if weeps is True else weeps)
    return b


def below(p):
    """The book under a point of space: (gap, book, the point as the book sees it)."""
    world, found = f.world(), []
    for bone, (w, h, d) in BOOKS:
        q = world[bone][:3, :3].T @ (p - world[bone][:3, 3])
        if abs(q[0]) < w / 2 and -d / 2 - 1 < q[2] < d / 2 and q[1] > h - .5:
            found.append((q[1] - h, bone, (w, h, d), q))
    return min(found, key=lambda k: k[0]) if found else None


def thread(bone, x, top, z, long, wide=1):
    f.box(bone, (x, top - long / 2, z), (wide, long, 1), INK, grow=-.1, draw=lambda face, c: (c.fill(INK.but(ramp=[WET, '#0c0913'])), face == 'front' and c.rect(0, c.h // 3, 1, 2, SHEEN)))


def weep(bone, at, long=None):
    """Black liquid that runs from `at` in two uneven threads flat on the leather, a bead that slides down the thick one, and
    the pool where it lands on the next book and runs over that one's edge too."""
    n = len(DRIPS)
    x, y, z = at
    m = f.world()[bone]
    hit = None if long else below(m[:3, :3] @ (np.array((x - 1.5, y, z - .75)) - f.bones[bone]['at']) + m[:3, 3])  # +x is the left of the picture
    far = hit[0] + .4 if hit else (long or 5) + 2
    long = long or min(7, max(1, math.ceil(far)))
    b = f.bone(f'd{n}', bone, (x, y, z))
    thread(b, x - 1.5, y, z - .8, long, 2)
    thread(b, x + 2, y, z - .7, max(1, round(long * .6)))
    bead = f.bone(f'q{n}', bone, (x - 1.5, y - .5, z - .74))
    f.box(bead, (x - 1.5, y - .8, z - .74), (2, 2, 1), INK, grow=.12, draw=lambda face, c: (c.rect(0, 0, c.w, c.h, WET), face == 'front' and c.set(0, 0, SHEEN)))
    DRIPS.append((n, rnd.random(), far - .6))
    if hit:
        stain(*hit[1:])


def stain(bone, size, q):
    (w, h, d), base = size, f.bones[bone]['at']
    ends = [(w / 2 - q[0], (w / 2, q[2]), (1, 0)), (w / 2 + q[0], (-w / 2, q[2]), (-1, 0)), (d / 2 - q[2], (q[0], d / 2), (0, 1)), (d / 2 + 1 + q[2], (q[0], -d / 2 - 1), (0, -1))]
    gap, edge, way = min(ends)
    cx, cz = math.floor(q[0]) + .5, math.floor(q[2]) + .5

    def pool(c):
        for i in range(11):
            for j in range(11):
                x, z = cx + 5 - i, cz + 5 - j  # as spot() has it on a top face
                lane = abs((x - q[0]) * way[1] + (z - q[2]) * way[0]) < 1.1 and (x - q[0]) * way[0] + (z - q[2]) * way[1] > 0 and gap < 5
                if abs(x) < w / 2 and -d / 2 - 1 < z < d / 2 and (math.hypot((x - q[0]) * .8, z - q[2]) < 2.5 or lane):
                    c.set(i, j, SHEEN if (i, j) in ((4, 4), (5, 4)) else WET)
    f.sheet(bone, base + (cx, h + .05, cz), (11, 11), pool, axis='y')
    if gap < 5:
        for off, long, wide in ((0, h, 2), (3, max(2, h // 2), 1)):
            x, z = edge[0] - way[0] * .3 + off * way[1], edge[1] - way[1] * .3 + off * way[0]
            f.box(bone, base + (x, h + .25 - long / 2, z), (wide, long, 1) if way[1] else (1, long, wide), INK, grow=-.1, draw=lambda face, c: (c.rect(0, 0, 1, c.h, WET), c.h > 3 and c.set(0, 2, SHEEN)))


# ---------------------------------------------------------------- books

def leaves(ramp, upright=False):
    """The cut edges of the pages: fine lines along the leaves, shade under the upper cover."""
    ramp = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in ramp]

    def draw(face, c):
        if face in ('top', 'bottom') and not upright:
            return c.rect(0, 0, c.w, c.h, ramp[3])
        lines, long = (c.w, c.h) if upright else (c.h, c.w)
        for k in range(lines):
            tone = 1 if k == 0 and not upright else c.rnd.choice((3, 4, 4, 5)) if k % 2 else c.rnd.choice((2, 3, 3))
            run = 0
            for q in range(long):
                if run <= 0:
                    step, run = c.rnd.choice((0, 0, 0, -1)), c.rnd.randrange(3, 9)
                run -= 1
                edge = (q in (0, long - 1)) + (k == lines - 1 and not upright)
                colour = ramp[max(0, min(5, tone + step - edge))]
                c.set(*((k, q) if upright else (q, k)), colour)
    return draw


def board(mat, light, tip=0):
    """A cover: worn light edge, a gilt line on the leather, brass on the corners of its +x end (`tip` 1), its -x end (-1) or all."""
    gilt, ramp = GOLD[mat], mat.ramp
    bright = light > 3 and mat not in (UMBER, PLUM, BLACK)
    pale = mat in (TAN, VELLUM, CALF)  # small dull corners on the light books, or they would compete with the eyes
    brass = ('#e0a850', '#a8702c', '#a8702c', '#7a4a1c') if pale else ('#ffd06c', '#e09a3a', '#a8702c', '#6b3f1a') if bright else ('#b97a2e', '#93561d', '#7d4e20', '#4f2c14')

    def draw(face, c):
        if c.h == 1:
            ends = {'front': (1, -1), 'back': (-1, 1), 'right': (1, 1), 'left': (-1, -1)}[face]  # which end of the book each side of the strip is
            for x in range(c.w):
                c.set(x, 0, ramp[light - (c.rnd.random() < .25)])
            for k in range(2 if pale else 3):
                for x, end in ((k, ends[0]), (c.w - 1 - k, ends[1])):
                    if not tip or end == tip:
                        c.set(x, 0, brass[1 if k < 2 else 2])
            return
        c.rect(2, 2, c.w - 4, 1, gilt), c.rect(2, c.h - 3, c.w - 4, 1, gilt), c.rect(2, 2, 1, c.h - 4, gilt), c.rect(c.w - 3, 2, 1, c.h - 4, gilt)
        for x, dx in ((0, 1), (c.w - 1, -1)):
            if tip and dx != tip:
                continue
            for y, dy in ((0, 1), (c.h - 1, -1)):
                for k in range(3 if pale else 5):
                    for q in range((3 if pale else 5) - k):
                        c.set(x + dx * q, y + dy * k, brass[(0 if (k, q) == (0, 1) else 1 if k + q < 2 else 3) if pale else 0 if k + q == 1 else 1 if k + q < 3 else 2 if k + q < 4 else 3])
    return draw


def spine(mat, bands, w, signs=True, tip=None):
    """The back of a book: gilt lines beside the raised bands, one dark label with signs."""
    gilt = GOLD[mat]

    def draw(face, c):
        if face != 'front':
            return
        if signs == 'eye':  # too thin a book for a moving one
            c.art(('.bhhhb.', 'bookoob', '.doood.'), dict(b='#93561d', h='#c98431', d='#5a2f13', k='#0b0508', o='#ffd06c'), c.w // 2 - 7, 0)
        for x in bands:
            c.rect(x - 1, 0, 1, c.h, mat.ramp[1]), c.rect(x + 2, 0, 1, c.h, mat.ramp[1])
        if tip is not None:
            for x in range(3):
                for y in (0, c.h - 1):
                    c.set(x if tip == 1 else c.w - 1 - x, y, ('#a8702c' if not y else '#7a4a1c') if mat in (TAN, VELLUM, CALF) else '#e09a3a' if not y else '#93561d')
        if signs and len(bands) > 1 and c.h > 3:
            a, b = (bands[0] + 4, bands[1] - 2) if signs == 1 else (bands[-2] + 4, bands[-1] - 2)
            if b - a > 2:
                c.rect(a, 0, b - a, c.h, mat.ramp[0])
                c.rect(a, 0, 1, c.h, gilt), c.rect(b - 1, 0, 1, c.h, gilt)
                for x in range(a + 2, b - 3, 4):
                    c.art(c.rnd.choice(SIGNS)[:c.h], dict(x=gilt), x, max(0, (c.h - 5) // 2))
    return draw


def haze(colour, share=.35):
    return tuple(round(a * (1 - share) + b * share) for a, b in zip(rgb(colour), rgb(VIOLET)))


def book(bone, at, size, mat, pages, yaw=0., tilt=(0., 0.), bands=(), signs=1, tip=1, fades=False):
    """A lying volume, its back towards -z of `yaw`. `at`: middle of its underside. `bands`: pixels of the raised cords on the
    back, counted from its right end. `tip`: the end with the brass. `fades`: the corners of the other end go over into the
    illusion. Returns its bone."""
    b = f.bone(f'b{len(f.bones)}', bone, at, (tilt[0], yaw, tilt[1]))
    (x, y, z), (w, h, d) = at, size

    def part(up, back, box, skin, paint, **more):
        def draw(face, c):
            paint(face, c)
            if not fades:
                return
            half = np.array(box) / 2
            for j in range(c.h):
                for i in range(c.w):
                    px, py, pz = spot(face, -half, half, i, j)
                    rest = (w / 2 + px * tip) + d / 2 + 1 - abs(pz + back) + (h - up - py) * .4
                    if rest < 1:
                        c.set(i, j, None)
                    elif rest < 4:
                        c.set(i, j, haze(c.px[j, i]), alpha=round(60 + 45 * rest))
        f.box(b, (x, y + up, z + back), box, skin, draw=draw, **more)
    part(.5, 0, (w, 1, d), mat, board(mat, 3, tip))
    part(h - .5, 0, (w, 1, d), mat, board(mat, 5, tip))
    part(h / 2, -.5, (w - 2, h - 2, d - 1), VOID, leaves(PAPER[pages]))
    front = -d / 2
    part(h / 2, front - .5, (w, h, 1), mat, spine(mat, bands, w, signs if signs == 'eye' else 0, tip))
    if h > 4:
        part(h / 2, front - 1.5, (w, h - 2, 1), mat.but(lit=.58), spine(mat, bands, w, signs))
    for k in bands:
        f.box(b, (x + w / 2 - k - 1, y + h / 2, z + front - (1 if h > 4 else .6)), (2, h, 2), mat.but(lit=.66), grow=.3)
    BOOKS.append((b, size))
    return b


def on(b, side, along, up, size, mat, **more):
    """An eye on a `side` of book `b`: its back, the cut pages opposite, or one of its ends."""
    (x, y, z), (w, h, d) = f.bones[b]['at'], dict(BOOKS)[b]
    at, yaw = {'spine': ((along, -d / 2 - (1.6 if h > 4 else .6)), 0), 'pages': ((along, d / 2 - 1.1), 180), 'right': ((w / 2 - .7, along), -90), 'left': ((.7 - w / 2, along), 90)}[side]
    return eye(b, (x + at[0], y + up, z + at[1]), yaw, size, mat, **more)


def standing(bone, x, y, z, w, h, d, mat, pages, face=1):
    """An upright volume in a shelf, its back towards -z (`face` 1) or +z."""
    gilt = GOLD[mat]

    def draw(side, c):
        if side == ('front' if face == 1 else 'back'):
            c.rect(0, 0, 1, c.h, mat.ramp[4]), c.rect(c.w - 1, 0, 1, c.h, mat.ramp[1])
            # a small brass eye, half shut
            c.art(('hhhd', 'okko', 'boob') if c.w > 3 else ('hhd', 'oko', 'bob'), dict(b='#93561d', h='#c98431', d='#5a2f13', k='#0b0508', o='#ffd06c'), 0, 2)
            c.rect(0, c.h - 1, c.w, 1, gilt)
        elif side == 'top':
            c.rect(1, 1, c.w - 2, c.h - 2, PAPER[pages][3])
        elif side in ('front', 'back'):
            leaves(PAPER[pages], True)(side, c)
            c.rim(mat.ramp[3], 'left right')
    return f.box(bone, (x, y + h / 2, z), (w, h, d), mat.but(lit=.56), draw=draw)


def ghost(i, real, mat, pages, bands=(), ahead=40, far=11):
    """The illusion: the book `real` of storey `i` once more, turned a step further along the spiral. It is thick where it
    leaves the real one and is gone `far` units away from it; it keeps clear of every eye."""
    (w, h, d), rest = dict(BOOKS)[real], f.bones[real]
    pivot = np.array((0, rest['at'][1], 0))
    g = f.bone(f'g{i}', f's{i}', pivot, (0, ahead, 0))
    b = f.bone(f'gb{i}', g, rest['at'], rest['turn'])
    world, box, mid = f.world(), (w, h, d + 1), np.array((0, h / 2, -.5))
    here, half = world[b], np.array(box) / 2
    views = [(np.linalg.inv(world[e]) @ here, ew / 2 + 1.5, eh / 2 + 1.5) for e, ew, eh in PLACES]
    back = np.linalg.inv(world[real]) @ here
    paper = PAPER[pages]

    def draw(face, c):
        c.px[:] = 0
        for j in range(c.h):
            for k in range(c.w):
                p = np.array([*(spot(face, -half, half, k, j) + mid), 1])
                q = back @ p
                off = math.hypot(max(abs(q[0]) - w / 2, 0), max(abs(q[2] + .5) - d / 2 - .5, 0))
                if off > far or any(abs(e[0]) < ew and abs(e[1]) < eh and e[2] < 0 for e, ew, eh in ((m @ p, ew, eh) for m, ew, eh in views)):
                    continue
                share = 1 - off / far
                if face in ('top', 'bottom'):
                    colour = GOLD[mat] if k in (2, c.w - 3) or j in (2, c.h - 3) else mat.ramp[4 if face == 'top' else 2]
                elif face == 'front':
                    colour = mat.ramp[5 if any(k in (x, x + 1) for x in bands) else 1 if any(k in (x - 1, x + 2) for x in bands) else 4 if j == 0 else 3]
                else:
                    colour = mat.ramp[4 if j == 0 else 2] if j in (0, c.h - 1) else paper[4 if j % 2 else 2]
                c.set(k, j, haze(colour), alpha=round((190 if share * 2 > BAYER[j % 4, k % 4] + .47 else 145) * share ** .7) + 9)
    f.box(b, rest['at'] + mid, box, None, draw=draw, grow=-.25)
    GHOSTS.append((f'g{i}', i))


def loose(at, turn, ramp):
    """A loose page in the air, bent across the middle: `at` is (angle about the tower, height, distance)."""
    n = len(LOOSE)
    o = f.bone(f'o{n}', 'root', (0, at[1], 0), (0, at[0], 0))
    y, z = at[1], -at[2]
    b = f.bone(f'w{n}', o, (0, y, z), turn)
    low = f.bone(f'v{n}', b, (0, y, z), (34, 0, 0))

    def draw(c, half):
        c.rect(0, 0, 6, 4, ramp[5 - half])
        for r in (1, 3) if not half else (1,):  # writing, too small to read
            for x in range(1, 5):
                if (x * 3 + r + n + half) % 4:
                    c.set(x, r, ramp[4 - half])
        for x, r in ((5, 3), (4, 3), (5, 2)) if half else ():
            c.set(x, r, None)  # one torn corner
    f.sheet(b, (0, y + 2, z), (6, 4), lambda c: draw(c, 0))
    f.sheet(low, (0, y - 2, z), (6, 4), lambda c: draw(c, 1))
    LOOSE.append(n)


def tongue(half, at, yaw, long, hang):
    """Darkness that creeps out from under the globe over the pages of a `half` of the open book and hangs down over its rim.
    `at`: where it goes over the rim; `yaw`: which way out; `long`: on the page; `hang`: how far down."""
    n = len(TONGUES)
    x, y, z = at
    o = f.bone(f'jo{n}', half, at, (0, yaw, 0))
    b = f.bone(f'j{n}', o, at)

    def lie(c):
        for j in range(c.h):
            for i in range(c.w):
                if abs(i + .5 - c.w / 2 - math.sin(j * .9 + n)) < 2 + 1.6 * (1 - j / c.h):
                    c.set(i, j, SHEEN if (i * 3 + j * 5 + n) % 13 == 0 else WET)
    f.sheet(o, (x, y + .1, z + long / 2 - .5), (8, long), lie, axis='y')
    flip = 1 if n % 2 else -1
    for off, wide, deep, more in ((0, 6, 2, 0), (.6, 2, hang, .14), (-2, 1, round(hang * .6), .07)):
        f.box(b, (x + off * flip, y + .2 - deep / 2, z - .6), (wide, deep, 1), INK, grow=more,
              draw=lambda face, c: (c.rect(0, 0, c.w, c.h, WET), c.h > 2 and c.w < 3 and (c.set(0, 1, SHEEN), c.set(0, c.h // 2, SHEEN), c.rim('#3f2d60'))))
    TONGUES.append(n)


# ---------------------------------------------------------------- the tower

f.bone('root')

# the two lowest books carry the tower and shuffle
f.bone('foot_r', 'root', (7.6, 0, 1))
b = book('foot_r', (8.6, .35, -2.6), (22, 6, 14), TAN, 1, yaw=-104, bands=(3, 17), signs=0)
eye('foot_r', (10, 3.7, -13.2), -14, 'M', TAN, roll=-3, gaze=(-1, 0))
f.bone('foot_l', 'root', (-7.6, 0, 1))
b = book('foot_l', (-7.8, .35, -.8), (21, 6, 14), TAN, 1, yaw=78, bands=(3, 16), signs=0)
eye(b, (-7.8, 3.7, -.8 - 9), 0, 'M', TAN, round=True, gaze=(1, 0))
eye(b, (-7.8 + 9.7, 3.3, -.8), -90, 'S', TAN)


OUT = 4
TURN = [0, 0, 4, 34, 70, 108, 136, 157, 176]  # even with the height, so that the ends of the books lie on one screw line
Y = [0, 0, 6.4, 14.9, 25, 36.8, 43, 50.8, 55.2]


def storey(i, high, lean, core):
    """Storey `i`: the bending joint, the turned plate for its books, and in the shade between the books the dark edges of thinner ones."""
    y = Y[i]
    f.bone(f't{i}', f't{i - 1}' if i > 2 else 'root', (0, y, 0), lean)
    s = f.bone(f's{i}', f't{i}', (0, y, 0), (0, TURN[i], 0))
    f.box(s, (3.3, y + high / 2, 0), (core[0], high + 3, core[1]), VOID, draw=leaves(PAPER[3]))
    return s


def gap(s, y, size, mat, *eyes):
    """An opening of three units between two books: a thin dark volume far back in it, and eyes that look out."""
    w, h, d = size
    f.box(s, (OUT, y + h / 2, 0), size, mat, draw=lambda face, c: face in ('front', 'back', 'right', 'left') and (leaves(PAPER[3])(face, c), c.rim(mat.ramp[1], 'top bottom')))
    for side, along, more in eyes:
        at, yaw = {'front': ((along, -d / 2), 0), 'back': ((along, d / 2), 180), 'right': ((w / 2, along), -90), 'left': ((-w / 2, along), 90)}[side]
        eye(s, (OUT + at[0], y + h / 2 + .1, at[1]), yaw, 'G', **more)


s = storey(2, 8, (4, 0, 7), (18, 9))
size = (32, 8, 17)
b = book(s, (OUT, Y[2], 0), size, VELLUM, 0, bands=(3, 28), signs=0)
on(b, 'spine', -1.5, 4.7, 'L', VELLUM, weeps=True, gaze=(1, 0))
on(b, 'pages', 2, 4, 'M', VELLUM, round=True, weeps=True, gaze=(-1, 0))
on(b, 'right', 0, 4.2, 'M', VELLUM, weeps=True, gaze=(1, .5))

OUT = 5.5
s = storey(3, 9, (3, 0, 9), (15, 7))
b = book(s, (OUT, Y[3], 0), (30, 4, 16), CALF, 1, yaw=-9, bands=(4, 23), signs=0)
on(b, 'spine', -8, 2.6, 'S', CALF, round=True, weeps=True)
on(b, 'right', -1, 2.1, 'S', CALF)
gap(s, Y[3] + 4, (20, 3, 9), CHESTNUT, ('front', -3, {}), ('back', -1, dict(round=True)), ('left', 0, {}))
size = (29, 3, 15)
b = book(s, (OUT, Y[3] + 6.9, 0), size, RUSSET, 1, yaw=9, signs='eye')
on(b, 'right', 0, 1.6, 'S', RUSSET, lid=-.3)

OUT = 7.5  # the middle steps out furthest
s = storey(4, 10, (1, 0, -6), (14, 6))
b = book(s, (OUT, Y[4], 0), (28, 3, 15), CHESTNUT, 1, yaw=-9, signs='eye')
x = 13
for w, h, mat, deep in ((4, 7, OXBLOOD, 0), (3, 6, CALF, .8), (4, 7, UMBER, -.3), (0, 0, None, 0), (3, 7, RUSSET, .4), (4, 6, CHESTNUT, 0)):
    if not mat:
        for side in (1, -1):
            eye(s, (OUT + side * (x - 3), Y[4] + 6, -side * 4.4), 90 - 90 * side, 'S', round=side == 1)
        x -= 6
        continue
    for side in (1, -1):
        standing(s, OUT + side * (x - w / 2), Y[4] + 2.7, -side * (3.5 + deep), w, h, 7, mat, 1, side)
    x -= w
eye(s, (OUT + 13, Y[4] + 6.6, -.6), -90, 'M', OXBLOOD, roll=6, weeps=True, gaze=(0, 0))
size = (27, 3, 14)
b = book(s, (OUT, Y[4] + 8.8, 0), size, OXBLOOD, 2, yaw=9, signs='eye')
GHOST = [(4, b, OXBLOOD, 2, ())]

# from here on the backs of the books are turned to the other side, or nobody would see them from the front
s = storey(5, 5, (-3, 0, -13), (13, 6))
size = (26, 6, 13)
b = book(s, (OUT, Y[5] + .2, 0), size, CHESTNUT, 2, yaw=180, bands=(3, 9, 15, 21), signs=1, tip=-1)
on(b, 'left', 0, 3.6, 'M', CHESTNUT, roll=-6, round=True, gaze=(1, 0))
on(b, 'right', -1, 3.1, 'S', CHESTNUT)
on(b, 'pages', 8, 3.2, 'S', CHESTNUT)
GHOST.append((5, b, CHESTNUT, 2, (3, 9, 15, 21)))

OUT = 5.5
s = storey(6, 7, (-7, 0, -5), (11, 5))
gap(s, Y[6] + .1, (15, 3, 7), UMBER, ('right', 0, dict(round=True)), ('back', 2, {}), ('left', 0, {}))
size = (24, 5, 12)
b = book(s, (OUT, Y[6] + 3, 0), size, UMBER, 2, yaw=180, bands=(3, 19), signs=0, tip=-1)
on(b, 'left', 0, 2.6, 'S', UMBER, gaze=(-1, 0))
on(b, 'spine', 1, 2.5, 'S', UMBER, lid=.34)
on(b, 'pages', 7, 2.5, 'S', UMBER)
GHOST.append((6, b, UMBER, 2, (3, 19)))

s = storey(7, 3, (-7, 0, 4), (10, 5))
size = (22, 4, 11)
b = book(s, (OUT, Y[7] + .3, 0), size, PLUM, 3, yaw=180, bands=(3, 17), signs=0, tip=-1, fades=True)
on(b, 'spine', .5, 2.12, 'S', PLUM, round=True)
on(b, 'left', 0, 2.1, 'S', PLUM, lid=-.32)

s = storey(8, 3, (-5, 0, 7), (9, 5))
size = (20, 3, 11)
b = book(s, (OUT - 1, Y[8] + .3, 0), size, BLACK, 3, yaw=180, signs=0, tip=-1, fades=True)
on(b, 'spine', -3, 1.6, 'S', BLACK)
on(b, 'left', 0, 1.6, 'S', BLACK)
for g in GHOST:
    ghost(*g)

# ---------------------------------------------------------------- the open book and the great eye
top = Y[8] + 3.4
f.bone('crown', 't8', (0, top, 0), (14, -8, 5))
f.box('crown', (0, top + .8, 0), (6, 2, 19), BLACK)


def spread(inner):
    """The open pages: lines too small to read, black liquid creeping out from under the eye. `inner`: the column next to the fold."""
    def draw(face, c):
        leaves(PAPER[3])(face, c)
        if face == 'top':
            for r in range(2, c.h - 2, 2):
                for x in range(1, c.w - 1):
                    if c.rnd.random() < .78:
                        c.set(x, r, PAPER[3][4 if c.rnd.random() < .5 else 2])
            for r in range(c.h if inner is not None else 0):
                for x in range(c.rnd.randrange(1, 4)):
                    c.set(inner(c.w) - x if inner(c.w) else x, r, '#0a0812')
    return draw


for side, n in ((1, 'r'), (-1, 'l')):
    h = f.bone('half_' + n, 'crown', (0, top + 1, 0), (0, 0, side * 26))
    f.box(h, (side * 8, top + 1, 0), (15, 1, 20), BLACK, draw=board(BLACK, 5, side))
    f.box(h, (side * 4.5, top + 3, 0), (7, 3, 18), VOID, draw=spread(lambda w, side=side: w - 1 if side == 1 else 0))
    f.box(h, (side * 10.5, top + 2.5, 0), (8, 2, 18), VOID, draw=spread(None), grow=-.08)
f.box('crown', (0, top + 4, 0), (8, 2, 17), INK)
tongue('crown', (0, top + 5.1, -8.5), 0, 5, 9)
tongue('half_r', (10.5, top + 3.6, -10), 0, 6, 6)
tongue('half_l', (-15.5, top + 1.6, 3), 90, 2, 6)
tongue('half_l', (-5, top + 4.6, 9), 180, 5, 9)
mid = (0, top + 10.2, 0)
f.bone('orb', 'crown', mid)


def vein(way, long, fork, bend):
    """A line on the globe from the rim of the iris outwards, and its one branch: points (x, y, z) on the unit ball."""
    def path(way, a, b, bend):
        n = 40
        return [(math.sin(t) * math.cos(w), math.sin(t) * math.sin(w), -math.cos(t)) for t, w in
                ((a + (b - a) * k / n, way + bend * math.sin(k / n * 4.4)) for k in range(n + 1))]
    split = .8 + (long - .8) * .45
    at = way + bend * math.sin(.45 * 4.4)
    return path(way, .75, long, bend) + [p for p in path(at, split, split + .5, fork)]


VEINS = np.array([p for v in ((.5, 1.7, .5, .22), (1.95, 1.15, -.4, -.2), (2.75, 1.75, .45, .2), (3.75, 1.45, .5, -.2), (4.75, 1.6, -.5, .2), (5.7, 1.5, -.45, .16)) for p in vein(*v)])


def great(x, y, z):
    """The globe: smooth old brass in front, lit from its upper right, six black veins that creep out from the iris and fork, all the rest in the dark."""
    n = np.array([x, y, z]) / math.sqrt(x * x + y * y + z * z)
    far = math.acos(-n[2])
    if n @ (.5, .62, -.6) > .994:
        return '#ffe9a8', False
    if np.linalg.norm(VEINS - n, axis=1).min() * 8.3 < .5:
        return '#1c0d13' if far < 1.05 else '#351b18', False  # thinner to the eye the further it is from the iris
    if far < 1.72:
        t = .62 + .42 * (n @ (.5, .78, -.36)) - .95 * max(0, far - .95)
        return ('#241318', '#3f221a', '#5f371b', '#83501f', '#a96d29', '#cc9139', '#e6b35a')[int(np.clip(t * 7, 0, 6))], False
    t = .5 + .5 * n[1] + .12 * math.sin(math.atan2(n[1], n[0]) * 3 + far * 5)  # a last cold light on the crown
    return ('#0c0711', '#130b1a', '#1c1226', '#291b35', '#382747')[int(np.clip(t * 4.6, 0, 4))], False


def iris(i, j):
    x, y = i - 5, j - 5
    r = math.hypot(x, y)
    if abs(x) <= (1 if abs(y) < 3 else 0) and abs(y) < 5:
        return '#0a0508'
    return ('#fff4bf' if r < 2.6 else '#ffd257' if r < 3.7 else '#ff9d2a' if r < 4.8 else '#c4601a'), True


DISC = np.hypot(*(np.mgrid[0:11, 0:11] - 5)) < 5.7

# the beam: three long strips lying and three standing, spread like a fan, so that its edges are straight lines
LONG, WIDE, STRIP = 75, 14, 5


def shaft(bone, start, strong):
    def light(c):
        for k in range(LONG):
            alpha = strong * min(1, (k / 13) ** 2, 2 * (1 - k / LONG))
            if alpha > 4:
                c.rect(0, LONG - 1 - k, STRIP, 1, '#ffeaa0', True, int(alpha))
    for flat in (0, 1):
        for k in (-1, 0, 1):
            off = k * (WIDE - STRIP) / 2
            tip = np.array((off, 0, -LONG) if flat else (0, off, -LONG))
            lift = np.array((0, .12 * k, 0) if flat else (.12 * k, 0, 0))
            f.box(bone, start + tip / 2 + lift, (STRIP, LONG, 0), {}, turn=aim(tip, (1, 0, 0) if flat else (0, 1, 0)), draw=lambda face, c: light(c))


for name in ('gaze', 'glare', 'strike'):
    f.bone(name, 'orb', mid)
    solid(name, mid, [(17, 7, 7), (7, 17, 7), (15, 9, 9), (9, 15, 9), (13, 13, 7), (13, 7, 13), (7, 13, 13), (11, 11, 11)], great)
    solid(name, (0, mid[1], 1), [(7, 7, 15), (9, 9, 13)], lambda x, y, z: great(x, y, z + 1))
    f.box(name, (0, mid[1], -6.5), (11, 11, 2), VOID, draw=cut(DISC, iris))
    f.ring(name, (0, mid[1], -7.1), 6, 12, (3, 1, 3), Mat(['#1a0b10', '#2c1514', '#472417', '#6b3b1a'], 'plain', soft=.1, lit=.5), start=15, grow=.08)
    beam = f.bone('beam_' + name, name, (0, mid[1], -9.4))
    shaft(beam, np.array((0, mid[1], -9.4)), 150 if name == 'strike' else 84)

for at, turn, k in (((-84, 30, 34), (20, 40, 15), 0), ((86, 40, 34), (-25, -30, -20), 1), ((150, 24, 31), (10, 25, 30), 0), ((-112, 55, 28), (-15, -40, -25), 2)):
    loose(at, turn, PAPER[k])

for hand, side in (('right', 1), ('left', -1)):
    f.bone('hand_' + hand[0], 'root', (side * 28, 26, -7))
    f.item(hand, 'hand_' + hand[0], (side * 28, 26, -7), size=1.25)

# ---------------------------------------------------------------- motion

JOINTS = range(2, 9)
TINY = .02  # a bone hidden by its size


def rows(a, kind, bone, keys):
    """Key frames at free times: (time 0..1, x, y, z)."""
    a.tracks[kind, bone] = keys


def search(t):
    """Where the great eye looks, with its beam: nine seconds from side to side, then once round everything."""
    if t < .75:
        return 75 * math.sin(2 * math.pi * t / .75)
    k, v = (t - .75) * 4, 75 * 2 * math.pi / 3  # comes in and goes out as fast as the sweep
    return 360 * k * k * (3 - 2 * k) + v * k * (1 - k) * (1 - 2 * k)


a = f.anim('idle', 12)
for i in JOINTS:
    a.turn(f't{i}', x=wave(1.2, -.06 * i, 3), z=wave(1.7, -.09 * i, 2), keys=36)
    a.move(f't{i}', y=wave(.22, -.05 * i, 3, mid=.1), keys=36)
    a.turn(f's{i}', y=wave(1.9 * i, -.055 * i, 2), keys=24)
for name, i in GHOSTS:
    a.turn(name, y=wave(2.5, -.055 * i - .12, 2), keys=24).move(name, x=wave(.5, -.055 * i, 3), keys=36)
for n, p, room, lid in EYES:
    r = random.Random(n * 31 + 5)
    shut = [(0, 1, lid, 1)]
    for c in sorted((p * .3 + .04 + .3 * k + r.uniform(0, .06)) for k in range(3)):
        shut += [(c - .02, 1, lid, 1), (c - .012, 1, lid, 1), (c - .004, 1, 1, 1), (c + .004, 1, 1, 1), (c + .014, 1, lid, 1), (c + .022, 1, lid, 1)]
    rows(a, 'size', f'l{n}', shut + [(1, 1, lid, 1)])
    look, t = [(0, 0, 0, 0)], r.uniform(.02, .1)
    while t < .9:
        now = (r.uniform(-1, 1) * (1 + .7 * room), r.uniform(-.5, .5) * (1 if room else .4), 0)
        look += [(t, *look[-1][1:]), (t + .008, *now)]
        t += r.uniform(.05, .16)
    rows(a, 'move', f'p{n}', look + [(.97, *look[-1][1:]), (.978, 0, 0, 0), (1, 0, 0, 0)])
rows(a, 'turn', 'gaze', [(k / 72, 0, search(k / 72), 0) for k in range(72)] + [(1 - 2 / 12000, 0, 360, 0), (1 - 1 / 12000, 0, 360, 0), (1, 0, 0, 0)])
a.turn('orb', x=wave(4, .2, 3, mid=-1), keys=36)
a.turn('glare', y=wave(25, 0, 2), keys=36)
for name in ('glare', 'beam_glare', 'strike', 'beam_strike'):
    a.size(name, TINY, TINY, TINY, keys=1)
a.turn('crown', x=wave(1.5, .4, 3), z=wave(2, .15, 2), keys=36)
for side, n in ((1, 'r'), (-1, 'l')):
    a.turn('half_' + n, z=wave(3.5 * side, .1 + .04 * side, 3), keys=36)
    a.turn('foot_' + n, y=wave(1.5, .25 * side, 2), keys=24)
    a.move('hand_' + n, y=wave(1.2, .2 * side, 3), z=wave(.6, .1, 2), keys=36).turn('hand_' + n, x=wave(4, .3 * side, 3), z=wave(3, .1, 2), keys=36)
for n, p, deep in DRIPS:
    a.size(f'd{n}', y=wave(.12, p, 2, mid=.94), keys=24)
    run = [(0, 0), (.3, 0), (.45, -.25 * deep), (.6, -.4 * deep), (.8, -deep), (.86, -deep), (.87, 0), (1, 0)]
    a.move(f'q{n}', y=lambda t, p=p, e=ease(run): e((t * 2 + p) % 1) if 0 < t < 1 else e(p), keys=60)
    a.size(f'q{n}', *[lambda t, p=p, e=ease([(0, TINY), (.3, 1), (.8, 1), (.86, TINY), (1, TINY)]): e((t * 2 + p) % 1)] * 3, keys=60)
for n in range(len(LOOSE)):
    p = n * .37 % 1
    a.turn(f'o{n}', y=wave(9, p), keys=24).move(f'o{n}', y=wave(3, p + .2, 2), keys=24)
    a.turn(f'w{n}', x=wave(22, p, 2), y=wave(18, p + .3), z=wave(16, p + .1, 3), keys=36).turn(f'v{n}', x=wave(24, p + .4, 4), keys=48)
for n in TONGUES:
    a.size(f'j{n}', y=wave(.16, n * .29, 2, mid=.94), keys=36)

# feet: a book carries for 42 % of the cycle and goes back exactly as fast as the ground, then it is lifted and thrown forward
CARRY = .42
REACH = CARRY * f.stride * 16 / f.scale / 2


def step(t, shift):
    u = (t + shift) % 1
    if u < CARRY:
        return -REACH + 2 * REACH * u / CARRY, 0, 0
    k = (u - CARRY) / (1 - CARRY)
    return REACH - 2 * REACH * k * k * (3 - 2 * k), 3.6 * math.sin(math.pi * k), 7 * math.sin(2 * math.pi * k)


a = f.anim('walk', 1)
for side, n in ((1, 'r'), (-1, 'l')):
    p = 0 if side == 1 else .5
    a.move('foot_' + n, y=lambda t, p=p: step(t, p)[1], z=lambda t, p=p: step(t, p)[0], keys=50).turn('foot_' + n, x=lambda t, p=p: -step(t, p)[2], keys=50)
    a.move('hand_' + n, y=wave(1, .3 * side, 2), z=wave(3 * side))
for i in JOINTS:
    k = i - 2
    a.turn(f't{i}', x=wave(1.2, -.08 * k, 2, mid=-2.4), z=wave(3 if i == 2 else -1.4 if i < 5 else 1.2, .3 - .07 * k), keys=24)
    a.turn(f's{i}', y=wave(9, .25 - .11 * k), keys=24)
    a.move(f't{i}', y=wave(.7 if i == 2 else .22, .1 - .06 * k, 2, mid=.5 if i == 2 else .1), keys=24)
for name, i in GHOSTS:
    a.move(name, x=wave(.7, .15 - .11 * (i - 2), mid=.6), keys=24)
def ahead(a):
    """The eye that searches draws back into the one that looks where the tower is going."""
    a.size('gaze', .6, .6, .6, keys=1).size('beam_gaze', TINY, TINY, TINY, keys=1).size('glare', 2.1, 2.1, 2.1, keys=1).size('beam_glare', 2, 2, 2, keys=1)


ahead(a)
a.turn('crown', x=wave(3, .3, 2, mid=9), z=wave(2.5, -.2), keys=24)
for side, n in ((1, 'r'), (-1, 'l')):
    a.turn('half_' + n, z=wave(5 * side, .05, 2), keys=24)
for n in range(len(LOOSE)):
    a.turn(f'w{n}', x=wave(18, n * .3, mid=-25)).turn(f'v{n}', x=wave(24, n * .3 + .3, 2))

# in the air the stack comes apart like an accordion, leans into the flight and winds itself through it
a = f.anim('air', 2)
for i in JOINTS:
    k = i - 2
    a.turn(f't{i}', x=wave(3.4, -.1 * k, mid=-4.5), z=wave(3, .2 - .12 * k), keys=24)
    a.move(f't{i}', y=wave(.6, -.12 * k, mid=3.4 if i == 2 else 1.4), keys=24)
    a.turn(f's{i}', y=wave(15, -.12 * k), keys=24)
for name, i in GHOSTS:
    a.move(name, x=wave(.7, -.12 * (i - 2) - .12, mid=.8), keys=24)
ahead(a)
a.turn('crown', x=wave(4, .3, mid=20))
for side, n in ((1, 'r'), (-1, 'l')):
    a.turn('foot_' + n, x=wave(13, .25 * side, mid=-13), z=wave(5, .1 * side, mid=5 * side)).move('foot_' + n, y=wave(.8, .25 * side, mid=4.4), z=2)
    a.turn('half_' + n, z=wave(5.5 * side, 0, 2), keys=24)
    a.move('hand_' + n, y=wave(1.5, .2 * side, mid=2), z=2)
for n in range(len(LOOSE)):
    a.turn(f'o{n}', y=wave(8, n * .37)).move(f'o{n}', y=wave(4, n * .21, mid=-3), z=wave(2, n * .3, mid=2)).turn(f'w{n}', x=wave(40, n * .3, 2, mid=20)).turn(f'v{n}', x=wave(30, n * .3 + .3, 2))

# winds itself up and back, whips over from the foot to the top and lands with the great eye open on the enemy
a = f.anim('attack', .5, loop=False, keys=25)
FOLD = {2: -15, 3: -22, 4: -25, 5: -26, 6: -26, 7: -23, 8: -17}
HIT, FREE = .54, .62  # the rim of the black book is on the ground from HIT to FREE; the top is a little late on the way down and carries on when the foot has stopped
for i in JOINTS:
    late = .012 * (i - 2)
    a.turn(f't{i}', x=ease([(0, 0), (.26 + late, 6.5), (.46 + late, FOLD[i]), (HIT, FOLD[i]), (FREE, FOLD[i]), (.78, FOLD[i] * .5), (.9, 1.5), (1, 0)]), keys=50)
    a.turn(f's{i}', y=ease([(0, 0), (.24 + late, -7 * (i - 1)), (.44 + late, 3 * (i - 1)), (.62, 0), (1, 0)]))
    a.move(f't{i}', y=ease([(0, 0), (.24, -.3), (.46, 1.6), (HIT, 0 if i > 4 else -.7), (FREE, .2), (.74, .9), (1, 0)]), keys=50)
for name, i in GHOSTS:
    a.move(name, x=ease([(0, 0), (.24, -1.5), (.46, 1.5), (.66, 1), (1, 0)]))
a.turn('crown', x=ease([(0, 0), (.3, 6), (.5, 40), (HIT, 40), (FREE, 40), (.8, 22), (1, 0)]), keys=50)
a.turn('orb', x=ease([(0, 0), (.3, -8), (.5, 94), (FREE, 94), (.8, 30), (1, 0)]), keys=50)
a.size('strike', *[ease([(0, 1), (.06, 1), (.24, 2.04), (.4, 2.02), (.54, 2.22), (.7, 2.1), (.84, 2.06), (1, 1)])] * 3)
for name in ('gaze', 'glare'):
    a.size(name, *[ease([(0, 1), (.22, 1), (.32, .7), (.76, .7), (.86, 1), (1, 1)])] * 3)
    a.size('beam_' + name, *[ease([(0, 1), (.2, TINY), (.8, TINY), (1, 1)])] * 3)
a.size('beam_strike', *[ease([(0, 1), (.42, 1), (.52, 3.6), (.64, 3.4), (.78, 1), (1, 1)])] * 2, ease([(0, 1), (.42, 1), (.52, 2), (.64, 1.9), (.78, 1), (1, 1)]))
for side, n in ((1, 'r'), (-1, 'l')):
    a.turn('half_' + n, z=ease([(0, 0), (.28, 5 * side), (.52, -14 * side), (.72, -8 * side), (1, 0)]))
    a.turn('foot_' + n, x=ease([(0, 0), (.24, -3), (.5, 0), (1, 0)]))
a.turn('hand_r', x=ease([(0, 0), (.26, 70), (.52, -30), (.7, -18), (1, 0)])).move('hand_r', y=ease([(0, 0), (.26, 8), (.52, -3), (1, 0)]), z=ease([(0, 0), (.26, 4), (.52, -14), (.7, -10), (1, 0)]), x=ease([(0, 0), (.52, -8), (1, 0)]))
for n in range(len(LOOSE)):
    a.turn(f'w{n}', x=ease([(0, 0), (.3, 20), (.56, -50), (1, 0)]))

# the storeys spin up out of the ground one by one, the black book opens last and the eye swells in it
a = f.anim('appear', 1.3, loop=False, keys=26)
for i in JOINTS:
    go = .03 + .062 * (i - 2)
    full = Y[i] - Y[i - 1]
    a.move(f't{i}', y=ease([(0, -.85 * full), (go, -.85 * full), (go + .24, 1.1), (go + .36, 0), (1, 0)]))
    a.turn(f's{i}', y=ease([(0, -190), (go, -190), (go + .3, 10), (go + .42, 0), (1, 0)]))
    a.size(f's{i}', *[ease([(0, TINY), (go, TINY), (go + .2, 1.06), (go + .3, 1), (1, 1)])] * 3)
a.move('crown', y=ease([(0, -3), (.5, -3), (.7, 1), (.8, 0), (1, 0)]))
for side, n in ((1, 'r'), (-1, 'l')):
    a.size('foot_' + n, *[ease([(0, .3), (.16, 1.05), (.24, 1), (1, 1)])] * 3)
    a.turn('half_' + n, z=ease([(0, 58 * side), (.6, 58 * side), (.8, -8 * side), (.92, 0), (1, 0)]))
a.size('orb', *[ease([(0, TINY), (.6, TINY), (.82, 1.14), (.94, 1), (1, 1)])] * 3)
a.size('beam_gaze', *[ease([(0, TINY), (.8, TINY), (1, 1)])] * 3)
for n in TONGUES:
    a.size(f'j{n}', *[ease([(0, TINY), (.66 + .05 * n, TINY), (.84 + .04 * n, 1), (1, 1)])] * 3)
for n in range(len(LOOSE)):
    a.size(f'w{n}', *[ease([(0, TINY), (.2 + .06 * n, TINY), (.45 + .06 * n, 1), (1, 1)])] * 3)
    a.turn(f'o{n}', y=ease([(0, -220), (.15, -220), (.9, 0), (1, 0)]))
f.export()
