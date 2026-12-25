"""Sun: the Sunbird. A divine bird hovering upright before the sun it carries on its back, wings spread to face all things, a sword of light
under its talons. Two worlds that must stay apart: burning feathers (white gold to deep orange) and the armour, mask and crown of rationality
that bind it (hard, clean, darker gold). Everything is lit by its own fire, so all shade is painted: light tops, darker sides."""
import math

import numpy as np

from kit import Form, Mat, degrees, ease, matrix, wave

FIRE = ['#8f1d06', '#bb3506', '#e0560b', '#f77c1c', '#ff9f2c', '#ffc03c', '#ffd95c', '#ffec96', '#fff7cc']
DOWN = Mat(['#8a2406', '#b23c07', '#d95a0c', '#f47d1c', '#ff9d2e', '#ffbb48', '#ffda78'], 'feathers', glow=True, size=4, soft=.3)
GOLD = Mat(['#4a1d0a', '#74390b', '#a05b0f', '#c4811a', '#dfa52f', '#f3cb5c', '#fff0b4'], glow=True, soft=.2)
INK = '#4a1d0a'
UP = 9.5  # everything is drawn this much lower than it hangs: the sword reaches down to y = 0 (see the end)

f = Form('sun', scale=.765, stride=3., look={'neck1': .2, 'neck2': .3, 'head': .5})


# ---------------------------------------------------------------- pictures

