"""Darkness: the Demonic Wolf. A giant, gaunt black wolf on four legs, with four more long clawed limbs growing from its ribs
and its waist, and a tail that dissolves into the dark."""
import math

import numpy as np

from kit import Form, Mat, degrees, ease, matrix, wave


def coat(self, face, w, h, x, y, rnd):
    """Short dense fur: one calm tone, and on it single pointed locks, light along their back and dark under the tip. `flow`
    'down' (limbs, head) or 'back' (the trunk); `locks`: how much of the face they take; `silk`: the sheen along the back."""
    back = face in ('right', 'left') and self.opt.get('flow') == 'back'
    a, b = (h, w) if back else (w, h)  # across the hair, along the hair
    lean = self.opt.get('lean', .25) if face in ('right', 'left') else 0
    t, step, start = np.zeros((b, a)), 1 / len(self.ramp), -rnd.randrange(4)
    shine = step * (1.7 if face in ('right', 'left') else 1.1)  # sides get half the light
    while start < b:
        c = -rnd.randrange(4)
        while c < a:
            wide, long, first = rnd.choice((2, 2, 3)), rnd.randrange(5, 8), start + rnd.randrange(-1, 3)
            if rnd.random() < self.opt.get('locks', .42):
                for k in range(long + 1):
                    thin = max(0, k - long + 2)  # the last pixels run to a point
                    for i in range(wide):
                        u, v = c + i + round(k * lean), first + k
                        if 0 <= u < a and 0 <= v < b:
                            if k == long or i >= wide - thin:
                                t[v, u] = -step
                            elif k and (i == 0 or i == 1 and k < 4):
                                t[v, u] = shine
            c += wide + rnd.choice((1, 2, 3))
        start += 7
    if back:  # the hair runs to the back edge and a little down
        t = t.T[:, ::-1] if face == 'right' else t.T
    elif face == 'right':
        t = t[:, ::-1]
    elif face in ('top', 'bottom'):
        t = t[::-1]
    # the game lights sides at half and tops in full: even that out, and round the form from its upper edge down
    t = t + {'right': .01, 'left': .01, 'front': -.12, 'back': -.12, 'top': -.18, 'bottom': -.09}[face] + .09 * self._noise(w, h, rnd, 7)
    if face not in ('top', 'bottom') and h > 4:
        t += self.opt.get('round', .2) * (.4 - y / (h - 1))
    if face != 'top':
        return np.minimum(t, max(.05, .66 - self.lit))  # the brightest strands belong to the back
    if self.opt.get('silk'):  # long strands, brightest beside the ridge
        c = np.abs((x + .5) / w * 2 - 1)
        strand = np.array([rnd.random() for _ in range(w)]) * .5 + .5 * np.clip(.6 + 1.2 * self._noise(w, h, rnd, 5), 0, 1)
        t += self.opt['silk'] * np.clip(1.2 - np.abs(c - .45) / .4, 0, 1) * strand + .04
    return t


Mat._coat = coat

COAT = Mat(['#07070b', '#0d0e14', '#15161e', '#1e202b', '#2a2d3b', '#3d4559', '#687489', '#a0adc6'], 'coat', lit=.46, soft=0, edge=.4)
BODY = COAT.but(flow='back', lean=.2, lit=.49)
BACK = BODY.but(silk=.42)
UNDER = COAT.but(lit=.34, locks=.25)
DARK = COAT.but(lit=.34, edge=.2)  # what lies behind the head, seen from the front
PALE = COAT.but(lit=.6, edge=0, round=.1)
LEG = COAT.but(lit=.4, edge=0, locks=.4, round=.12)
LEGLIT = LEG.but(lit=.56)  # the front edge of a leg
ARM = COAT.but(lit=.47, edge=0, round=.06, locks=.42)
SHEEN = ARM.but(lit=.58, locks=.55)  # the side of an arm that looks up
PAWS = COAT.but(lit=.44, edge=.2, locks=0)
HAND = ARM.but(lit=.47, locks=.12)
VEIL = COAT.but(ramp=['#04040a', '#080913', '#0d101f', '#141a30'], edge=0, lit=.5)
SKIN = Mat(['#09080c', '#141118', '#221c26', '#352c38', '#4f4350', '#8a8291'], 'plain', lit=.4, soft=.15, contrast=.5)
CLAW = Mat(['#17151c', '#2e2b36', '#514e5c', '#827f8c', '#b5b3b9', '#e4e1dc'], 'plain', soft=.1, contrast=.5)
TOOTH = Mat(['#57493d', '#94846a', '#c9ba96', '#ece3c6', '#fffcee'], 'plain', soft=.1, contrast=.3, lit=.75)
GUM = Mat(['#14070d', '#270d17', '#431825', '#642937', '#8a444c', '#ad6a68'], 'flesh', size=3, lit=.45, soft=.2, contrast=.6)
TONGUE = Mat(['#2c0f1d', '#4b1c2e', '#6f3043', '#94485a', '#b86f78'], 'flesh', lit=.5, soft=.2, contrast=.4)
INK = '#030306'

f = Form('darkness', scale=.85, stride=2.8, look={'neck': .4, 'head': .6})
SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- helpers

