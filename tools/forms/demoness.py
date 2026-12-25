"""Demoness: the Gorgon. A calm, beautiful lady in a high-necked gown of white bones who hangs in the air; her black hair is
a crown of thick, slick serpents that end in snake heads and in rolling black-and-white eyes."""
import math

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, wave

SIDES = ((1, 'r'), (-1, 'l'))
V = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
LIGHT, BEHIND = unit((.25, 1, -.75)), unit((-.3, .8, 1))
# face: (outward, the way its picture's x runs) in the cube's own space
SHEETS = dict(front=((0, 0, -1), (-1, 0, 0)), back=((0, 0, 1), (1, 0, 0)), right=((1, 0, 0), (0, 0, -1)), left=((-1, 0, 0), (0, 0, 1)))


class Tube(Mat):
    """A long box painted as if it were round: the light falls on it from above and in front, whichever way the box lies (`m`: its
    turn as a matrix). `gloss`: a wet streak. `scales`: chevrons of a snake's skin in that
    streak, `start` px into their rhythm. `comb`: strands of hair,
    `band`: how far down they catch the light (0..1)."""

    def __init__(self, ramp, m, base=.1, light=.5, gloss=0., scales=0, start=0, comb=0., band=None, glow=False):
        super().__init__(ramp, glow=glow)
        self.m, self.base, self.light, self.gloss, self.scales, self.start, self.comb, self.band = m, base, light, gloss, scales, start, comb, band

    def paint(self, face, w, h, rnd):
        if face not in SHEETS:
            n = self.m @ V(0, 1 if face == 'top' else -1, 0)
            return self.ink(np.full((h, w), self.base + .3 * self.gloss + (0 if self.comb else .5) * self.light * max(0, n @ LIGHT)), w, h, 0)
        out, right = (self.m @ V(*v) for v in SHEETS[face])
        t = np.zeros((h, w))
        for x in range(w):
            a = ((x + .5) / w * 2 - 1) * .8
            n = out * math.cos(a) + right * math.sin(a)
            t[:, x] = (self.base + self.light * max(0, n @ LIGHT, .8 * (n @ BEHIND)) + self.gloss * max(0, n @ LIGHT) ** 7
                       + .7 * self.gloss * max(0, n @ BEHIND) ** 9)
        if self.scales:
            y, x = np.mgrid[0:h, 0:w]
            t -= .13 * (np.floor(y + self.start + abs(x - (w - 1) / 2)) % self.scales < 1) * (t > .42)
        if self.comb:
            t += [rnd.choice((-1, 0, 0, .7)) * self.comb for _ in range(w)]
        if self.band is not None:
            t += .34 * np.exp(-((np.arange(h) - self.band * h) / 1.2) ** 2)[:, None] * [rnd.choice((.6, .8, 1)) for _ in range(w)]
        return self.ink(t, w, h, 0)

    def ink(self, t, w, h, soft=0):
        self.soft = soft
        return super().ink(t, w, h)


INK_RAMP = ['#0a0b12', '#12141f', '#1c2030', '#2a3146', '#3d4863', '#5b6d8d', '#90a5c1', '#d6e3f0']
BONE_RAMP = ['#4c4346', '#7a6e6e', '#a89c98', '#cdc3ba', '#e8e0d6', '#f6f1e8', '#fffefa']
GAP = ('#3a3438', '#5c5454')  # the shadow between the bones
BONE = Mat(BONE_RAMP, 'plain', lit=.72, contrast=.4, soft=.1, edge=.8)
UNDER = Mat(['#3a3438', '#4a4346', '#5c5454', '#6f6563'], 'plain', lit=.45, contrast=.4, soft=.1, edge=.3)
SKIN = Mat(['#c9a9b8', '#e3cdd6', '#fff4f0', '#fffaf8'], 'plain', lit=.62, contrast=0, soft=0, edge=0)
HAND = SKIN.but(ramp=['#e3cdd6', '#f3e2e8', '#fffaf8', '#ffffff'])
HAIR = Mat(INK_RAMP, 'plain', lit=.25, contrast=.3, soft=0, edge=.6)
MAW = Mat(['#3a0612', '#650d1e', '#96182b', '#c13443', '#dd6a68'], 'plain', lit=.45, contrast=.5, soft=0, edge=.4)
WHITE = Mat(['#8e8da6', '#b9bccb', '#dfe2e6', '#f7f8f6'], 'plain', lit=.8, contrast=.2, soft=0, edge=.5)

f = Form('demoness', scale=.7, stride=3.4, look={'neck': .3, 'head': .7, 'crown': .4})


# ---------------------------------------------------------------- helpers

def rod(bone, a, b, wide, deep, ramp=BONE_RAMP, side=(1, 0, 0), spin=0., extra=0., grow=0., draw=None, paint=None, **tube):
    """A box from a to b, painted round."""
    a, b = V(*a), V(*b)
    m = matrix(aim(b - a, side)) @ matrix((0, spin, 0))
    tube = tube or dict(base=.42, light=.5)
    f.box(bone, (a + b) / 2, (wide, max(1, round(np.linalg.norm(b - a) + extra)), deep), paint or Tube(ramp, m, **tube), turn=degrees(m), grow=grow, draw=draw)


odd = lambda v: int((v - 1) / 2 + .6) * 2 + 1


