"""Priest: the Flaming Calamity Giant. A burnt giant of iron-black metal, half skeleton: molten blood glows between its ribs and in
every crack, black-purple flames stream from head, shoulders, back and forearms, and a ragged ring of storm cloud with
lightning and hail turns around it."""
import math
import random

import numpy as np

from kit import BAYER, Form, Mat, aim, degrees, ease, matrix, rgb, wave


def charred(self, face, w, h, x, y, rnd):
    """Metal that burnt and burst: flat plates in few tones, each with a lit upper edge, and a cold sheen across them."""
    n = self._noise(w, h, rnd, 5) + .45 * self._noise(w, h, rnd, 2.2)
    q = np.floor(n * 5) / 5
    up = np.vstack([q[:1], q[:-1]])
    t = .27 * q + .13 * (q > up) - .1 * (q < up) + .02
    return t + .08 * (np.sin((x + y * .7) * .5 + rnd.random() * 6) > .8)


def forged(self, face, w, h, x, y, rnd):
    """The bare skeleton: smoother, a long highlight down the shaft, pitted by the heat."""
    t = .06 * self._noise(w, h, rnd, 3)
    if face not in ('top', 'bottom') and w > 2:
        t += .17 * (x == w // 3) - .14 * (x == w - 1)
    for _ in range(w * h // 26):
        t[rnd.randrange(h), rnd.randrange(w)] -= .2
    return t


def billow(self, face, w, h, x, y, rnd):
    """One puff of cloud: a big soft light on its head, its foot in shade, nothing small in it."""
    foot = y / max(h - 1, 1) if face not in ('top', 'bottom') else .75
    return .4 * (.5 - foot) + .14 * self._noise(w, h, rnd, 4)


Mat._charred, Mat._forged, Mat._billow = charred, forged, billow

IRON = Mat(['#09080f', '#12121c', '#1c1d2b', '#2b2d3e', '#41455a', '#626a80', '#949db0'], 'charred', soft=.15, lit=.42)
DARK = IRON.but(lit=.28)
PALE = IRON.but(lit=.54)
LILAC = ['#3b2d5c', '#584684', '#8069b0']                           # firelight on iron
BONE = Mat(['#0f0e18', '#1b1c29', '#2c2f40', '#434758', '#62687c', '#8b92a4', '#bcc3cf'], 'forged', soft=.15, lit=.5)
MELT = Mat(['#33030f', '#650818', '#9d0f20', '#d41c28', '#f8433a', '#ff8f74'], 'plain', glow=True, edge=0, soft=.4, lit=.6)
SOOT, CLOT, BLOOD, HOT, CORE = '#07050b', '#650818', '#b81222', '#f5322f', '#ff9b80'
FIRE = [rgb(c) for c in ('#12071f', '#27103f', '#451a72', '#6a28ab', '#9340dc', '#bb6cfb', '#dfb0ff', '#fbeeff')]

f = Form('priest', scale=.66, tag=4.4, stride=2.5, look={'neck': .35, 'head': .65})
SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- painting helpers

def sym(s, draw):
    """The same drawing on the left half of the body, mirrored."""
    if s == 1 or draw is None:
        return draw

    def flipped(face, c):
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
        draw({'right': 'left', 'left': 'right'}.get(face, face), c)
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
    return flipped


def crack(c, *paths):
    """The metal is split: sooty lips, blood-red melt inside, hottest in the middle of the run."""
    runs = []
    for path in paths:
        run = []
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
            run += [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)]
        runs.append(list(dict.fromkeys(run)))
    for x, y in (p for run in runs for p in run):
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            c.set(x + dx, y + dy, SOOT)
    for run in runs:
        for k, (x, y) in enumerate(run):
            far = min(k, len(run) - 1 - k)
            c.set(x, y, CLOT if far == 0 and len(run) > 3 else BLOOD if far == 1 else CORE if k % 5 == 3 else HOT, glow=True)


def seams(**faces):
    return lambda face, c: crack(c, *faces[face]) if face in faces else None


def firelit(**rows):
    """Firelight on the iron: only the two or three rows beside the root of a flame, dissolved into the black."""
    def draw(face, c):
        for i in range(c.w if face in rows else 0):
            for j in range(c.h):
                d = abs(j - rows[face])
                if d < 1 or d < 2 and (i + j) % 2 or d < 3 and (i + 2 * j) % 4 == 0:
                    c.set(i, j, LILAC[2 if d < 1 and i % 3 else 1 if d < 2 else 0])
    return draw


def both(*draws):
    return lambda face, c: [d(face, c) for d in draws]


# one sign on each forearm that nobody can read, burnt into a calm piece of iron
SIGN = ('..gg.', '.g..g', '....g', 'gggl.', '..g..', '..ggg', '.g...', '...g.')


def sign(c, x, y):
    c.fill(IRON.but(contrast=.35, lit=.3), np.pad(np.ones((len(SIGN) + 2, 7), bool), ((0, c.h - len(SIGN) - 2), (0, c.w - 7))) if c.h > 9 else None)
    c.art(SIGN, dict(g=FIRE[4], l=FIRE[6]), x, y, glow='gl')


# ---------------------------------------------------------------- fire

def burn(w, h, tongues, seed, calm=False, tip=7):
    """A picture of flames, its root at the lower edge. Every tongue is a flame inside a flame: a black-violet core, violet
    around it, lilac-white at the tip. Tongue: middle of its root, half its width there, x of its tip, height (share of h),
    how far the tip hooks over. Later ones stand in front; the greatest throws a small lick to the side.
    `tip`: the brightest colour; white only where the tips stand against the sky, not before other flames.
    `calm`: no licks, no sparks, no white: the sheet that only gives another one depth."""
    pic, rnd, root = np.zeros((h, w, 4), np.uint8), random.Random(seed), min(4, round(h * .25))

    def tongue(x0, wide, x1, low, high, hook, dark):
        p, q = rnd.random() * 6, rnd.random() * 6
        for j in range(max(0, round(low)), min(h, round(high))):
            t = (j + .5 - low) / (high - low)
            mid = x0 + (x1 - x0) * t + hook * (1.6 * t ** 3 - 1.1 * t * t) + .11 * wide * math.sin(t * 7 + p)
            half = wide * (1 - t) ** .8 * min(1.12, .5 + 2.6 * t)
            left, right = (max(.95 if t < .93 else .55, half * (1 + .2 * math.sin(t * 9 + k))) for k in (p, q))
            for i in range(w):
                d = i + .5 - mid
                d = -d / left if d < 0 else d / right
                if d <= 1:
                    tone = dark + .02 + .9 * t ** .9 + .36 * d ** 2 * (1 - .5 * t) + .5 * BAYER[j % 4, i % 4] / len(FIRE)
                    if calm:
                        tone = min(tone * .85, 6.9 / len(FIRE))
                    tone = tone * (tip + .9) / 7.9 if tone * 8 > 3 else tone
                    if j < root + (i * 7 % 3 == 0):                                                                   # black-violet where it springs from the iron
                        tone = min(tone, (.6 if j < root * .5 else 1.6) / len(FIRE))
                    pic[h - 1 - j, i] = (*FIRE[int(np.clip(tone, 0, .999) * len(FIRE))], 255)
        return mid

    for x0, wide, x1, top, hook in tongues:
        x0, high = w / 2 + (x0 - w / 2) * .6, top * h                                                              # they spring from one place
        side = -1 if hook > 0 else 1
        x = x0 + (x1 - x0) * .3 + side * wide * .7
        if not calm and top > .9:
            tongue(x, wide * .42, x + side * wide * .75, high * .2, high * .68, -hook, .12)                                  # the lick
        end = tongue(x0, wide, x1, 0, high, hook, 0)
        i, j = int(end + rnd.uniform(-2, 2)), int(h - high - 2)                                                     # a spark that tore off
        if not calm and top > .9 and 0 <= i < w and 0 <= j and not pic[j:j + 2, i, 3].any():
            pic[j, i] = (*FIRE[6], 255)
    return pic


FLAMES = []


def fire(name, parent, at, up, side, size, tongues, segs=3, curl=0., cross=0., tip=7, twist=0.):
    """One sheet of flame on a chain of joints, so that a wave can run up in it. `curl`: rest bend of every joint, `twist`: its turn
    about the flame, so that a sheet is never seen edge-on over its whole length. `cross`: width
    of a second sheet that stands across the first on the same joints, so that the flame is never seen as a line."""
    (w, h), last, names, at = size, parent, [], np.array(at, float)
    part, wide = h // segs, round(w * cross)
    assert part * segs == h, f'{name}: {h} is no multiple of {segs}'
    sheets = [(w, burn(w, h, tongues, len(FLAMES) * 1.7, tip=tip), None)]
    if cross:
        top = tongues[-1][3]
        sheets.append((wide, burn(wide, h, [(wide * .3, wide * .24, wide * .16, top * .6, -2), (wide * .54, wide * .34, wide * .6, top * .88, 3)], len(FLAMES) * 1.7 + .9, True, tip), (0, 63, 0)))
    for i in range(segs):
        last = f.bone(f'{name}{i}', last, at + [0, part * i, 0], aim(up, side) if i == 0 else (curl, twist, 0))
        lap = 2 if i else 0                                                                                        # reaches under the joint, or a bend would open a slit
        for w, pic, turn in sheets:
            rows = pic[h - part * (i + 1):h - part * i + lap]

            def draw(c, rows=rows):
                c.px[:], c.lit[:] = rows, rows[..., 3] > 0
            f.sheet(last, at + [0, part * (i + .5) - lap / 2, 0], (w, part + lap), draw, turn=turn)
        names.append(last)
    FLAMES.append(names)
    return names


def crust(bone, low, top, wide, deep, mat=IRON, side=(1, 0, 0), draw=None, bite=3, extra=0, **more):
    """Burnt metal that still clings to the bone: a shell without a floor, its lower edge broken off and glowing here and there."""
    def broken(face, c):
        if draw:
            draw(face, c)
        if face == 'top':
            return
        c.ragged(bite)
        for i in range(c.w):
            for j in range(c.h - 1, 0, -1):
                if c.px[j, i, 3]:
                    c.set(i, j, *(((BLOOD, True) if c.rnd.random() < .5 else (CLOT, True)) if c.rnd.random() < .3 else (SOOT,)))
                    break
    f.beam(bone, low, top, wide, deep, mat, side=side, draw=broken, only='front back right left top', extra=extra, **more)


# ---------------------------------------------------------------- hips and the bare spine

HIP, KNEE, ANKLE = (2, 35), (-5, 19.5), (2.5, 4)     # (z, y) of the leg's joints; walk and crouch are solved from these
LIFT = HIP[1] - 29                                   # the body is drawn with its hips at 29 and set on the legs when it is finished

f.bone('hips', None, (0, 29, 2))
f.box('hips', (0, 29.5, 4.6), (7, 8, 6), BONE.but(lit=.42), turn=(10, 0, 0))
f.beam('hips', (0, 24.4, -1.6), (0, 29, 0), 5, 4, BONE)
for s, n in SIDES:
    f.box('hips', (s * 6, 31.8, 2.4), (8, 7, 9), IRON, turn=(0, s * -16, s * -30), draw=sym(s, seams(front=[[(2, 0), (3, 3), (6, 5)]], back=[[(6, 1), (4, 4), (5, 6)]])))
    f.beam('hips', (s * 1, 25.2, -2), (s * 7, 28.6, -1.4), 3, 3, BONE)

f.bone('waist', 'hips', (0, 32, 4.5))
for k, (y, z) in enumerate(((34.6, 4.6), (38.4, 5))):
    f.box('waist', (0, y, z), (6, 3, 6), BONE)
    f.box('waist', (0, y, z + 1), (12 - 2 * k, 2, 2), BONE.but(lit=.4))
    f.beam('waist', (0, y - 1, z + 6), (0, y, z + 2), 2, 3, BONE.but(lit=.4))
    f.box('waist', (0, y + 1.9, z), (5, 1, 5), MELT)
for s, n in SIDES:
    f.beam('waist', (s * 6.6, 31, 1), (s * 8, 42, 0), 2, 3, DARK)
    f.beam('waist', (s * 4.4, 31, .6), (s * 6.4, 42, 3), 2, 2, IRON)

# ---------------------------------------------------------------- the rib cage around the molten heart

f.bone('chest', 'waist', (0, 41, 4))


def furnace(face, c):
    y, x = np.mgrid[0:c.h, 0:c.w] + .5
    if face in ('front', 'right', 'left'):
        d = np.hypot((x - c.w / 2) / c.w * 2, (y - c.h * .5) / c.h * 2) + .3 * MELT._noise(c.w, c.h, c.rnd, 3)
        for lo, col, lit in ((9, '#0c050b', 0), (1.15, '#2a0610', 0), (1., CLOT, 1), (.8, BLOOD, 1), (.56, HOT, 1), (.28, CORE, 1)):
            c.px[d < lo] = (*rgb(col), 255)
            c.lit[d < lo] = bool(lit)


f.bone('heart', 'chest', (0, 48.6, 4))
f.box('heart', (0, 48.6, 1.4), (17, 15, 11), DARK, draw=furnace)
f.beam('chest', (0, 41, 6.4), (0, 56, 8.4), 6, 5, BONE.but(lit=.4))
f.beam('chest', (0, 44.6, -8.6), (0, 54, -6.6), 3, 2, BONE.but(lit=.64))
for k, (y, w) in enumerate(((53, 11.4), (48.4, 12.4), (43.8, 11.4))):
    for s, n in SIDES:
        side, front = (s * w, y - .4, 3), (s * (w - 2.6), y - 2, -4.6)
        f.beam('chest', (s * 2, y + 1.6, 8.4), side, 2, 2, BONE.but(lit=.42), side=(0, 1, 0), extra=1)
        f.beam('chest', side, front, 2, 2, BONE, side=(0, 1, 0), extra=1.4)
        f.beam('chest', front, (s * (1.4 if k < 2 else 3.4), y - (3.6 if k < 2 else 1.4), -8), 2, 2, BONE.but(lit=.62), side=(0, 1, 0), extra=1)

# the burnt flesh of iron across the shoulders
f.box('chest', (0, 56.6, 2.6), (22, 6, 11), IRON, turn=(-14, 0, 0), front=DARK, draw=both(firelit(top=0, back=0), seams(top=[[(3, 9), (8, 7), (9, 3)], [(18, 9), (15, 6), (16, 2)]])))
for s, n in SIDES:
    f.beam('chest', (s * 1.4, 55.4, -7), (s * 14, 58.4, -2.4), 2, 2, BONE.but(lit=.66), side=(0, 1, 0))                                   # collarbone
    crust('chest', (s * 4.4, 51.6, -7), (s * 4, 57, -3.8), 6, 3, PALE, draw=sym(s, seams(front=[[(1, 1), (3, 2), (3, 4)]])), side=(1, 0, s * .15))
    crust('chest', (s * 10.4, 51, -6), (s * 9.4, 57.4, -2.6), 7, 3, IRON, side=(1, 0, s * .4), bite=2)
    f.beam('chest', (s * 14, 56.4, 2.2), (s * 2, 61, 3.2), 5, 9, IRON, side=(0, 1, 0))
    f.box('chest', (s * 7, 50.5, 9.4), (9, 12, 3), IRON, turn=(6, s * 12, s * -10), draw=sym(s, both(firelit(back=1), seams(back=[[(2, 1), (4, 5), (3, 9)], [(4, 5), (7, 7)]]))))

# ---------------------------------------------------------------- neck and skull

f.bone('neck', 'chest', (0, 57, 0))
f.beam('neck', (0, 55, 2), (0, 65, -4.6), 6, 7, BONE.but(lit=.36), extra=1)
for s, n in SIDES:
    f.beam('neck', (s * 6, 58, 1), (s * 4, 65, -4.6), 2, 3, DARK, extra=2)

f.bone('head', 'neck', (0, 63.5, -4.6))
SKULL = {'all': BONE.but(lit=.53), 'right': BONE.but(lit=.74), 'left': BONE.but(lit=.74)}
skull = lambda lit: BONE.but(lit=lit)
HY, HZ = 69, -6.4                                                    # middle of the brain case


def temple(face, c):
    """The hollow behind the eye: a slanting oval, dark grey and not black, under a worn ridge; on its left side the skull is burst there too."""
    if face in ('right', 'left'):
        c.art(['..rrrrr.', '.rmmmm..', '.mddddm.', '..mddddm', '...mmddm', '.....mm.'], dict(r='#bcc3cf', m='#4d5164', d='#363a4c'), flip=face == 'left')
    if face == 'left':
        crack(c, [(5, 0), (4, 2), (6, 4)])


def maxilla(face, c):
    """Gums eaten away over the back teeth."""
    if face in ('right', 'left'):
        c.art(['......', '.d.d..', 'tktkt.'], dict(d='#2c2f40', t='#bcc3cf', k='#07050b'), flip=face == 'left')


def throat(face, c):
    c.fill(DARK.but(lit=.1))
    if face == 'front':
        c.art(['......', '.brrb.', 'brhhrb', '.brrb.'], dict(b=CLOT, r=BLOOD, h=HOT), glow='brh')
    elif face != 'back':
        c.art(['....', '..b.', '.brb', '..rb'], dict(b=CLOT, r=BLOOD), glow='br', flip=face == 'left')


SOCKET = dict(k='#06040a', d=FIRE[1], v=FIRE[3], V=FIRE[4], L=FIRE[6], W='#ffffff')


def holes(face, c):
    """Sockets with a flame deep inside, the pit of the nose."""
    if face == 'front':
        c.art(['kkkkkkkkkk', 'kddkkkkddk', 'dVLWkkWLVd', 'kvVdkkdVvk', '.kkk..kkk.', '....kk....', '...k..k...'], SOCKET, glow='dvVLW')
    elif face in ('right', 'left'):
        c.art(['.kk', 'kkk', 'kkV', 'kkv', '.kk'], SOCKET, glow='dvVLW', flip=face == 'left')


f.box('head', (0, HY, HZ + .6), (10, 7, 11), SKULL)
f.box('head', (0, HY - .4, HZ + 1.6), (12, 6, 8), SKULL, draw=temple)
f.box('head', (0, HY + 4.3, HZ + .9), (7, 3, 5), skull(.6), grow=.08)                                                                                    # the crown, highest in its middle
f.beam('head', (0, HY + 1.4, HZ - 5.2), (0, HY + 4.9, HZ - .8), 7, 3, skull(.6), draw=seams(front=[[(3, 0), (4, 2), (2, 4)]]), extra=1)          # the brow falls away
f.beam('head', (0, HY + 1, HZ + 6), (0, HY + 4.9, HZ + 2.6), 7, 3, skull(.48), side=(-1, 0, 0), extra=1)                                         # and the back of the head
for s, n in SIDES:
    f.beam('head', (s * 3.7, HY + 2.6, HZ - 4.4), (s * 3.9, HY + 3.6, HZ + 1), 4, 3, skull(.56), side=(1, s * -.9, 0), extra=1)
    f.beam('head', (s * 3.9, HY + 2.4, HZ + 6), (s * 3.9, HY + 3.5, HZ + 1), 4, 3, skull(.5), side=(1, s * -.9, 0), extra=0, grow=.05)
f.box('head', (0, HY - 4.2, HZ + 1.4), (8, 3, 8), skull(.34))
f.box('head', (0, HY - 2.6, HZ - 3.9), (10, 7, 3), SKULL, draw=holes, grow=.1)
for s, n in SIDES:
    f.beam('head', (s * .4, HY - .4, HZ - 5.7), (s * 4.4, HY + 1.4, HZ - 5.3), 2, 2, skull(.64), side=(0, 1, 0), extra=1)                       # brow, on the rim of the socket
    f.beam('head', (s * 4.6, HY + 1.2, HZ - 5), (s * 5.7, HY + .2, HZ - 1.6), 2, 2, skull(.62), side=(0, 1, 0), extra=.6)
    f.beam('head', (s * 2.2, HY - 5.6, HZ - 6), (s * 5.4, HY - 4.2, HZ - 4.6), 2, 2, skull(.68), side=(0, 1, 0), extra=.6)                      # cheekbone
    f.beam('head', (s * 5.6, HY - 4.4, HZ - 4.6), (s * 5.9, HY - 3.4, HZ + 2.8), 2, 1, skull(.56), side=(0, 1, 0))
f.beam('head', (0, HY - 3, HZ - 6.3), (0, HY - .2, HZ - 5.6), 2, 2, skull(.62))
f.box('head', (0, HY - 6.6, HZ - 4.8), (7, 3, 6), skull(.58), draw=maxilla)                                                             # upper jaw, pushed forward
f.box('head', (0, HY - 7, HZ - .6), (6, 4, 4), DARK, draw=throat)
f.bone('jaw', 'head', (0, HY - 5, HZ + 2), (-16, 0, 0))
f.box('jaw', (0, HY - 10.4, HZ - 4.6), (6, 3, 4), skull(.5), draw=seams(front=[[(5, 0), (4, 1), (4, 2)]]))
for s, n in SIDES:
    f.beam('jaw', (s * 4, HY - 9.8, HZ + .6), (s * 4.4, HY - 4.4, HZ + 1.8), 2, 3, SKULL)
    f.beam('jaw', (s * 4, HY - 9.8, HZ + 1.2), (s * 2.7, HY - 10.4, HZ - 5), 2, 3, SKULL)
    for x in (.6, 1.8, 2.9):
        f.box('head', (s * x, HY - 8.6, HZ - 7.3 + .3 * x), (1, 2, 1), BONE.but(lit=.95))
        f.box('jaw', (s * x * .9, HY - 8.4, HZ - 6 + .3 * x), (1, 2, 1), BONE.but(lit=.9))

# ---------------------------------------------------------------- arms

def chipped(face, c):
    """A corner of the shoulder is broken off."""
    for x, y in {'top': ((-1, -1), (-2, -1), (-1, -2), (-3, -1), (-1, -3)), 'front': ((-1, 0), (-2, 0), (-1, 1), (-3, 0)), 'right': ((-1, 0), (-2, 0), (-1, 1), (-3, 0))}.get(face, ()):
        c.set(x % c.w, y % c.h, None)
    for x, y in {'top': ((-2, -2), (-4, -1), (-1, -4)), 'front': ((-2, 1), (-1, 2))}.get(face, ()):
        c.set(x % c.w, y % c.h, SOOT)


for s, n in SIDES:
    f.bone('arm_' + n, 'chest', (s * 14.5, 54, 1.5))
    # shoulder: the melt shows between four burst lumps of iron
    f.box('arm_' + n, (s * 16, 54, 1.5), (8, 8, 9), MELT, turn=(0, 0, s * -20))
    f.box('arm_' + n, (s * 16.6, 58, 1.6), (9, 4, 10), IRON, turn=(6, s * 8, s * -26), front=DARK, draw=sym(s, both(firelit(top=2), chipped)), only='front back right left top')
    f.box('arm_' + n, (s * 20.2, 53.6, 1.8), (4, 8, 10), IRON, turn=(4, 0, s * 12), draw=sym(s, seams(right=[[(2, 1), (4, 4), (8, 5)]])))
    f.box('arm_' + n, (s * 15.4, 52.8, -3.8), (8, 6, 4), IRON, turn=(-8, s * -14, s * -14), draw=sym(s, seams(front=[[(5, 5), (4, 3), (6, 1)]])))
    f.box('arm_' + n, (s * 15.4, 53, 6.6), (8, 7, 4), IRON, turn=(8, s * 14, s * -14), draw=sym(s, firelit(back=0)))
    f.beam('arm_' + n, (s * 20.4, 39.4, 4), (s * 16.6, 51, 1.5), 4, 5, BONE)
    crust('arm_' + n, (s * 20.8, 42, 3), (s * 18, 51, 1.6), 6, 7, IRON, draw=sym(s, seams(right=[[(4, 1), (2, 4), (4, 7)]], front=[[(4, 1), (2, 4)]])))
    f.bone('fore_' + n, 'arm_' + n, (s * 20.4, 39, 4))
    f.box('fore_' + n, (s * 20.4, 39, 4), (5, 5, 5), BONE.but(lit=.56), turn=(45, 0, 0))
    f.beam('fore_' + n, (s * 21, 27.6, -4), (s * 22, 39, 3.6), 2, 3, BONE)
    f.beam('fore_' + n, (s * 18.6, 27.6, -5), (s * 18.8, 39, 2.6), 2, 3, BONE)
    f.beam('fore_' + n, (s * 19.8, 28.4, -4), (s * 20.4, 38, 3), 1, 2, MELT)
    crust('fore_' + n, (s * 20.2, 28.6, -2.8), (s * 21, 39.4, 4.4), 7, 7, IRON, bite=3,
          draw=sym(s, lambda face, c: sign(c, 1, 1) if face == 'front' else face == 'right' and crack(c, [(2, 1), (4, 4), (3, 7), (4, c.h - 2)])))
    f.beam('fore_' + n, (s * 22.6, 33, 3), (s * 22.6, 40.6, 7.4), 4, 5, IRON, draw=firelit(back=1))                                         # the point of the elbow
    f.bone('hand_' + n, 'fore_' + n, (s * 19.8, 27.4, -4.8))
    f.box('hand_' + n, (s * 19.3, 24.7, -6.1), (5, 6, 7), IRON, turn=(27, 0, 0))
    f.bone('grip_' + n, 'hand_' + n, (s * 20, 23, -6))
    f.bone('tips_' + n, 'grip_' + n, (s * 21.6, 18.8, -6))
    for z, to, low in ((-9.4, -12.6, 1), (-7.2, -8.6, 0), (-5, -4.8, .2), (-3, -1.4, 1.2)):                                             # knuckle, claw
        f.beam('grip_' + n, (s * 21.6, 18 + low, (z + to) / 2 - .4), (s * 20.2, 23.4, z), 2, 2, BONE.but(lit=.44))
        f.beam('tips_' + n, (s * 18.6, 14.6 + low, to), (s * 21.8, 18.6 + low, (z + to) / 2 - .4), 2, 2, BONE.but(lit=.62))
    f.beam('hand_' + n, (s * 15.8, 21, -10.8), (s * 18, 25.4, -9.4), 2, 2, BONE)
    f.item('right' if s == 1 else 'left', 'hand_' + n, (s * 18.4, 20.6, -7.2), turn=(12, 0, 0), size=1.4)

# ---------------------------------------------------------------- flames

def skew(deg):
    """A side for a sheet that is never quite edge-on, from the front or from the side."""
    return math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))


