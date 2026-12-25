"""Emperor: the Black Emperor. A giant black baboon with curly hair, NINE arms (four on its right, five on its left: order is
broken here) and a dark crown. Every bone rests at turn 0 and limbs are placed by where the hand or foot is: `reach` turns such
targets into bone turns, so that soles and knuckles stay on the ground while they carry."""
import math

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, wave

FUR = Mat(['#0a0a0f', '#13141b', '#1e2029', '#2d313e', '#485063', '#727f95', '#a8b7c6'], 'wool', size=5, soft=0, lit=.42, contrast=.85, edge=.35)
HIDE = Mat(['#0a0a0f', '#13141b', '#1e2029', '#2d313e', '#485063'], 'wool', size=5, soft=0, lit=.36, contrast=.66, edge=1.9)  # straight hair: black and calm, so that the curls stand out
CURL = FUR.but(grain='curl', size=8, soft=.1, lit=.44, contrast=1.)
SNAIL = FUR.but(grain='snail', soft=.1, lit=.45, contrast=1., edge=0)
CORK = FUR.but(grain='cork', size=6, soft=.1, lit=.46, contrast=.8, edge=1.)
SKIN = Mat(['#121118', '#211f29', '#35323e', '#4d4954', '#69646c', '#8b868a', '#aba6a4'], 'flesh', size=4, soft=.15, lit=.46, contrast=.6)
NAIL, GUM, MAW = '#a39c92', '#3d1720', '#190a10'
FANG = Mat(['#5d5145', '#8f7f66', '#c2b18f', '#e6dabb', '#fbf5e0'], 'plain', soft=.1, lit=.75, contrast=.3, edge=.3)
IRON = Mat(['#0b0b10', '#17171d', '#25262f', '#3a3c48', '#5b5f6d', '#8b90a0'], 'metal', soft=.1, lit=.42, contrast=.7)
GOLD, OLD, DEEP = '#b8924a', '#84642d', '#4f3b20'
SASH = Mat(['#100a15', '#1d1024', '#2f1a34', '#452a49', '#614162', '#80607c'], 'cloth', size=3, soft=.15, lit=.44)
COLD, WHITE, ICE = '#7fc4ff', '#f2fbff', '#2f6fb8'

V = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- three kinds of curly hair

def curl(self, face, w, h, x, y, rnd):
    """Big snail curls in staggered rows, light on top, a dark gap between them."""
    s = self.size
    p = np.array([(i * s + (j % 2) * s / 2 + rnd.uniform(-.9, .9), j * s * .8 + rnd.uniform(-.7, .7), rnd.choice((1, -1)), rnd.random())
                  for j in range(-1, int(h / (s * .8)) + 2) for i in range(-1, int(w / s) + 2)])
    dx, dy = x[..., None] - p[:, 0], y[..., None] - p[:, 1]
    r = np.hypot(dx, dy)
    k = r.argmin(-1)
    r, dx, dy = (np.take_along_axis(a, k[..., None], -1)[..., 0] for a in (r, dx, dy))
    t = .2 * np.cos(2 * math.pi * (r / (s * .46) - p[k, 2] * np.arctan2(dy, dx) / 2 / math.pi - p[k, 3]))
    return t - .16 * dy / s - .08 * dx / s - .22 * (r > s * .56) + .05


def snail(self, face, w, h, x, y, rnd):
    """One big curl that fills the face."""
    dx, dy, s = x - (w - 1) / 2, y - (h - 1) / 2, max(w, h)
    turn = rnd.choice((1, -1)) * np.arctan2(dy, dx) / 2 / math.pi + rnd.random()
    return .24 * np.cos(2 * math.pi * (np.hypot(dx, dy) / (s * .4) - turn)) - .24 * dy / s - .1 * dx / s + .04


def cork(self, face, w, h, x, y, rnd):
    """One corkscrew lock."""
    u = (x + .5) / w * 2 - 1
    t = .2 * np.sin((y + rnd.choice((1, -1)) * u * w * .55) * 2 * math.pi / self.size + rnd.random() * 6)
    return t - .16 * u ** 2 + .06 * self._noise(w, h, rnd)