def knob(wide, near, u):
    """The end of a long bone, two round knobs with a notch between them: how light it is `near` rows from its end and `u` px
    from its middle line (0 dark .. 6), None beside it. `wide` is odd."""
    half = wide // 2 - (near in (0, 3))
    if abs(u) > half or near < 2 and u == 0:
        return None
    if u == 0:
        return 3 if near == 2 else 5
    middle = (wide // 2 + 1) / 2 * (1 if u > 0 else -1)  # of its own knob: that is where it bulges
    return 6 if near in (1, 2) and u <= middle and u != -half else 3 if u == half or near == 0 else 5


def long_bone(c, top, low=None, start=0, room=None, dim=0):
    """Paint one long bone down the middle of a panel. `top`, `low`: how wide its ends are, None: just a shaft; beside the slim
    shaft lie lenses of shadow. `start`: rows above it that stay shadow. `room(y)`: how wide the panel is there, the rest is cut away."""
    x = c.w // 2
    for y in range(c.h):
        d, left = y - start, c.h - 1 - y
        for i in range(c.w):
            u = i - x
            v = None
            if room and abs(u) + .5 > room(y) / 2 + .6:
                c.set(i, y, None)
                continue
            if top and 0 <= d < 4:
                v = knob(top, d, u)
            elif low and left < 4:
                v = knob(low, left, u)
            shaft = (max(3, odd(room(y) - (.1 if top else .4)) - 2) if room else 3) // 2
            if v is None and d >= (1 if top else 0) and (left or not low):
                v = 6 if u == (-1 if shaft > 1 else 0) else 5 if abs(u) < shaft or u == -shaft else (4 if shaft < 2 else 3) if u == shaft else 2 if u == shaft + 1 == 2 else None
            c.set(i, y, GAP[int(abs(u) == shaft + 1 + (shaft < 2) and d > 3)] if v is None else BONE_RAMP[max(1, v - dim)])


def condyle(face, c):
    """The lower end of a long bone as a box of its own, 4 px high: its two knobs stand out from the skirt."""
    for y in range(c.h):
        for x in range(c.w):
            if face in ('front', 'back'):
                v = knob(c.w, 3 - y, x - c.w // 2)
            elif face == 'top':
                v = 5 if 0 < x < c.w - 1 else None
            else:
                v = 4 if face != 'bottom' and y in (1, 2) else None
            cleft = v is None and x == c.w // 2 and face in ('front', 'back')
            c.set(x, y, GAP[0] if cleft else None if v is None else BONE_RAMP[v])


def spline(pts, n):
    """Catmull-Rom through the points, cut into n steps of equal length."""
    p = np.array(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fine = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, 24, endpoint=False):
            fine.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.array(fine + [p[-2]])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    return np.array([[np.interp(run[-1] * k / n, run, fine[:, i]) for i in range(3)] for k in range(n + 1)])


def facing(way):
    """The frame of a head that looks along `way` with its crown up: its own -z is the gaze."""
    z = -unit(way)
    x = unit(np.cross((0, 1, 0), z))
    return np.stack([x, np.cross(z, x), z], 1)


# ---------------------------------------------------------------- body and bodice

f.bone('body', None, (0, 42, 0))
f.bone('waist', 'body', (0, 46, 0))
f.bone('chest', 'waist', (0, 51, .3))
f.box('body', (0, 43, .3), (9, 8, 8), UNDER)
f.box('waist', (0, 48.5, .2), (8, 7, 6), UNDER)
f.box('chest', (0, 53.5, .2), (11, 5, 7), UNDER, grow=-.05)
f.box('chest', (0, 58, .4), (13, 5, 7), UNDER, grow=.03)
f.box('chest', (0, 61, .6), (11, 3, 6), BONE)
f.box('chest', (0, 56, -3.3), (11, 5, 3), UNDER, turn=(-12, 0, 0))

# the ribs: a corset that runs down to a point, each pair a front piece and a flank piece
RIBS = ((60.6, 6.9, -4.3, 'chest'), (57.9, 7, -5.3, 'chest'), (55.2, 6.4, -5, 'chest'), (52.5, 5.7, -4, 'chest'), (49.8, 4.7, -3.7, 'waist'), (47.1, 4.7, -3.9, 'waist'))
for k, (y, half, z, bone) in enumerate(RIBS):
    for s, n in SIDES:
        front, corner, rear = V(s * .8, y - 2.2, z - .5), V(s * half, y + .4, z + 1.8), V(s * (half - .6), y + 1.6, 4)
        rod(bone, corner, front, 1, 2, side=(0, 0, 1), extra=.2, grow=.04 * (k % 2), base=.5, light=.45)
        rod(bone, rear, corner - V(s * .4, 0, -.5), 1, 2, side=(1, 0, 0), grow=.06 + .04 * (k % 2), base=.5, light=.45)


def keel(face, c):
    if face == 'front':
        for y in range(c.h):
            c.set(0, y, BONE_RAMP[6 if y % 3 else 4])
            c.set(1, y, BONE_RAMP[5 if y % 3 else 3])
            c.set(2, y, BONE_RAMP[4 if y % 3 else 2])


f.beam('chest', (0, 50.6, -6.3), (0, 60.8, -5.6), 3, 2, BONE, draw=keel)
f.beam('waist', (0, 43.4, -6.2), (0, 50.8, -5.6), 3, 2, BONE, draw=keel, grow=.05)


def vertebra(face, c):
    if face in ('front', 'back'):
        c.art(['aWWa', 'WWWl', 'amma'], dict(a=GAP[1], W=BONE_RAMP[6], l=BONE_RAMP[4], m=BONE_RAMP[3]))


for y, bone in ((55.5, 'chest'), (51.5, 'chest'), (47.5, 'waist')):
    f.box(bone, (0, y, 4.8), (3, 3, 2), BONE, turn=(0, 0, 0))
    f.beam(bone, (0, y - .5, 5), (0, y - 2, 7.4), 1, 1, BONE)

# the high collar: rings of vertebrae up to the chin
f.bone('neck', 'chest', (0, 62, .8))
f.box('neck', (0, 66.5, .8), (4, 11, 4), SKIN)
for y, w, g in ((62.4, 8, .1), (64.4, 6, .2), (66.4, 6, .35)):
    f.box('neck', (0, y, .9), (w, 2, w), BONE.but(lit=.74), grow=g,
          draw=lambda face, c: face not in ('top', 'bottom') and [c.set(x, y, BONE_RAMP[(6, 3)[y] - 2 * (x % 3 == 2)]) for x in range(c.w) for y in (0, 1)])

# ---------------------------------------------------------------- head

f.bone('head', 'neck', (0, 68, 1.6))
PAL = dict(w='#fff4f0', b='#8b6a72', L='#1b1019', e='#ffffff', I='#3b1f4f', u='#5a3a7a', g='#cdb0ee', h='#12141f',
           c='#ffdcdb', s='#e3cdd6', n='#ffffff', R='#8f1229', r='#b01c36', p='#d9626f', q='#f0b9bd')
FACE = ['hhhhwwwhhhh',
        'hhwwwwwwwhh',
        'hwbbwwwbbwh',
        'wbwwwwwwwbw',
        'wwLLwwwLLww',
        'wLgIwwwgILw',
        'weuIwwwuIew',
        'wwsswwwssww',
        'cwwwwnwwwwc',
        'wwwwwswwwww']


def brow(face, c):
    """The wing of the lashes runs on round the corner of the face; a soft shadow under the cheekbone gives the side a form."""
    if face == 'front':
        c.art(FACE, PAL)
    elif face in ('left', 'right'):
        c.art(['hh', 'h', '', 'b', '', 'L', 'e'], PAL, x=c.w - 1 if face == 'right' else 0)


def cheek(face, c):
    if face in ('left', 'right'):
        c.art(['', '', '', '', '', '', '', '...ss', '..s..'], PAL, flip=face == 'right')


def jaw_line(face, c):
    if face in ('left', 'right'):
        c.rim(PAL['s'], 'bottom')
    elif face == 'front' and c.w == 7:
        c.art(['qpq'], PAL, x=2)


SIDE = SKIN.but(lit=.8)
SIDES_LIT = dict(left=SIDE, right=SIDE)
# a heart: broad at the cheekbones, then step by step to a small chin; the jaw gets shorter towards the bottom, so that its line rises to the ear
f.box('head', (0, 76, -5), (11, 10, 2), SKIN, draw=brow, **SIDES_LIT)
f.box('head', (0, 76, -1.5), (11, 10, 5), SKIN, draw=cheek, **SIDES_LIT)
f.box('head', (0, 70.5, -2.9), (9, 1, 6), SKIN, **SIDES_LIT)
f.box('head', (0, 69.5, -3.4), (7, 1, 5), SKIN, draw=jaw_line, **SIDES_LIT)
f.box('head', (0, 68.5, -3.9), (5, 1, 4), SKIN, **SIDES_LIT)
f.box('head', (0, 67.5, -4.4), (3, 1, 3), SKIN, **SIDES_LIT)
f.box('head', (0, 73, -5.9), (1, 2, 1), Mat(['#ffece6'] * 3, edge=0), turn=(24, 0, 0))
f.box('head', (0, 70.6, -5.6), (3, 1, 1), Mat([PAL['r']] * 3, edge=0), draw=lambda face, c: face == 'front' and c.set(1, 0, PAL['R']))

# the slick cap of hair, parted in the middle


def cap(face, c):
    """A ring of light around the crown of the head, and combed strands."""
    if face in ('top', 'bottom'):
        return
    for x in range(c.w):
        for y in range(c.h):
            t = .16 + .05 * ((x * 5) % 3 == 0) + .45 * math.exp(-((y - 2.2 - .35 * abs(x - c.w / 2)) / 1.1) ** 2)
            c.set(x, y, INK_RAMP[int(min(.99, t) * 8)])


f.box('head', (0, 81.6, .6), (13, 4, 10), HAIR.but(lit=.4), draw=cap)
f.box('head', (0, 83.4, .8), (9, 2, 8), HAIR.but(lit=.5), draw=cap)
f.box('head', (0, 75.6, 5), (12, 12, 5), HAIR, draw=cap)
STRAND = dict(base=.2, light=.3, gloss=.45, comb=.1)
for s, n in SIDES:  # from the parting over the temples and in behind the jaw, so that the face stays free
    P = [V(s * x, y, z) for x, y, z in ((.3, 83.4, -5), (4.7, 82, -5.2), (6.9, 78, -2.6), (6.8, 72.5, 1.2), (5.4, 66, 3.6))]
    for i in range(4):
        rod('head', P[i + 1], P[i], (3, 3, 2, 2)[i], (3, 3, 3, 3)[i], INK_RAMP, side=(0, 0, 1) if i < 2 else (1, 0, 0), extra=1.4, grow=.05 * (i % 2) + .03 * (s > 0), **STRAND, band=(.9, .45, .1, None)[i])
    rod('head', (s * 6.4, 68.6, 4), (s * 6.4, 81, 3.4), 2, 5, INK_RAMP, extra=.4, **STRAND)

# ---------------------------------------------------------------- hair: a crown of serpents

f.bone('crown', 'neck', (0, 68, 1.6))
f.bone('mane', 'crown', (0, 70, 8))
# broad combed strands, each down to its own fine tip: the middle one between the shoulders, the outer ones out into the roots of the lower locks
STRANDS = (([(0, 84, 1.5), (0, 81.8, 7), (0, 74, 10.4), (0, 63, 10.8), (0, 52.5, 9.4)], (6, 6, 5, 3)),
           ([(3, 83, 1.5), (3.9, 80.8, 6.4), (4.9, 73, 9.4), (6, 65, 10), (8.2, 57.6, 11.6)], (6, 6, 5, 3)),
           ([(5, 82, 1.5), (7, 79.4, 5), (8.4, 74, 7.6), (10.6, 69.4, 9.2), (14.6, 65.4, 11)], (5, 5, 4, 2)))
for k, (pts, wide) in enumerate(STRANDS):
    for s in (1, -1) if k else (1,):
        P = [V(s * x, y, z) for x, y, z in pts]
        for i in range(4):
            rod('mane' if i == 3 else 'crown', P[i + 1], P[i], wide[i], 3, INK_RAMP, extra=1.6, grow=.08 * i + .1 * (k == 1) + .02 * (s > 0),
                base=.22, light=.34, gloss=.4, comb=.1, band=(None, .35 + .15 * k, None, None)[i])

# name: (its curve on the right hand side, segments, what it ends in)
SHAPES = {
    'c': ([(0, 80, 5), (0, 85.5, 6.8), (0, 89.4, 5), (0, 90, 1)], 6, 'eye'),
    '1': ([(4.5, 80, 3.6), (8.4, 86.8, 6), (12.5, 90.6, 6), (16.6, 91, 2.6), (18, 88, -2.4)], 9, 'snake'),
    '2': ([(6, 78, 4), (13, 82, 7.6), (21, 87, 8.6), (28, 88.6, 6), (32.4, 87, 1)], 8, 'eye'),
    '3': ([(6, 74, 4), (15, 73, 8.4), (25, 70.6, 10), (34, 71, 7.8), (40, 73.4, 2.4)], 8, 'snake'),
    '4': ([(6, 70, 4.6), (13, 64, 9.6), (21, 56, 11.4), (30, 52, 9.2), (36.4, 53.2, 3.6)], 9, 'eye'),
    '5': ([(5.4, 66, 6), (9.4, 56, 11.4), (12, 45.6, 13.6), (17.6, 35, 13.4), (25, 31, 9.6), (30, 34, 3.6)], 11, 'snake'),
}
GAZE = {'c': (0, -.12, -1), '1': (.3, -.3, -1), '2': (.65, -.1, -1), '3': (.55, .1, -1), '4': (.68, .05, -1), '5': (.5, .2, -1)}
rest, KIND, OUT, FRAME = {}, {}, {}, {}


def snake_head(bone, jaw, tongue, k):
    """A viper's head in its own frame: neck at (0, 0, 0), gaze along -z; `k`: where it sits."""
    slick = HAIR.but(lit=.36, edge=1.2)
    a = V(*k)
    look = Mat(['#eef2ee'] * 3, edge=0)

    def gum(face, c):
        if face == 'top':
            c.rim(INK_RAMP[3], 'left right')
            c.rim('#f4f1ea', 'bottom')
            c.rect(c.w // 2, 0, 1, c.h, '#6d0f22')

    def slit(face, c):
        if face in ('left', 'right', 'front'):
            c.rect(0 if face == 'left' else c.w - 1 if face == 'right' else 0 if side > 0 else 1, 0, 1, 2, '#08080d')

    def skull(face, c):
        if face == 'top':
            for y, row in enumerate(('..hh.hh..', '.hssssshh', '.s.hhh.s.', '...hsh...', '....h....')):
                for x, ch in enumerate(row[:c.w]):
                    if ch != '.':
                        c.set(x, y, INK_RAMP[6 if ch == 'h' else 4])
    f.box(bone, a + (0, .6, -2.4), (8, 4, 5), slick, top=HAIR.but(lit=.62, edge=1), draw=skull)
    f.box(bone, a + (0, .9, -6), (6, 3, 5), slick, top=HAIR.but(lit=.66, edge=1), bottom=MAW, turn=(6, 0, 0))
    f.box(bone, a + (0, .6, -8.6), (4, 2, 3), slick, top=HAIR.but(lit=.6), bottom=MAW, turn=(10, 0, 0))
    f.box(bone, a + (0, -1.4, -3.6), (5, 3, 3), MAW, grow=-.1)
    f.box(jaw, a + (0, -2.6, -5.4), (5, 1, 7), HAIR.but(lit=.55), top=MAW.but(lit=.6), draw=gum)
    for s in (1, -1):
        f.box(bone, a + (s * 1.6, -1.6, -8.8), (1, 3, 1), WHITE)
        side = s
        f.box(bone, a + (s * 2.5, 1.7, -7.8), (2, 2, 2), look, draw=slit)
        f.box(bone, a + (s * 2.7, 2.9, -6.2), (2, 1, 5), slick.but(lit=.55), turn=(6, 0, s * 12))
    red = Mat(['#7d1026', '#b51f35', '#e0485a'], lit=.6, edge=0)
    f.beam(tongue, a + (0, -1.8, -5), a + (0, -2.4, -11), 1, 1, red)
    f.sheet(tongue, a + (0, -2.9, -12.4), (5, 4), lambda c: c.art(['..P..', '.pPp.', 'p...p', 'p...p'], dict(p='#b51f35', P='#e0485a')), turn=(-20, 0, 0), axis='y')


def eye(bone, ball, k):
    """A round rolling eye: a pixel ball of 9 with a proud black pupil, in a slick cup and under one curved lid."""
    a = V(*k) + (0, 0, -3)
    pal = dict(k='#06060b', g='#ffffff', o='#8a90a6', q='#d3def2')

    def rounded(face, c):
        """White that falls off towards the rim of the ball, a little sooner below."""
        for y in range(c.h):
            for x in range(c.w):
                far = math.hypot(x - (c.w - 1) / 2, y - (c.h - 1) / 2) + .3 * (y > c.h / 2)
                c.set(x, y, '#f7f8f6' if far < 3.2 else '#dde0e8' if far < 4 else '#b3b8cc')

    def pupil(face, c):
        rounded(face, c)
        if face == 'front':
            c.art(['!kkk!', 'kgkkk', 'kkkkk', 'kkkkk', '!kkk!'], pal, glow='g')
        elif face != 'back':  # the black runs on over the edge: seen from the side it is still a pupil
            if face in ('left', 'right'):
                front = [(0 if face == 'left' else c.w - 1, y) for y in range(c.h)]
            else:
                front = [(x, c.h - 1) for x in range(c.w)]
            for k, (x, y) in enumerate(front):
                c.set(x, y, None if k in (0, 4) else pal['k'])

    def shine(face, c):
        rounded(face, c)
        if face == 'front':
            c.art(['', '.o...o.', '', '', '', '.o...o.', '..qqq.'], pal, glow='q')
    for size, draw in (((5, 5, 9), pupil), ((7, 7, 7), shine), ((9, 5, 5), rounded), ((5, 9, 5), rounded)):
        f.box(ball, a, size, WHITE, draw=draw)
    for size in ((9, 5, 4), (7, 7, 4), (5, 9, 4)):
        f.box(bone, a + (0, 0, 3), size, HAIR.but(lit=.36, edge=1.2), grow=.3 + .02 * size[0])
    lid = HAIR.but(lit=.5, edge=1.2)
    f.box(bone, a + (0, 3.7, -.3), (7, 1, 7), lid, turn=(-16, 0, 0), grow=.3)
    f.box(bone, a + (0, 4.8, .1), (5, 1, 6), lid, turn=(-16, 0, 0), grow=.3)


BENT = {'1l': (1, -2.4, 0), '2l': (1.6, 1.2, -1), '3l': (-1.4, -1.6, 0), '4l': (1.4, .4, -1), '5l': (2, -.8, -1)}  # the left side is no mirror
for name, (pts, segs, kind) in SHAPES.items():
    for s, n in SIDES if name != 'c' else ((1, ''),):
        me = name + n
        P = spline([(s * x, y, z) for x, y, z in pts], segs)
        P = P + np.linspace(0, 1, segs + 1)[:, None] * V(*BENT.get(me, (0, 0, 0))) * (s, 1, 1)
        rest[me], KIND[me], OUT[me] = P, kind, s
        last, run = 'crown', 0
        flat = V(1, 0, 0) if name in 'c5' else V(0, 0, 1)
        for i in range(segs):
            last = f.bone(f'{me}_{i}', last, P[i])
            # always 6 px wide, so that the wet streak runs on; the body itself thins out evenly from 7 to 5
            rod(last, P[i], P[i + 1], 6, 6, INK_RAMP, side=flat, extra=1.4 if i else .6, grow=.5 - i / (segs - 1) + .02 * (i % 2), base=.1, light=.3, gloss=.5, scales=4, start=run)
            run += round(np.linalg.norm(P[i + 1] - P[i]))
        gaze = V(*GAZE[name]) * (s, 1, 1)
        FRAME[me] = facing(gaze)
        f.bone(me + '_h', last, P[-1])
        f.bone(me + '_H', me + '_h', P[-1], degrees(FRAME[me]))
        if kind == 'eye':
            eye(me + '_H', f.bone(me + '_b', me + '_H', P[-1] + (0, 0, -3)), P[-1])
        else:
            snake_head(me + '_H', f.bone(me + '_j', me + '_H', P[-1] + (0, -1.6, -2), (-24, 0, 0)), f.bone(me + '_t', me + '_j', P[-1] + (0, -1.8, -4)), P[-1])

# ---------------------------------------------------------------- the skirt of long bones

N = 10


def hem(a, y):
    """A point on the skirt at angle `a` (0 = front) and height `y`: slim to the knees, then a bell with a short train."""
    r = np.interp(y, (0, 1, 9, 23, 37, 47), (18, 17.4, 12.1, 9.9, 7.9, 4.6))
    back = max(0, -math.cos(a)) * np.interp(y, (0, 9, 23, 37), (6.4, 3.6, 1, 0))
    return V(math.sin(a) * r, y, -math.cos(a) * (r + back) * .94 + .3)


def along(a, y, h=math.pi / N):
    """How wide a piece of the skirt is that reaches from angle a - h to a + h, and the way it runs."""
    d = hem(a + h, y) - hem(a - h, y)
    return np.linalg.norm(d), unit(d)


ROWS = (46, 26.5, 9.8, .9)  # thigh bones, shin bones, a hem of finger bones
for y, w, h in ((29, 8, 24), (12.6, 13, 9)):  # what is seen between the bones is dark, not the grass behind her
    f.box('body', (0, y, .8), (w, h, w), UNDER.but(lit=.15))
gown = []
for k in range(N):
    a = 2 * math.pi * k / N
    out = V(math.sin(a), 0, -math.cos(a))
    P = [hem(a, y + d * (k % 2)) for y, d in zip(ROWS, (0, -3, -2, 0))]  # every second bone is longer: the joints make no hoop
    chain = []
    for i, (over, above, under) in enumerate(((.7, -.6, .2), (.4, .3, .8))):  # above: rows of shadow under the row over it
        chain.append(f.bone(f'gown{k}_{i}', chain[-1] if chain else 'body', P[i]))
        up, run = unit(P[i] - P[i + 1]), along(a, P[i + 1][1])[1]
        hi, lo = P[i] + out * over + up * above, P[i + 1] + out * over - up * under
        grown = 1 + over / 10
        top, low = along(a, hi[1])[0] * grown, along(a, lo[1])[0] * grown
        f.beam(chain[-1], lo, hi, max(odd(top), odd(low)), 1, BONE, side=run, only='front back', grow=.05 * (k % 2),
               draw=lambda face, c: long_bone(c, odd(top) if i else None, None, i, lambda y: top + (low - top) * (y + .5) / c.h, 2 * (face == 'back')))
        f.beam(chain[-1], lo + out * .6, lo + out * .6 + up * 4, odd(low - .3), 2, BONE, side=run, draw=condyle, grow=.05 * (k % 2))
    chain.append(f.bone(f'gown{k}_2', chain[-1], P[2]))
    for j in (-.25, .25):  # two finger bones, real boxes, so that they have a side when seen edge-on
        b = a + j * 2 * math.pi / N
        hi, lo = hem(b, P[2][1] + 1.4), hem(b, ROWS[3])
        f.beam(chain[2], lo, hi, max(5, odd(along(b, ROWS[3], math.pi / N / 2)[0])), 2, BONE.but(edge=.3), side=along(b, 4)[1], grow=.06 * (j > 0),
               draw=lambda face, c: face in ('front', 'back') and long_bone(c, 5, c.w, 1, None, 2 * (face == 'back')))
    gown.append((a, chain))
for k in range(10):  # the belt
    a = 2 * math.pi * (k + .5) / 10
    f.box('body', hem(a, 46.2) + V(math.sin(a), 0, -math.cos(a)) * 1.5, (4, 2, 2), BONE, turn=(0, -math.degrees(a), 0), grow=.05 * (k % 2),
          draw=lambda face, c: face in ('front', 'back') and c.art(['WWWa', 'lWma'], dict(W=BONE_RAMP[6], l=BONE_RAMP[4], m=BONE_RAMP[3], a=GAP[1])))

# ---------------------------------------------------------------- arms: sleeves of long bones, bare white hands

ARM = {'r': [(8, 59, .8), (13.4, 48.6, 1.8), (18.6, 53, -4), (20.2, 56.8, -5)], 'l': [(-8, 59, .8), (-13, 48.4, 2.8), (-16.8, 41.4, -4.4), (-18.8, 37.8, -6)]}
PALM = {'r': V(.85, 0, -.5), 'l': V(1, 0, .1)}  # the way the knuckles run
for s, n in SIDES:
    sh, el, wr, palm = (V(*p) for p in ARM[n])
    f.bone('arm_' + n, 'chest', sh)
    way = unit(el - sh)
    for i, (w, h, d) in enumerate(((6, 3, 7), (6, 3, 6), (5, 3, 5))):  # shoulder plates, one over the other
        f.box('arm_' + n, sh + way * (i * 2.6 - .4) + V(s * (.4 - .2 * i), .6, 0), (w, h, d), BONE.but(lit=.86 - .05 * i), turn=(0, 0, s * (24 + 6 * i)), grow=.1 * (2 - i),
              draw=lambda face, c: face not in ('top', 'bottom') and c.rim(BONE_RAMP[2], 'bottom'))

    def sleeve(face, c):
        """Two slim bones side by side, joined at both ends."""
        if face not in ('top', 'bottom'):
            for y in range(c.h):
                for x in range(4):
                    c.set(x, y, GAP[0] if x == 2 and 2 < y < c.h - 3 else BONE_RAMP[(5, 6, 5, 4)[x] - (y == 2 or y == c.h - 3)])
    f.beam('arm_' + n, el, sh, 4, 4, UNDER, extra=1, draw=sleeve)
    f.bone('fore_' + n, 'arm_' + n, el)
    f.beam('fore_' + n, wr, el, 4, 4, UNDER, extra=1.4, draw=sleeve, grow=-.1)
    f.bone('hand_' + n, 'fore_' + n, wr)
    d = unit(palm - wr)
    across = unit(np.cross(d, np.cross(PALM[n], d)))

    def bracelet(face, c):
        """The sleeve ends in a ring of vertebrae."""
        if face not in ('top', 'bottom'):
            c.art(['WWaW', 'lmal'], dict(W=BONE_RAMP[6], l=BONE_RAMP[4], m=BONE_RAMP[3], a=GAP[1]))
    f.beam('hand_' + n, wr - d * 1.2, wr + d * .8, 4, 4, BONE, side=across, draw=bracelet, grow=.4)
    f.beam('hand_' + n, wr, palm, 4, 2, HAND, side=across)
    for q in range(5):  # four slender fingers and the thumb
        if q < 4:
            root, long = palm + across * (q - 1.5) * 1.02 - d * .4, (3, 3.4, 3.2, 2.6)[q if s == 1 else 3 - q]
            go = unit(d + across * (q - 1.5) * .13 + V(0, .1, 0))
            curl = (0, .2, .7, 1.1)[q if s == 1 else 3 - q]  # the last two fingers are bent, as in a dance
            bend = unit(go + (V(-.3, 0, -1) * curl if s == 1 else (V(0, -.6, 0), V(0, -.5, 0), V(-.1, -.2, 0), V(-.35, .5, -.3))[3 - q]))
        else:
            root, long = wr + d * 1.2 - across * 1.6 * s, 2.4
            go = unit(d * .7 - across * s + V(0, .1, 0))
            bend = unit(go + d)
        f.beam('hand_' + n, root + go * long, root, 1, 1, HAND, extra=.5)
        f.beam('hand_' + n, root + go * long + bend * long, root + go * long, 1, 1, HAND.but(lit=.9), extra=.3, grow=-.06)
    f.item('right' if s == 1 else 'left', 'hand_' + n, palm, turn=(40 if s == 1 else 10, 0, 0), size=1.3)

# ---------------------------------------------------------------- motion: poses are given as curves, the turns are solved from them

SEGS = {n: len(p) - 1 for n, p in rest.items()}
ROWS_OF = {n: [f'{n}_{i}' for i in range(k)] for n, k in SEGS.items()}
STILL = [(0., 0., 0.)] * 12


def solve(points, target):
    """Turns of a chain of bones (unturned at rest, joints at `points`) that lay it along the directions of `target`."""
    turns, last = [], np.eye(3)
    for a, b, c, d in zip(points, points[1:], target, target[1:]):
        now, to = last @ unit(b - a), unit(d - c)
        axis, cos = np.cross(now, to), float(now @ to)
        k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        full = (np.eye(3) + k + k @ k / (1 + cos)) @ last
        turns.append(degrees(last.T @ full))
        last = full
    return turns


def head(n, turns, frame=None):
    """The turn that points a head along `frame`, whatever the lock below it does."""
    m = np.eye(3)
    for t in turns:
        m = m @ matrix(t)
    return degrees(m.T @ (FRAME[n] if frame is None else frame) @ FRAME[n].T)


def lay(n, *points, gaze=None):
    """A lock along a new curve (the first point is its root), its head looking along `gaze`: turns of all bones and the head."""
    turns = solve(rest[n], spline([rest[n][0], *points], SEGS[n]))
    return turns + [head(n, turns, None if gaze is None else facing(gaze))]


def blow(n, push):
    """The lock at rest, dragged along `push` the more the farther from its root; the head keeps its gaze."""
    P = rest[n]
    s = np.arange(len(P))[:, None] * np.linalg.norm(P[1] - P[0])
    turns = solve(P, P + s * V(*push))
    return turns + [head(n, turns)]


FAN = {'c': 0, '1': .06, '2': .07, '3': -.02, '4': -.08, '5': -.08}  # a dragged crown stays open: no head may run into the next


def reach(n, elbow, wrist, palm):
    return solve([V(*p) for p in ARM[n]], [V(*ARM[n][0]), V(*elbow), V(*wrist), V(*palm)])


assert max(abs(v) for n in rest for t in blow(n, (0, 0, 0)) for v in t) < .01, 'rest must solve to rest'


def roll(own, much):
    """An eye that wanders a little and once per loop rolls all the way round. Returns its x and y turn."""
    def at(t, c):
        u = ((t - own) % 1) / .45
        if u >= 1:
            return 0
        a = 2 * math.pi * (u * u * (3 - 2 * u)) + own * 9
        return much * math.sin(math.pi * u) ** .6 * (math.sin(a) if c else .8 * math.cos(a))
    return (lambda t: at(t, 0)), (lambda t: at(t, 1))


def swim(a, size=1., times=1, pose=None, lag=.1, look=7., rolls=26., jaw=0.):
    """Every lock swims like a snake: a wave that runs from the root to the tip, each lock in its own time. The heads stay calm
    and look about; the eyes roll, the tongues flick."""
    for k, (n, row) in enumerate(ROWS_OF.items()):
        e, own, s = pose(n) if pose else STILL, .37 * k % 1, OUT[n]
        waves = []
        for i, b in enumerate(row):
            w = size * (1.4 + .8 * i)
            if n[0] in 'c5':
                fns = wave(w, own - lag * i, times, e[i][0]), wave(w * .3, own, times, e[i][1]), wave(w * .6, own + .3 - lag * i, times, e[i][2])
            else:
                fns = wave(w * .3, own, times, e[i][0]), wave(w * .8 * s, own + .27 - lag * i, times, e[i][1]), wave(w * s, own - lag * i, times, e[i][2])
            waves.append(fns)
            a.turn(b, *fns)
        about = wave(look, own + .4, times), wave(look * 1.6, own + .1, times)

        def steady(c, waves=waves, about=about, n=n, e=e):
            def at(t):
                m = np.eye(3)
                for i, fns in enumerate(waves):
                    m = m @ matrix([g(t) for g in fns])
                want = np.eye(3)
                for turn in e[:len(waves) + 1]:
                    want = want @ matrix(turn)
                return degrees(m.T @ matrix((about[0](t), about[1](t), 0)) @ want)[c]
            return at
        a.turn(n + '_h', *[steady(c) for c in range(3)])
        if KIND[n] == 'eye':
            x, y = roll(own, rolls)
            a.turn(n + '_b', x=x, y=y, keys=24)
        else:
            a.turn(n + '_j', x=wave(5, own, times * 2, -3 + jaw))
            flick = lambda t, own=own: max(0, math.sin(2 * math.pi * (t * 3 * times + own))) ** 3
            a.size(n + '_t', z=lambda t, g=flick: .8 + .35 * g(t), keys=24).turn(n + '_t', x=lambda t, g=flick: -10 + 22 * g(t), keys=24)


def billow(a, size=1., times=1, open_=0., back=0., curl=0.):
    """The skirt: a slow wave runs around it and down it. `open_`: flares it, `back`: how far it trails, `curl`: more of that further down."""
    for ang, chain in gown:
        ox, oz = math.sin(ang), -math.cos(ang)
        for i, b in enumerate(chain):
            swing = wave(size * (.7, 1.9, 3.2)[i], ang / math.tau - .13 * i, times, open_)
            a.turn(b, x=lambda t, g=swing, i=i: -oz * g(t) - back - curl * i, z=lambda t, g=swing: ox * g(t))


def key(a, bones, poses, lag=0., keys=20):
    """Bones through whole poses: [(time, turns of all bones)], every bone `lag` later than the one before; from rest to rest."""
    for i, b in enumerate(bones):
        late = lambda t: t if t in (0, 1) else min(.97, t + lag * i)
        a.turn(b, *[ease([(late(t), turns[i][c]) for t, turns in poses]) for c in range(3)], keys=keys)


def arm(n):
    return ['arm_' + n, 'fore_' + n, 'hand_' + n]


def drift(a, size=1., times=1, pose=None):
    for s, n in SIDES:
        e = pose[n] if pose else STILL
        for i, b in enumerate(arm(n)):
            w, own = size * (1.6, 2.6, 5)[i], .2 + .3 * (s < 0) - .09 * i
            a.turn(b, x=wave(w, own, times, e[i][0]), y=wave(w * .4, own + .2, times, e[i][1]), z=wave(w * .7 * s, own + .1, times, e[i][2]))


# idle: she hangs in the air and breathes, the serpents swim, the hem stirs
a = f.anim('idle', 6)
a.move('body', y=wave(.9, 0, mid=1.5)).turn('body', x=wave(.7, .1), z=wave(.8, .3))
a.turn('waist', x=wave(1, .2), y=wave(1.6, .05)).turn('chest', x=wave(1.3, .12, times=2), y=wave(1.4, 0)).size('chest', *[wave(.01, .1, times=2, mid=1.01)] * 3)
a.turn('neck', x=wave(1.2, .15), y=wave(2, .3)).turn('head', x=wave(1.8, .05, mid=-1), y=wave(3.4, .22), z=wave(2.6, .45)).turn('crown', x=wave(1.2, .2), z=wave(1.2, .6))
swim(a)
billow(a)
drift(a)

# walk: she glides, leaning into it; everything loose trails behind
a = f.anim('walk', 2, keys=12)
a.move('body', y=wave(.7, 0, mid=2.1)).turn('body', x=wave(1.4, .2, mid=-9), y=wave(2.4, .1), z=wave(1.6, .3))
a.turn('waist', x=wave(1, .1, mid=2), y=wave(-2, .06)).turn('chest', x=wave(1, 0, mid=3), y=wave(-2.4, .02)).turn('neck', x=wave(1, .1, mid=3), y=wave(1.6, 0)).turn('head', x=wave(1.2, .05, mid=4), z=wave(1.6, .3))
a.turn('crown', x=4)
swim(a, .8, pose=lambda n: blow(n, (.04 * OUT[n], FAN[n[0]] - .02, .5)), look=3, rolls=12)
billow(a, 1.2, back=2.6, curl=2, open_=0)
drift(a, .9, pose={'r': reach('r', (13.4, 49, 4), (18.8, 48.6, -3.2), (20.4, 52, -4.6)), 'l': reach('l', (-12.6, 49, 5), (-17.2, 43, -.4), (-19, 39, -1.6))})

# air: the skirt closes and trails, arms and serpents spread as if under water
a = f.anim('air', 2.4, keys=16)
a.move('body', y=wave(1.4, .1, mid=1.6)).turn('body', x=wave(2.4, 0, mid=-18), z=wave(1.8, .2)).turn('waist', x=wave(2, .92, mid=4)).turn('chest', x=wave(2.2, .85, mid=5))
a.turn('neck', x=wave(1.4, .8, mid=4)).turn('head', x=wave(1.6, .75, mid=5), z=wave(2, .3)).turn('crown', x=wave(2, .7, mid=4))
swim(a, 1.3, pose=lambda n: blow(n, (.1 * OUT[n], FAN[n[0]] + .27, .4)), look=4, rolls=14, jaw=-6)
billow(a, 1.5, open_=-2.5, back=2, curl=4)
drift(a, 1.3, pose={'r': reach('r', (14.6, 54, 4.6), (22.6, 57.4, .6), (26, 60, -.4)), 'l': reach('l', (-14.6, 53, 4.6), (-23, 54, 1.4), (-27, 55, .8))})


# attack: the serpents rear up behind her like cobras, then all of them strike forward with open jaws
def posed(n, middle, paths, gaze):
    """A lock in the pose of its pair: the middle one along `middle`, the others along `paths`, each about as long as the lock
    itself, so that its head ends where the path does and the heads keep clear of one another."""
    s, k = OUT[n], int(n[0]) - 1 if n != 'c' else None
    if k is None:
        return lay(n, *middle, gaze=(0, -.3, -1))
    return lay(n, *((x * s, y, z) for x, y, z in paths[k]), gaze=(-s * gaze[k][0], gaze[k][1], -1))


def rear(n):
    return posed(n, ((0, 87, 9), (0, 93, 9), (0, 96, 4)),
                 (((8, 87, 8), (12, 95, 9), (12.5, 97, 3)), ((14, 81, 12), (25, 88, 14), (26, 91.6, 7)), ((17, 72, 13), (30, 75, 15), (32, 80, 7)),
                  ((16, 62, 14), (29, 60, 17), (33, 65, 8)), ((12, 53, 15), (22, 42, 20), (30, 43, 14), (30, 49, 6))),
                 ((.1, -.1), (.2, 0), (.3, .1), (.3, .2), (.2, .3)))


def strike(n):
    """An open ring of heads around her face, so that it stays in the middle."""
    return posed(n, ((0, 88, 7), (0, 94, 5), (0, 95, -3)),
                 (((10, 92, 6), (19, 100, 2), (23, 101, -9)), ((17, 83, 6), (31, 86, -3), (34, 85, -17)), ((18, 73.5, 5), (32, 73, -4), (35, 71, -17)),
                  ((15, 62, 9), (27, 53, 2), (31, 49, -13)), ((14, 50, 13), (25, 36, 7), (29, 30, -16))),
                 ((.1, -.05), (.2, .05), (.2, .15), (.2, .2), (.2, .3)))


hit = lambda up, down, late=0.: ease([(0, 0), (.27 + late, up), (.5 + late, down), (.66 + late, down * .85), (1, 0)])
a = f.anim('attack', .5, loop=False)
a.move('body', y=hit(3, 1), z=hit(3, -4)).turn('body', x=hit(8, -12)).turn('waist', x=hit(5, -7)).turn('chest', x=hit(7, -8)).turn('neck', x=hit(4, 6)).turn('head', x=hit(6, 10)).turn('crown', x=hit(4, 14))
for k, (n, row) in enumerate(ROWS_OF.items()):
    up, down, late = rear(n), strike(n), .006 * (k % 5)
    key(a, row + [n + '_h'], [(0, STILL), (.25 + late, up), (.49 + late, down), (.63 + late, down), (1, STILL)], lag=.003)
    if KIND[n] == 'snake':
        a.turn(n + '_j', x=ease([(0, 0), (.25, -14), (.42 + late, -30), (.62 + late, -28), (.76, 6), (1, 0)])).size(n + '_t', z=ease([(0, 1), (.25, .5), (.5, 1.1), (.66, 1.1), (1, 1)])).turn(n + '_t', x=ease([(0, 0), (.25, 0), (.46, 38), (.66, 38), (1, 0)]))
    else:
        a.size(n + '_b', *[ease([(0, 1), (.3, .92), (.5, 1.14), (.66, 1.12), (1, 1)])] * 3)
for s, n in SIDES:
    up, down = reach(n, (s * 14, 53, 6), (s * 20, 59, -.4), (s * 21.4, 63, .4)), reach(n, (s * 11, 52, -4.6), (s * 10, 53, -14), (s * 9.4, 54.6, -17.8))
    key(a, arm(n), [(0, STILL), (.26, up), (.5, down), (.66, down), (1, STILL)], lag=.02)
for ang, chain in gown:
    for i, b in enumerate(chain):
        a.turn(b, x=hit(3, -4, .03 * i))


# appear: she stands wrapped in her own hair, arms crossed and head bowed; the serpents fly open
def cocoon(n):
    if n == 'c':
        return lay(n, (0, 85, 1), (0, 83, -7), (0, 76, -10), gaze=(0, -1, -.6))
    s, k = OUT[n], int(n[0])
    around = lambda deg, y, r: (s * r * math.sin(math.radians(deg)), y, -r * math.cos(math.radians(deg)) * .9)
    first = (60, 95, 120, 145, 165)[k - 1]
    return lay(n, *[around(first - 50 * j, 75 - (8 + 1.6 * (k % 3)) * j - 4 * k, 14 + 2 * (k % 2)) for j in range(1, 4)], gaze=(-s * .8, -.4, -.8))


a = f.anim('appear', 1.2, loop=False, keys=24)
rise = lambda low, over=0., t0=.22, t1=.62: ease([(0, low), (t0, low), (t1, over), (.78, over * .8), (1, 0)])
a.move('body', y=rise(.6, 4)).turn('body', x=rise(-5, 6)).turn('waist', x=rise(-7, 5)).turn('chest', x=rise(-9, 7, .24, .64))
a.turn('neck', x=rise(-10, 6, .27, .66)).turn('head', x=rise(-20, 10, .3, .68)).turn('crown', x=rise(4, 6))
for k, (n, row) in enumerate(ROWS_OF.items()):
    closed, wide, late = cocoon(n), blow(n, (.16 * OUT[n], FAN[n[0]] + .36, .1)), .015 * (k % 5)
    key(a, row + [n + '_h'], [(0, closed), (.2 + late, closed), (.58 + late, wide), (.72 + late, [tuple(.7 * v for v in e) for e in wide]), (1, STILL)], lag=.01, keys=24)
    if KIND[n] == 'snake':
        a.turn(n + '_j', x=ease([(0, 22), (.3, 22), (.6, -34), (.76, -28), (1, 0)]))
for s, n in SIDES:
    crossed = reach(n, (s * 11, 49, -1.6), (s * 3, 52.6, -8.6), (s * -.6, 55, -9.4))
    wide = reach(n, (s * 14, 54, 4), (s * 23, 58, 0), (s * 26, 61, -.6))
    key(a, arm(n), [(0, crossed), (.26, crossed), (.64, wide), (.78, wide), (1, STILL)], lag=.02, keys=24)
for ang, chain in gown:
    for i, b in enumerate(chain):
        g = rise(-1.6, .8 + .8 * i, .2 + .04 * i, .6 + .04 * i)
        a.turn(b, x=lambda t, g=g: math.cos(ang) * g(t), z=lambda t, g=g: math.sin(ang) * g(t))
f.export()