def leaning(s, w, *tongues):
    """Drawn leaning to the left, mirrored for the right half."""
    return list(tongues) if s == -1 else [(w - a, b, w - c, d, -e) for a, b, c, d, e in tongues]


for s, n in SIDES:
    # one great tongue on each shoulder and one on each shoulder blade; they lean out and back
    fire('sho_a' + n, 'chest', (s * 14, 57, 4.6), (s * .55, 1, .3), skew(-38 * s), (28, 33), leaning(s, 28, (21, 5, 24, .5, 3), (6, 6, 3, .62, -4), (14, 8, 10, .97, 7)), curl=6, twist=-15 * s)
    fire('back_a' + n, 'chest', (s * 8, 52, 10), (s * .5, 1, .5), skew(-42 * s), (26, 33), leaning(s, 26, (19, 5, 22, .5, 3), (13, 8.5, 10, .97, 7)), curl=5, tip=5, twist=-15 * s)
    # forearms: a tongue stands beside each of them
    fire('arm_f' + n, 'fore_' + n, (s * 22.6, 32.5, 2), (s * .9, .9, .6), skew(-20 * s), (15, 21), leaning(s, 15, (11, 3.5, 13, .6, 3), (4, 3, 2, .5, -2), (7, 5, 7, .96, -4)), curl=6, cross=.7)
    # mane, the sides
    fire('mane_b' + n, 'head', (s * 4.2, HY - 1, HZ + 4), (s * .5, 1, .95), skew(90 - 28 * s), (24, 27), [(18, 5.5, 21, .6, 4), (11, 8.5, 13, .97, 6)], curl=5)