def lerp(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def plume(c, s=1, t0=0., t1=1., tongues=2.6, bend=.1, phase=0., root=.5, hot=.97, cold=.02, fade=1.7, tone=0., notch=.42, point=.55, sink=False, fork=False, low=2):
    """A feather that ends as a flame, tip at the top of the canvas (`sink`: at the bottom); `t0`..`t1`: the part of it this sheet shows.
    Its trailing edge (left for s = 1) breaks into tongues that lick towards the tip, `fork`: its last third parts into two. `low`: the
    coldest colour it may reach; only the very last pixels of a flight feather go down to red."""
    n, px = len(FIRE), 2 / c.w
    for j in range(c.h):
        t = t0 + (t1 - t0) * (1 - (j + .5) / c.h)
        body = min(1, root + 2.2 * t) * (1 if t < point else ((1 - t) / (1 - point)) ** .75)
        trail = body * (1 - notch * (1 - (t * tongues + phase) % 1)) if t > .3 else body
        mid = bend * math.sin(t * 5 + phase * 6) * t
        for i in range(c.w):
            u = ((i + .5) / c.w * 2 - 1) * s - mid
            edge = trail if u < 0 else body
            if fork and t > .62:
                k = (t - .62) / .38
                k, u = (k * 1.5, u + .42) if u < -.04 else (k, u - .42)
                if k > 1:
                    continue
                edge = .38 * (1 - k) ** .7
            if abs(u) > max(edge, px * .5):
                continue
            inside = (edge - abs(u)) / px
            v = hot + (cold - hot) * t ** fade + tone
            if abs(u) < px * .6 and t < .8:
                v += .1
            if inside < 1:
                v -= .17
            elif inside > 2 and t > .45:
                v += .12
            c.set(i, c.h - 1 - j if sink else j, FIRE[1 if low == 2 and not fork and t > 1 - 1.2 * (t1 - t0) / c.h else int(max(low, min(n - 1, v * n)))], glow=True)


def plate(face, c, hem=True, dim=0., gleam=True):
    """Hammered smooth: light falls down it in broad steps, one slanting gleam, a raised hem that mirrors the fire, a dark seam under it."""
    ramp = GOLD.ramp
    base = {'top': 4.7, 'front': 3.7, 'back': 3., 'right': 2.9, 'left': 2.9, 'bottom': 1.}[face] - dim
    upright = face not in ('top', 'bottom') and c.h > 2
    for j in range(c.h):
        for i in range(c.w):
            v = base + (1.3 - 2.5 * j / (c.h - 1) if upright else 0)
            shine = gleam and c.w > 3 and (i + j * .6 - c.w * .3) % (c.w + 6) < 1.6
            c.set(i, j, ramp[int(max(0, min(6, v + shine)))], glow=True)
    if hem and upright and c.h > 3:
        c.rect(0, c.h - 2, c.w, 1, ramp[5], glow=True)
        c.rect(0, c.h - 1, c.w, 1, ramp[1], glow=True)


def breast(tone, gleam, edge=1):
    """One flat plane of the breastplate: a single tone, a lit upper hem, a dark lower one, at most one clean gleam across it."""
    def draw(face, c):
        ramp = GOLD.ramp
        c.rect(0, 0, c.w, c.h, ramp[max(1, tone - {'front': 0, 'top': -1}.get(face, edge))], glow=True)
        if face != 'front':
            return
        c.rect(0, c.h - 3, c.w, 3, ramp[tone - 1], glow=True)
        if gleam:
            for j in range(1, c.h - 2):
                c.set(5 - j // 2, j, ramp[6], glow=True)
                c.set(4 - j // 2, j, ramp[5], glow=True)
        c.rect(0, 0, c.w, 1, ramp[min(6, tone + 1)], glow=True)
        c.rect(0, c.h - 1, c.w, 1, ramp[1], glow=True)
    return draw


def lame(s):
    """A shoulder piece: smooth top, a bright rolled edge towards the body and the dark seam where it lies on the next one."""
    def draw(face, c):
        ramp = GOLD.ramp
        plate(face, c, hem=False, dim=-.3, gleam=False)
        if face in ('front', 'back', 'top', 'bottom'):
            inner = c.w - 1 if (s == 1) != (face in ('back', 'bottom')) else 0
            step = -1 if inner else 1
            c.rect(inner, 0, 1, c.h, ramp[2 if face == 'top' else 1], glow=True)
            c.rect(inner + step, 0, 1, c.h, ramp[6 if face == 'top' else 5], glow=True)
        if face not in ('top', 'bottom'):
            c.rect(0, c.h - 1, c.w, 1, ramp[1], glow=True)
    return draw


def strip(s):
    """The leading edge of a forearm: bright above, dark below, nothing across it, so that two pieces read as one."""
    def draw(face, c):
        r = GOLD.ramp
        c.rect(0, 0, c.w, c.h, r[{'back': 5, 'front': 1}.get(face, 3) if s > 0 else {'front': 5, 'back': 1}.get(face, 3)], glow=True)
        if face in ('left', 'right'):
            up = (face == 'left') == (s > 0)
            c.rect(c.w - 1 if up else 0, 0, 1, c.h, r[5], glow=True)
            c.rect(0 if up else c.w - 1, 0, 1, c.h, r[2], glow=True)
    return draw


def armour(**more):
    return lambda face, c: plate(face, c, **more)


def down(lit=.55, **more):
    """Burning down: it is lit at night too, so that the shade of its sides is painted."""
    return {face: DOWN.but(lit=lit + shade, **more) for face, shade in (('all', 0), ('right', -.13), ('left', -.13), ('back', -.05))}


def lick(c, s=1):
    """A loose flame, hot at its foot: one long tongue that curls towards the side `s` (1: the left edge) and a short one beside it."""
    for j in range(c.h):
        t = 1 - (j + .5) / c.h
        for reach, foot, wide in ((1, .04, .33), (.55, -.24, .2)):
            k = t / reach
            if k > 1:
                continue
            half = c.w * wide * min(1, .7 + 1.4 * k) * (1 - k) ** .75
            mid = c.w / 2 - s * c.w * (foot + .26 * k * k * reach - .16 * math.sin(k * 3.1))
            for i in range(c.w):
                d = abs(i + .5 - mid)
                if d <= max(half, .5):
                    c.set(i, j, FIRE[int(max(2, min(8, 8.6 - 6.4 * t - (1.4 if d > half - 1 else 0))))], glow=True)


def feather(bone, at, angle, long, wide, s, art, roll=0., lean=0.):
    """A sheet rooted at `at`, pointing `angle` degrees away from up towards its own side; `lean` + sweeps its tip back."""
    return f.sheet(bone, (at[0], at[1] + long / 2, at[2]), (wide, long), art, turn=(lean, s * roll, -s * angle), pivot=at)


# ---------------------------------------------------------------- body: a proud, slim bird held upright

def ridge(face, c):
    c.rect(0, 0, c.w, c.h, GOLD.ramp[6 if face in ('front', 'top') else 5], glow=True)
    c.rect(0, c.h - 1, c.w, 1, GOLD.ramp[2], glow=True)


licks = []  # all loose flames, for the animation
f.bone('body', None, (0, 36, 0))
f.box('body', (0, 31, 3.4), (7, 9, 7), down(.45), turn=(-30, 0, 0))
f.box('body', (0, 35.5, 1), (8, 9, 8), down(.5), turn=(-8, 0, 0))
f.bone('chest', 'body', (0, 38, 1))
f.box('chest', (0, 42, .8), (10, 10, 9), down(), turn=(12, 0, 0), grow=.05)
for s in (1, -1):
    f.box('chest', (s * 5, 44.6, 1.8), (6, 6, 8), down(.6), turn=(6, 0, s * -24))
    f.box('chest', (s * 2.8, 42, -5.2), (6, 11, 2), GOLD, turn=(10, s * -28, s * -11), draw=breast(5 if s == 1 else 3, s == 1))
    f.box('chest', (s * 5.2, 41.6, -1.9), (6, 10, 2), GOLD, turn=(6, s * -70, s * -13), draw=breast(4 if s == 1 else 2, False, 0))
    f.box('body', (s * 2.6, 36, -4), (6, 4, 2), GOLD, turn=(-8, s * -26, s * -14), draw=plate)
    f.box('body', (s * 2.1, 33, -2.8), (5, 4, 2), GOLD, turn=(-18, s * -26, s * -18), draw=plate)
f.box('chest', (0, 41, -6), (3, 12, 3), GOLD, turn=degrees(matrix((10, 0, 0)) @ matrix((0, 45, 0))), draw=ridge)  # the keel, as a bird's breast has one
f.box('chest', (0, 47, -.6), (9, 3, 8), GOLD, turn=(12, 0, 0), grow=.1, draw=plate)
f.box('chest', (0, 49, -.2), (7, 2, 7), GOLD, turn=(12, 0, 0), draw=plate)

collar = []
for k in range(6):
    a = 60 * k
    x, z = math.sin(math.radians(a)) * 3.8, math.cos(math.radians(a)) * 3.8
    collar.append(f.sheet('chest', (x, 51.5, z), (5, 6), lambda c: lick(c, 1 if k % 2 else -1), turn=(14, a, 0), pivot=(x, 48.5, z)))

# neck: an S that carries the head before the sun
WIDE = (5, 4, 4, 4)
neck = f.chain('neck', 'chest', (0, 48, .4), [((0, 4.2, 0), (18, 0, 0)), ((0, 4.2, 0), (-4, 0, 0)), ((0, 4.2, 0), (-18, 0, 0)), ((0, 4, 0), (-22, 0, 0))],
               lambda i, b, at, step: f.box(b, at + step / 2, (WIDE[i], 6, WIDE[i]), down(.58 + .03 * i, size=3, edge=.25), grow=.02 * i))

# head: mask, beak and crown
top = f.bones[neck[-1]]['at'] + [0, 4, 0]
f.bone('head', neck[-1], top, (24, 0, 0))


def h(x, y, z):
    return top[0] + x, top[1] + y, top[2] + z


def mask(face, c):
    """The plate that covers the face: calm and light, with a bright rolled rim where the feathers come out behind it."""
    r = GOLD.ramp
    c.rect(0, 0, c.w, c.h, r[{'bottom': 2}.get(face, 4)], glow=True)
    if face in ('right', 'left'):
        c.rect(0, c.h - 2, c.w, 1, r[3], glow=True)
        c.rect(0, c.h - 1, c.w, 1, r[5], glow=True)
        c.rect(0 if face == 'right' else c.w - 1, 0, 1, c.h, r[6], glow=True)


def cheek(face, c):
    r = GOLD.ramp
    c.rect(0, 0, c.w, c.h, r[4 if face != 'bottom' else 2], glow=True)
    if face == 'front':
        c.rect(0, c.h - 1, c.w, 1, r[5], glow=True)


def beak(dim):
    """A ridge down the middle that parts light from shade."""
    def draw(face, c):
        plate(face, c, hem=False, dim=dim, gleam=False)
        if face in ('front', 'top') and c.w == 3:
            c.rect(1, 0, 1, c.h, GOLD.ramp[4], glow=True)
            c.rect(2, 0, 1, c.h, GOLD.ramp[1], glow=True)
    return draw


f.box('head', h(0, 3, 1.6), (6, 6, 5), down(.5, size=3))
f.box('head', h(0, 3.2, -1.1), (6, 6, 5), GOLD, grow=.3, draw=mask)
for s in (1, -1):
    face = matrix((0, s * -46, 0))
    f.box('head', h(s * 2.1, 2.7, -3.6), (5, 5, 2), GOLD, turn=degrees(face), draw=cheek)
    # a short slit of light close to the beak, dark only above it and at its inner corner: an eye under a brow
    f.sheet('head', h(s * 2.1, 3.3, -3.6) + face @ [s * -.1, 0, -1.12], (5, 3), lambda c: c.art(
        ['kkkkk', '..wwk'], dict(k=INK, w='#fffdf0'), glow='kw', flip=s < 0), turn=degrees(face @ matrix((0, 0, s * 22))))
    f.beam('head', h(s * .9, 4.1, -5.9), h(s * 3.4, 5.4, -2.6), 2, 1, GOLD, side=(1, 0, s), draw=lambda face, c: c.rect(0, 0, c.w, c.h, GOLD.ramp[2 if face == 'back' else 3], glow=True))  # a stern brow
# the beak: short and hooked, darker than the mask
f.box('head', h(0, 2.9, -5.3), (3, 4, 3), GOLD, turn=(-14, 0, 0), draw=beak(.4), grow=.1)
f.box('head', h(0, 2.4, -7), (3, 3, 3), GOLD, turn=(-38, 0, 0), draw=beak(.7), grow=-.1)
f.box('head', h(0, .9, -7.9), (2, 2, 2), GOLD, turn=(-8, 0, 0), draw=armour(hem=False, dim=1.4), grow=-.15)
f.box('head', h(0, .6, -5.4), (2, 1, 4), GOLD.but(lit=.2))


for k, (lean, long) in enumerate(((40, 8), (68, 9), (96, 8))):  # the burning crest streams back from under the crown
    y, z = 4.6 - k * 1.6, 3.4
    licks.append(f.sheet('head', h(0, y + long / 2, z), (6, long), lambda c: lick(c, -1), turn=(lean, 0, 0), axis='x', pivot=h(0, y, z)))


def crown(face, c):
    """A band that hugs the mask; solid points, the middle one tallest, only low ones round the back; cut out of the box."""
    r = GOLD.ramp
    c.rect(0, 0, c.w, c.h, None)
    c.art({'front': ('...w...', '...l...', '..wll..', 'w.lll.w', 'lllllll'), 'right': ('', '', '', '.w..w..w', 'lll.lll' + 'l'),
           'left': ('', '', '', 'w..w..w.', 'llll.lll'), 'back': ('', '', '', '.w...w.', 'lll.lll')}[face], dict(w=r[6], l=r[4 if face == 'front' else 3]), glow='wl')
    c.rect(0, c.h - 2, c.w, 1, r[6 if face == 'front' else 5], glow=True)
    c.rect(0, c.h - 1, c.w, 1, r[2], glow=True)


f.box('head', h(0, 8.3, .1), (7, 7, 8), GOLD, only='front back left right', draw=crown, turn=(5, 0, 0), grow=.25)

# ---------------------------------------------------------------- the sun on its back

SUN = (0, 55, 16)
R = 15
f.bone('sun', 'chest', SUN)
HEAT = Mat(['#f07414', '#ff9c26', '#ffbd36', '#ffd450', '#ffe77e', '#fff5bc'], glow=True, edge=0, soft=.35)


def ball(size):
    """A box of the sun's ball, painted as one sphere: hot heart, the limb deeper, slow clouds."""
    lo, hi = np.array(SUN) - np.array(size) / 2, np.array(SUN) + np.array(size) / 2

    def draw(face, c):
        j, i = np.mgrid[0:c.h, 0:c.w] + .5
        x, y, z = {'front': (hi[0] - i, hi[1] - j, lo[2]), 'back': (lo[0] + i, hi[1] - j, hi[2]), 'right': (hi[0], hi[1] - j, hi[2] - i),
                   'left': (lo[0], hi[1] - j, lo[2] + i), 'top': (hi[0] - i, hi[1], hi[2] - j), 'bottom': (lo[0] + i, lo[1], hi[2] - j)}[face]
        x, y, z = x - SUN[0], y - SUN[1], (z - SUN[2]) * 1.18
        t = .9 - .55 * (np.hypot(x, y) / R) ** 2.4 + .01 * y
        if face not in ('front', 'back'):  # the steps of the ball take the tone of what they lie on, the outermost that of the side view
            t = np.maximum(t, .74 - .2 * (np.hypot(z, y if face in ('right', 'left') else x) / R) ** 2 + {'top': .1, 'bottom': -.2}.get(face, .012 * y))
        if face == 'front':  # a deep limb, so that the round edge cuts clean against the wings
            far = np.hypot(x, y)
            t = np.where(far > R - 1, .05, np.where(far > R - 2.1, .22, np.where(far > R - 3.4, .4, t)))
        t = t + .1 * (t > .4) * np.sin(x * .5 + 1.4 * np.sin(y * .45 + z * .3)) * np.sin(y * .5 + 1.2 * np.sin(x * .4 - z * .4))
        c.px[:], c.lit[:] = HEAT.ink(np.broadcast_to(t, (c.h, c.w)), c.w, c.h), True
    f.box('sun', SUN, size, HEAT, draw=draw)


for size in ((30, 10, 8), (26, 16, 8), (20, 22, 8), (16, 26, 8), (10, 30, 8), (24, 8, 15), (20, 14, 15), (14, 20, 15), (8, 24, 15),
             (20, 8, 19), (14, 14, 19), (8, 20, 19), (14, 8, 22), (8, 14, 22), (8, 8, 25)):
    ball(size)


def ray(c):
    for j in range(c.h):
        half = c.w / 2 * (j + 1) / c.h
        for i in range(c.w):
            d = abs(i + .5 - c.w / 2)
            if d <= max(half, .5):
                c.set(i, j, ('#f0781a', '#ff9c26', '#ffb530', '#ffc944', '#ffdc62')[min(4, int(5 * j / c.h + (.3 if d < 1 else 0)))], glow=True)


rays = []
for a, long, wide, tilt in ((14, 10, 6, 20), (42, 15, 8, -14), (70, 17, 8, 20), (98, 12, 7, -20), (126, 13, 7, 20), (28, 7, 5, -24), (56, 8, 5, 24), (84, 7, 5, -24)):  # none on the root of the train
    for s in (1, -1):
        out = matrix((0, 0, s * a)) @ matrix((tilt, 0, 0))
        at = np.array(SUN) + out @ [0, 1, 0] * 13
        rays += [f.sheet('sun', at + [0, long / 2, 0], (w, long), ray, turn=degrees(out @ matrix((0, roll, 0))), pivot=at) for roll, w in ((0, wide), (90, 5))]


def halo(c):
    for j in range(c.h):
        for i in range(c.w):
            d = math.hypot(i + .5 - c.w / 2, j + .5 - c.h / 2) / (c.w / 2)
            if d < 1:
                c.set(i, j, '#ffe07a', glow=True, alpha=int(200 * (1 - d) ** 1.4) // 6 * 6)


glory = f.bone('glory', 'sun', SUN)
f.sheet(glory, (0, SUN[1], SUN[2] + .6), (46, 46), halo)

# ---------------------------------------------------------------- wings

wing = {}
for s, n in ((1, 'r'), (-1, 'l')):
    S, E, W, T = (s * 5, 45, 2), (s * 15.5, 48.5, 1), (s * 28, 55, 0), (s * 33.5, 57.5, 0)
    f.bone('arm_' + n, 'chest', S, (0, s * 10, 0))
    f.bone('fore_' + n, 'arm_' + n, E, (0, s * 10, 0))
    f.bone('hand_' + n, 'fore_' + n, W, (0, s * 6, 0))
    f.beam('arm_' + n, S, E, 5, 5, down(.6), side=(0, 0, 1), extra=2)
    f.beam('fore_' + n, E, W, 4, 4, down(.64), side=(0, 0, 1), extra=2)
    f.beam('hand_' + n, W, T, 3, 3, down(.68), side=(0, 0, 1), extra=1)
    # armour: lames over the shoulder, then one slim strip that tapers along the leading edge to the wrist
    for x, y, tilt, size in ((5.6, 48, 2, (4, 3, 7)), (8.8, 48.9, -10, (5, 3, 8)), (12.6, 50.2, -18, (6, 2, 7))):
        f.box('arm_' + n, (s * x, y, 1.4), size, GOLD, turn=(0, 0, s * -tilt), draw=lame(s))
    for a, b, wide, deep in ((.0, .56, 5, 3), (.5, 1.02, 4, 2)):
        lift = np.array([s * -.46, .89, -.3]) * 1.6
        f.beam('fore_' + n, lerp(E, W, a) + lift, lerp(E, W, b) + lift, wide, deep, GOLD, side=(0, 0, 1), draw=strip(s))
    wing[n] = []

    def row(bone, a, b, z, feathers, wide, lean, **art):
        for i, (angle, long) in enumerate(feathers):
            at = lerp(a, b, (i + .2) / len(feathers))
            wing[n].append(feather(bone + '_' + n, (at[0], at[1] - .5, z + i * .3), angle, long, wide, s,
                                   lambda c: plume(c, s, phase=i * .37, **{'tone': -.05 * (i % 2), 'fork': i % 2, **art}), roll=8, lean=lean))
    # loose flames: they stand on the upper edge and break the outline
    for bone, a, b, k, angle, long, wide in (('hand', W, T, .95, 32, 14, 7), ('hand', W, T, .3, 20, 16, 8), ('fore', E, W, .7, 10, 13, 7), ('fore', E, W, .38, 4, 15, 8)):
        at = np.array(lerp(a, b, k)) + matrix((0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))) @ [0, s * .4, 0]
        licks.append(feather(bone + '_' + n, (at[0], at[1], 1.4 + k), angle, long, wide, s, lambda c: lick(c, s), lean=16))
    row('hand', T, W, .3, [(62, 21), (73, 27), (84, 23), (96, 28), (109, 23), (123, 27), (137, 20)], 10, 4, notch=.52, tongues=2.2, bend=.16)
    row('fore', W, E, 1, [(148, 24), (156, 18), (164, 23), (171, 18), (177, 22)], 9, 4)
    row('arm', E, S, 1.6, [(181, 17), (184, 19), (187, 13)], 7, 4, tone=-.08)
    soft = dict(tongues=1, notch=.1, root=.9, hot=.8, cold=.42, fade=1.2, point=.7, bend=0, low=3, fork=False)
    for z, lean in ((-1.8, -1), (3.4, 7)):
        row('hand', T, W, z, [(64, 12), (82, 13), (100, 13), (118, 12), (136, 12)], 7, lean, **soft)
        row('fore', W, E, z + .4, [(148, 12), (157, 11), (166, 11), (174, 10)], 7, lean, **soft)
        for i in range(4):  # behind the shoulder lames, darker towards the body
            wing[n].append(feather('arm_' + n, (s * (14 - 2.7 * i), 50 - i, z - .4 + i * .3), 180 + 3 * i, 13 - i, 5, s, lambda c: plume(c, s, tone=-.06 - .05 * i, **soft), roll=8, lean=lean))

# ---------------------------------------------------------------- legs and the sword of light

def scutes(face, c):
    """A bird's shank: lit in front, a dark step under every other scale."""
    r = GOLD.ramp
    for j in range(c.h):
        c.rect(0, j, c.w, 1, r[{'front': 4, 'right': 3, 'left': 3}.get(face, 2) - (j % 3 == 2) - (j % 3 == 2 and face == 'front')], glow=True)


GUARD = (0, 16.5, -2.6)
f.bone('legs', 'body', (0, 31, 0))
for s, n in ((1, 'r'), (-1, 'l')):
    f.bone('leg_' + n, 'legs', (s * 3.4, 31.5, 0))
    f.beam('leg_' + n, (s * 4, 28.6, .4), (s * 3.4, 34, .6), 5, 6, down(.55))
    f.beam('leg_' + n, (s * 4, 25.4, 1.5), (s * 3.9, 30, .4), 3, 4, down(.5))
    f.beam('leg_' + n, (s * 3.5, 18.6, -2), (s * 4, 26.4, 1.5), 2, 2, GOLD, draw=scutes)
    for x, z, lean, long, wide in ((4.2, -2.7, -10, 8, 5), (5.9, .6, 4, 8, 6), (2.6, 2.6, 14, 7, 5)):
        f.sheet('leg_' + n, (s * x, 32 - long / 2, z), (wide, long), lambda c: plume(c, s, tongues=2, sink=True, hot=.62, cold=.2, low=2, root=.95), turn=(-lean, s * (70 if x > 5 else -24), s * (8 if x > 5 else 0)), pivot=(s * x, 32, z))
    f.box('leg_' + n, (s * 3.5, 18.6, -2.2), (3, 2, 3), GOLD, draw=armour(hem=False, gleam=False))
    for dx in (-1.15, 0, 1.15):  # the claws close round the guard
        x = s * 3.5 + dx
        f.beam('leg_' + n, (x, 18.8, -2), (x + dx * .3, 17.6, -4.8), 1, 2, GOLD.but(lit=.45))
        f.beam('leg_' + n, (x + dx * .3, 18.2, -4.6), (x + dx * .3, 15, -4), 1, 1, GOLD.but(lit=.22))
    f.beam('leg_' + n, (s * 3.5, 18.8, -2), (s * 3.5, 15.3, -.6), 1, 1, GOLD.but(lit=.22))
    for y, out, long in ((30.5, 34, 11), (27.4, 50, 8)):
        licks.append(feather('leg_' + n, (s * 5.2, y, .6), out, long, 5, s, lambda c: lick(c, s), lean=24))
f.bone('sword', 'legs', GUARD)


def hilt(face, c):
    """Darker than the blade: lit from above, wound with wire on the grip."""
    r = GOLD.ramp
    for j in range(c.h):
        v = 4 if face == 'top' else 1 if face == 'bottom' else (3 - j if c.h < 3 else 3 - 2 * (j % 2))
        c.rect(0, j, c.w, 1, r[v], glow=True)


def on(x, y):
    return x, GUARD[1] + y, GUARD[2]


f.box('sword', on(0, 0), (12, 2, 2), GOLD, draw=hilt)
for s in (1, -1):
    f.box('sword', on(s * 6.2, -.6), (2, 3, 2), GOLD, draw=hilt, grow=.15)
f.box('sword', on(0, 3), (2, 4, 2), GOLD, draw=hilt)
f.box('sword', on(0, 5.7), (2, 2, 2), GOLD.but(lit=.6), grow=.25)
f.bone('blade', 'sword', on(0, -1))  # on its own, so that only the light grows in the blow


def blade(face, c):
    """White heart, thin gold edges."""
    c.rect(0, 0, c.w, c.h, '#fffdf0' if c.w != 2 or face in ('right', 'left') else '#fff3b8', glow=True)
    if c.w > 2 and face not in ('top', 'bottom'):
        c.rim('#f3b23a', 'left right', glow=True)


f.box('blade', on(0, -10.5), (3, 19, 2), GOLD, draw=blade)
f.box('blade', on(0, -22), (2, 4, 2), GOLD, draw=blade, grow=-.05)
f.box('blade', on(0, -25), (1, 2, 1), GOLD, draw=blade)


def shine(c):
    for j in range(c.h):
        for i in range(c.w):
            d = math.hypot(max(0, abs(i + .5 - c.w / 2) - 1), max(0, j + 5 - c.h, 5 - j)) / 5
            if d < 1:
                c.set(i, j, '#ffe07a', glow=True, alpha=int(110 * (1 - d)) // 6 * 6)


for y in (0, 90):
    f.sheet('blade', on(0, -13), (12, 29), shine, turn=(0, y, 0))

# ---------------------------------------------------------------- train of flame feathers

train = {}
for k, turn in enumerate((-60, -40, -20, 0, 20, 40, 60)):
    out = abs(k - 3)
    size = (9 - out % 2, 11 - out)
    train[k] = f.chain(f'tail{k}_', 'body', (turn / 20 * .8, 30, 5.6 - out * .2),
                       [((0, -size[1] + .5, 0), t) for t in ((-62, 0, turn), (16, 0, 0), (12, 0, 0), (-26, 0, 0))],
                       lambda i, b, at, step: f.sheet(b, at + step / 2, size, lambda c: plume(c, 1 if turn > 0 else -1, i / 4, (i + 1) / 4, tongues=4, phase=k * .3, bend=.15, sink=True, fork=k % 2)))

for s, hand in ((1, 'right'), (-1, 'left')):
    f.item(hand, 'body', (s * 18, 33, -14), turn=(20, 0, 0), size=1.3)

# ---------------------------------------------------------------- motion

SIDES = ((1, 'r'), (-1, 'l'))
PRIMARIES = 7


def wings(a, lift, sweep, fold=0., spread=1.5, roll=0., keys=None):
    """Root first, tips last: `lift` and `sweep` give (size, phase, mid) of the beat up and to the front, for arm, forearm and hand.
    `fold`: how far the hand closes on the way up. `roll`: turns the feathers about their shafts, so that they show their planes from the side."""
    for s, n in SIDES:
        for bone, up, out in zip(('arm_', 'fore_', 'hand_'), lift, sweep):
            a.turn(bone + n, z=wave(s * up[0], up[1], mid=s * up[2]), y=wave(s * out[0], out[1], mid=s * out[2]), keys=keys)
        for i, b in enumerate(wing[n]):
            if i > 14:  # the coverts lie still
                if roll:
                    a.turn(b, y=s * (roll + 3 * (i % 3)), keys=1)
                continue
            close = fold * (PRIMARIES - i) / PRIMARIES if i < PRIMARIES else 0
            a.turn(b, z=lambda t, i=i, close=close, s=s: s * (wave(spread, -.07 * i)(t) - close * (.5 + .5 * math.sin(2 * math.pi * (t + lift[2][1] + .25)))), y=s * (roll + 2.5 * (i % 3)) if roll else 0., keys=keys)


def fire(a, times, high=.18):
    """The flames and the sun's rays: rays swell in turn, so that the light runs round the disc."""
    for i, b in enumerate(licks + collar):
        a.size(b, y=wave(high, i * .37, times=times + i % 2, mid=1), keys=times * 8)
        a.turn(b, z=wave(7, i * .29, times=times), keys=times * 8)
    for i, b in enumerate(rays):
        a.size(b, y=wave(.16, -(i // 2) / 5, times=times // 2, mid=1.02), keys=16)


def tail(a, sway, lift, mid=(0, 0, 0, 0), times=1):
    for k, chain in train.items():
        for i, b in enumerate(chain):
            a.turn(b, x=wave(lift * (.6 + .4 * i), -.13 * i - .03 * abs(k - 3), times, mid[i]), z=wave(sway * (.5 + .3 * i), -.13 * i + .06 * k, times))


a = f.anim('idle', 4)
a.move('body', y=wave(1., .02, mid=2.7)).turn('body', x=wave(1.2, .2))
a.turn('chest', x=wave(1.6, .1))
for i, b in enumerate(neck):
    a.turn(b, x=wave(1.6, -.08 * i), y=wave(1.2, .3 - .06 * i))
a.turn('head', x=wave(-3, -.14), y=wave(-3, .1))
a.turn('legs', x=wave(2.5, -.1)).turn('sword', x=wave(2, -.22))
wings(a, ((5, -.2, 5), (4, -.29, 4), (5, -.38, 3)), ((3, .05, 0), (3, -.05, 0), (3, -.15, 0)))
fire(a, 4)
for s, hand in ((1, 'right'), (-1, 'left')):
    a.move('item_' + hand, y=wave(1.2, .1 * s)).turn('item_' + hand, z=wave(4 * s, .3))
a.size(glory, *[wave(.05, 0, 2, 1.02)] * 3)
tail(a, 2.6, 3)

a = f.anim('walk', 1.6)
a.move('body', y=wave(.8, 0, mid=.6), z=wave(.6, .25)).turn('body', x=wave(1.5, .1, mid=-25))
for b, x in zip(neck, (2, 7, 7, 4)):
    a.turn(b, x=x)
a.turn('head', x=wave(1.5, .3, mid=5)).turn('legs', x=wave(4, -.1, mid=-10)).turn('sword', x=wave(3, -.25, mid=-4))
wings(a, ((8, -.25, -9), (6, -.35, -8), (8, -.45, -8)), ((4, 0, -22), (4, -.1, -14), (4, -.2, -8)), fold=5, roll=14)
tail(a, 2, 4, (6, 2, 2, 4))

a = f.anim('air', 1)
a.move('body', y=wave(2, .5, mid=1)).turn('body', x=wave(3, .3, mid=-20))
for b, x in zip(neck, (0, 5, 6, 3)):
    a.turn(b, x=wave(1.5, .1, mid=x))
a.turn('head', x=wave(2, .1, mid=6)).turn('legs', x=wave(5, .3, mid=-24)).turn('sword', x=wave(4, .15, mid=-6))
wings(a, ((30, 0, 2), (17, -.1, -3), (20, -.2, -2)), ((9, -.25, 0), (6, -.35, 0), (6, -.45, 0)), fold=16, spread=0, roll=-18)
tail(a, 2.5, 7, (10, 2, 2, 4))

# attack: it rears, wings high, then throws both wings to the front while the sword sweeps up out of the talons' grip
a = f.anim('attack', .5, loop=False)


def strike(back, hit, late=0.):
    return ease([(0, 0), (.24 + late, back), (.52 + late, hit), (.66 + late, hit * .92), (1, 0)])


a.turn('body', x=strike(9, -12)).move('body', z=strike(2, -4), y=strike(4, 2))
a.turn('chest', x=strike(6, -8)).turn('legs', x=strike(-26, 63))
a.turn('sword', x=strike(-10, 66, .03)).size('blade', *[ease([(0, 1), (.24, 1), (.5, k), (.7, k), (1, 1)]) for k in (1, 1.35, 1)])  # the light lengthens
for b, x in zip(neck, (4, 5, 5, 4)):
    a.turn(b, x=strike(x, -x))
a.turn('head', x=strike(-6, 14))
for s, n in SIDES:
    a.turn('arm_' + n, y=strike(-9 * s, 17 * s), z=strike(16 * s, 15 * s))
    a.turn('fore_' + n, y=strike(-5 * s, 6 * s, .03), z=strike(8 * s, 2 * s, .03))
    a.turn('hand_' + n, y=strike(-4 * s, 9 * s, .06), z=strike(8 * s, 6 * s, .06))
    for i, b in enumerate(wing[n]):  # the feathers turn against the throw, so that the wing stays a plane from the front
        a.turn(b, y=strike(0, s * (3 * (i % 3) - 34), .03))
for chain in train.values():
    for i, b in enumerate(chain[1:]):
        a.turn(b, x=strike(6, -9, .03 * i))
a.size('sun', *[ease([(0, 1), (.24, .92), (.54, 1.16), (1, 1)])] * 3)  # it flares with the blow
a.turn('item_right', x=strike(55, -45)).move('item_right', z=strike(2, -10), y=strike(6, 0))

# appear: a sphere of light; it opens, wings first, then the train, and the sword drops into place
a = f.anim('appear', 1.3, loop=False)


def unfold(start, frm=0., to=.6, over=0.):
    return ease([(frm, start), (to, over), (min(1, to + .2), -over * .3), (1, 0)] if over else [(frm, start), (to, 0), (1, 0)])


def grown(start, frm, to, over=1.):
    return ease([(frm, start), (to, over), (min(1, to + .16), 1), (1, 1)])


a.size('body', *[grown(.35, .1, .5, 1.05)] * 3, keys=24)
a.size('sun', *[grown(2, .12, .55)] * 3, keys=24).move('sun', y=unfold(-17, .1, .55), z=unfold(-16, .1, .55), keys=24)
for s, n in SIDES:
    a.turn('arm_' + n, y=unfold(62 * s, .15, .62, -6 * s), z=unfold(-30 * s, .15, .62, 7 * s), keys=24)
    a.turn('fore_' + n, y=unfold(60 * s, .2, .68, -5 * s), z=unfold(-46 * s, .2, .68, 6 * s), keys=24)
    a.turn('hand_' + n, y=unfold(30 * s, .25, .74, -4 * s), z=unfold(-60 * s, .25, .74, 8 * s), keys=24)
for i, b in enumerate(neck):
    a.turn(b, x=unfold((-20, -24, -24, -10)[i], .2, .66), keys=24)
a.turn('legs', x=unfold(40, .3, .7), keys=24)
for b, late in (('neck0', 0), ('legs', .16), ('arm_r', 0), ('arm_l', 0)):  # nothing sticks out of the sphere before it opens
    a.size(b, *[grown(.1, .14 + late, .52 + late / 2)] * 3, keys=24)
a.size('sword', x=grown(.05, .5, .72), y=grown(.05, .5, .82, 1.02), z=grown(.05, .5, .72), keys=24)
for chain in train.values():
    a.size(chain[0], *[grown(.1, .25, .75, 1.06)] * 3, keys=24)

for b in f.bones.values():
    b['at'][1] += UP
    for c in b['cubes']:
        c['at'][1] += UP
f.export()