def wool(self, face, w, h, x, y, rnd):
    """Wavy locks, three or four wide, each light at its root and pointed at its tip: calm, for the big planes."""
    t = np.zeros((h, w + 8))
    c = 0
    q = rnd.random() * 6
    while c < w + 8:
        n = rnd.choice((3, 3, 4))
        row = -rnd.randrange(self.size * 2)
        while row < h:
            long = rnd.randrange(self.size, self.size * 2)
            for j in range(max(row, 0), min(row + long + 2, h)):
                k = (j - row) / long
                for i in range(n):
                    if c + i < w + 8 and j - row < long + (1 if i == n // 2 else -1 if i in (0, n - 1) else 0):
                        t[j, c + i] = .15 - .27 * k + (.07 if i == n // 2 - 1 else -.06 if i == n - 1 else 0)
            row += long
        c += n
    sway = np.rint(1.2 * np.sin(y * .62 + q))
    return np.take_along_axis(t, (x + 3 + sway).astype(int), 1)


Mat._curl, Mat._snail, Mat._cork, Mat._wool = curl, snail, cork, wool

STEP, DUTY = 16., .54  # half a step in units, the share of the cycle a foot carries
f = Form('emperor', scale=.7, stride=round(2 * STEP / DUTY * .7 / 16, 2), look={'neck': .3, 'head': .6})


def shaggy(deep=3, sides='front back left right'):
    """Cut the lower end into pointed locks, so that a box of hair does not stop like a box."""
    def draw(face, c):
        if face == 'bottom':
            c.px[:] = 0
        elif face in sides.split():
            x = 0
            while x < c.w:
                n, d = c.rnd.choice((3, 4, 4, 5)), c.rnd.randrange(max(1, deep - 2), deep + 1)
                tip = c.rnd.randrange(1, n)
                for i in range(n):
                    for k in range(min(deep + 1, deep - d + abs(i - tip) * (2 if i < tip else 1))):
                        c.set(x + i, c.h - 1 - k, None)
                x += n
    return draw


def soft_top(face, c, deep=3):
    """Locks below, and no light line across the upper end."""
    if face == 'top':
        c.fill(HIDE.but(lit=.2, edge=0))
    elif face != 'bottom':
        c.px[0] = c.px[1]
    shaggy(deep)(face, c)


def cuff(face, c):
    """The same locks at the wrist, but painted over the skin and not cut out: no sky between arm and hand."""
    if face == 'bottom':
        c.rect(0, 0, c.w, c.h, SKIN.ramp[1])
        return
    x = 0
    while face != 'top' and x < c.w:
        n, d = c.rnd.choice((2, 3, 3)), c.rnd.randrange(0, 2)
        for i in range(n):
            for k in range(3 - d - (2 if i == n // 2 else 0)):
                c.set(x + i, c.h - 1 - k, SKIN.ramp[1 if k else 2])
        x += n


def round_off(face, c):
    """Cut the corners: a clump of curls instead of a cube."""
    for x, y in ((0, 0), (1, 0), (0, 1)) if min(c.w, c.h) > 5 else ((0, 0),):
        for a, b in ((x, y), (c.w - 1 - x, y), (x, c.h - 1 - y), (c.w - 1 - x, c.h - 1 - y)):
            c.set(a, b, None)


def dim(face, c):
    """The same for clumps that hang free, where a cut corner would be a hole: dark corners."""
    for x, y in ((0, 0), (1, 0), (0, 1)):
        for a, b in ((x, y), (c.w - 1 - x, y), (x, c.h - 1 - y), (c.w - 1 - x, c.h - 1 - y)):
            c.set(a, b, FUR.ramp[1 if x + y == 0 else 2])


def snails(bone, spots, mat=SNAIL):
    """Fat curls, each a turned clump with one spiral on every side: (x, y, z, size, turn y, turn z). Their corners
    are painted dark, not cut out: against the sky one would see through the clump."""
    for x, y, z, size, ry, rz in spots:
        f.box(bone, (x, y, z), (size, size, size - 1), mat, top=mat.but(lit=mat.lit - .14), turn=(0, ry, rz), draw=dim)


def lock(bone, root, tip, wide, hook, mat=CORK, bulge=1.6):
    """A corkscrew lock from root to tip that ends in a fat curl rolled towards `hook`."""
    root, tip, hook = V(*root), V(*tip), unit(hook)
    a = root + (tip - root) * .5 + hook * bulge
    side = np.cross(tip - root, hook)
    f.beam(bone, a, root, wide, wide - 1, mat, side=side, extra=1.4)
    f.beam(bone, tip, a, wide - 1, wide - 1, mat.but(lit=mat.lit - .03), side=side, extra=1)
    f.box(bone, tip + hook * 1.2, (wide + 1, wide + 1, wide), SNAIL.but(lit=.54), turn=aim(tip - a + hook * .8, side), draw=dim)


# ---------------------------------------------------------------- trunk: leaning, all weight in the shoulders

f.bone('hips', None, (0, 25, 3))
f.box('hips', (0, 25.5, 3.5), (20, 11, 14), HIDE.but(lit=.32))
f.bone('waist', 'hips', (0, 31, 3))
f.box('waist', (0, 36, 1.5), (19, 13, 14), HIDE.but(lit=.36), turn=(-8, 0, 0))
f.bone('chest', 'waist', (0, 39, 2))
f.box('chest', (0, 45.4, 1), (25, 13, 17), HIDE.but(lit=.36), turn=(-14, 0, 0), draw=shaggy(3))
f.box('chest', (0, 51, .4), (31, 14, 19), HIDE, turn=(-14, 0, 0), draw=shaggy(3))
f.box('chest', (0, 58, 2), (38, 12, 17), CURL, turn=(-20, 0, 0), draw=round_off)
f.box('chest', (0, 65, 7), (26, 10, 15), CURL.but(lit=.48), top=CURL.but(lit=.2, contrast=.6), turn=(-30, 0, 0), draw=dim)
for s, n in SIDES:
    f.box('chest', (s * 6.6, 50.5, -10.6), (13, 10, 4), HIDE.but(lit=.46), turn=(-14, s * -10, s * 5), draw=shaggy(3))

f.bone('neck', 'chest', (0, 60, -6))
f.box('neck', (0, 61, -8), (16, 13, 12), CURL.but(lit=.34), turn=(-20, 0, 0))

# ---------------------------------------------------------------- head: long ridged muzzle, eyes deep under one heavy brow

f.bone('head', 'neck', (0, 62, -12))


def skull(face, c):
    if face == 'front':
        c.fill(SKIN.but(lit=.36))
        c.rect(0, 0, c.w, 3, '#13141b')
        for x in (1, 9):
            c.rect(x, 3, 5, 4, '#0a0a0f')
        c.rect(6, 3, 3, 8, '#35323e')


f.box('head', (0, 63.5, -16.5), (15, 12, 12), HIDE.but(lit=.42), draw=skull)
f.box('head', (0, 64.6, -23), (3, 4, 2), SKIN.but(lit=.5))
for s, n in SIDES:
    f.box('head', (s * 4.4, 67.4, -22.6), (8, 3, 4), SKIN.but(lit=.56), top=HIDE.but(lit=.53), turn=(-10, s * -10, s * 13), draw=lambda face, c: face == 'front' and c.rim('#211f29', 'bottom'))
    f.box('head', (s * 4.2, 64.7, -22.2), (3, 2, 1), {'all': Mat([ICE, COLD], glow=True, edge=0, contrast=0, soft=0, lit=.9)}, turn=(0, s * -8, s * 13),
          draw=lambda face, c, s=s: face == 'front' and c.art(['cwi', 'icc'], dict(w=WHITE, c=COLD, i=ICE), glow='wci', flip=s == -1))
    f.box('head', (s * 6.4, 61, -20.4), (4, 6, 6), SKIN.but(lit=.45), turn=(0, s * -18, s * -10))
    f.box('head', (s * 8.4, 65.4, -15), (2, 5, 4), SKIN, turn=(0, s * 24, s * -14))


def muzzle(face, c):
    """Lips drawn back from the teeth, folds that run up from the lip."""
    if face in ('left', 'right'):
        at = (lambda k: c.w - 1 - k) if face == 'right' else (lambda k: k)
        for k in range(2, c.w - 1, 4):
            c.line(at(k), c.h - 3, at(k + 3), 1, '#35323e')
            c.line(at(k + 1), c.h - 3, at(k + 4), 1, '#69646c')
        c.rect(0, c.h - 2, c.w, 1, '#121118')
        for k in range(c.w - 2):
            c.set(at(k), c.h - 1, ('#c2b18f', '#8f7f66', '#e6dabb')[k % 3])


f.box('head', (0, 59.6, -23.6), (10, 8, 8), SKIN.but(lit=.45), turn=(-9, 0, 0), draw=muzzle)
f.box('head', (0, 58.2, -31), (7, 5, 11), SKIN.but(lit=.5), turn=(-11, 0, 0), draw=muzzle)


def ridge(face, c):
    """The swollen cheek of a baboon: long grooves from the eye to the nose."""
    if face in ('front', 'back', 'top'):
        for x in range(0, c.w, 2):
            c.rect(x, 0, 1, c.h, '#35323e')
            c.rect(x + 1, 0, 1, c.h, '#8b868a')
    elif face != 'bottom':
        for y in range(0, c.h, 2):
            c.rect(0, y, c.w, 1, '#77727a')
            c.rect(0, y + 1, c.w, 1, '#35323e')


for s, n in SIDES:
    f.box('head', (s * 4.2, 60.9, -27), (4, 4, 10), SKIN.but(lit=.56), turn=(-11, s * 7, s * 16), draw=ridge)
f.box('head', (0, 61.9, -27.6), (2, 2, 15), SKIN.but(lit=.36), turn=(-12, 0, 0))
f.box('head', (0, 58.4, -37), (7, 5, 3), SKIN.but(lit=.5), turn=(15, 0, 0), draw=lambda face, c: face == 'front' and c.art(
    ['.dodod.', 'ddododd', 'dkkdkkd', 'hkkdkkh', '.hhkhh.'], dict(k='#08080c', d='#2a2833', o='#4d4954', h='#77727a')))
f.bone('jaw', 'head', (0, 57.6, -18), (0, 0, 0))
gum = Mat([MAW, GUM, '#5e2430'], 'flesh', edge=0, lit=.4)


def lower(face, c):
    """A bare grey jaw with its row of teeth."""
    if face == 'front':
        c.art(['nbkkbn', 'ohhhho', '.ohho.'], dict(b='#c2b18f', n='#8f7f66', k='#3d1720', o='#35323e', h='#69646c'))
    elif face in ('left', 'right'):
        for k in range(c.w):
            c.set(k, 0, ('#c2b18f', '#8f7f66')[k % 2])


f.box('jaw', (0, 53.8, -22.4), (8, 5, 9), SKIN.but(lit=.38), top=gum, turn=(-4, 0, 0))
f.box('jaw', (0, 53, -30), (6, 3, 10), SKIN.but(lit=.52), top=gum, turn=(-5, 0, 0), draw=lower)
f.box('head', (0, 54.7, -35.9), (5, 2, 1), {}, front=FANG, only='front', draw=lambda face, c: c.art(['bbkbb', 'n!k!n'], dict(b='#e6dabb', n='#c2b18f', k='#8f7f66')))
for s, n in SIDES:
    f.beam('head', (s * 3.6, 50, -33.4), (s * 3.9, 53.6, -34.3), 1, 1, FANG, back=FANG.but(lit=.3))
    f.beam('head', (s * 3.8, 53, -34.2), (s * 3.2, 58.4, -33.4), 2, 2, FANG.but(lit=.7), grow=-.1, draw=lambda face, c: face == 'back' and c.rim('#8f7f66', 'bottom', 2))
    f.beam('jaw', (s * 2.6, 53, -33.6), (s * 2.9, 56, -33.8), 1, 1, FANG)
    lock('jaw', (s * 3.4, 53, -23.4), (s * 4.2, 46, -21.6), 4, (s, .2, -.2), bulge=.8)
lock('jaw', (0, 52, -21), (0, 47.4, -20.4), 5, (.2, .2, -1), bulge=.6)

# the ruff: two rows of fat curls round the face
for s, n in SIDES:
    f.bone('ruff_' + n, 'head', (s * 7, 64, -12))
    f.box('ruff_' + n, (s * 10, 63, -10.5), (9, 16, 10), CURL.but(lit=.42), turn=(0, s * 14, s * -6), draw=round_off)
    snails('ruff_' + n, [(s * x, y, z, size, s * -20 + 9 * k, s * r) for k, (x, y, z, size, r) in enumerate((
        (9.6, 69.4, -17, 6, 20), (11.4, 64.4, -18, 7, -10), (11, 58.6, -19, 7, -30), (8.4, 53.4, -20.4, 7, -50),
        (13.6, 73, -11, 7, 34), (16.6, 67.6, -12.4, 8, 8), (17.4, 60.6, -13.6, 8, -16), (15, 53.6, -15.4, 8, -40), (10.4, 47.8, -17.4, 8, -60)))])
f.box('head', (0, 69, -13), (17, 4, 15), CURL.but(lit=.45), draw=dim)

# the mantle of curls over the shoulders, down the back and over the chest
for s, n in SIDES:
    f.bone('cape_' + n, 'chest', (s * 14, 61, 0))
    lock('cape_' + n, (s * 5, 52, -13), (s * 4.6, 42.6, -15), 6, (s * .4, .2, -1), bulge=1)
    lock('cape_' + n, (s * 12, 56, -10), (s * 12.4, 44.6, -13), 6, (s * .5, .2, -1), bulge=1)
    snails('cape_' + n, [(s * x, y, z, size, ry, s * r) for x, y, z, size, ry, r in (
        (18.4, 63.4, -4, 9, 20, 12), (19.6, 57, -7.4, 8, -14, -20), (19.4, 64.6, 5, 9, 60, 30), (13, 69.4, 3, 9, 30, 8), (20.4, 57.6, 8.6, 8, 40, -14))])
f.bone('cape_b', 'chest', (0, 64, 12))
f.box('cape_b', (0, 57, 13.5), (29, 14, 5), CURL.but(lit=.46), turn=(8, 0, 0), draw=round_off)
snails('cape_b', [(x, y, z, size, ry, r) for x, y, z, size, ry, r in ((-9, 63, 14.6, 9, 14, 16), (-1.6, 66.6, 14, 8, 25, -16), (3.4, 60.6, 16.2, 7, -30, 20), (10, 62.6, 14.4, 9, -20, 24), (-12, 54, 15, 8, 20, -14), (-3.4, 55, 16, 8, 24, 22), (5.6, 53.6, 16, 8, -20, -18), (13, 54.6, 14.4, 8, -24, 10))])
f.bone('cape_c', 'cape_b', (0, 51, 14))
f.box('cape_c', (0, 46.6, 13), (24, 11, 5), CURL.but(lit=.4), turn=(4, 0, 0), draw=round_off)
for x, y in ((-10.4, 40), (-5.4, 36.4), (0, 39), (5.4, 36.8), (10.4, 39.4)):
    lock('cape_c', (x * .94, 46, 14), (x * 1.05, y, 14.6), 5, (.3 if x > 0 else -.3, .4, 1), bulge=.6)

# ---------------------------------------------------------------- the crown: black iron, jagged, no two spikes alike

f.bone('crown', 'head', (0, 70, -14))
C = V(0, 70, -14)


def band(face, c):
    if face == 'front':
        c.rim(OLD, 'top')
        c.rect(c.w // 2 - 1, 0, 2, 1, GOLD)
        c.rim('#0b0b10', 'bottom')
        for x in (1, c.w - 2):
            c.set(x, 2, '#8b90a0')
            c.set(x, 3, '#0b0b10')


BLADES = dict(  # forged pieces, each (foot x, y, tip x, y, wide, deep) on the flat side of the blade; a square turned on its corner ends it
    spear=((-2, -.5, -.7, 11, 4, 2), (2, -.5, .7, 11, 4, 2), (0, 9, .1, 17, 3, 2), (-3, 4, -5.4, 9.6, 2, 2), (3.2, 3, 4.8, 7.6, 2, 2), (.1, 17, 2)),
    horn=((-1.7, -.5, -1.6, 8, 4, 2), (1.6, -.5, .4, 8, 4, 2), (-.7, 6.6, 1.2, 13, 4, 2), (.9, 11.6, 3.6, 16, 3, 1), (-2.8, 5, -5, 10, 2, 1), (3.7, 16.2, 2)),
    thorn=((0, -.5, 0, 6, 5, 2), (0, 4, 1, 10, 3, 2), (-2, 2, -3.8, 7, 2, 1), (1, 10, 2)),
    stump=((0, -.5, .4, 6, 6, 2), (-1.4, 5, -2, 8.6, 3, 1), (2, 5, 3, 7.4, 2, 1), (-2, 8.6, 2)))


def blade(at, lean, kind, flip=1, look=None, tall=False):
    """A jagged blade of solid black iron on the band. `look`: which way its flat side faces, if not outwards; then it leans
    sideways, along its flat side. `tall`: dull gold on the last few pixels."""
    foot = C + matrix((0, at, 0)) @ V(0, 3, -8.6)
    m = matrix((-lean, at, 0)) if look is None else matrix((0, look, 0)) @ matrix((0, 0, math.copysign(lean, at)))
    *parts, (px, py, wide) = BLADES[kind]
    point = lambda x, y: foot + m @ V(x * flip, y, 0)

    def forged(face, c, high=0., tilt=False):
        if face in ('top', 'bottom') and not tilt:
            return
        c.rim('#5b5f6d' if face != 'back' else '#3a3c48', 'left')
        if c.w > 2:
            c.rim('#25262f', 'right')
        for y in range(c.h if tall else 0):
            up = high - y
            if tilt:
                c.rect(0, y, c.w, 1, OLD if y else GOLD)
            elif up > py - 3:
                c.set(0, y, OLD)
                c.set(c.w - 1, y, OLD)
    for k, (x0, y0, x1, y1, w, deep) in enumerate(parts):
        f.beam('crown', point(x0, y0), point(x1, y1), w, deep, IRON.but(lit=.38 + .04 * (k % 3), edge=.5), side=m @ V(1, 0, 0), grow=.04 * k, draw=lambda face, c, y1=y1: forged(face, c, y1))
    f.box('crown', point(px, py), (wide, wide, 1), IRON.but(lit=.5), turn=degrees(m @ matrix((0, 0, 45))), grow=.12, draw=lambda face, c: forged(face, c, py, True))


for k in range(8):
    f.box('crown', C + matrix((0, 45 * k, 0)) @ V(0, 1.4, -8.6), (8, 5, 2), IRON.but(lit=.36), turn=(-6, 45 * k, 0), pivot=C + matrix((0, 45 * k, 0)) @ V(0, 0, -8.6), grow=.1 + .03 * (k % 2), draw=band)
for spike in ((0, 5, 'spear', 1, None, True), (45, 13, 'thorn'), (90, 20, 'horn', -1, 32, True), (135, 15, 'stump'), (180, 9, 'spear'), (-135, 15, 'thorn', -1), (-90, 20, 'horn', 1, -32, True), (-45, 13, 'stump', -1)):
    blade(*spike)

# ---------------------------------------------------------------- hands and arms

CURLS = dict(open=((4, 8), (0, 6), (2, 8), (8, 14)), claw=((20, 45), (14, 40), (18, 44), (28, 50)), fist=((92, 88),) * 4,
             point=((0, 0), (88, 92), (92, 90), (96, 88)))


def hand(n, s, at, way, palm, pose, spread=.2):
    """A leathery hand at the wrist `at`, fingers along `way`, the palm looking to `palm`. The four fingers hang on `claw_n`."""
    d = unit(way)
    p = unit(V(*palm) - (V(*palm) @ d) * d)
    th = np.cross(d, p) * s  # towards the thumb
    inner, outer = ('back', 'front') if s == 1 else ('front', 'back')
    b = f.bone('hand_' + n, 'fore_' + n, at)
    S, E, _ = ARMS[n]
    fo = unit(at - E)
    flat = unit(np.cross(E - S, fo))
    flat = max((flat, -flat, np.cross(flat, fo), np.cross(fo, flat)), key=lambda v: v @ th)
    # the joint, turned halfway between forearm and hand on every axis: it fills the bend and no corner comes through the fur
    f.box(b, at + d * .8, (7, 5, 6), SKIN.but(lit=.42, edge=.3), turn=aim(-d - fo, flat + th))
    f.beam(b, at + d * 7, at + d * 1.4, 8, 5, SKIN, side=th, draw=lambda face, c: face == inner and [c.line(1, 3, c.w - 2, 4, '#211f29'), c.line(1, 5, c.w - 3, 5, '#69646c')])
    c4 = f.bone('claw_' + n, b, at + d * 6.4)
    shut = pose == 'fist'
    for k, (c1, c2) in enumerate(CURLS[pose]):
        fan = 0 if shut or (pose == 'point' and k) else spread
        turned = lambda a: unit(d * math.cos(math.radians(a)) + p * math.sin(math.radians(a)) + th * fan * (1.5 - k))
        a, long = at + d * 6.2 + th * (3 - 2 * k) * 1.04 + p * (.6 if c1 > 80 else 0), (3.6, 4.4, 4.2, 3.2)[k]
        m = a + turned(c1) * long
        e = m + turned(c1 + c2) * (long - .4)
        bone = tip = c4
        if pose == 'point' and k == 0:  # two joints of its own, so that he can make a fist of it
            bone = f.bone('index_' + n, b, a)
            tip = f.bone('index1_' + n, bone, m)
            FOLDS[n] = np.cross(d, p)
        split = lambda face, c, k=k: face in (inner, outer) and k < 3 and c.rim('#211f29', 'left' if (face == 'front') == (s == 1) else 'right')
        f.beam(bone, m, a, 2, 3, SKIN.but(lit=.54), side=th, extra=1, grow=.06 * (k % 2), draw=split)

        def nail(face, c, split=split):
            split(face, c)
            if face == outer:
                c.rect(0, c.h - 2, c.w, 2, NAIL)
        f.beam(tip, e, m, 2, 2, SKIN.but(lit=.56), side=th, extra=.6, grow=.1 * (k % 2), draw=nail)
    t0 = at + d * 2 + th * 3.6 + p * .8
    t1 = t0 + unit(th * (.2 if shut else 1) + d * .7 + p * (.9 if c1 > 80 else .3)) * 4
    t2 = t1 + unit((-th * .8 + p * .3 + d * .3) if c1 > 80 else th * .4 + d + p * .3) * 3.4
    f.beam(b, t1, t0, 3, 3, SKIN.but(lit=.5), side=p, extra=1)
    f.beam(b, t2, t1, 2, 2, SKIN.but(lit=.56), side=p, extra=.8)


ARMS, FOLDS = {}, {}


def arm(n, s, S, E, W, way, palm, pose, big=0, spread=.2, light=0.):
    """Shoulder, elbow, wrist in absolute places for the right side; the left side is mirrored."""
    m = V(s, 1, 1)
    S, E, W, way, palm = (V(*v) * m for v in (S, E, W, way, palm))
    ARMS[n] = (S, E, W)
    up, fo = unit(E - S), unit(W - E)
    side = np.cross(up, fo)
    f.bone('arm_' + n, 'chest', S)
    f.beam('arm_' + n, S + up * 9, S - up * 3, 11 + big, 11 + big, CURL.but(lit=.42), side=side, draw=shaggy(3))
    f.beam('arm_' + n, E, S, 8 + big, 8 + big, HIDE.but(lit=.40), side=side)
    f.bone('fore_' + n, 'arm_' + n, E)
    f.box('fore_' + n, E + (up + fo) * .4, (9 + big, 9 + big, 9 + big), HIDE.but(lit=.42 + light / 2, edge=.3), turn=aim(-up - fo, side), grow=.15, draw=lambda face, c: soft_top(face, c, 2))
    f.beam('fore_' + n, E + (W - E) * .74, E, 9 + big, 9 + big, HIDE.but(lit=.5 + light), side=side, draw=soft_top)
    f.beam('fore_' + n, W, E + fo * 3, 7 + big, 7 + big, HIDE.but(lit=.48 + light), side=side, extra=1.6, draw=cuff)
    # the long hair under a baboon's forearm
    out = unit(np.cross(side, fo))
    out = out if out @ (up - fo) > 0 else -out

    def hair(c):
        for k in range(5):
            x, long = c.w - 1 - 3 * k, (7, 9, 8, 7, 5)[k] + c.rnd.randrange(-1, 2)
            c.shape([(x + .5, 0), (x - 4, 0), (x - 5.6, long * .6), (x - 5, long), (x - 2.4, long * .7)], HIDE.but(lit=.44 - .04 * (k % 3), edge=0), FUR.ramp[2])
    f.sheet('fore_' + n, E + (W - E) * .42 + out * 7.4, (18, 10), hair, turn=aim(-out, fo))
    hand(n, s, W, way, palm, pose, spread)


#        shoulder       elbow          wrist           fingers          palm
arm('r1', 1, (16, 49, 3), (26, 29, 9), (22, 9.4, -3), (-.05, -1, -.12), (0, -.1, 1), 'fist', big=1)
arm('r2', 1, (15, 52, -5), (29, 42, -9), (18, 37, -25), (-.3, 0, -1), (-1, 0, 0), 'fist', light=.1)
arm('r3', 1, (17, 57, 3), (34, 51, 12), (49, 58, 14), (.8, .5, .3), (-.1, .75, -.7), 'open')
arm('r4', 1, (12, 64, 9), (27, 70, 11), (33, 82, 1), (.1, 1, -.1), (-.5, 0, -1), 'fist')
arm('l1', -1, (16, 48, 3), (27, 29, 8), (24, 9.4, -2), (0, -1, -.1), (0, -.1, 1), 'fist', big=1)
arm('l2', -1, (15, 51, -5), (30, 41, -10), (20, 35, -26), (-.3, 0, -1), (-1, 0, 0), 'fist', light=.1)
arm('l3', -1, (17, 56, 2), (33, 49, 0), (49, 47, -12), (.85, -.1, -.4), (-.1, -1, -.2), 'claw')
arm('l4', -1, (15, 61, 7), (31, 60, 12), (44, 70, 4), (.75, .5, -.45), (-.4, -.4, -.9), 'point')
arm('l5', -1, (9, 65, 11), (22, 72, 22), (27, 83, 15), (.4, .75, -.4), (0, -.35, -1), 'open', spread=.28)
f.item('right', 'hand_r2', ARMS['r2'][2] + V(-1.5, 0, -5.6), (35, 0, 0), size=1.4)
f.item('left', 'hand_l2', ARMS['l2'][2] + V(1.5, 0, -5.6), (35, 0, 0), size=1.4)

# ---------------------------------------------------------------- legs

LEGS = {}
for s, n in SIDES:
    H, K, A = V(s * 7.5, 24, 3), V(s * 11, 13.6, -5.5), V(s * 10, 4.4, 3.4)
    LEGS[n] = (H, K, A)
    f.bone('leg_' + n, 'hips', H)
    f.beam('leg_' + n, H + (K - H) * .7, H, 12, 13, HIDE.but(edge=.8, lit=.40), extra=3, draw=shaggy(3))
    f.beam('leg_' + n, K, H, 10, 10, HIDE.but(edge=.8, lit=.36))
    f.bone('shin_' + n, 'leg_' + n, K)
    f.box('shin_' + n, K, (9, 9, 9), HIDE.but(edge=.8, lit=.44), turn=(35, 0, 0), draw=round_off)
    f.beam('shin_' + n, A, K, 8, 8, HIDE.but(edge=.8, lit=.36), extra=1, draw=shaggy(3))
    f.bone('foot_' + n, 'shin_' + n, A)
    f.beam('foot_' + n, A - V(0, 2, 0), A + V(0, 2.6, -1), 6, 6, SKIN.but(lit=.34))
    f.box('foot_' + n, (s * 10.4, 1.9, -1.4), (8, 4, 12), SKIN.but(lit=.42), turn=(0, s * -8, 0), grow=-.05)
    for k, (x, long) in enumerate(((-2.9, 4), (-.8, 5), (1.2, 5), (3.1, 4))):
        f.box('foot_' + n, (s * (11.3 + x), 1.4, -7 - long / 2 + .4 * abs(k - 1)), (2, 3, long), SKIN.but(lit=.5), turn=(0, s * (-14 - 5 * x), 0), draw=lambda face, c: (face == 'front' and c.rect(0, 0, c.w, 2, NAIL)))
    f.box('foot_' + n, (s * 6.2, 1.4, -3.6), (3, 3, 6), SKIN.but(lit=.48), turn=(0, s * 26, 0))

# ---------------------------------------------------------------- short tail, torn sash

tail = f.chain('tail', 'hips', (0, 28, 9.6), [((1.6, 6, 5), (0, 0, 0)), ((3.6, 2.6, 5), (0, 0, 0)), ((2.6, -5, 2), (0, 0, 0))],  # up and out, then broken off: a baboon's tail
               lambda i, b, at, step: f.beam(b, at + step, at, 5 - i // 2, 5 - i // 2, HIDE.but(lit=.4, edge=.8), extra=2))
f.box(tail[-1], f.bones[tail[-1]]['at'] + V(3, -6.4, 2.4), (6, 7, 6), CURL.but(lit=.46), turn=(-24, 0, 0), draw=shaggy(3))


def trim(face, c):
    if face not in ('top', 'bottom'):
        c.rim(OLD, 'top')
        c.rim(DEEP, 'bottom')


f.box('hips', (0, 30.6, 3), (22, 5, 16), SASH, turn=(-5, 0, 0), draw=trim)
f.box('hips', (-7, 30, -5.6), (6, 6, 3), SASH.but(lit=.54), turn=(0, 0, 14), draw=trim)


def cloth(bone, middle, wide, tall, hem=None, holes=0, **more):
    """A strip of the sash: two sides, each with its own light, old gold along the edges. `hem`: how long each rag at the lower
    end is, as shares of the height."""
    def draw(face, c):
        c.rect(0, 0, 1, c.h, OLD)
        c.rect(c.w - 1, 0, 1, c.h, OLD)
        if not hem:
            return
        rags = hem if face == 'front' else hem[::-1]
        each = c.w / len(rags)
        for x in range(c.w):
            k = int(x / each)
            low = round(c.h * (rags[k] - .16 * abs((x + .5) / each - k - .5) * 2))
            c.rect(x, low, 1, c.h, None)
            if k in (0, len(rags) - 1) or rags[k] == max(rags):
                c.set(x, low - 2, OLD)
        for _ in range(holes):
            x, y = c.rnd.randrange(2, c.w - 2), c.rnd.randrange(1, max(2, c.h // 2))
            c.rect(x, y, 1, c.rnd.randrange(2, 5), None)
    for face, z in (('front', .4), ('back', -.4)):
        f.box(bone, V(*middle) + V(0, 0, z), (wide, tall, 1), {}, only=face, draw=draw, **{face: SASH.but(lit=.47 if face == 'front' else .4, edge=0)}, **more)


f.bone('flap', 'hips', (0, 29.6, -5.6))
cloth('flap', (0, 24.6, -5.8), 11, 10)
f.bone('flap1', 'flap', (0, 20, -5.8))
cloth('flap1', (0, 13.6, -5.8), 11, 13, (.7, 1, .56), 1)
f.bone('knot', 'hips', (-7, 28, -6.6))
cloth('knot', (-7.4, 20, -7), 5, 15, (1, .7), 1, turn=(0, 0, -5))
f.bone('train', 'hips', (0, 30, 11))
cloth('train', (0, 23.6, 11.6), 15, 12)
f.bone('train1', 'train', (0, 18, 11.6))
cloth('train1', (0, 10.6, 11.6), 15, 15, (.62, 1, .48, .84), 2)

# ---------------------------------------------------------------- motion: hands and feet by where they are

LIMBS = {n: ('chest', 'arm_' + n, 'fore_' + n, 'hand_' + n, joints) for n, joints in ARMS.items()}
LIMBS.update({'leg_' + n: ('hips', 'leg_' + n, 'shin_' + n, 'foot_' + n, joints) for n, joints in LEGS.items()})
fun = lambda v: v if callable(v) else ease(v) if isinstance(v, (list, tuple)) else (lambda t: v)
at3 = lambda fns, t: V(*(fun(v)(t) for v in fns))


def reach(top, joints, goal, pole=(0, 0, 0)):
    """Two bone turns that bring the wrist to `goal`. `top`: world matrix of the trunk bone they hang on, with its rest pivot."""
    m, pivot = top
    S, E, W = joints
    s1 = m[:3, :3] @ (S - pivot) + m[:3, 3]
    a, b, d = np.linalg.norm(E - S), np.linalg.norm(W - E), V(*goal) - s1
    far = min(max(np.linalg.norm(d), abs(a - b) + 1), (a + b) * .997)
    d = unit(d)
    rest = unit(W - S)
    out = m[:3, :3] @ ((E - S) - ((E - S) @ rest) * rest) + V(*pole)
    out = unit(out - (out @ d) * d)
    along = (a * a - b * b + far * far) / 2 / far
    e1 = s1 + d * along + out * math.sqrt(max(0, a * a - along * along))
    w1 = s1 + d * far

    def frame(p, q, r):
        y, n = unit(q - p), unit(np.cross(q - p, r - q))
        return np.stack([y, n, np.cross(y, n)], 1)
    F, G = frame(S, E, W), frame(s1, e1, w1)
    y0, y1 = unit(W - E), unit(w1 - e1)
    low = np.stack([y1, G[:, 1], np.cross(y1, G[:, 1])], 1) @ np.stack([y0, F[:, 1], np.cross(y0, F[:, 1])], 1).T
    return G @ F.T, low


def play(a, trunk, goals, keys, longer={}):
    """`trunk`: {bone: (turn xyz, move xyz)} for hips, waist and chest. `goals`: {limb: t -> (place of the wrist or ankle, turn of the
    hand or foot in the world or None, where the elbow or knee is pushed)}. `longer`: {limb: t -> how much the whole arm is stretched}."""
    rows, last = {}, {}
    order = range(keys + 1) if a.loop else range(keys, -1, -1)  # what plays once must end at rest, so it is unwound from its end
    for k in order:
        t = k / keys
        m, joint, top = np.eye(4), np.zeros(3), {}
        for b in ('hips', 'waist', 'chest'):
            turn, move = (at3(v, t) for v in trunk.get(b, ((0, 0, 0), (0, 0, 0))))
            step = np.eye(4)
            step[:3, :3], step[:3, 3] = matrix(turn), f.bones[b]['at'] - joint + move
            m, joint = m @ step, f.bones[b]['at']
            top[b] = (m, joint)
        for n, goal in goals.items():
            on, up, lo, end, joints = LIMBS[n]
            place, held, pole = goal(t)
            if n in longer:
                joints = [joints[0] + (j - joints[0]) * longer[n](t) for j in joints]
            one, two = reach(top[on], joints, place, pole)
            turns = {up: top[on][0][:3, :3].T @ one, lo: one.T @ two}
            if held is not None:
                turns[end] = two.T @ matrix(held)
            for b, r in turns.items():
                x, y, z = degrees(r)
                old = last.get(b, (0, 0, 0))
                near = lambda e: tuple(v + 360 * round((o - v) / 360) for v, o in zip(e, old))
                last[b] = min(near((x, y, z)), near((x + 180, 180 - y, z + 180)), key=lambda e: sum(abs(v - o) for v, o in zip(e, old)))
                rows.setdefault(b, {})[k] = last[b]
    for b, (turn, move) in trunk.items():
        a.turn(b, *turn, keys=keys)
        a.move(b, *move, keys=keys)
    for b, r in rows.items():
        a.turn(b, *[lambda t, j=j, r=r: r[round(t * keys)][j] for j in range(3)], keys=keys)
    for n, long in longer.items():
        a.size(LIMBS[n][1], long, long, long, keys=keys)


def about(axis, angle):
    """The matrix of a turn round any axis."""
    x, y, z = unit(axis)
    k, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), math.radians(angle)
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def planted(n):
    """The hand or foot stays where it stands, whatever the trunk does."""
    return lambda t: (LIMBS[n][4][2], (0, 0, 0), (0, 0, 0))


def sway(big, p, small=0., q=0., times=2):
    return lambda t: big * math.sin(2 * math.pi * (t + p)) + small * math.sin(2 * math.pi * (times * t + q))


side = lambda n: 1 if n[0] == 'r' else -1

# idle: he breathes; seven hands reign, each in its own time, the two lowest rest on their knuckles
a = f.anim('idle', 7, keys=28)
play(a, dict(hips=((0, wave(1.2, .1), wave(.8, .1)), (wave(.6, .12), wave(.45, .3, 2, -.3), 0)), waist=((wave(.8, .22, 2), 0, 0), (0, 0, 0)),
             chest=((wave(1.5, .15, 2), wave(1.6, .85), wave(-.8, .1)), (0, wave(.35, .2, 2), 0))),
     {n: planted(n) for n in ('leg_r', 'leg_l', 'r1', 'l1')}, 28)
a.turn('neck', x=wave(1, .05, 2), y=wave(3, .1)).turn('head', x=wave(1.2, .95, 2, -.4), y=sway(4, .02, 1.6, .3), z=wave(1.4, .3)).turn('jaw', x=wave(2.2, .05, 2, -1.4))
for n, (x, y, z) in dict(r2=(sway(2, .1, 2, 0), 0, sway(1.4, .3)), l2=(sway(2.4, .6, 1.4, .4), 0, sway(1.6, .8)),
                         r3=(sway(1.5, .4, .8, 0, 3), sway(4, .25), sway(3.4, .7, 1, .3)), l3=(sway(2, .9), sway(3, .55, 1.2, .1, 3), sway(4, .15)),
                         r4=(sway(3, .5, 1, .2), sway(3, .8), sway(2, .35, 1.4, .7, 3)), l4=(sway(2, .2, 1, .6, 3), sway(3.4, .45), sway(3, .95, 1, 0)),
                         l5=(sway(2.6, .75, 1, .1, 3), sway(3, .3), sway(3.6, .5))).items():
    a.turn('arm_' + n, x, y, z)
for n, (x, y, z) in dict(r2=(sway(3, .95, 1.5, .85), 0, 0), l2=(sway(3, .45, 1, .2), 0, 0), r3=(0, sway(5, .1), sway(3, .55, 2, .1)), l3=(sway(3, .7), sway(4, .4), sway(4, .0, 1.5, .9, 3)),
                         r4=(sway(5, .35, 1.5, 0, 3), 0, sway(3, .2)), l4=(sway(2, .05), sway(5, .3, 1.5, .8), sway(3, .8)), l5=(sway(4, .6), sway(4, .15), sway(4, .35, 1.4, .4))).items():
    a.turn('fore_' + n, x, y, z)
for n, (x, y, z) in dict(r2=(sway(3, .8), 0, 0), l2=(sway(3, .3), 0, 0), r3=(sway(7, .4), 0, sway(8, .95, 3, .5)), l3=(sway(4, .55), 0, sway(9, .85, 3, .4)), r4=(sway(5, .2), sway(8, .6), 0),
                         l4=(sway(4, .9), sway(5, .15), sway(5, .65)), l5=(sway(8, .45), sway(5, .0), sway(6, .2))).items():
    a.turn('hand_' + n, x, y, z)
for n, p, times in (('r3', .1, 2), ('l3', .7, 3), ('l4', .3, 4), ('l5', .5, 2), ('r4', .9, 2)):
    a.turn('claw_' + n, x=wave(5 if n != 'r4' else 2, p, times), z=wave((6 if n != 'r4' else 1) * side(n), p + .1, times))
for s, n in SIDES:
    a.turn('ruff_' + n, y=wave(2 * s, .9, 2), z=wave(1.6 * s, .95, 2)).turn('cape_' + n, x=wave(1.4, .1, 2), z=wave(2 * s, .05, 2))
a.turn('cape_b', x=wave(1.4, .0, 2)).turn('cape_c', x=wave(2.4, .88, 2), z=wave(1.6, .3))
a.turn('flap', x=wave(1.6, .1, 2)).turn('flap1', x=wave(3, .98, 2), z=wave(1.6, .4)).turn('knot', x=wave(2, .0, 2), z=wave(2, .6)).turn('train', x=wave(1.6, .5, 2)).turn('train1', x=wave(3, .38, 2), z=wave(2, .1))
for i, b in enumerate(tail):
    a.turn(b, x=wave(3, .1 - .12 * i, 2), y=wave(7 + 3 * i, -.1 * i, 1))

# walk: on two feet and the knuckles of the two lowest arms, opposite hand and foot together; the weight rolls from side to side
glide = lambda k: k * k * (3 - 2 * k)


def gait(n, p, step, middle, lift, toe=None):
    """Down and straight back while it carries, up and forward in the rest of the cycle."""
    W = LIMBS[n][4][2]

    def at(t):
        u = (t + p) % 1
        if u < DUTY:
            z, up, pitch = -step + 2 * step * u / DUTY, 0., -26 * glide(max(0, u / DUTY - .68) / .32) if toe else 0.
        else:
            k = (u - DUTY) / (1 - DUTY)
            z, up = step - 2 * step * (k + .12 * math.sin(2 * math.pi * k) * -1), lift * math.sin(math.pi * k) ** .8
            pitch = (-26 * (1 - glide(min(1, k * 1.6))) + 12 * math.sin(math.pi * k) * (k > .5)) if toe else 22 * math.sin(math.pi * k)
        held = (pitch, 0, 0)
        place = V(W[0], 0, middle + z + (W[2] - middle))
        if toe:
            ball = V(W[0], .4, W[2] - 13)
            place = ball + matrix(held) @ (W - ball) + V(0, up, z)
        else:
            place = W + V(0, up + LOW, z + middle)
        return place, held, (0, 0, 0)
    return at


LOW = -1.2
a = f.anim('walk', 1.3, keys=24)
play(a, dict(hips=((-3, wave(-7, .25), wave(3, .02)), (wave(-1.8, .02), wave(1., .1, 2, -2.2), 0)), waist=((-4, wave(3, .25), wave(-1.5, .02)), (0, 0, 0)),
             chest=((wave(1.6, .05, 2, -5), wave(9, .22), wave(-3, .98)), (0, 0, 0))),
     dict(leg_r=gait('leg_r', 0, STEP, 0, 5, True), leg_l=gait('leg_l', .5, STEP, 0, 5, True), r1=gait('r1', .46, STEP, -8, 6), l1=gait('l1', .96, STEP, -8, 6)), 24)
a.turn('neck', x=wave(1.2, .0, 2, 5), y=wave(-3, .2)).turn('head', x=wave(1.4, .92, 2, 6), y=wave(-3, .15), z=wave(1.6, .0)).turn('jaw', x=wave(2, .3, 2, -2))
for n, p, x, z in (('r2', .5, 7, 2), ('l2', 0, 7, 2), ('r3', .62, 5, 5), ('l3', .15, 5, 6), ('r4', .3, 6, 4), ('l4', .85, 5, 5), ('l5', .7, 7, 5)):
    a.turn('arm_' + n, x=wave(x, p), z=wave(z * side(n), p + .2, 1 if n in ('r2', 'l2', 'l5') else 2)).turn('fore_' + n, x=wave(x * .8, p - .12), z=wave(z * side(n), p + .05, 1 if n in ('r2', 'l2', 'l5') else 2))
    a.turn('hand_' + n, x=wave(x, p - .22), z=wave(z * side(n), p - .08))
for s, n in SIDES:
    a.turn('ruff_' + n, x=wave(2, .1, 2), z=wave(2.4 * s, .9, 2)).turn('cape_' + n, x=wave(3, .15, 2), z=wave(3 * s, .95, 2))
a.turn('cape_b', x=wave(2, .1, 2, 3), z=wave(2, .1)).turn('cape_c', x=wave(4, .95, 2, 5), z=wave(3, .0))
a.turn('flap', x=wave(7, .1, 2, 4), z=wave(3, .1)).turn('flap1', x=wave(9, .92, 2, 3), z=wave(4, .0)).turn('knot', x=wave(8, .2, 2, 4), z=wave(5, .0)).turn('train', x=wave(5, .4, 2, 8), z=wave(4, .1)).turn('train1', x=wave(8, .25, 2, 6), z=wave(5, .0))
for i, b in enumerate(tail):
    a.turn(b, x=wave(5, .1 - .12 * i, 2, 6), y=wave(9, -.12 * i))

# air: a leap with every arm flung out; the hands climb through the air one after the other, round the whole fan
FAN = ('r1', 'r2', 'r3', 'r4', 'l5', 'l4', 'l3', 'l2', 'l1')
a = f.anim('air', 1.5, keys=20)


def climb(n):
    k, s, W = FAN.index(n) / 9, side(n), ARMS[n][2]
    out = V(s * (12 if n[1] == '1' else 4), 26 if n[1] == '1' else 10 if n[1] == '2' else 4, -8 if n[1] == '1' else 0)

    def at(t):
        w = 2 * math.pi * (t - k)
        return W + out + V(s * 3 * math.cos(w), 7 * math.sin(w), -7 * math.cos(w)), None, (0, 0, 0)
    return at


def kick(n, y, z, p):
    W = LEGS[n][2]
    return lambda t: (W + V(side(n) * 2, y + 2.4 * math.sin(2 * math.pi * (t + p)), z + 4 * math.cos(2 * math.pi * (t + p))), (-34 + 10 * math.sin(2 * math.pi * (t + p - .15)), 0, 0), (0, 0, 0))


play(a, dict(hips=((wave(2, .3, 1, -9), wave(3, .1), wave(2, .0)), (0, wave(1.6, .4), 0)), waist=((wave(2, .2, 1, -2), 0, 0), (0, 0, 0)), chest=((wave(3, .1, 1, 2), wave(-4, .05), wave(-2, .95)), (0, 0, 0))),
     dict(leg_r=kick('r', 8, -5, 0), leg_l=kick('l', 3, 8, .5), **{n: climb(n) for n in FAN}), 20)
a.turn('neck', x=wave(1.5, .0, 1, 4)).turn('head', x=wave(2, .9, 1, 5), z=wave(2, .1)).turn('jaw', x=wave(3, .2, 1, -9))
for k, n in enumerate(FAN):
    a.turn('hand_' + n, x=wave(12, -k / 9 - .15, 1, 6 if n[1] != '1' else 24), z=wave(6 * side(n), -k / 9 - .1))
    if n not in ('r2', 'l2'):
        a.turn('claw_' + n, x=wave(8, -k / 9 - .25, 1, 28 if n[1] == '1' else 0))
for s, n in SIDES:
    a.turn('ruff_' + n, x=wave(3, .1), z=wave(5 * s, .2, 1, 9 * s)).turn('cape_' + n, x=wave(4, .2), z=wave(5 * s, .1, 1, 14 * s))
a.turn('cape_b', x=wave(5, .1, 1, 14)).turn('cape_c', x=wave(8, .95, 1, 18), z=wave(4, .3))
a.turn('flap', x=wave(9, .1, 1, 22), z=wave(5, .3)).turn('flap1', x=wave(12, .95, 1, 14), z=wave(6, .2)).turn('knot', x=wave(10, .2, 1, 24), z=wave(6, .1)).turn('train', x=wave(8, .4, 1, 26), z=wave(5, .1)).turn('train1', x=wave(12, .25, 1, 16), z=wave(6, .95))
for i, b in enumerate(tail):
    a.turn(b, x=wave(8, -.12 * i, 1, 14), y=wave(9, .2 - .12 * i))

# attack: he rears up with all nine arms over his head, then they come down like a closing fan one after the other, the high arms, the
# middle ones, at last the two great fists, while the trunk drops in three jolts; all stay on the ground until the last has landed
a = f.anim('attack', .5, loop=False, keys=25)
#             lifted         struck           lands  stretch: round the fan, one after the other, and an arc on the ground that leaves his face free
BLOWS = dict(r4=((26, 92, 2), (18, 9, -37), .36, 1.32), l5=((-20, 98, 4), (-20, 16, -31), .40, 1.2), l4=((-50, 76, -6), (-31, 10, -30), .44, 1.26),
             r3=((47, 78, -2), (33, 14, -14), .52, 1.14), l3=((-52, 58, -4), (-37, 16.5, -13), .56, 1.14), r2=((33, 64, -22), (27, 10, -27), .58, 1.12), l2=((-35, 62, -22), (-29, 8, -20), .62, 1.12),
             r1=((47, 44, -20), (12, 9.6, -45), .70, 1), l1=((-48, 41, -20), (-15, 9.6, -45), .74, 1))


def blow(n):
    up, down, hit, _ = BLOWS[n]
    W, up, down = ARMS[n][2], V(*up), V(*down)
    rise, fall = ease([(0, 0), (.24, 1), (hit - .08, 1.04), (hit, 0), (1, 0)]), ease([(0, 0), (hit - .08, 0), (hit, 1), (.8, 1), (1, 0)])
    arc = ease([(0, 0), (hit - .08, 0), (hit - .04, 1), (hit, 0), (.8, 0), (.9, .6), (1, 0)])
    return lambda t: (W + (up - W) * rise(t) + (down - W) * fall(t) + V(side(n) * 9, 6, -6) * arc(t), None, (0, 0, 0))


def swing(back, front, late=0.):
    """Back, then forward with a jolt on every beat."""
    return ease([(0, 0), (.2 + late, back), (.28 + late, back * 1.05), (.4 + late, front * .82), (.47 + late, front * .74), (.56 + late, front * .94), (.63 + late, front * .86), (.72 + late, front), (.8 + late, front * .97), (1, 0)])


play(a, dict(hips=((swing(3, -14), swing(-3, 3), 0), (0, swing(1.2, -7.4), swing(2, -1.6))), waist=((swing(5, -20), swing(-3, 3), 0), (0, 0, 0)), chest=((swing(10, -28), swing(-9, 5), swing(3, -2)), (0, 0, 0))),
     {**{n: blow(n) for n in FAN}, 'leg_r': planted('leg_r'), 'leg_l': planted('leg_l')}, 50,
     {n: ease([(0, 1), (hit - .08, 1), (hit, long), (.8, long), (1, 1)]) for n, (_, _, hit, long) in BLOWS.items() if long > 1})
a.turn('neck', x=swing(3, 24)).turn('head', x=swing(8, 26, .03), y=swing(5, -4)).turn('jaw', x=ease([(0, 0), (.2, -24), (.72, -28), (.88, -6), (1, 0)]))
for n in FAN:
    hit = BLOWS[n][2]
    a.turn('hand_' + n, x=ease([(0, 0), (.24, 26), (hit - .08, 30), (hit, 0), (1, 0)]), keys=50)
for n, axis in FOLDS.items():  # the pointing finger closes into the fist
    for b, far in (('index_', 88), ('index1_', 92)):
        shut = ease([(0, 0), (.04, 0), (.2, far), (.8, far), (1, 0)])
        a.turn(b + n, *[lambda t, j=j, shut=shut: degrees(about(axis, shut(t)))[j] for j in range(3)])
for s, n in SIDES:
    a.turn('ruff_' + n, x=swing(-5, 8, .04), z=swing(5 * s, -3 * s, .04)).turn('cape_' + n, x=swing(-6, 10, .05), z=swing(10 * s, -4 * s, .05))
a.turn('cape_b', x=swing(-4, 10, .05)).turn('cape_c', x=swing(-8, 16, .08)).turn('flap', x=swing(-10, 16, .04)).turn('flap1', x=swing(-12, 18, .08)).turn('knot', x=swing(-12, 18, .06)).turn('train', x=swing(-6, 18, .04)).turn('train1', x=swing(-8, 16, .08))
for i, b in enumerate(tail):
    a.turn(b, x=swing(-8, 18, .03 * i))

# appear: a crouching mass of hair; the arms open from below to above, the ninth last, and he roars
a = f.anim('appear', 1.3, loop=False, keys=40)
FOLD = dict(r1=(11, 13, -20), l1=(-12, 12, -19), r2=(7, 27, -29), l2=(-8, 25, -30), r3=(16, 33, -30), l3=(-17, 31, -31), l4=(-23, 22, -38), r4=(12, 24, -43), l5=(-17, 11, -40))
ORDER = ('r1', 'l1', 'r2', 'l2', 'l3', 'r3', 'l4', 'r4', 'l5')


def unfold(n):
    go, W, F = .22 + .045 * ORDER.index(n), ARMS[n][2], V(*FOLD[n])
    u = ease([(0, 0), (go, 0), (go + .22, 1.12), (min(go + .4, .98), 1), (1, 1)])
    return lambda t: (F + (W - F) * u(t) + V(side(n) * 10, 0, -4) * (4 * max(0, min(1, u(t))) * (1 - max(0, min(1, u(t))))), None, (0, 0, 0))


rise = lambda low, over=0., go=.2, top=.6: ease([(0, low), (go, low), (top, over), (.8, over * .8), (1, 0)])
play(a, dict(hips=((rise(-10, 2), 0, 0), (0, rise(-9, .8), rise(3, 0))), waist=((rise(-16, 4), rise(6, 0), 0), (0, 0, 0)), chest=((rise(-26, 7, .24, .64), rise(8, -3), 0), (0, 0, 0))),
     {**{n: unfold(n) for n in FAN}, 'leg_r': planted('leg_r'), 'leg_l': planted('leg_l')}, 40)
a.turn('neck', x=rise(12, 6, .3, .66)).turn('head', x=rise(12, 14, .34, .7)).turn('jaw', x=ease([(0, 0), (.45, 0), (.64, -30), (.82, -28), (.96, 0), (1, 0)]))
for s, n in SIDES:
    a.turn('ruff_' + n, z=rise(-6 * s, 9 * s, .3, .7)).turn('cape_' + n, z=rise(-6 * s, 12 * s, .3, .68))
a.turn('cape_b', x=rise(-4, 6)).turn('cape_c', x=rise(-6, 10)).turn('flap', x=rise(24, -8)).turn('flap1', x=rise(10, -10)).turn('knot', x=rise(24, -8)).turn('train', x=rise(12, 10)).turn('train1', x=rise(-10, 12))
for i, b in enumerate(tail):
    a.turn(b, x=rise(-10, 12, .2 + .05 * i, .6 + .05 * i))
f.export()