# the crown behind the skull, and one long stream from there over the nape down to the shoulders
fire('mane_d', 'head', (0, HY + 3.4, HZ + 3.6), (0, 1, .5), (1, 0, 0), (14, 16), [(10, 3, 12, .6, 2), (6.5, 5, 6, .97, 3)], segs=2, curl=9)
fire('mane_a', 'head', (0, HY - 3, HZ + 6), (0, 1, .5), (1, 0, 0), (32, 30), [(9.5, 6, 4, .7, -5), (22.5, 6, 28, .76, 5), (16, 8.5, 16, .97, -6)], curl=8)
for s, n in SIDES:                                                   # two sheets crossed over the spine: one stream from behind, and never a line from the side
    fire('nape_' + n, 'chest', (0, 58, 6.4 + .1 * s), (0, 1, .52), skew(-34 * s), (28, 39), [(6.5, 5, 3, .5, -4), (21.5, 5, 25, .56, 4), (14, 9.5, 14, .97, 5)], curl=5, tip=5)

WISPS = []
for k, (parent, x, y, z) in enumerate((('chest', 13, 74, 11), ('chest', -16, 72, 9), ('chest', 4, 66, 22), ('chest', -8, 70, 21), ('head', 3, 86, 12), ('head', -6, 84, 8))):
    WISPS.append(f.bone(f'wisp{k}', parent, (x, y, z)))                                                             # licks that tore off and rise
    f.sheet(WISPS[-1], (x, y, z), (5, 7), lambda c: c.art(
        [['...e.', '..ed.', '..dd.', '.dcc.', '.dccd', '..cd.', '...d.'], ['.e...', '.de..', '.dd..', 'dccd.', '.dcd.', '..d..', '.....']][k % 2],
        dict(e=FIRE[7], d=FIRE[5], c=FIRE[4]), glow='edc'), turn=(0, 40 * k, 0))