def tuft(bone, middle, size, axis='x', turn=None, mat=COAT):
    """A sheet of hair ending in pointed locks of uneven length."""
    def draw(c):
        c.fill(mat)
        i = 0
        while i < c.w:
            wide = c.rnd.choice((3, 4))
            long = c.h - c.rnd.randrange(0, max(1, c.h // 3))
            for k in range(wide):
                end = long - round(abs(k - (wide - 1) / 2) * 1.7)
                c.rect(i + k, max(1, end), 1, c.h, None)
            i += wide
    f.sheet(bone, middle, size, draw, turn=turn, axis=axis)


def hem(face, c, deep=3):
    """The lower end of a piece of limb runs out in pointed locks, so that no edge shows where the next piece begins."""
    if face in ('top', 'bottom'):
        return
    x = -c.rnd.randrange(2)
    while x < c.w:
        wide, up = c.rnd.choice((2, 3, 3)), c.rnd.randrange(deep)
        for k in range(wide):
            cut = up + (k != wide // 2) * c.rnd.choice((1, 1, 2))
            if 0 <= x + k < c.w:
                c.rect(x + k, c.h - min(cut, deep), 1, deep, None)
        x += wide


def mane(bone, a, b, hang, deep, mat):
    """A row of hair along the line from a to b, its locks lying towards b and standing out towards `hang`."""
    a, b = np.array(a, float), np.array(b, float)
    along = unit(b - a)
    y = np.array(hang, float)
    y = -unit(y - (y @ along) * along)

    def draw(c):  # the left edge is at b
        c.fill(mat)
        x = c.w - 1
        while x >= 0:
            long = c.rnd.randrange(4, 7)
            for k in range(long + 1):
                high = 2 + round((c.h - 2) * min(1, k / long) * min(1, (x - k + 2) / 5)) if k < long else 2
                c.rect(x - k, high, 1, c.h, None)
            x -= long + 1
    f.sheet(bone, (a + b) / 2 - y * (deep / 2 - 1.6), (round(np.linalg.norm(b - a)), deep), draw, turn=degrees(np.stack([np.cross(y, along), y, along], 1)), axis='x')


def taper(bone, a, b, sizes, mat, side=(1, 0, 0), s=0, **more):
    """A limb from a to b in as many pieces as `sizes` (wide, deep) has, thick to thin, each with a ragged hem over the next.
    `s`: its side of the body, to shade the face that looks inwards."""
    if s:
        more['left' if s == 1 else 'right'] = mat.but(lit=mat.lit - .16)
    a, b, n = np.array(a, float), np.array(b, float), len(sizes)
    for k, (w, d) in enumerate(sizes):
        p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        f.beam(bone, q, p, w, d, mat, side=side, extra=4, grow=.05 * k, draw=hem, only='front back right left top', **more)


def fang(bone, a, b, wide=2):
    """A long canine: a stout root and a thin point."""
    a, b = np.array(a, float), np.array(b, float)
    if wide > 1:
        f.beam(bone, a + (b - a) * .45, a, wide, wide, TOOTH.but(lit=.8))
        a = a + (b - a) * .35
    f.beam(bone, b, a, 1, 1, TOOTH.but(lit=.95))


def lock(bone, a, b, wide, mat=COAT, thick=2, side=(0, 1, 0), rim=None):
    """A thick pointed lock of hair from a to b. `rim`: a line of light along the edge that `side` points to."""
    a, b, mat = np.array(a, float), np.array(b, float), mat.but(edge=0, round=-.06)

    def root(face, c, w=wide):  # no hard edge where it grows out of the coat
        if face not in ('top', 'bottom'):
            for x in range(c.w):
                c.rect(x, 0, 1, c.rnd.randrange(3), None)
        light(face, c, w)

    def light(face, c, w=wide - 2):
        if rim and face in ('front', 'back'):
            c.rect(0 if face == 'front' else c.w - 1, 0, 1, c.h, rim)
        for x in range(c.w):  # both pieces run to a point
            cut = round(abs(x - (c.w - 1) / 2) * 1.5) if face in ('front', 'back') else round((w - 1) * .75) if face in ('right', 'left') else 0
            c.rect(x, c.h - min(cut, c.h // 2), 1, cut, None)
    sides = dict(only='front back right left top')
    f.beam(bone, a + (b - a) * .7, a, wide, thick, mat, side=side, extra=1, draw=root, **sides)
    f.beam(bone, a + (b - a) * .9, a + (b - a) * .45, wide - 2, thick, mat, side=side, grow=-.06, draw=light, **sides)
    f.beam(bone, a + (b - a) * .95, a + (b - a) * .6, max(1, wide - 4), 1, mat, side=side)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def sym(s, draw):
    """The same drawing on the left half of the body, mirrored."""
    if s == 1:
        return draw

    def flipped(face, c):
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
        draw({'right': 'left', 'left': 'right'}.get(face, face), c)
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
    return flipped


def stars(**faces):
    """The few faint star points deep in the fur."""
    def draw(face, c):
        for x, y, colour in faces.get(face, ()):
            c.set(x, y, ('#5b6fa8', '#8fa6dc')[colour], glow=True)
    return draw


# ---------------------------------------------------------------- trunk

f.bone('body', None, (0, 41, 2))
f.box('body', (0, 45, 9), (9, 8, 18), BACK, turn=(4, 0, 0))
f.beam('body', (0, 42.4, 17), (0, 38.4, 0), 6, 5, UNDER)
f.bone('chest', 'body', (0, 43, 1))
f.bone('hips', 'body', (0, 43, 12))
f.bone('ribs', 'chest', (0, 46, -4))  # on its own, so that breathing does not stretch the limbs
f.box('ribs', (0, 44.4, -6), (14, 17, 19), BACK, turn=(7, 0, 0))
f.box('ribs', (0, 34, -8), (9, 8, 17), UNDER, turn=(-12, 0, 0))
f.box('chest', (0, 52.6, -8.6), (8, 5, 15), BACK, turn=(7, 0, 0))
f.box('chest', (0, 43, -16.4), (13, 16, 6), COAT, front=DARK, turn=(14, 0, 0))
f.box('chest', (0, 35, -16.4), (8, 9, 5), DARK, turn=(-16, 0, 0))
lock('chest', (0, 33, -17), (0, 23.4, -11.6), 6, UNDER.but(lit=.36), side=(1, 0, 0), thick=3)
for z, y, x in ((-17, 54.8, 2), (-9.6, 55.3, 2.4), (-2.4, 53, 2)):  # hackles: flat locks, one laid over the next
    for s, n in SIDES:
        lock('chest', (s * x, y, z), (s * (x + 1.4), y - (.6 if z < -12 else 2.6 if z < -5 else 3.6), z + 12.6), 5, BODY.but(lit=.6, locks=.55), side=(1, 0, s * -.12))
for z, y in ((8, 49.4), (12, 48.8), (16, 48.4)):  # the spine shows
    f.box('body' if z < 14 else 'hips', (0, y, z), (3, 2, 3), BACK.but(silk=0, lit=.56), turn=(4, 0, 0))


def ribs(face, c):
    """Three ribs under the skin, slanting down to the front, in the free part behind the arm."""
    if face in ('right', 'left'):
        for k in range(3):
            for y in range(2, c.h - k * 2):
                x = 1 + k * 4 + (y + 1) // 4
                for i, colour in enumerate(('#0d0e14', '#434a61' if y < 9 else '#2a2d3b', '#2a2d3b' if y < 9 else '#1e202b')):
                    c.set(x + i if face == 'right' else c.w - 1 - x - i, y, colour)


for s, n in SIDES:
    f.box('ribs', (s * 6.6, 42.6, -1), (3, 14, 15), BODY.but(locks=0), turn=(8, s * 7, s * -5), draw=ribs)
f.box('hips', (0, 43, 17.6), (11, 11, 12), BACK, turn=(12, 0, 0))
for s, n in SIDES:
    f.box('hips', (s * 4, 47.4, 18), (3, 3, 6), BODY.but(lit=.54), turn=(12, s * -12, s * -16))

# ---------------------------------------------------------------- neck and head

f.bone('neck', 'chest', (0, 46, -14))
f.beam('neck', (0, 46, -10), (0, 44, -22), 12, 15, DARK)
f.beam('neck', (0, 44.4, -20), (0, 42.6, -33), 10, 12, DARK)
f.box('neck', (0, 52, -19.4), (6, 4, 9), BACK, turn=(-3, 0, 0))
f.box('neck', (0, 49.4, -26.6), (5, 3, 8), BACK, turn=(-6, 0, 0))
for s, n in SIDES:
    f.box('neck', (s * 6, 45, -19), (3, 13, 9), BODY, front=DARK, turn=(12, s * 14, s * 10))
    f.box('neck', (s * 5.2, 43.4, -26.4), (3, 11, 8), BODY, front=DARK, turn=(8, s * 16, s * 10), draw=stars(right=[(2, 5, 0)]) if s == 1 else stars(left=[(3, 3, 1)]))
lock('neck', (0, 39, -25), (0, 29.6, -18.4), 7, DARK, side=(1, 0, 0), thick=3)
for s, n in SIDES:
    lock('neck', (s * 4, 39, -21), (s * 5.4, 29, -14.6), 6, DARK, side=(1, 0, .4 * s), thick=3)

f.bone('head', 'neck', (0, 43, -31), (-6, 0, 0))
f.box('head', (0, 43.6, -34.6), (12, 10, 11), COAT)
f.box('head', (0, 48.6, -34.4), (9, 3, 9), BACK, turn=(4, 0, 0))


def edged(face, c):
    """One light pixel along both edges of a ridge."""
    if face == 'front':
        c.rect(0, 0, 1, c.h, '#566077')
        c.rect(c.w - 1, 0, 1, c.h, '#566077')


f.beam('head', (0, 44, -45.4), (0, 49.6, -37.6), 6, 3, PALE)


def snarl(face, c):
    """The skin of the muzzle drawn up in folds, and the lip lifted off the gum."""
    if face in ('right', 'left'):
        for k in range(2):
            for x, y in ((0, 0), (1, 1), (1, 2)):
                x = 2 + 3 * k + x
                x = c.w - 1 - x if face == 'right' else x
                c.set(x, y + 1, '#090910')
                c.set(x + (-1 if face == 'right' else 1), y + 1, '#4c5a7d')
    if face != 'top' and face != 'bottom':
        c.rect(0, c.h - 2, c.w, 1, '#0a0910')
        c.rect(0, c.h - 1, c.w, 1, '#5a2937')


f.box('head', (0, 41.6, -43.5), (8, 7, 9), COAT, bottom=GUM, draw=snarl)
f.box('head', (0, 42, -50.8), (6, 6, 8), COAT, front=COAT.but(lit=.62, locks=0, round=0), bottom=GUM, draw=snarl)
f.beam('head', (0, 44.6, -54), (0, 45.6, -43.4), 4, 2, PALE, draw=edged)
f.box('head', (0, 43.8, -55), (4, 3, 2), SKIN, draw=lambda face, c: c.art(
    ['.hh.', 'k..k', '.kk.'], dict(k=INK, h='#4f4a5c')) if face == 'front' else None)


def eye(face, c):
    """A slanted hole that drinks the light, and a pale glint at its inner corner. The outer corner is on the left."""
    if face == 'front':
        c.art(['kk.....', 'kkkk...', 'kkkkk..', '.kkkP..', '..pp...'], dict(k='#000001', p='#5b6fa8', P='#dbe8ff'), glow='pP')
    elif face == 'right':
        c.art(['...', '..k', '..k'], dict(k='#000001'))


for s, n in SIDES:
    f.box('head', (s * 4.8, 44.6, -39.7), (7, 5, 3), COAT.but(lit=.6, edge=0, locks=0, round=0), turn=(0, s * -38, s * -4), draw=sym(s, eye))
    f.beam('head', (s * 1, 46.8, -43.4), (s * 7.8, 49.5, -37), 3, 3, PALE, side=(0, 1, 0), draw=lambda face, c, s=s: [c.set(0 if s == 1 else c.w - 1, y, '#566077') for y in range(c.h)] if face == ('front' if s == 1 else 'back') else None)
    f.box('head', (s * 5.2, 40.2, -34.4), (3, 7, 9), COAT.but(lit=.56), turn=(0, s * 10, 0))
    lock('head', (s * 6, 43, -36), (s * 14.6, 44.4, -23), 5, COAT.but(lit=.56), rim='#4a546b')
    lock('head', (s * 6.2, 40, -36.6), (s * 14, 37.4, -24.6), 5, COAT.but(lit=.5), rim='#434a61')
    lock('head', (s * 5.8, 37.6, -37), (s * 12.6, 31.4, -27.4), 5, COAT.but(lit=.52), rim='#4a546b')
    lock('head', (s * 4.6, 36, -37.4), (s * 9.4, 27.6, -30), 5, COAT.but(lit=.46), rim='#434a61')
    f.sheet('head', (s * 3.1, 37.7, -47.8), (12, 3), lambda c: c.art(['TtTtTtTtTtTt', 'T.t.T.t.T.t.', 'T...T.......'], dict(t='#b7a785', T='#f6f0d8')), axis='x')
    fang('head', (s * 1.9, 39.4, -52.9), (s * 2.1, 34.4, -52.1))
    root, up, open_ = np.array([s * 5, 48, -34.4]), unit((s * .3, 1, .4)), unit((s * .3, .3, -1))  # upright: laid to the side they look like the brim of a hat
    open_ = unit(open_ - open_ @ up * up)
    f.bone('ear_' + n, 'head', root, degrees(np.stack([np.cross(up, -open_), up, -open_], 1)))
    for e in (1, -1):  # two halves that lean together to the tip
        f.beam('ear_' + n, root + [e * 2.1, -1.4, 0], root + [e * .1, 10.6, 0], 3, 2, COAT.but(lit=.5, edge=0, round=0, locks=.2), grow=.06 * (e == 1), draw=lambda face, c, e=e: (
            c.rect(0 if e == 1 else 2, 0, 1, c.h, '#4a546b'), c.rect(2 if e == 1 else 0, 3, 1, c.h, '#2f2532')) if face == 'front' else None)
    f.box('ear_' + n, root + [0, 11.6, 0], (1, 3, 2), COAT.but(lit=.5, edge=0), grow=-.05)
f.box('head', (0, 38.6, -54), (3, 2, 1), TOOTH, draw=lambda face, c: c.art(['.k.', '!k!'], dict(k='#431825')) if face in ('front', 'back') else None)

f.bone('jaw', 'head', (0, 39.6, -34), (-11, 0, 0))
f.box('jaw', (0, 37.6, -38.6), (8, 5, 9), COAT, top=GUM)
f.box('jaw', (0, 37, -46.6), (5, 3, 12), COAT, top=GUM)
f.box('jaw', (0, 38.7, -44.6), (3, 1, 12), TONGUE, grow=.05, draw=lambda face, c: c.rect(1, 0, 1, c.h - 1, '#4b1c2e') if face == 'top' else None)
for s, n in SIDES:
    f.sheet('jaw', (s * 2.3, 39.4, -46), (11, 2), lambda c: c.art(['t...T...t..', 't.T.t.T.t.T'], dict(t='#b7a785', T='#f6f0d8')), axis='x')
    fang('jaw', (s * .75, 38, -51.6), (s * .8, 40.6, -52), 1)

# ---------------------------------------------------------------- limbs. Joints first: the walk is solved from them

LIMBS = {}


def limb(kind, n, parent, joints, contact=None):
    """Three bones upper, lower and end at the joints. `contact`: z of heel and toe on the ground."""
    names = [f'{kind}{part}_{n}' for part in ('', '2', '3')]
    for name, up, at in zip(names, [parent] + names, joints):
        f.bone(name, up, at)
    LIMBS[kind, n] = dict(names=names, parent=parent, joints=[np.array(j, float) for j in joints], contact=contact)
    return names


def paw(bone, x, z):
    """Four toes with claws, the middle ones in front."""
    f.box(bone, (x, 2.5, z - .2), (6, 4, 4), PAWS, turn=(-12, 0, 0))
    for i, off in enumerate((-2.7, -.9, .9, 2.7)):
        far = -4.2 if i in (1, 2) else -3
        f.box(bone, (x + off, 1.5, z + far + .4), (2, 3, 6), PAWS, turn=(0, off * -3, 0), grow=.06 * (i % 2))
        f.beam(bone, (x + off * 1.1, .9, z + far - 4.4), (x + off, 2, z + far - 1.6), 1, 1, CLAW.but(lit=.8), extra=.6)


for s, n in SIDES:
    S, E, W = (s * 7.5, 38, -14), (s * 8.6, 27.5, -6.6), (s * 8.4, 10, -10.4)
    f.bone('blade_' + n, 'chest', (s * 6, 51, -8))
    f.beam('blade_' + n, (s * 7.8, 37, -14.6), (s * 6, 54.4, -7.6), 5, 10, COAT, draw=stars(right=[(3, 6, 1), (6, 12, 0)]) if s == 1 else stars(left=[(6, 4, 0)]))
    up, low, end = limb('fore', n, 'blade_' + n, (S, E, W), (-9.4, -18.4))
    taper(up, S, E, [(7, 8), (6, 7)], LEG, s=s, front=LEGLIT)
    f.box(up, (s * 8.6, 35, -13.6), (6, 9, 8), LEG.but(lit=.46), front=LEGLIT, turn=(-24, 0, s * 6), draw=hem, only='front back right left top')
    tuft(up, (s * 8.8, 25.6, -3), (6, 8), axis='x', turn=(-24, 0, 0), mat=LEG)
    taper(low, E, W, [(6, 7), (5, 6), (4, 5)], LEG, s=s, front=LEGLIT)
    tuft(low, (s * 8.5, 19, -4.4), (4, 11), axis='x', mat=LEG)
    lock(low, (s * 8.6, 29, -5), (s * 8.8, 23, .6), 5, LEG.but(lit=.46), side=(1, 0, 0), thick=3)
    f.beam(end, (s * 8.4, 2.6, -12.4), (s * 8.4, 11, -10.2), 4, 4, LEG, front=LEGLIT, grow=.2)
    paw(end, s * 8.4, -11.4)

    H, K, A = (s * 6.5, 41, 17), (s * 8.5, 26.5, 9), (s * 8.2, 15, 22)
    up, low, end = limb('hind', n, 'hips', (H, K, A), (17.2, 8))
    taper(up, (s * 6.5, 43, 18), K, [(7, 13), (6, 9)], LEG, s=s, front=LEGLIT)
    taper(low, K, A, [(5, 7), (4, 6), (4, 5)], LEG, s=s, front=LEGLIT)
    f.box(up, (s * 8.4, 38, 16), (6, 12, 11), LEG.but(lit=.47), front=LEGLIT, turn=(-26, 0, s * 6), draw=stars(right=[(2, 4, 0)]) if s == 1 else stars(left=[(7, 3, 1), (4, 8, 0)]))
    tuft(up, (s * 8, 28, 18), (8, 12), axis='x', turn=(-34, 0, 0), mat=LEG)
    f.beam(end, (s * 8.2, 2.6, 15.4), (s * 8.2, 16.4, 22.2), 3, 4, LEG, front=LEGLIT, grow=.12)  # its upper end is the point of the hock
    f.beam(end, (s * 8.2, 12, 21), (s * 8.2, 19.2, 25), 2, 3, LEG)
    paw(end, s * 8.2, 15.4)


def hand(kind, n, s, bone, wrist, way, palm):
    """A paw grown into a hand: palm, four clawed fingers in two joints, a thumb."""
    w, d = np.array(wrist, float), unit(np.array(way) * [s, 1, 1])
    p = np.array(palm, float) * [s, 1, 1]
    p = unit(p - (p @ d) * d)
    side = np.cross(d, p) * s
    at = lambda along, down, off=0.: w + d * along + p * down + side * off
    up = {'back' if s == 1 else 'front': HAND.but(lit=.58)}
    f.beam(bone, at(8, .4), at(-1.4, 0), 6, 4, ARM, side=side, draw=hem, only='front back right left top', **{k: SHEEN for k in up})
    grip = f.bone(f'{kind}grip_{n}', bone, at(6, 0))
    tips = f.bone(f'{kind}tips_{n}', grip, at(10.6, 1.2))
    for i, off in enumerate((-2.9, -1, 1, 2.9)):
        long = (4.2, 5.2, 5, 4)[i]
        f.beam(grip, at(6 + long, 1.2, off * 1.25), at(5.4, .4, off), 2, 2, HAND, side=side, extra=1, **up)
        f.beam(tips, at(6.4 + long, 5, off * 1.35), at(6 + long, .8, off * 1.25), 2, 2, HAND, side=side, grow=.09)
        f.beam(tips, at(5 + long, 8.6, off * 1.4), at(6.4 + long, 4.6, off * 1.35), 1, 1, CLAW.but(lit=.7), side=side, extra=.6)
    f.beam(bone, at(4, 3.6, -4.4), at(2, .6, -2.6), 2, 2, HAND, side=side, extra=1)
    f.beam(bone, at(5, 6.6, -4.2), at(4, 3.4, -4.4), 1, 1, CLAW.but(lit=.7), side=side)
    return at


for s, n in SIDES:
    up_ = 'front' if s == 1 else 'back'  # the side of the upper arms that looks up
    S, E, W = (s * 8, 43, -5.5), (s * 21.4, 39.6, .4), (s * 27, 33.8, -16.6)
    up, low, end = limb('rib', n, 'chest', (S, E, W))
    taper(up, S, E, [(7, 8), (6, 7), (6, 6)], ARM, side=(0, 0, 1), **{up_: SHEEN})
    mane(up, (s * 10, 40, -4), (s * 20, 37, 0), (0, -1, .3), 6, ARM)
    taper(low, E, W, [(6, 6), (5, 6), (4, 5)], ARM, s=s, front=SHEEN)
    lock(low, (s * 21, 39.4, -2), (s * 22, 35.6, 8), 5, ARM.but(lit=.52), side=(1, 0, 0), thick=3)
    mane(low, (s * 22, 36.6, -2), (s * 26, 32.6, -13), (0, -1, .2), 6, ARM)
    at = hand('rib', n, s, end, W, (-.3, -.45, -.86), (-.3, -.9, .4))
    f.item('right' if s == 1 else 'left', end, at(7.6, 4), turn=(14, 0, 0), size=1.5)

    S, E, W = (s * 5.6, 44, 11), (s * 20, 37, 18), (s * 28, 14.4, 9)
    up, low, end = limb('waist', n, 'body', (S, E, W))
    taper(up, S, E, [(7, 7), (6, 6), (5, 6)], ARM, side=(0, 0, 1), **{up_: SHEEN})
    mane(up, (s * 9, 40.6, 13), (s * 18, 35.6, 17), (0, -1, .3), 6, ARM)
    taper(low, E, W, [(6, 6), (5, 6), (5, 5), (4, 5)], ARM, s=s, **{'right' if s == 1 else 'left': SHEEN})
    lock(low, (s * 20, 36, 17), (s * 21.4, 32, 25), 5, ARM.but(lit=.52), side=(1, 0, 0), thick=3)
    mane(low, (s * 21.6, 32, 18.4), (s * 26, 19.6, 13.4), (0, -.3, 1), 6, ARM)
    hand('waist', n, s, end, W, (.16, -.72, -.66), (-.3, -.6, .7))

# ---------------------------------------------------------------- tail

def dissolve(start, end):
    """Fur that crumbles into the dark: more and more holes from the front of the piece to its back."""
    def draw(face, c):
        q = COAT._noise(c.w, c.h, c.rnd, 1.6) + .5
        for y in range(c.h):
            for x in range(c.w):
                k = {'right': 1 - x / c.w, 'left': x / c.w, 'top': 1 - y / c.h, 'bottom': 1 - y / c.h, 'front': 0, 'back': 1}[face]
                if q[y, x] < start + (end - start) * k:
                    c.set(x, y, None)
    return draw


BEND = [(50, 0), (6, 0), (-8, 0), (-16, 0), (-18, 0), (-12, 0), (-6, 0)]
WIDE = (6, 8, 10, 9, 8, 7, 5)


def wisps(thin):
    """Strands of darkness that trail off to the back (the left edge) and let the light through."""
    def draw(c):
        y = 0
        while y < c.h:
            high, long = c.rnd.choice((1, 2, 2)), round(c.w * (1 - abs((y + .5) / c.h * 2 - 1) ** 2 * .5) * c.rnd.uniform(.55, 1))
            for x in range(c.w - long, c.w):
                k = (x - c.w + long) / long  # 0 at the tip
                for i in range(high if k > .3 else 1):
                    c.set(x, y + i, VEIL.ramp[c.rnd.choice((0, 1, 1, 2)) + (i == 0)], alpha=round(thin * (.18 + .82 * k ** .7)))
            y += high + (c.rnd.random() < .4)
    return draw


def ridge(i):
    """A broken line of light along the middle of the tail, fading before the tail dissolves."""
    def draw(face, c):
        dissolve(*((0, 0), (0, 0), (0, .25))[i])(face, c)
        if face == 'top':
            for y in range(c.h):
                for x in (c.w // 2 - 1, c.w // 2):
                    if c.rnd.random() < .8 - .2 * i:
                        c.set(x, y, ('#434a61', '#3d4559', '#2f3546')[i])
        if i == 1:
            stars(top=[(6, 3, 1), (1, 6, 0)])(face, c)
    return draw


def brush(i, b, at, step):
    w, mid = WIDE[i], at + step / 2
    if i < 5:
        f.box(b, mid, (w, w, 9), BODY.but(lean=.1, lit=.44) if i < 3 else BACK.but(lean=.1, silk=.2), grow=.04 * i, draw=ridge(i) if i < 3 else dissolve(*((0, 0), (0, 0), (0, .25), (.2, .6), (.5, .95))[i]))
    if i in (1, 2, 3):
        for s in (1, -1):
            f.box(b, mid + [s * w * .4, -.6, 1], (3, w - 2, 8), BODY, turn=(0, s * 14, 0), draw=dissolve(*((0, 0), (0, .3), (.3, .8))[i - 1]))
    if i in (2, 3, 4):
        f.box(b, mid, (w - 1, w - 1, 8), VEIL.but(veil=(.85, .75, .6)[i - 2]), draw=dissolve(*((0, .1), (.05, .3), (.3, .8))[i - 2]))
    if i > 2:
        for k, turn in enumerate(((0, 0, 0), (0, 0, 60), (0, 0, -60))):
            f.sheet(b, mid + [0, 0, 2.6], (13, w + 1), wisps((210, 190, 165, 130)[i - 3]), turn=turn, axis='x')


tail = f.chain('tail', 'hips', (0, 46, 21), [((0, 0, 7), (x, y, 0)) for x, y in BEND], brush)

# ---------------------------------------------------------------- motion: every limb is solved from where its paw should be

def placed(pose, bone, t):
    """Matrix of a bone's frame while the trunk is in `pose` at time t."""
    b = f.bones[bone]
    up = placed(pose, b['parent'], t) if b['parent'] else np.eye(4)
    turn, move = ([fn(t) for fn in pose.get((kind, bone), [lambda t: 0.] * 3)] for kind in ('turn', 'move'))
    m = np.eye(4)
    m[:3, :3] = matrix(np.array(b['turn']) + turn)
    m[:3, 3] = b['at'] - (f.bones[b['parent']]['at'] if b['parent'] else 0) + move
    return up @ m


def frame(u, n):
    return np.stack([u, n, np.cross(u, n)], 1)


def reach(limb, up, to, hold):
    """Turns of the three bones that bring the last joint to `to` and hold paw or hand in the turn `hold` (both in the world)."""
    S, E, W = limb['joints']
    at, r = f.bones[limb['parent']]['at'], up[:3, :3]
    to = r.T @ (to - up[:3, 3]) + at
    l1, l2, line = np.linalg.norm(E - S), np.linalg.norm(W - E), to - S
    d = min(max(np.linalg.norm(line), abs(l1 - l2) + .1), l1 + l2 - .02)
    line = unit(line)
    was = unit(W - S)
    pole = unit((E - S) - (E - S) @ was * was)

    def bend(v):
        """Where the elbow points: the resting direction, carried along by the shortest turn from the old line to the new one."""
        axis = np.cross(was, v)
        return pole + np.cross(axis, pole) + np.cross(axis, np.cross(axis, pole)) / (1 + was @ v)
    along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    e = S + along * line + math.sqrt(max(0, l1 * l1 - along * along)) * bend(line)
    w = S + d * line
    n0, n1 = np.cross(was, pole), np.cross(line, bend(line))
    r1 = frame(unit(e - S), n1) @ frame(unit(E - S), n0).T
    r2 = frame(unit(w - e), n1) @ frame(unit(W - E), n0).T
    return [degrees(m) for m in (r1, r1.T @ r2, r2.T @ r.T @ hold)]


def near(a, last):
    """The same turn written with the angles next to the last ones."""
    x, y, z = a
    ways = [tuple(v + 360 * round((q - v) / 360) for v, q in zip(w, last)) for w in ((x, y, z), (x + 180, 180 - y, z + 180))]
    return min(ways, key=lambda w: sum(abs(v - q) for v, q in zip(w, last)))


class Act:
    """An animation whose trunk moves are remembered, so that limbs can be solved against them."""

    def __init__(self, name, seconds, loop=True, keys=24):
        self.a, self.keys, self.pose = f.anim(name, seconds, loop, keys), keys, {}

    def _add(self, kind, bone, xyz):
        fns = [v if callable(v) else ease(v) if isinstance(v, list) else (lambda t, v=v: v) for v in xyz]
        self.pose[kind, bone] = fns
        getattr(self.a, kind)(bone, *fns)
        return self

    def turn(self, bone, x=0., y=0., z=0.):
        return self._add('turn', bone, (x, y, z))

    def move(self, bone, x=0., y=0., z=0.):
        return self._add('move', bone, (x, y, z))

    def tread_hand(self, n, step):
        """A waist hand that walks: `step` as in `plant`, but dz and lift are where its claw tips go, whatever wrist and fingers do."""
        limb, tips = LIMBS['waist', n], 'waisttips_' + n
        W, points = limb['joints'][2], []
        for b in (f.bones[k] for k in f.bones if k.startswith(tips + '~')):
            c = b['cubes'][0]
            points += [b['at'] - f.bones[tips]['at'] + matrix(b['turn']) @ (c['at'] + np.array(c['size']) * [k & 1, k >> 1 & 1, k >> 2] - b['at']) for k in range(8)]
        points = np.array(points)

        def claws(t, hold):
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = hold, W
            for b, up in (('waistgrip_' + n, limb['names'][2]), (tips, 'waistgrip_' + n)):
                k = np.eye(4)
                k[:3, :3] = matrix([fn(t) for fn in self.pose.get(('turn', b), [lambda t: 0.] * 3)])
                k[:3, 3] = f.bones[b]['at'] - f.bones[up]['at']
                m = m @ k
            now = points @ m[:3, :3].T + m[:3, 3]
            return now[:, 1].min(), now[:, 2].mean()
        home = (points + f.bones[tips]['at'])[:, 2].mean()

        def fixed(t):
            p = dict(dx=0, dz=0, lift=0, pitch=0, yaw=0, roll=0) | step(t)
            low, z = claws(t, matrix((p['pitch'], p['yaw'], p['roll'])))
            return p | dict(dz=p['dz'] + home - z, lift=p['lift'] + .1 - low)
        return self.plant('waist', n, fixed)

    def plant(self, kind, n, step):
        """`step(t)`: dict of dx, dz, lift from the resting place, and pitch, yaw, roll of the end. A paw rolls over its heel or
        toe, a hand turns in its wrist."""
        limb = LIMBS[kind, n]
        rows, last = [], [(0., 0., 0.)] * 3
        for k in range(self.keys + 1):
            t = k / self.keys
            p = dict(dx=0, dz=0, lift=0, pitch=0, yaw=0, roll=0) | step(t)
            W, ground = limb['joints'][2], limb['contact']
            pivot = np.array([W[0], 0, ground[p['pitch'] < 0]]) if ground else W
            hold = matrix((p['pitch'], p['yaw'], p['roll']))
            to = pivot + [p['dx'], p['lift'], p['dz']] + hold @ (W - pivot)
            last = [near(a, b) for a, b in zip(reach(limb, placed(self.pose, limb['parent'], t), to, hold), last)]
            rows.append(last)
        for i, bone in enumerate(limb['names']):
            self.a.turn(bone, *[lambda t, i=i, j=j: rows[round(t * self.keys)][i][j] for j in range(3)])
        return self


    def ribcage(self, x, y=1.):
        self.a.size('ribs', x, y, 1.)
        return self


def paws(a, step=lambda t: {}):
    for kind in ('fore', 'hind'):
        for s, n in SIDES:
            a.plant(kind, n, step)


# idle: planted and low, breathing hard; the head searches, the hands knead the air and now and then the ground
a = Act('idle', 5, keys=40)
a.move('body', y=wave(.7, 0, mid=0), x=wave(.5, 0)).turn('body', z=wave(.8, 0))
a.turn('chest', x=wave(1.2, .05), y=wave(1, .1)).turn('hips', x=wave(-1, .05), y=wave(-1.4, .05))
a.ribcage(wave(.025, .02, times=2, mid=1.025), wave(.012, .02, times=2, mid=1.01))
a.turn('neck', x=wave(2, -.05), y=wave(5, .02)).turn('head', x=wave(-2.4, -.12), y=wave(6, -.08), z=wave(2.4, .1))
a.turn('jaw', x=wave(2.4, .1, times=2, mid=-.8))
for s, n in SIDES:
    p = 0 if s == 1 else .5
    a.plant('rib', n, lambda t, s=s, p=p: dict(dx=wave(.6 * s, p)(t), lift=wave(1, p + .1)(t), dz=wave(1, p + .3)(t), pitch=wave(8, p)(t), roll=wave(5 * s, p + .2)(t)))
    a.turn('ribgrip_' + n, x=wave(10, p + .15, times=2)).turn('ribtips_' + n, x=wave(16, p + .05, times=2, mid=2))
    # the waist hands: one is lifted and set down again while the other one leans on its claws
    up = ease([(0, 0), (.1 + p * .9, 0), (.2 + p * .9, 1), (.32 + p * .9, 1), (.4 + p * .9, 0), (1, 0)])
    a.plant('waist', n, lambda t, s=s, up=up: dict(dx=-3 * s * up(t), lift=6 * up(t), dz=-4 * up(t), pitch=16 * up(t)))
    a.turn('waistgrip_' + n, x=lambda t, up=up: -14 * up(t)).turn('waisttips_' + n, x=lambda t, up=up: -30 * up(t))
    a.turn('blade_' + n, x=wave(1, p))
    flick = ease([(0, 0), (.62, 0), (.65, 1), (.68, -.2), (.71, .8), (.76, 0), (1, 0)] if s == 1 else [(0, 0), (.24, 0), (.27, 1), (.33, 0), (1, 0)])
    a.turn('ear_' + n, x=lambda t, g=flick: -14 * g(t), y=lambda t, g=flick, s=s: 20 * s * g(t))
paws(a)  # last: the forelegs are solved against the shoulder blades
for i, b in enumerate(tail):
    a.turn(b, x=wave(1.6, .1 - .09 * i), y=wave(3 + .8 * i, -.1 * i))

# walk: a stalk on eight limbs. Each paw is set down, carried back by the ground and swung forward low; the shoulder blades pump
STEP, HOLD = f.stride * 16 / f.scale, .6


def tread(high=6., share=1., curl=1., hold=HOLD):
    """`share`: part of the ground's way that the limb goes along with."""
    def at(u):
        u, half = u % 1, STEP * hold * share / 2
        if u < hold:
            k = u / hold
            return dict(dz=half * (2 * k - 1), pitch=curl * (-34 * max(0, (k - .62) / .38) ** 1.7 + 8 * max(0, 1 - k / .15)))
        k = (u - hold) / (1 - hold)
        e = k * k * (3 - 2 * k)
        return dict(dz=half * (1 - 2 * e), lift=high * math.sin(math.pi * k) ** .9, pitch=curl * (-34 - 34 * math.sin(math.pi * min(1, k * 1.7)) + 42 * e))
    return at


PHASE = {('hind', 'r'): 0, ('fore', 'r'): -.25, ('hind', 'l'): .5, ('fore', 'l'): .25}
a = Act('walk', 1.1)
a.move('body', y=wave(.8, .1, times=2, mid=-4.8), x=wave(1, .1)).turn('body', z=wave(2, .15))
a.turn('chest', x=wave(1.4, .3, times=2, mid=-1), y=wave(5, .1), z=wave(-1.4, .1)).turn('hips', x=wave(1.6, .05, times=2), y=wave(-6, .3), z=wave(2, .2)).move('hips', y=wave(.5, .5, times=2, mid=-.5))  # they sink as a waist hand takes the weight
for (kind, n), p in PHASE.items():
    s = 1 if n == 'r' else -1
    if kind == 'fore':
        a.turn('blade_' + n, x=wave(11, p + .22), z=wave(2 * s, p)).move('blade_' + n, y=wave(1.8, p - .05))
    go = tread(5.5 if kind == 'fore' else 6)
    a.plant(kind, n, lambda t, go=go, p=p, mid=2 if kind == 'fore' else -1: (q := go(t + p)) | dict(dz=q['dz'] + mid))
a.turn('neck', x=wave(1.8, .5, times=2, mid=-3), y=wave(-3, .1)).turn('head', x=wave(2, .4, times=2, mid=7), y=wave(-3, .02), z=wave(-1.5, .1)).turn('jaw', x=wave(2.5, .3, times=2, mid=-1))
for s, n in SIDES:
    p = .25 if s == 1 else .75
    go = tread(8, .45, .5)
    a.plant('rib', n, lambda t, s=s, p=p, go=go: (q := go(t + p)) | dict(lift=q.get('lift', 0) - 9, dz=q['dz'] - 5, dx=wave(2 * s, p)(t)))
    a.turn('ribgrip_' + n, x=wave(14, p + .3, mid=4)).turn('ribtips_' + n, x=wave(20, p + .2, mid=2))
    p = .5 if s == 1 else 0
    go = tread(8, 1., .7, .5)
    a.turn('waistgrip_' + n, x=wave(12, p + .55)).turn('waisttips_' + n, x=wave(18, p + .5, mid=-4))
    a.tread_hand(n, lambda t, p=p, go=go: go(t + p))
    a.turn('ear_' + n, x=wave(5, .1, times=2, mid=6))
for i, b in enumerate(tail):
    a.turn(b, x=wave(2, .3 - .07 * i, times=2, mid=(10, 0, -2, -2, -2, -2, -2)[i]), y=wave(6, .1 - .09 * i))

# air: an endless bound. The spine opens and closes, forelegs and hind legs reach apart and gather
a = Act('air', 1.1)
a.move('body', y=wave(2, .1, mid=6)).turn('body', x=wave(7, .3, mid=2)).turn('chest', x=wave(8, .02, mid=2)).turn('hips', x=wave(-10, .02, mid=-2))
a.turn('neck', x=wave(-5, .05, mid=4)).turn('head', x=wave(-7, 0, mid=4)).turn('jaw', x=wave(6, .2, mid=-8))
for s, n in SIDES:
    d = .04 * s
    a.turn('blade_' + n, x=wave(14, d, mid=6))
    a.turn('fore_' + n, x=wave(38, d, mid=28)).turn('fore2_' + n, x=wave(-26, d - .06, mid=16)).turn('fore3_' + n, x=wave(26, d - .1, mid=-42))
    a.turn('hind_' + n, x=wave(-38, -d, mid=-14)).turn('hind2_' + n, x=wave(26, -d - .08, mid=2)).turn('hind3_' + n, x=wave(-24, -d - .14, mid=-14))
    p = .25 * s
    q = .05 * s - .04  # the front hands reach for the landing as the spine opens, outside and below the jaw
    a.plant('rib', n, lambda t, s=s, q=q: dict(dx=wave(1.5 * s, q + .5, mid=-.5 * s)(t), lift=wave(3, q + .1, mid=-3)(t), dz=wave(8, q + .5, mid=-3)(t), pitch=wave(20, q, mid=14)(t), roll=wave(5 * s, q + .3)(t)))
    a.turn('ribgrip_' + n, x=wave(16, p - .2, mid=8)).turn('ribtips_' + n, x=wave(20, p - .25, mid=8))
    a.turn('waist_' + n, x=wave(-18, p, mid=-26), z=wave(8 * s, p + .1, mid=14 * s)).turn('waist2_' + n, x=wave(-18, p - .1, mid=-12)).turn('waist3_' + n, x=wave(-14, p - .2, mid=-20))
    a.turn('waistgrip_' + n, x=wave(14, p - .25, mid=-8)).turn('waisttips_' + n, x=wave(16, p - .3, mid=-4))
    a.turn('ear_' + n, x=wave(6, .2, mid=12))
for i, b in enumerate(tail):
    a.turn(b, x=wave(7, .1 - .09 * i, mid=(-34, -2, 4, 8, 8, 6, 4)[i]), y=wave(3, -.1 * i))

# attack: gathers itself with both front hands up, throws them out past its nose with spread claws, then drags the prey down
# and in, one hand crossing the other, while the jaws snap shut over it
a = Act('attack', .5, loop=False, keys=20)
hit = lambda up, down, late=0., rest=0.: ease([(0, rest), (.27 + late, up), (.5 + late, down), (.64 + late, down * .85), (1, rest)])
a.move('body', y=hit(-3, -4), z=hit(6, -9)).turn('body', x=hit(6, -1))
a.turn('chest', x=hit(12, -6)).turn('hips', x=hit(-6, 6))
a.turn('neck', x=ease([(0, 0), (.27, 16), (.44, 22), (.6, 3), (.7, 3), (1, 0)])).turn('head', x=ease([(0, 0), (.28, 10), (.46, 14), (.6, -5), (.7, -2), (1, 0)])).turn('jaw', x=ease([(0, 0), (.28, -30), (.47, -34), (.59, 10), (.68, 7), (1, 0)]))
for s, n in SIDES:
    a.turn('blade_' + n, x=hit(-4, 8))
    late = .03 if s == 1 else 0  # one hand crosses in front of the other
    path = lambda up, out, down, late=late: ease([(0, 0), (.27, up), (.43, out), (.62 + late, down), (.7 + late, down * .9), (1, 0)])
    dx, dy, dz = path(-1 * s, -15 * s, -25 * s), path(26, 2, -12 + 2.5 * s), path(9, -31, -16 - 3 * s)
    pitch, roll, yaw = path(62, 20, -34), path(-16 * s, 0, 14 * s), path(0, -14 * s, 26 * s)
    a.plant('rib', n, lambda t, dx=dx, dy=dy, dz=dz, pitch=pitch, roll=roll, yaw=yaw: dict(dx=dx(t), lift=dy(t), dz=dz(t), pitch=pitch(t), roll=roll(t), yaw=yaw(t)))
    a.turn('ribgrip_' + n, x=path(34, 16, -18)).turn('ribtips_' + n, x=path(30, 44, -34))
    lx, lz = hit(3 * s, 4 * s), hit(-2, 2)
    a.plant('waist', n, lambda t, lx=lx, lz=lz: dict(dx=lx(t), dz=lz(t)))
    a.turn('waisttips_' + n, x=hit(10, -14))
    a.turn('ear_' + n, x=hit(16, 10))
paws(a)  # last: the forelegs are solved against the shoulder blades
for i, b in enumerate(tail):
    a.turn(b, x=hit(-6, 7, .03 * i), y=hit(3, -4, .03 * i))

# appear: a heap of darkness on the ground, folded into itself; it stands up, throws the extra limbs open and bares its throat
a = Act('appear', 1.3, loop=False, keys=26)
rise = lambda low, over=0., t0=.16, t1=.6: ease([(0, low), (t0, low), (t1, over), (.76, over * .85), (1, 0)])
a.move('body', y=rise(-20, 1.5), z=rise(4, 0)).turn('body', z=rise(6, 0))
a.turn('chest', x=rise(-8, 8, .2, .62)).turn('hips', x=rise(10, -3))
a.turn('neck', x=rise(-9, 26, .22, .66), y=rise(26, 0, .2, .56)).turn('head', x=rise(6, 28, .26, .68), y=rise(22, 0, .2, .56)).turn('jaw', x=ease([(0, 9), (.4, 9), (.64, -30), (.8, -26), (1, 0)]))
for s, n in SIDES:
    a.turn('blade_' + n, x=rise(6, -4))
    for kind, low, over, d in (('rib', (-13 * s, -23, 8), (5 * s, 12, -3), 0), ('waist', (-15 * s, -3, -4), (5 * s, 14, -6), .05)):
        dx, dy, dz = (rise(q, v, .2 + d, .58 + d) for q, v in zip(low, over))
        pitch = rise(-20, 40, .22 + d, .62 + d)
        a.plant(kind, n, lambda t, dx=dx, dy=dy, dz=dz, pitch=pitch: dict(dx=dx(t), lift=dy(t), dz=dz(t), pitch=pitch(t)))
        a.turn(kind + 'grip_' + n, x=rise(-30, 26, .26 + d, .64 + d)).turn(kind + 'tips_' + n, x=rise(-40, 24, .28 + d, .66 + d))
    a.turn('ear_' + n, x=rise(16, -10))
paws(a)  # last: the forelegs are solved against the shoulder blades
for i, b in enumerate(tail):
    a.turn(b, x=rise((14, 0, 8, 10, 8, 4, 2)[i], 3, .16 + .03 * i, .56 + .03 * i), y=rise((30, 26, 26, 24, 24, 20, 16)[i], -5, .16 + .03 * i, .56 + .03 * i))
f.export()