# ---------------------------------------------------------------- molten blood: it wells out of a crack, swells to a drop and burns away black and violet

def pus(face, c):
    """Thick and dark like blood, one hot thread down its light side."""
    for j in range(c.h):
        t = j / c.h
        for i in range(c.w):
            c.set(i, j, (HOT if j % 5 else CORE) if i == 0 and t < .75 else BLOOD if t < .6 else CLOT, True)


def drop(face, c):
    c.art(['brb', 'rhb', 'rrb'] if face not in ('top', 'bottom') else ['bbb', 'brb', 'bbb'], dict(b=CLOT, r=BLOOD, h=HOT), glow='brh')


def flamelet(c):
    c.art(['..d..', 'd.cc.', 'cdcc.', 'bccbd', 'abbbc', '.aab.'], dict(a=FIRE[1], b=FIRE[2], c=FIRE[3], d=FIRE[4]), glow='abcd')


f.beam('chest', (5.4, 45.4, -5.6), (5.4, 42.6, -8.6), 2, 2, MELT)                                                                        # out of the lowest gap, over the rib
RUNS, DROPS, BURNS = [], [], []
for k, (parent, x, y, z, long) in enumerate((('chest', 5.5, 43.4, -9, 11), ('jaw', -4, HY - 10.8, HZ - 3.4, 6), ('fore_r', 24.2, 30.6, -1.6, 11))):
    RUNS.append(f.bone(f'run{k}', parent, (x, y, z), (16 if parent == 'jaw' else 0, 0, 0)))
    f.box(RUNS[-1], (x, y - long / 2, z), (2, long, 2), {}, draw=pus)
    DROPS.append(f.bone(f'drop{k}', RUNS[-1], (x, y - long, z)))
    f.box(DROPS[-1], (x, y - long - .6, z), (3, 3, 3), {}, draw=drop)
    BURNS.append(f.bone(f'burn{k}', DROPS[-1], (x, y - long - 1, z)))
    for turn in (45, -45):
        f.sheet(BURNS[-1], (x, y - long - 1.4, z), (5, 6), flamelet, turn=(0, turn, 0))

for b in f.bones.values():
    b['at'][1] += LIFT
    for c in b['cubes']:
        c['at'][1] += LIFT

# ---------------------------------------------------------------- legs

for s, n in SIDES:
    f.bone('leg_' + n, 'hips', (s * 7, HIP[1], HIP[0]))
    f.box('leg_' + n, (s * 7.4, 35, 2), (6, 6, 6), BONE.but(lit=.56), turn=(45, 0, 0))
    f.beam('leg_' + n, (s * 10, 19.5, -5), (s * 7.4, 35, 2), 4, 5, BONE)
    crust('leg_' + n, (s * 9.7, 22.4, -4.2), (s * 8, 36, 1.6), 8, 8, IRON, draw=sym(s, seams(front=[[(2, 2), (3, 5), (5, 8)]], right=[[(5, 2), (3, 5), (4, 9)]])), bite=4)
    f.bone('shin_' + n, 'leg_' + n, (s * 10, KNEE[1], KNEE[0]))
    f.box('shin_' + n, (s * 10, 19.9, -5), (5, 6, 6), BONE.but(lit=.6), turn=(45, 0, 0))
    f.beam('shin_' + n, (s * 11, 3.6, 2.2), (s * 9.6, 19.5, -5.4), 3, 4, BONE)                                                               # the bare shin: two bones
    f.beam('shin_' + n, (s * 13.4, 4, 3.4), (s * 11.8, 18.6, -3), 2, 2, BONE.but(lit=.42))
    crust('shin_' + n, (s * 11, 10.6, -.8), (s * 10.2, 18.6, -4.4), 7, 7, PALE, bite=2, draw=sym(s, seams(front=[[(3, 0), (3, 2), (4, 4), (2, 6), (3, 7)]])))
    for x in (-3.9, 4):                                                                                                                      # calf plates: broad below the knee
        crust('shin_' + n, (s * 10.8 + x * .85, 12, -.4), (s * 10.2 + x, 18.8, -4), 2, 9, IRON, bite=3)
    f.bone('foot_' + n, 'shin_' + n, (s * 11.5, ANKLE[1], ANKLE[0]))
    f.box('foot_' + n, (s * 11.5, 4.2, 2.5), (6, 4, 4), BONE.but(lit=.5), turn=(45, 0, 0))                                                    # ankle
    f.box('foot_' + n, (s * 11.5, 1.9, 3.3), (5, 4, 5), IRON, turn=(-9, 0, 0))
    f.beam('foot_' + n, (s * 11.5, 2.2, -4), (s * 11.5, 4.2, 2.6), 6, 3, IRON, grow=.1)                                                      # instep
    for i, x in enumerate((-3, 0, 3)):
        f.beam('foot_' + n, (s * 11.5 + x * 1.3, 1.4, -8 + abs(x) * .4), (s * 11.5 + x * .7, 2.7, -1), 3, 3, BONE, grow=.02 * i)
    # hips and shins burn too
    fire('hip_f' + n, 'leg_' + n, (s * 11, 31, 1.4), (s * .5, 1, .25), skew(-25 * s), (10, 14), leaning(s, 10, (7, 2.6, 9, .6, 2), (4.5, 3.6, 4, .96, -3)), segs=2, curl=8, cross=.8)
    fire('shin_f' + n, 'shin_' + n, (s * 14, 12, -1), (s * .45, 1, .35), skew(-25 * s), (7, 8), leaning(s, 7, (3.6, 2.8, 4, .97, -2)), segs=2, curl=8, cross=.8)

# ---------------------------------------------------------------- the weather: three like sectors, so that a third of a turn closes the loop

BELLY, SHADE, MIDDLE, PALEST, WHITEST = '#4a4468', '#655d8e', '#8f88c0', '#c3bcec', '#ebe7ff'
ICE = Mat(['#7fa3c4', '#a9cbe2', '#d3ecf7', '#ffffff'], 'crystal', soft=0, lit=.6)
BOLT = Mat(['#e4f5ff'], glow=True, edge=0, contrast=0, soft=0)
HALO = Mat(['#6f74ff', '#8f8dff'], glow=True, veil=.3, edge=0, soft=0)
SKY = 52                                                                                                                                # height of the ring: across the lowest ribs
f.bone('storm', None, (0, SKY, 0), (-3, 0, 3))
f.bone('turning', 'storm', (0, SKY, 0))
STONES, BOLTS = [], []


def alike(mat, key):
    """The same picture in every sector."""
    def draw(face, c):
        c.px[:] = mat.paint(face, c.w, c.h, random.Random(f'{key}{face}'))
    return draw


def fork(bone, points, wide=1):
    for p, q in zip(points, points[1:]):
        f.beam(bone, p, q, wide, wide, BOLT, extra=.6)


def mist(c, seed):
    """The tail of a cloud bank: dense where it leaves the puffs (its left end), thinning out to rags; a few lit wisps lie on it."""
    rnd = random.Random(seed)
    n = PUFF._noise(c.w, c.h, rnd, 5) + .5 * PUFF._noise(c.w, c.h, rnd, 2.4)
    for y in range(c.h):
        for x in range(c.w):
            along = (x + .5) / c.w
            high = (2 * (y + .5) / c.h - 1) / (1 - .7 * along)
            near = 1.15 - high ** 2 - .75 * along ** 2 + 1.3 * n[y, x]
            if near > .3:
                tone = high + 1.2 * n[y, x]
                c.set(x, y, PALEST if tone < -.35 else MIDDLE if tone < .1 else SHADE, tone < -.6, 255 if tone < -.6 else 175 if near > .7 else 115)


PUFF = Mat([BELLY], edge=0, veil=.8)


def puff(key, struck=False):
    """A cloud in two tones: a pale head that shines by itself, a dark violet belly one can see through. The same in every sector.
    `struck`: lit from below by the lightning that leaves it. The corners are worn off."""
    def draw(face, c):
        rnd = random.Random(f'{key}{face}')
        n = PUFF._noise(c.w, c.h, rnd, 3.6)
        for y in range(c.h):
            for x in range(c.w):
                t = .2 + .3 * n[y, x] if face == 'top' else 1.2 if face == 'bottom' else (y + .5) / c.h + .06 + .4 * n[y, x]
                colour = WHITEST if t < .12 else PALEST if t < .34 else MIDDLE if t < .5 else SHADE if t < .78 else BELLY
                c.set(x, y, colour, t < .24, 255 if t < .24 else 205 if t < .5 else 160)
        if struck and face != 'top':
            y, x = np.mgrid[0:c.h, 0:c.w] + .5
            d = np.hypot(x - c.w / 2, y - c.h / 2) if face == 'bottom' else np.hypot(x - c.w / 2, y - c.h - .4) + .6 * (x.astype(int) % 2)
            for lo, colour in ((3., '#8f8ad0'), (2.1, '#b4b6ec'), (1.3, '#dfe6ff')):
                c.px[d < lo], c.lit[d < lo] = (*rgb(colour), 255), True
        for i, j in ((0, 0),):
            for x in (i, c.w - 1 - i):
                for y in (j, c.h - 1 - j):
                    c.set(x, y, None)
    return draw


def frost(key):
    def draw(face, c):
        alike(ICE, key)(face, c)
        if face in ('front', 'right'):
            c.rim('#eef6ff', 'top', glow=True)
    return draw


R = 31.5
around = lambda ang, y, r=R: (*(matrix((0, ang, 0)) @ np.array([0, y, -r])),)
for k in range(3):
    b = f.bone(f'sector{k}', 'turning', (0, SKY, 0), (0, 120 * k + 62, 0))
    for j, (ang, y, r, size, turn, struck) in enumerate((                                                                               # one bank: 70 degrees of cloud, 50 of clear air
            (0, 0, R, (11, 8, 8), 4, True), (-13, -.8, R + .6, (9, 7, 7), -8, False), (14, -.6, R - .4, (9, 7, 7), -6, True), (-6, 5, R - .3, (8, 5, 6), 10, False),
            (7, 4.4, R + .8, (7, 6, 6), -12, False), (-24, -.2, R + .2, (7, 6, 5), 12, False), (25, .2, R + .5, (6, 5, 5), 14, False), (1, 8, R + .2, (5, 4, 4), -8, False))):
        f.box(b, around(ang, SKY + y, r), size, PUFF, turn=(0, ang + turn, turn), draw=puff(j, struck))
    f.sheet(b, around(-38, SKY, R + .4), (24, 13), lambda c: mist(c, 7), turn=(0, -38, 0))
    for i, (ang, x0) in enumerate(((1, 0), (13, 0))):
        c, y = f.bone(f'bolt{k}{i}', b, (0, SKY, 0), (0, ang, 0)), SKY - 3
        BOLTS.append(c)
        fork(c, [(x0, y, -R), (x0 + 3, y - 8, -R + 1), (x0 - 1.5, y - 12, -R), (x0 + 2, y - 21, -R - 1)][:4 - i])
        fork(c, [(x0 - 1.5, y - 12, -R), (x0 - 5, y - 17, -R + .6)])
    for i, (ang, r, w) in enumerate(((-15, R - 2, 2), (-7, R + 2, 3), (9, R + 1, 2), (20, R - 2, 2))):
        at = around(ang, 40 - i * 7 % 23, r)
        c = f.bone(f'hail{k}{i}', b, at)
        STONES.append((c, k, i))
        f.box(c, at, (w, w, w), ICE, turn=(35, ang, 40), draw=frost(i))

# the two bolts of the blow; only the attack shows them. They come down outside the arms; the last piece meets the fist
STRIKES = []
FX, FZ = 11.6, -36                                                                                                                    # where the fists land
for s, n in SIDES:
    b = f.bone('strike_' + n, None, (s * FX, 0, FZ))
    STRIKES.append(b)
    way = [(s * FX, 0, FZ), (s * (FX + 4), 8, FZ - 2), (s * (FX + 11), 20, FZ - 1), (s * (FX + 9), 27, FZ - 3), (s * (FX + 17), 42, FZ - 3), (s * (FX + 15), 49, FZ - 2), (s * (FX + 21), 64, FZ - 1)]
    for k, (p, q) in enumerate(zip(way, way[1:])):                                                                                      # a white core in a violet shell, broad where it hits
        f.beam(b, p, q, 1 if k else 3, 1 if k else 3, BOLT, extra=1)
        if k:
            f.beam(b, p, q, 3, 3, HALO, extra=3)
    for p, q in ((way[1], (s * (FX + 12), 1, FZ - 3)), (way[3], (s * (FX + 17), 18, FZ - 3)), (way[4], (s * (FX + 10), 35, FZ - 5))):
        f.beam(b, p, q, 1, 1, BOLT, extra=.6)
    for k, (x, y, size) in enumerate(((21, 66, (9, 6, 7)), (26, 67.4, (6, 5, 5)), (16, 67, (6, 5, 5)))):
        f.box(b, (s * (FX + x), y, FZ), size, PUFF, turn=(0, 12 * k, 8 - 8 * k), draw=puff(f's{k}', k == 0))
    f.sheet(b, (s * FX, .4, FZ), (23, 23), lambda c: [c.line(11, 11, x, y, '#e4f5ff' if k % 2 else FIRE[5], True) for k, (x, y) in enumerate(
        ((0, 9), (4, 1), (12, 3), (20, 0), (22, 10), (18, 17), (13, 22), (6, 18), (2, 21)))], axis='y')

# ---------------------------------------------------------------- motion

def leg(dz=0., lift=0., pitch=0., hz=0., hy=0.):
    """Turns of thigh, shin and foot that put the foot `dz` behind and `lift` above its rest place, pitched by `pitch`, while the
    hips are moved by (hz, hy)."""
    turn = lambda v, a: (v[0] * math.cos(a) + v[1] * math.sin(a), v[1] * math.cos(a) - v[0] * math.sin(a))  # v = (z, y)
    ang = lambda v: math.atan2(v[0], v[1])
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    phi, edge = math.radians(pitch), 5.6 if pitch > 0 else -5.6   # it rolls over its heel or its toes
    v = turn((ANKLE[0] - edge, ANKLE[1]), phi)
    to = (edge + dz + v[0] - HIP[0] - hz, lift + v[1] - HIP[1] - hy)
    l1, l2 = math.dist(HIP, KNEE), math.dist(KNEE, ANKLE)
    d = min(math.hypot(*to), l1 + l2 - .05)
    thigh = ang(to) + math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    knee = (math.sin(thigh) * l1, math.cos(thigh) * l1)
    a1 = wrap(thigh - ang((KNEE[0] - HIP[0], KNEE[1] - HIP[1])))
    a2 = wrap(ang((to[0] - knee[0], to[1] - knee[1])) - ang((ANKLE[0] - KNEE[0], ANKLE[1] - KNEE[1])))
    return [math.degrees(v) for v in (a1, a2 - a1, phi - a2)]


assert max(map(abs, leg())) < .01, f'the rest pose must solve to itself: {leg()}'


def legs(a, n, pose, keys=None, yaw=0., roll=0.):
    """`pose(t)`: the arguments of leg(). `yaw`, `roll`: what the thigh takes back of the turn of the hips, so that the foot stays put."""
    for k, bone in enumerate(('leg_', 'shin_', 'foot_')):
        a.turn(bone + n, x=lambda t, k=k: leg(*pose(t))[k], y=0 if k else yaw, z=0 if k else roll, keys=keys)


def flow(a, times, size=1., lean=lambda name, t: (0, 0, 0), grow=None, keys=32):
    """The fire: `lean` bends a whole flame (degrees in the frame of what it burns on, more at every joint), a wave runs up in it."""
    for i, names in enumerate(FLAMES):
        phase, k = i * .381, times[i % len(times)]
        rest = f.bones[names[0]]['turn']
        axes = matrix(rest).T

        def root(t, names=names, rest=rest, phase=phase, k=k):
            x, y, z = lean(names[0], t)
            now = degrees(matrix((x + size * 3 * math.sin(math.tau * (k * t + phase)), y, z + size * 3 * math.sin(math.tau * (k * t + phase + .3)))) @ matrix(rest))
            return [(p - q + 180) % 360 - 180 for p, q in zip(now, rest)]
        a.turn(names[0], *[lambda t, j=j, root=root: root(t)[j] for j in range(3)], keys=keys)
        for m, bone in enumerate(names[1:], 1):
            def joint(t, m=m, names=names, axes=axes, phase=phase, k=k):
                v = axes @ np.array(lean(names[0], t), float)
                return (v[0] + size * (3 + 3 * m) * math.sin(math.tau * (k * t + phase - .17 * m)), v[1], v[2] + size * (3 + 3 * m) * math.sin(math.tau * (k * t + phase + .3 - .17 * m)))
            a.turn(bone, *[lambda t, j=j, joint=joint: joint(t)[j] for j in range(3)], keys=keys)
        if grow:
            a.size(names[0], y=lambda t, i=i, phase=phase, k=k: grow(i, t) + size * .08 * math.sin(math.tau * (k * t + phase + .1)), keys=keys)


def handover(a, kind, bone, fn, keys):
    """A track whose end is the beginning of the next sector's: the way back lies inside the last millisecond."""
    late = [1 - k / 1000 / a.seconds for k in (10, 2, 1)]
    a.tracks[kind, bone] = [(t, *fn(t)) for t in [k / keys for k in range(keys)] + late] + [(1., *fn(0))]


TAU = math.tau

# idle: slow heavy breath, a double beat of the molten heart, the storm turns, hail falls
a = f.anim('idle', 4)
bob = wave(.7, .25)
a.move('hips', y=bob).turn('hips', y=wave(1.2, .1))
for s, n in SIDES:
    legs(a, n, lambda t: (0, 0, 0, 0, bob(t)))
    a.turn('arm_' + n, x=wave(2.6, 0), z=wave(1.6 * s, .1, mid=1 * s)).turn('fore_' + n, x=wave(3.4, -.1, mid=1)).turn('hand_' + n, x=wave(5, -.2), z=wave(4 * s, -.12))
    a.turn('grip_' + n, z=wave(4 * s, -.2, mid=-3 * s)).turn('tips_' + n, z=wave(7 * s, -.3, mid=-6 * s))
a.turn('waist', x=wave(1.2, .15), y=wave(1.2, .2)).turn('chest', x=wave(2.2, .08), y=wave(1.4, .3))
beat = ease([(0, 1), (.05, 1.07), (.12, 1), (.17, 1.045), (.25, 1), (.5, 1), (.55, 1.07), (.62, 1), (.67, 1.045), (.75, 1), (1, 1)])
a.size('heart', beat, beat, beat, keys=40)
a.turn('neck', x=wave(-2, .02), y=wave(3, .35)).turn('head', x=wave(-1.8, .92), y=wave(4, .28), z=wave(1.6, .5)).turn('jaw', x=wave(3, .95, mid=-2))
flow(a, (4, 3, 5), grow=lambda i, t: 1)
for k, b in enumerate(WISPS):
    ph = lambda t, k=k: (2 * t + k * .29) % 1
    a.move(b, y=lambda t, ph=ph: -8 + 18 * ph(t), x=lambda t, ph=ph, k=k: 2 * math.sin(TAU * ph(t) + k), z=lambda t, ph=ph: 5 * ph(t), keys=32)
    v = lambda t, ph=ph: max(.01, min(1, 4.5 * (ph(t) - .1), 1.8 * (.9 - ph(t))))
    a.size(b, v, v, v, keys=32)
for k, (run, b, burnt) in enumerate(zip(RUNS, DROPS, BURNS)):       # the drop swells, pulls the run long, tears off, falls, burns out; the next one wells up
    ph = lambda t, k=k: (t + k / 3) % 1
    pull = lambda t, ph=ph: ease([(0, 1), (.3, 1.05), (.52, 1.4), (.6, .8), (.8, .9), (1, 1)])(ph(t))
    fat = lambda t, ph=ph: ease([(0, .9), (.4, 1.15), (.56, 1.1), (.78, .3), (.84, .05), (.88, .05), (1, .9)])(ph(t))
    fall = lambda t, ph=ph: -70 * max(0, ph(t) - .52) ** 2 if ph(t) < .86 else 0
    blaze = lambda t, ph=ph: ease([(0, .7), (.4, 1), (.56, 1.1), (.74, 1.7), (.85, .05), (.88, .05), (1, .7)])(ph(t))
    a.size(run, y=pull, keys=48)
    a.move(b, y=lambda t, fall=fall, pull=pull: fall(t) / pull(t), keys=48)
    a.size(b, fat, lambda t, fat=fat, pull=pull: fat(t) / pull(t), fat, keys=48)
    a.size(burnt, *[lambda t, fat=fat, blaze=blaze: blaze(t) / fat(t)] * 3, keys=48)
handover(a, 'turn', 'turning', lambda t: (0, -120 * t, 0), 8)
a.turn('storm', x=wave(1.5, .1), z=wave(1.5, .4)).move('storm', y=wave(.8, .3))
for b, k, i in STONES:
    fall = lambda t, k=k, i=i: (13 * ((t - k) % 3) / 3 + i * .27) % 1
    top = f.bones[b]['at'][1]
    handover(a, 'move', b, lambda t, fall=fall, top=top: (0, SKY - 3 - (SKY - 6) * fall(t) - top, 0), 48)
    handover(a, 'size', b, lambda t, fall=fall: [max(.01, min(1, 9 * (fall(t) - .09), 9 * (.91 - fall(t))))] * 3, 48)
DARKNESS = ([(.05, .09), (.3, .34), (.37, .39), (.62, .7), (.88, .92)], [(.0, .04), (.18, .28), (.45, .5), (.53, .55), (.78, .84)])
for m, b in enumerate(BOLTS):
    handover(a, 'size', b, lambda t, k=m // 2, gaps=DARKNESS[m % 2]: [.01 if any(lo <= ((t - k) % 3) / 3 < hi for lo, hi in gaps) else 1.] * 3, 48)
for b in STRIKES:
    a.size(b, .01, .01, .01, keys=1)

# walk: a slow stamp; the feet stay where they are set down
STEP, HOLD = 60, .56  # units per cycle; share of it that a foot carries
f.stride = round(STEP * f.scale / 16, 2)


def tread(t, hy):
    """Set down on the heel, carried back by the ground, off over the toes, swung forward high."""
    u = t % 1
    if u < HOLD:
        k = u / HOLD
        return STEP * HOLD * (k - .5), 0, -24 * max(0, (k - .7) / .3) ** 1.6 + 13 * max(0, 1 - k / .14), 0, hy
    k = (u - HOLD) / (1 - HOLD)
    e = k * k * (3 - 2 * k)
    return STEP * HOLD * (.5 - e), 6 * math.sin(math.pi * k) ** 1.1, -24 - 22 * math.sin(math.pi * min(1, k * 1.5)) + 37 * e ** 1.5, 0, hy


a = f.anim('walk', 1.3, keys=24)
bob = wave(1.2, .56, times=2, mid=-2.6)
a.move('hips', y=bob).turn('hips', y=wave(6, .25), z=wave(2.6, .02))
for s, n in SIDES:
    p = 0 if s == 1 else .5
    legs(a, n, lambda t, p=p: tread(t + p, bob(t)), yaw=wave(-6, .25), roll=wave(-2.6, .02))
    a.turn('arm_' + n, x=wave(-20, .22 + p, mid=2), z=wave(2 * s, .1, times=2)).turn('fore_' + n, x=wave(-12, .12 + p, mid=7)).turn('hand_' + n, x=wave(-10, .03 + p)).turn('grip_' + n, z=-14 * s).turn('tips_' + n, z=-34 * s)
a.turn('waist', x=-4, y=wave(-4, .23), z=wave(-1.6, .02)).turn('chest', x=wave(1.8, .5, times=2, mid=-6), y=wave(-8, .2), z=wave(-2, .02))
a.turn('neck', x=wave(1.6, .35, times=2, mid=5), y=wave(4, .2)).turn('head', x=wave(2.4, .25, times=2, mid=4), y=wave(4, .18)).turn('jaw', x=wave(4, .2, times=2, mid=-3))
flow(a, (2, 1), .8, lambda name, t: (9 + 4 * math.sin(TAU * (2 * t + .1)), 0, 0), keys=20)
a.turn('storm', x=wave(1.5, .1, times=2, mid=2))
hang = lambda *turns: lambda t: -.85 * sum(v(t) for v in turns)             # the blood on the arm hangs straight down, whatever the arm does
a.turn(RUNS[0], x=wave(8, 0, times=2, mid=9)).turn(RUNS[1], x=wave(8, .1, times=2, mid=4)).turn(RUNS[2], x=hang(wave(-20, .22, mid=2), wave(-12, .12, mid=7)))

# air: a leap: knees up, arms thrown wide, all the fire whipping upwards
a = f.anim('air', 1.1, keys=20)
a.move('hips', y=wave(1.4, .4)).turn('waist', x=wave(3, .1, mid=6), z=wave(2, .2)).turn('chest', x=wave(3, 0, mid=6), y=wave(4, .1))
a.turn('neck', x=wave(2, .05, mid=-8)).turn('head', x=wave(3, .9, mid=-8)).turn('jaw', x=wave(4, .2, mid=-14))
for s, n in SIDES:
    p = .5 if s == 1 else 0
    legs(a, n, lambda t, s=s, p=p: ((-7 if s == 1 else 6) + 2 * math.sin(TAU * (t + p)), 6 + 1.5 * s + 1.5 * math.sin(TAU * (t + p + .2)), -28))
    a.turn('arm_' + n, x=wave(8, .1 + p, mid=16), z=wave(6 * s, .3, mid=40 * s)).turn('fore_' + n, x=wave(9, p, mid=30)).turn('hand_' + n, x=wave(8, p - .12, mid=8)).turn('grip_' + n, z=wave(6 * s, p, mid=8 * s)).turn('tips_' + n, z=wave(8 * s, p - .1, mid=6 * s))
flow(a, (2, 3), 1.3, lambda name, t: (-5, 0, 0), grow=lambda i, t: 1.16, keys=24)
a.turn('storm', x=wave(5, .1), z=wave(5, .35)).move('storm', y=-4)
a.turn(RUNS[0], x=wave(8, 0, times=2, mid=-10)).turn(RUNS[1], x=wave(8, .1, times=2, mid=4)).turn(RUNS[2], x=hang(wave(8, .6, mid=16), wave(9, .5, mid=30)))

# attack: both fists over the head, down, and the lightning follows them
a = f.anim('attack', .5, loop=False, keys=20)
hit = lambda up, down, late=0.: ease([(0, 0), (.28 + late, up), (.5 + late, down), (.68 + late, down * .85), (1, 0)])
hz, hy = hit(2, -6), hit(1.2, -19.6)
a.move('hips', y=hy, z=hz)
for s, n in SIDES:
    legs(a, n, lambda t: (0, 0, 0, hz(t), hy(t)))
    a.turn('arm_' + n, x=hit(150, 62), y=hit(0, 8 * s), z=hit(-16 * s, -14 * s)).turn('fore_' + n, x=hit(38, -8, .03)).turn('hand_' + n, x=hit(-24, 18, .05))
    fist = lambda deg: ease([(0, 0), (.16, deg), (.76, deg), (1, 0)])
    a.turn('grip_' + n, z=fist(-34 * s)).turn('tips_' + n, z=fist(-82 * s))
a.turn('waist', x=hit(8, -18)).turn('chest', x=hit(16, -24)).turn('neck', x=hit(4, 14)).turn('head', x=hit(12, 16)).turn('jaw', x=ease([(0, 0), (.28, -22), (.66, -24), (1, 0)]))
late = lambda name: name.startswith(('sho', 'mane'))                  # these stay behind the blow, or they would hide the skull
flow(a, (1,), 0, lambda name, t: (hit(-7, 25 if late(name) else 13, .03)(t), 0, 0), keys=20,
     grow=lambda i, t: ease([(0, 1), (.3, .85), (.54, 1.1 if late(FLAMES[i][0]) else 1.2 if FLAMES[i][0].startswith('nape') else 1.35), (1, 1)])(t))
for m, b in enumerate(STRIKES):
    on = lambda t, m=m: 1.99 if .47 <= t < .6 or .65 + .05 * m <= t < .74 + .05 * m else 1
    a.size(b, on, on, on, keys=40)
a.turn('storm', x=hit(-6, 6, .03)).move('storm', y=hit(2, -25, .03), z=hit(0, -6, .03))                       # the blow pushes the weather down and away
spread = ease([(0, 1), (.31, .96), (.53, 1.15), (.72, 1.1), (1, 1)])
a.size('storm', spread, 1, spread)
for b in RUNS:                                                        # they would hang upwards from the lifted arm
    v = ease([(0, 1), (.12, .05), (.7, .05), (1, 1)])
    a.size(b, v, v, v)

# appear: a heap of burnt iron; the fire bursts out of it, it rises and roars, the storm gathers
a = f.anim('appear', 1.3, loop=False, keys=26)
rise = lambda low, over=0., t0=.2, t1=.62: ease([(0, low), (t0, low), (t1, over), (.78, over * .85), (1, 0)])
hy = rise(-20, .8)
a.move('hips', y=hy)
for s, n in SIDES:
    legs(a, n, lambda t: (0, 0, 0, 0, hy(t)))
    a.turn('arm_' + n, x=rise(44, -14, .24, .64), z=rise(-14 * s, 26 * s, .24, .64)).turn('fore_' + n, x=rise(26, 22, .26, .66)).turn('hand_' + n, x=rise(20, -18, .28, .68))
a.turn('waist', x=rise(-26, 6)).turn('chest', x=rise(-34, 12, .24, .64)).turn('neck', x=rise(-16, 8, .28, .68)).turn('head', x=rise(-18, 16, .3, .68))
a.turn('jaw', x=ease([(0, 4), (.4, 4), (.62, -28), (.82, -26), (1, 0)]))
for i, names in enumerate(FLAMES):
    d = .025 * (i * 5 % 7)
    v = ease([(0, .05), (.12 + d, .05), (.5 + d, 1.35), (.8, 1.2), (1, 1)])
    a.size(names[0], ease([(0, .3), (.12 + d, .3), (.45 + d, 1), (1, 1)]), v, 1)
v = ease([(0, .01), (.45, .01), (.8, 1.08), (1, 1)])
a.size('storm', v, v, v)

f.export()
