"""Moon: a noble of ageless beauty, silver hair to the thighs, bright red eyes, the phantom crimson moon at the back. The bat wings are
worn as a cloak and open flat, wine red inside: `solve` turns wrist and finger directions into bone turns, so the skins between the
fingers stay closed in every pose. Legs are posed by where the foot stands (`leg`), so that feet neither slide nor sink."""
import math

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, wave

COAT = Mat(['#0f0c16', '#1a1523', '#282133', '#3b3149', '#554863', '#786884', '#9f8fa6'], 'plain', soft=.1, lit=.44, contrast=.22)
WINE = Mat(['#25060f', '#430b18', '#6a1222', '#931d2d', '#bd3339', '#dd5a4e'], 'plain', soft=.15, lit=.5, contrast=.5)
SKIN = Mat(['#a87a80', '#cf9c98', '#ecc0b6', '#fbd6ca', '#ffe6db', '#fff3ec'], 'plain', soft=0, lit=.78, contrast=.1, edge=.2)
HAIR = Mat(['#7f85a9', '#a4abc8', '#bfc6dc', '#d6dcea', '#eaeef7', '#ffffff'], 'locks', soft=.1, lit=.62, edge=0)
SILVER = Mat(['#3a3c50', '#5e6279', '#8d93a9', '#bcc2d1', '#e4e8ef', '#ffffff'], 'plain', soft=.1, lit=.62)
BOOT = Mat(['#0f0c16', '#1b1624', '#2c2538', '#44394f', '#665871', '#8e7f97'], 'plain', soft=.1, lit=.46, contrast=.4)
LIMB = Mat(['#150d15', '#251923', '#392833', '#533c48', '#755864', '#9d7d85'], 'plain', soft=0, lit=.5, contrast=.15)
CLAW = Mat(['#3b2a33', '#6d515b', '#a58a8d', '#d6c3bf'], 'plain', soft=.1, contrast=.4)
OUT = Mat(['#2a0b16', '#430f1f', '#5f1529', '#7c1b30', '#9c2a3a', '#c24a50'], 'plain', soft=0)
IN = Mat(['#38060f', '#5a0c1b', '#811426', '#a92132', '#cc3a40', '#e8655a'], 'plain', soft=0)
TRIM, TRIM_LOW = '#ccd1de', '#7e849b'
MOONLIT = '#4c1020'  # the light of the moon along the wings


def locks(self, face, w, h, x, y, rnd):
    """Smooth strands: columns light, mid and dark; `lane` is the same for all pieces of a tress, so that they run on over its joints."""
    lane = self.opt.get('lane', 0)
    t = np.array([.07, .02, -.05, .09, -.14, 0, .05, -.09])[(x.astype(int) + lane) % 8]
    if face in ('top', 'bottom') or h < 3:
        return t
    long = np.array([rnd.randrange(3, 9) for _ in range(w)])[x.astype(int)]  # some strands end within the piece
    return t + np.where((y > h - long) & ((x.astype(int) + lane) % 3 == 0), -.07, 0)


Mat._locks = locks

# the long hair turns against the head, so that it goes on hanging down when they look up or down
f = Form('moon', scale=.75, stride=2.7, look={'neck': .3, 'head': .55, 'hair': -.6, 'lock_r0': -.65, 'lock_l0': -.65})
SIDES = ((1, 'r'), (-1, 'l'))
V = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


SUNS = [unit((.2, 1, -.7)), unit((-.2, 1, .7))]
OUTSIDE = dict(front=(0, 0, -1), back=(0, 0, 1), right=(1, 0, 0), left=(-1, 0, 0), top=(0, 1, 0), bottom=(0, -1, 0))


def even(mat, turn, lit):
    """Skins for a turned box that take back most of the game's own shading, so that pale things stay pale on every side."""
    m = matrix(turn)
    light = {face: min(1, .4 + .6 * sum(max(0, m @ V(*n) @ l) for l in SUNS)) for face, n in OUTSIDE.items()}
    return {face: mat.but(lit=min(.97, lit + .75 * (.74 - v)) - TONE.get(face, 0)) for face, v in light.items()}


TONE = dict(top=.16, bottom=-.24, front=.03, back=-.03)  # what Mat.tone adds by itself


def slab(bone, a, b, wide, deep, mat, side=(1, 0, 0), extra=0., lit=None, **more):
    """`beam` with even light."""
    a, b = V(*a), V(*b)
    turn = aim(b - a, side)
    f.box(bone, (a + b) / 2, (wide, max(1, round(float(np.linalg.norm(b - a)) + extra)), deep), even(mat, turn, mat.lit if lit is None else lit), turn=turn, **more)


def leaf(bone, middle, size, draw, **more):
    """A cut-out cloth with two different sides, `draw(face, canvas)`: two single faces a hair apart, each with its own light."""
    for face, z in (('front', .4), ('back', -.4)):
        f.box(bone, V(*middle) + V(0, 0, z), (*size, 1), {}, only=face, draw=draw, **more)


# ---------------------------------------------------------------- hips and legs

HIP, THIGH, SHIN = V(2.8, 38, 0), 17.5, 16.5


def leg(fore, ankle, pitch=0., hip=38.):
    """Turns of thigh, shin and foot that put the ankle `fore` units ahead of the hip and at height `ankle`, the sole at `pitch`."""
    high = hip - ankle
    d = min(math.hypot(fore, high), THIGH + SHIN - .02)
    a = math.degrees(math.atan2(fore, high) + math.acos((THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d)))
    b = math.degrees(math.acos((THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN))) - 180
    return a, b, pitch - a - b


# the weight rests on the right leg, the left one is set forward with a loose knee; hips and shoulders tilt against each other
STAND_AT = {'r': (-1.6, 4, 0), 'l': (5.4, 5.6, -17)}  # ahead, height of the ankle, pitch
STAND = {n: leg(*v) for n, v in STAND_AT.items()}
OUTWARD = {'r': (-5, 0), 'l': (12, -1)}

f.bone('hips', None, (0, 40, 0), (0, 0, 2.5))
f.box('hips', (0, 39.6, 0), (10, 5, 6), COAT)
f.box('hips', (0, 36.6, 0), (9, 3, 5), BOOT)
for s, n in SIDES:
    a, b, c = STAND[n]
    at = HIP * (s, 1, 1)
    f.bone('leg_' + n, 'hips', at, (a, OUTWARD[n][0], OUTWARD[n][1] - 2.5))
    f.box('leg_' + n, at + V(0, -4, 0), (5, 9, 5), BOOT)
    f.box('leg_' + n, at + V(0, -12.4, 0), (4, 11, 4), BOOT, grow=.1)
    f.bone('shin_' + n, 'leg_' + n, at - V(0, THIGH, 0), (b, 0, 0))

    def boot(face, c):
        if face not in ('top', 'bottom'):
            c.rect(0, 1, c.w, 1, TRIM)
    f.box('shin_' + n, at + V(0, -20.4, .2), (4, 8, 5), BOOT.but(lit=.54), grow=.12, draw=boot)
    f.box('shin_' + n, at + V(0, -28.2, .1), (3, 12, 4), BOOT.but(lit=.5), grow=.1)
    f.bone('foot_' + n, 'shin_' + n, at - V(0, THIGH + SHIN, 0), (c, 0, 0))
    f.box('foot_' + n, at + V(0, -34.4, -.6), (3, 4, 5), BOOT.but(lit=.5), turn=(24, 0, 0), grow=.05)
    f.box('foot_' + n, at + V(0, -37, -2.6), (3, 2, 7), BOOT.but(lit=.56), draw=lambda face, c: face == 'front' and c.rect(0, 1, 3, 1, TRIM_LOW))
    f.box('foot_' + n, at + V(0, -36.9, 1.9), (2, 2, 2), SILVER.but(lit=.4), grow=.08)

# ---------------------------------------------------------------- the coat below the waist: panels round the body, open in front

f.bone('skirt', 'hips', (0, 42, 0))
FOLDS = [-.08, .06, .14, .06, -.02, -.1, -.02, .1, .04]


def cloth(last, edge, shift=0):
    def draw(face, c):
        if face in ('top', 'bottom'):
            return
        if c.w > 2:
            m, base = (COAT, .44) if face == 'front' else (WINE, .36)
            t = np.array([[base + FOLDS[(x + shift) % 9] * (1.1 if face == 'front' else .7) + (.05 if not last else .03) * (.5 - y / c.h) for x in range(c.w)] for y in range(c.h)])
            c.px[:] = m.but(soft=0).ink(t, c.w, c.h)
        if edge and (face == 'front' or c.w < 3):
            c.rect(0 if edge == 'left' else c.w - 1, 0, 1, c.h, TRIM)
        if last and face != 'back':
            c.rect(0, c.h - 2, c.w, 1, TRIM)
            c.rect(0, c.h - 1, c.w, 1, TRIM_LOW)
    return draw


coats = []
for a, low, flare in ((36, 14, 8), (80, 13, 4), (128, 9, 9), (180, 7, 10)):
    for s, n in SIDES[:1 if a == 180 else 2]:
        name = f'coat{a}_{n}'
        at = V(s * 4.7 * math.sin(math.radians(a)), 42.6, -3. * math.cos(math.radians(a)))
        half = round((43 - low) * .46)
        rest = round(43 - low) - half
        edge = ('right' if s == 1 else 'left') if a == 36 else None
        f.bone(name + '_0', 'skirt', at, (flare + (7 if name == 'coat36_l' else 0), -s * a, 0))
        f.box(name + '_0', at + V(s * .9 if edge else 0, .5 - half / 2, -.4 - .07 * (a % 7)), (8, half, 1), COAT, draw=cloth(False, edge, 1 if s == 1 else 0))
        low_at = at - V(0, half - .5, 0)
        f.bone(name + '_1', name + '_0', low_at, (3, 0, 0))
        f.box(name + '_1', low_at + V(s * 1.3 if edge else 0, .7 - rest / 2, -.55 - .07 * (a % 7)), (9, rest, 1), COAT, draw=cloth(True, edge), turn=(0, 0, s * 2 if edge else 0),
              pivot=low_at + V(-s * 3.2 if edge else 0, 0, 0))
        coats.append((s * a, (name + '_0', name + '_1')))

# ---------------------------------------------------------------- waist, chest, collar

f.bone('waist', 'hips', (0, 42, 0), (0, 0, -2))
f.box('waist', (0, 43.6, 0), (8, 5, 5), COAT, grow=.1, draw=lambda face, c: face == 'front' and (c.rect(3, 0, 2, 5, WINE.ramp[3]), c.rect(2, 0, 1, 5, TRIM), c.rect(5, 0, 1, 5, TRIM)))
f.box('waist', (0, 43.7, 0), (8, 1, 5), SILVER.but(lit=.5), grow=.45)
f.bone('chest', 'waist', (0, 46, 0), (0, 3, -2.5))
f.bone('ribs', 'chest', (0, 50, 0))


def bodice(face, c):
    """The wine red waistcoat shows between the silver edges of the coat, wider towards the throat; a row of buttons on both sides."""
    if face != 'front':
        return
    m, wide = c.w // 2, [3, 3, 3, 2, 2, 2, 1, 1] if c.w > 11 else [1] * 5
    for y, k in enumerate(wide):
        c.rect(m - k, y, 2 * k + 1, 1, WINE.ramp[3])
        c.set(m, y, WINE.ramp[2])
        for x in (m - k - 1, m + k + 1):
            c.set(x, y, TRIM)


f.box('ribs', (0, 48, 0), (9, 5, 6), COAT, draw=bodice)
f.box('ribs', (0, 53, 0), (13, 8, 7), COAT, draw=bodice)
for s, n in SIDES:
    f.beam('ribs', (s * 1.6, 57.6, .4), (s * 9, 55.6, .3), 3, 6, COAT.but(lit=.5), side=(0, 1, 0))
f.bone('collar', 'chest', (0, 57, 0))
for a, w, tall, lean in ((180, 7, 7, 14), (128, 6, 7, 18), (78, 5, 6, 22)):
    for s in (1, -1)[:1 if a == 180 else 2]:
        at = V(s * 3.2 * math.sin(math.radians(a)), 56.8, .6 - 3.4 * math.cos(math.radians(a)))
        f.box('collar', at + V(0, tall / 2, -.4), (w, tall, 1), COAT.but(lit=.5), back=WINE.but(lit=.55), turn=(-lean, -s * a, 0), pivot=at,
              draw=lambda face, c: face not in ('top', 'bottom') and c.rect(0, 0, c.w, 1, TRIM), top=SILVER.but(lit=.3))

# ---------------------------------------------------------------- head

f.bone('neck', 'chest', (0, 57, .4), (0, -2, 1.5))
f.beam('neck', (0, 55.5, .8), (0, 63, .2), 4, 4, SKIN.but(lit=.5))
f.bone('head', 'neck', (0, 62, 0), (4, -3, 3))
PORCELAIN = '#ffe9df'
SHADE = Mat(['#ffdccf'] * 3, edge=0, soft=0)  # warm where the game darkens it
FACE = dict(k='#2b1222', K='#4a2436', L='#8d5f69', r='#c8102a', R='#ff2a48', h='#ffb9c6', w='#fff6f4', b='#c9b3b4', m='#e58d92', M='#cc6b76', c='#ffdcd2', s='#f3d3cb')


def paint(rows, flip=False):
    """Even porcelain, then the features."""
    def draw(face, c):
        if face == 'front':
            c.rect(0, 0, c.w, c.h, PORCELAIN)
            c.art(rows, FACE, glow='rRh', flip=flip)
    return draw


# a narrow front and two cheeks turned to the sides carry the face, so that the eyes are seen in profile too. Rows from brow to chin:
# (top, high, width of a cheek, cheek from the outer end to the nose, front, half width and front of the skull behind)
CHEEK = 30
for y, high, wide, cheek, front, half, z in (
        (73, 7, 4, ['....', '....', 'bbb.', '....', '.kKL', '.whr', '.wRR'], ['...'] * 7, 5, -3),
        (66, 2, 3, ['.cc', '...'], ['...', '.s.'], 4, -3.4),
        (64, 1, 2, ['..'], ['mMm'], 3, -3.9),
        (63, 1, 1, ['.'], ['...'], 2, -4.4)):
    f.box('head', (0, y - high / 2, -4), (3, high, 2), SHADE, draw=paint(front))
    for s, n in SIDES:
        edge = V(s * 1.5, y - high / 2, -5)
        f.box('head', edge + V(s * wide / 2, 0, 1), (wide, high, 2), SHADE, turn=(0, -s * CHEEK, 0), pivot=edge, draw=paint(cheek, s == -1))
    deep = round((2 if y < 70 else 5) - z)
    f.box('head', (0, y - high / 2, z + deep / 2), (2 * half, high, deep), SHADE)
f.box('head', (0, 65.9, -4.8), (1, 2, 1), SHADE.but(ramp=['#ffeee4'] * 3), turn=(-13, 0, 0), only='front right left')

# hair: parted in the middle. Every tress is a line of flat pieces that starts at the parting, lies on the round of the head and then falls
f.box('head', (0, 73.2, .4), (10, 3, 9), even(HAIR, (0, 0, 0), .4))
f.box('head', (0, 67.6, 3.6), (11, 12, 5), even(HAIR, (0, 0, 0), .42))
f.bone('hair', 'head', (0, 66, 4))


def point(face, c):
    """The end of a tress, cut to a point."""
    for y in range(c.h):
        left = (c.h - y) / c.h * 1.7  # the share of the width that is left
        for x in range(c.w):
            if face in ('right', 'left') and left < .8 or face in ('front', 'back') and abs(x + .5 - c.w / 2) > left * c.w / 2 + .01:
                c.set(x, y, None)


def strand(name, parent, points, sizes, across, rigid=2, lit=.58):
    """A tress along `points`; the first `rigid` pieces lie on the head with their width along `across`, every other one has its own
    bone and looks away from the middle of the body."""
    names, points, lane = [], [V(*p) for p in points], sum(map(ord, name))
    for i, (p, q) in enumerate(zip(points, points[1:])):
        mid = (p + q) / 2
        out = mid * (1, 0, 1)
        bone = 'head' if i < rigid else f.bone(f'{name}{i - rigid}', names[-1] if names else parent, p)
        names += [bone] * (i >= rigid)
        slab(bone, q, p, *sizes[i], HAIR.but(lane=lane), side=across if i < rigid else np.cross(p - q, out), extra=.8, lit=lit - .02 * i, grow=.1 - .04 * i, draw=point if i == len(sizes) - 1 else None)
    return names


back = [strand('hair_m', 'hair', ((0, 75.4, 2.4), (0, 73.6, 5.6), (0, 67, 7), (0, 58, 8.4), (.5, 49, 9.2), (0, 40, 9.6), (-1.4, 31, 10), (-.6, 22.5, 11)),
               ((6, 2), (6, 2), (6, 2), (5, 2), (5, 2), (4, 1), (3, 1)), (-1, 0, 0))]
lock = {}
END = {'r': ((3.8, 40, 9.6), (5.4, 32.6, 10), (8, 27, 10.8)), 'l': ((4.4, 41.6, 9.6), (4.6, 36, 10), (7, 31.4, 10.8))}
SIDE = {'r': ((7.2, 47, 8.4), (9.6, 41, 9.6)), 'l': ((8.4, 44.4, 8.4), (11.4, 38.6, 9.8))}
FRONT = {'r': ((8.3, 58.4, -2.6), (7, 52.6, -5.8), (5.8, 47, -6.6), (6.6, 41.4, -7.4)), 'l': ((8.2, 59, -2.6), (6.7, 53.8, -5.6), (6.4, 49.4, -6.3), (7.6, 45, -7))}
for s, n in SIDES:
    way = lambda *points: [(s * x, y, z) for x, y, z in points]
    # over the forehead to the temple; short, so that brow and eye stay free from the side
    strand('bang_' + n, 'head', way((0, 74.8, -4.2), (3, 73.8, -5), (5.1, 71, -3.9), (6.1, 67.4, -2.2)), ((3, 1), (3, 1), (2, 1)), (.45 * s, .8, .3), 3, .56)
    lock[n] = strand('lock_' + n, 'head', way((.6, 75.7, -1.8), (4.2, 74, -1.8), (6, 69.6, .3), (6.8, 64, .3), *FRONT[n]), ((4, 2), (4, 2), (3, 2), (2, 2), (2, 2), (2, 2), (2, 1)), (0, 0, 1), 3, .6)
    back.append(strand('side_' + n, 'hair', way((.6, 75.9, 1.6), (4.3, 74, 2.2), (6.2, 68.6, 3.4), (7, 60, 5.4), (7, 53, 7.4), *SIDE[n]), ((4, 2), (4, 2), (4, 2), (4, 2), (3, 2), (2, 1)), (-.2 * s, 0, 1)))
    back.append(strand('hair_' + n, 'hair', way((.8, 75.4, 4.2), (3.6, 72.6, 5.8), (4.6, 66, 6.8), (4.6, 57, 8.2), (3.6, 48, 9.2), *END[n]), ((4, 2), (4, 2), (4, 2), (4, 2), (4, 2), (3, 1), (2, 1)), (-.8 * s, 0, .6)))

# ---------------------------------------------------------------- arms


def hand(n, wrist, way, side, thumb, curl):
    """A slender pale hand: palm along `way`, four closed fingers next to each other along `side`, softly bent, each with its own bone."""
    bone, way, side = 'hand_' + n, unit(way), unit(side)
    down = np.cross(way, side) * thumb
    slab(bone, wrist - way * .6, wrist + way * 3.4, 4, 2, SKIN, side=side, grow=-.25, lit=.62)
    for k in range(4):
        root = wrist + way * 3 + side * (k - 1.5) * .84
        f.bone(f'finger{k}_{n}', bone, root)
        bent = curl * (.7 + .12 * k)
        knee = root + unit(way + down * bent * .5) * (2.6 + (.5 if k in (1, 2) else 0))
        slab(f'finger{k}_{n}', root - way * .5, knee, 1, 1, SKIN, side=side, extra=.3, grow=.03 * (k % 2), lit=.62 - .1 * (k % 2))
        slab(f'finger{k}_{n}', knee, knee + unit(way + down * bent * 1.5) * 2.4, 1, 1, SKIN, side=side, grow=-.1 + .03 * (k % 2), lit=.68 - .1 * (k % 2))
    root = wrist + way * .8 - side * 1.5
    slab(bone, root, root + unit(way - side * .35 + down * .6) * 3.4, 1, 1, SKIN, side=side, lit=.6)


ARMS = {'r': (V(8.6, 55, 0), V(10.4, 44.6, 1.6), V(9.8, 35.2, -1.6)), 'l': (V(-8.6, 55, 0), V(-11, 44.8, .8), V(-4.6, 44, -7.6))}
for s, n in SIDES:
    a, b, c = ARMS[n]
    f.bone('arm_' + n, 'chest', a)
    f.box('arm_' + n, a + V(s * .5, -.6, 0), (5, 5, 5), COAT.but(lit=.54), turn=(0, 0, s * 14), grow=.1)
    f.beam('arm_' + n, b, a, 4, 4, COAT.but(lit=.48), extra=1)
    f.bone('fore_' + n, 'arm_' + n, b)
    way = unit(c - b)
    f.beam('fore_' + n, c - way, b, 4, 4, COAT.but(lit=.5), extra=1, grow=-.05)
    f.beam('fore_' + n, c - way * 4, c - way * .2, 5, 5, WINE.but(lit=.56), draw=lambda face, c: face not in ('top', 'bottom') and c.rim(TRIM, 'top bottom'))
    f.bone('hand_' + n, 'fore_' + n, c)
PALM = {'r': ((-.1, -.97, -.2), (-.45, -.1, .85)), 'l': ((.8, .5, -.12), (.4, -.8, -.3))}
hand('r', ARMS['r'][2], *PALM['r'], 1, .5)
hand('l', ARMS['l'][2], *PALM['l'], -1, .35)
f.item('right', 'hand_r', ARMS['r'][2] + V(-.5, -3.6, -1.4), (6, 0, 0), size=1.15)
f.item('left', 'hand_l', ARMS['l'][2] + V(2, 1, -1.6), (0, 0, 0), size=1.1)

# ---------------------------------------------------------------- the moon

MOON, R = V(0, 57, 13), 24
f.bone('moon', 'chest', MOON)


SEAS = ((-8, -9, 10, 7), (11, -5, 6, 8), (-13, 8, 5, 6), (5, 12, 8, 4.5))  # middle and half width


def disc(face, c):
    """A soft see-through full moon: four seas, light gathering in its edge, a halo."""
    y, x = np.mgrid[0:c.h, 0:c.w] + .5 - c.h / 2
    d = np.hypot(x, y)
    m = Mat(['#6e0419', '#8a071e', '#a40a22', '#b80f26', '#c8142a', '#dc2433'], soft=0)
    sea = np.max([1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2 for cx, cy, rx, ry in SEAS], 0) + .7 * m._noise(c.w, c.h, c.rnd, 5)
    t = .74 - .34 * np.clip(sea * 2.4, 0, 1) + .1 * m._noise(c.w, c.h, c.rnd, 7)
    c.px[:] = m.ink(t, c.w, c.h)
    # the game shows both sides of it alike: thin where the bearer stands before it, so that hair and shoulders are seen through it from behind
    thick = np.clip((np.hypot(x / 13, (y - 4) / 22) - .55) / .75, 0, 1)
    c.px[..., 3] = np.where(d < R, 100 + 86 * thick * thick * (3 - 2 * thick) + 14 * np.clip(sea * 2.4, 0, 1), 0)
    for near, far, colour in ((R - 2.2, R - 1, (222, 34, 50, 214)), (R - 1, R, (240, 58, 66, 222))):
        c.px[(d >= near) & (d < far)] = colour
    for k, alpha in enumerate((110, 80, 54, 32, 15)):
        c.px[(d >= R + k) & (d < R + k + 1)] = (220, 22, 44, alpha)
    c.lit[:] = c.px[..., 3] > 0


f.box('moon', MOON, (2 * R + 10, 2 * R + 10, 0), {}, draw=disc)
f.ring('moon', MOON, R - .4, 28, (6, 1, 1), Mat(['#f03a42'], glow=True, veil=.45, soft=0, edge=0), grow=-.25)  # so that it does not vanish from the side

# ---------------------------------------------------------------- wings

A, HUM, FORE = V(3.5, 53, 4.5), 10.5, 15
LONG = (43, 47, 50, 50)
OPEN = (-84, -55, -26, 7)  # where the fingers point when the wing is flat: degrees from straight out
WRIST = V(19, 70, 6)
SPAN = [math.radians(b - a) for a, b in zip(OPEN, OPEN[1:])]
BOW = 1.6  # the fingers are bent a little, all to the same side


def fan(angles=OPEN, wrist=WRIST, sweep=(0, 0, 0, 0), bend=(.2, -1, .3)):
    """An open wing: fingers at `angles` in the frontal plane, each then swept to the front by its own `sweep` degrees; the skin next to
    the body widens as the wing is raised."""
    d = [matrix((0, w, 0)) @ V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) for a, w in zip(angles, sweep)]
    u = matrix((0, sweep[0], 0)) @ V(math.sin(math.radians(angles[0])), -math.cos(math.radians(angles[0])), 0)
    inn = math.tan(math.radians(25.5 + angles[0] - OPEN[0])) / math.tan(math.radians(25.5))
    return dict(W=V(*wrist), d=d, u=u, inn=inn, bend=V(*bend))


TIPS = np.array([(6, 11, 11.5), (16.5, 9, 10), (18.5, 10, -5), (5.5, 12, -14)])


def cloak(tips=TIPS, wrist=(11, 58.6, -.4), inn=.4, u=(-1, 0, .1), bend=(-.5, -1, .3)):
    """A folded wing: the finger tips stand round the body."""
    W = V(*wrist)
    return dict(W=W, d=[unit(V(*t) - W) for t in tips], u=V(*u), inn=inn, bend=V(*bend))


def between(p, q, k):
    """Part of the way from one pose to the other, the fingers turning at an even pace."""
    def slerp(a, b):
        w = math.acos(np.clip(a @ b, -1, 1))
        return a if w < 1e-6 else (a * math.sin((1 - k) * w) + b * math.sin(k * w)) / math.sin(w)
    return dict(W=p['W'] + (q['W'] - p['W']) * k, d=[slerp(a, b) for a, b in zip(p['d'], q['d'])], u=slerp(unit(p['u']), unit(q['u'])),
                inn=p['inn'] + (q['inn'] - p['inn']) * k, bend=p['bend'] + (q['bend'] - p['bend']) * k)


def frame(x, toward):
    x = unit(x)
    y = unit(np.asarray(toward, float) - (toward @ x) * x)
    return np.stack([x, y, np.cross(x, y)], 1)


def solve(p):
    """Turns of the right wing's bones, each in the frame of its parent, and the widths of the skins. The chain runs arm, wrist, first
    finger, second finger and so on: a finger only turns within the skin before it (z) and folds the next skin (x), so that nothing
    comes apart even while two animations add up."""
    W, d = p['W'], p['d']
    far = min(np.linalg.norm(W - A), HUM + FORE - .05)
    way = unit(W - A)
    c = (HUM ** 2 + far ** 2 - FORE ** 2) / (2 * HUM * far)
    elbow = way * HUM * c + unit(p['bend'] - (p['bend'] @ way) * way) * HUM * math.sqrt(max(0, 1 - c * c))
    arm = lambda v: frame(v, np.cross((0, 0, 1), v))
    fins = [frame(d[i], d[i + 1]) for i in range(3)]
    fins.append(frame(d[3], frame(d[3], d[2])[:, 1] * -1))
    turn = {'hum': arm(elbow), 'fore_w': arm(elbow).T @ arm(way * far - elbow), 'wrist': arm(way * far - elbow).T, 'fin0': fins[0],
            'inn': fins[0].T @ frame(d[0], -p['u'])}
    fold = [math.acos(np.clip(d[i] @ d[i + 1], -1, 1)) for i in range(3)]
    # a skin that is pressed together gets shorter along its upper finger, so every finger is as long as the skin before it
    long = [math.prod(math.cos(b) / math.cos(a) for a, b in zip(SPAN, fold)) ** .55]
    size = {'inn': (long[0], p['inn'])}
    for i in range(3):
        turn[f'fin{i + 1}'] = fins[i].T @ fins[i + 1]
        long.append(long[i] * math.cos(SPAN[i]) / math.cos(fold[i]))
        size[f'web{i}'] = long[i], long[i] * math.tan(fold[i]) / math.tan(SPAN[i])
    for i in range(4):  # and less bent
        size[f'ray{i}'] = long[i], .6 + .4 * size[f'web{min(i, 2)}'][1]
    return turn, size


REST = cloak()
rest_turn, rest_size = solve(REST)
rest_turn = {k: degrees(m) for k, m in rest_turn.items()}
WR = A + V(HUM + FORE, 0, 0)  # the wrist while the arm is drawn stretched out


def finger(i, n=9):
    """The bent line of a finger in its own plane, x along it."""
    return [(LONG[i] * k / n, BOW * math.sin(math.pi * k / n)) for k in range(n + 1)]


def skin(bone, s, low, high, hem):
    """One piece of membrane in the wing's own plane between the lines `low` and `high` (both from the wrist outwards) and the `hem` from the
    end of the one to the end of the other. Its front is the red lining, its back the dark leather."""
    pts = np.array(low + hem[1:-1] + high[::-1], float)
    x1, y0, y1 = math.ceil(pts[:, 0].max()), math.floor(pts[:, 1].min()), math.ceil(pts[:, 1].max())
    w, h = x1, y1 - y0

    def draw(side, c):
        j, i = np.mgrid[0:h, 0:w] + .5
        x = (w - i if s == 1 else i) if side == 'front' else (i if s == 1 else w - i)
        y = y1 - j
        inside = np.zeros((h, w), bool)
        for (ax, ay), (bx, by) in zip(pts, np.roll(pts, -1, 0)):
            if ay != by:
                inside ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)

        def gap(a, b):
            k = np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)
            return np.hypot(x - a[0] - k * (b[0] - a[0]), y - a[1] - k * (b[1] - a[1]))
        far = np.min([gap(a, b) for line in (low, high) for a, b in zip(line, line[1:])], 0)
        rim = np.min([gap(a, b) for a, b in zip(hem, hem[1:])], 0)
        r = np.hypot(x, y) / x1
        fold = np.array(hem[len(hem) // 2])
        run = np.floor(x / 3) * 3 + 1.5  # edges that step in runs of three
        vein = (np.abs(y - run * fold[1] / fold[0]) < .6) & (r > .3) & (r < .93)
        # one long lighter wedge beside the finger that lies along the sheet, fading towards the wrist
        wedge = (y * np.sign(fold[1]) < .2 * (np.floor(x / 5) * 5 - .35 * x1)) & (far > 2.6) & (rim > 3) & ~vein
        if side == 'front':
            t = np.where(far < 2.6, .25, .42) - .17 * (r < .2)
            t = np.where(wedge, .58, np.where(vein | (rim < 1), .25, t))
        else:
            t = np.where(far < 2.6, .36, .52) - .17 * (r < .2)
            t = np.where(vein, .36, np.where(rim < 1, .6, t))
        c.px[:] = 0
        c.px[inside] = (IN if side == 'front' else OUT).ink(t, w, h)[inside]
        c.lit[:] = False
    leaf(bone, WR * [s, 1, 1] + V(s * w / 2, (y0 + y1) / 2, 0), (w, h), draw)


def sag(p, q, deep, n=8):
    """A slack hem from p to q, drawn in towards the wrist."""
    p, q = np.array(p, float), np.array(q, float)
    m = (p + q) / 2 * (1 - 2 * deep)
    return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * m + t * t * q) for t in (k / n for k in range(n + 1))]


def lead(s):
    """Moonlight along the arm of a wing."""
    return lambda face, c: face == ('back' if s == 1 else 'front') and c.rect(0, 0, 1, c.h, MOONLIT, True)


for s, n in SIDES:
    side = V(s, 1, 1)
    flip = lambda t: (t[0], s * t[1], s * t[2])
    wr = WR * side
    f.bone('hum_' + n, 'chest', A * side, flip(rest_turn['hum']))
    f.beam('hum_' + n, A * side, A * side + V(s * HUM, 0, 0), 3, 3, LIMB, side=(0, 0, 1), extra=1, draw=lead(s))
    f.bone('fore_w_' + n, 'hum_' + n, A * side + V(s * HUM, 0, 0), flip(rest_turn['fore_w']))
    f.beam('fore_w_' + n, A * side + V(s * HUM, 0, 0), A * side + V(s * (HUM + FORE), 0, 0), 2, 2, LIMB, side=(0, 0, 1), extra=1, grow=.2, draw=lead(s))
    f.bone('wrist_' + n, 'fore_w_' + n, wr, flip(rest_turn['wrist']))
    f.box('wrist_' + n, wr, (2, 2, 2), LIMB.but(lit=.55), grow=.2)
    f.beam('wrist_' + n, wr + V(s * .5, .4, -.8), wr + V(s * .5, 1.4, -3.6), 1, 1, CLAW.but(lit=.3), grow=-.05)
    # the skin between the body and the first finger: drawn on the other side of that finger
    f.bone('fin0_' + n, 'wrist_' + n, wr, flip(rest_turn['fin0']))
    f.bone('inn_' + n, 'fin0_' + n, wr, flip(rest_turn['inn']))
    foot, neck = (41, -20), (15.5, -18.5)
    skin('inn_' + n, s, [(0, 0), neck, foot], finger(0), sag(foot, (LONG[0], 0), .02))
    for i in range(4):
        b = f'fin{i}_{n}' if i == 0 else f.bone(f'fin{i}_{n}', f'fin{i - 1}_{n}', wr, flip(rest_turn[f'fin{i}']))
        f.bone(f'ray{i}_{n}', b, wr)
        line = [wr + V(s * x, y, 0) for x, y in finger(i, 3)]
        for k, (wide, grow) in enumerate(((2, -.2), (1, .28), (1, .22))):
            f.beam(f'ray{i}_{n}', line[k], line[k + 1], wide, wide, LIMB.but(lit=.5 + .05 * k), side=(0, 0, 1), extra=.6, grow=grow + .02 * i)
        f.beam(f'ray{i}_{n}', line[3], line[3] + V(s * 1, -.4, 0), 1, 1, CLAW, side=(0, 0, 1), grow=-.1)
        if i < 3:
            f.bone(f'web{i}_{n}', b, wr)
            co, si = math.cos(SPAN[i]), math.sin(SPAN[i])
            up = [(x * co - y * si, x * si + y * co) for x, y in finger(i + 1)]
            skin(f'web{i}_{n}', s, finger(i), up, sag((LONG[i] - .5, 0), up[-1], .015))


def near(turn, goal):
    """The same turn, written with the angles nearest to `goal`."""
    x, y, z = turn
    same = [[v + 360 * round((o - v) / 360) for v, o in zip(e, goal)] for e in ((x, y, z), (x + 180, 180 - y, z + 180))]
    return min(same, key=lambda e: sum(abs(v - o) for v, o in zip(e, goal)))


def wings(a, pose, keys=None, idle=False, flat=1.):
    """`pose(t, side)` for both sides, written as the difference to the folded rest; idle also sets the folded width of the skins,
    whose size at rest is that of the open wing. `flat`: how much of the fold round the body the outer fingers give up."""
    keys = keys or a.keys
    for s, n in SIDES:
        rows, last = {}, dict(rest_turn)
        for k in range(keys + 1):
            turn, size = solve(pose(k / keys, s))
            for b, m in turn.items():
                last[b] = near(degrees(m), last[b])
                d = [v - o for v, o in zip(last[b], rest_turn[b])]
                if b in ('fin1', 'fin2'):
                    d[0] *= flat
                rows.setdefault(('turn', b), []).append((d[0], s * d[1], s * d[2]))
            for b, v in size.items():
                rows.setdefault(('size', b), []).append((*(v if idle else [1 + x - o for x, o in zip(v, rest_size[b])]), 1))
        for (kind, b), r in rows.items():
            get = [lambda t, j=j, r=r: r[round(t * keys)][j] for j in range(3)]
            getattr(a, kind)(f'{b}_{n}', *get, keys=keys)


# ---------------------------------------------------------------- motion

def swing(a, size, times, lean=(0, 0), shift=0.):
    """The coat runs through a wave from the waist to the hem, a little later on every panel round the body."""
    for ang, names in coats:
        for i, b in enumerate(names):
            a.turn(b, x=wave(size * (.5 + .6 * i), shift + abs(ang) / 420 - .14 * i, times, lean[i] * math.cos(math.radians(ang)) * -1), z=wave(size * .25, shift + ang / 300 - .1 * i, times))


def strands(a, size, times, fall=0., shift=0., front=None):
    for k, names in enumerate(back):
        for i, b in enumerate(names):
            a.turn(b, x=wave(size * (.4 + .28 * i), shift - .1 * i + .07 * k, times, fall if i == 0 else fall * .3), z=wave(size * (.55 if i < len(names) - 2 else 1.5), shift + .2 - .1 * i + .09 * k, times))
    size = front or size
    for s, n in SIDES:
        for i, b in enumerate(lock[n]):
            a.turn(b, x=wave(size * (.25 + .25 * i), shift + .06 * s - .11 * i, times, 2.5 if i == 0 and fall < 0 else 0), z=wave(size * .3 * s, shift + .3 - .1 * i, times))


def legs(a, spot, straight=1):
    """`spot(t, side name)` gives (ahead, ankle height, pitch, height of the hips); the turns are written as the difference to the stance."""
    for s, n in SIDES:
        rows = [leg(*spot(k / a.keys, n)) for k in range(a.keys + 1)]
        for j, b in enumerate(('leg_', 'shin_', 'foot_')):
            x = lambda t, j=j, rows=rows, n=n: rows[round(t * a.keys)][j] - STAND[n][j]
            a.turn(b + n, x=x, y=0 if j else straight * (-OUTWARD[n][0] - s * 2), z=0 if j else straight * (-OUTWARD[n][1] - s * 2))


def arm(n, upper, fore, way, side):
    """Turns of arm, forearm and hand that lay them along these directions (in the chest's frame); `side`: across the palm, away from the thumb."""
    a, b, c = ARMS[n]
    u, w = unit(b - a), unit(c - b)
    one = frame(upper, fore) @ frame(u, w).T
    two = frame(fore, upper) @ frame(w, u).T
    three = frame(way, side) @ frame(*PALM[n]).T
    return one, one.T @ two, two.T @ three


def reach(a, n, poses):
    """Runs the arm through [(time, arguments of `arm`)], from rest and back to rest."""
    made = [(t, [degrees(m) for m in arm(n, *p)]) for t, p in poses]
    for j, b in enumerate(('arm_', 'fore_', 'hand_')):
        keys, last = [(1, (0, 0, 0))], (0, 0, 0)
        for t, turns in made[::-1]:
            last = near(turns[j], last)
            keys.insert(0, (t, last))
        a.turn(b + n, *[[(0, 0)] + [(t, v[i]) for t, v in keys] for i in range(3)])


def spin(axis, angle):
    """The turn by `angle` degrees about `axis`."""
    x, y, z = unit(axis)
    k, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), math.radians(angle)
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


# idle: breathes, the cloak swells with the breath; the moon has its own slow rhythm
a = f.anim('idle', 8, keys=32)
a.turn('waist', x=wave(.8, .8, 2), z=wave(.8, .4)).turn('chest', x=wave(1.3, .72, 2), y=wave(1.6, .25)).size('ribs', *[wave(.012, .7, 2, 1.012)] * 3)
a.turn('neck', x=wave(1, .6, 2), y=wave(2.5, .18)).turn('head', x=wave(1.2, .55, 2, -1), y=wave(4, .12), z=wave(1.6, .35))
a.move('moon', y=wave(.8, .55)).turn('moon', x=wave(1.4, .2), y=wave(2, .7))
a.turn('arm_r', x=wave(1.6, .65, 2), z=wave(1.4, .6, 2)).turn('fore_r', x=wave(2.4, .55, 2)).turn('hand_r', x=wave(4, .45, 2), z=wave(2, .3))
a.turn('arm_l', x=wave(1.4, .62, 2), z=wave(-1.2, .6, 2)).turn('fore_l', x=wave(1.6, .5, 2)).turn('hand_l', x=wave(3, .4, 2), z=wave(4, .3))
swing(a, 1.4, 2, shift=.6)
strands(a, 3, 2, 2, .5)


def swell(t, s):
    k = [1.03 + .07 * math.sin(2 * math.pi * (2 * t - .3 - .05 * i)) + .02 * math.sin(2 * math.pi * (t + .2 * i + .1 * s)) for i in range(4)]
    return cloak([(x * m, y, z * m) for (x, y, z), m in zip(TIPS, k)])


wings(a, swell, idle=True)

# walk: long calm steps, one foot before the other, hips and shoulders against each other, everything loose trails
a = f.anim('walk', 1.1, keys=20)
STEP = f.stride * 16 / f.scale  # units per cycle
bob = wave(1., .0, 2, -1.7)


def step(t, n):
    p = (t + (0 if n == 'r' else .5)) % 1
    carry = .56
    if p < carry:
        k = p / carry
        lift = max(0, (k - .62) / .38)
        return STEP * carry * (.5 - k), 4 + 3.4 * lift ** 1.6, 10 * max(0, 1 - k * 6) - 34 * lift ** 1.4, 38 + bob(t)
    k = (p - carry) / (1 - carry)
    e = k * k * (3 - 2 * k)
    return STEP * carry * (e - .5), 7.4 - 3.4 * k + 3.2 * math.sin(math.pi * k), -34 + 44 * e, 38 + bob(t)


legs(a, step)
a.move('hips', y=bob).turn('hips', x=-3, y=wave(6, .25), z=wave(2, .0, mid=-2.5)).turn('waist', z=2).turn('chest', x=wave(1, .05, 2, -3), y=wave(-9, .25, mid=-3), z=wave(-2, 0, mid=2.5))
a.turn('neck', x=3, y=wave(3, .25, mid=2)).turn('head', x=wave(1, .1, 2, 3), y=wave(3, .25, mid=3), z=-2).turn('moon', x=5)
a.turn('arm_r', x=wave(-11, .25, mid=19), z=-2).turn('fore_r', x=wave(-9, .18, mid=8)).turn('hand_r', x=wave(-8, .1))
a.turn('arm_l', x=wave(5, .25, mid=-3)).turn('fore_l', x=wave(3, .2)).turn('hand_l', x=wave(3, .1))
for ang, names in coats:
    s = 1 if ang > 0 else -1
    front = max(0, math.cos(math.radians(ang))) * 1.4
    phase = .25 if s == 1 else .75
    for i, b in enumerate(names):
        if abs(ang) == 36:  # lifted by the thigh, the lower half breaks over the knee and follows later
            a.turn(b, x=wave(12, phase + .08, mid=9 - (12 if s == -1 else 0)) if i == 0 else wave(-10, phase, mid=-12), z=wave(1, .1 * i, 2))
        else:
            a.turn(b, x=wave(7 * front + 3, phase - .1 * i, mid=[3, -3][i] * (1 if front else 2)), z=wave(2, .1 * i, 2))
strands(a, 3.6, 2, -5, .3, 1.6)


def trail(t, s):
    k = [math.sin(2 * math.pi * (2 * t - .08 * i)) for i in range(4)]
    return cloak([(x * (1.1 + .05 * m) + .8 * s * m, y + 1.5 + m, z + (9, 11, 8, 3)[i] + 2.2 * m) for i, ((x, y, z), m) in enumerate(zip(TIPS, k))])


wings(a, trail)

# air: the wings stand open and beat in long strokes, root first, tips last
a = f.anim('air', 1.4, keys=20)
a.move('hips', y=wave(2.2, .45)).turn('hips', x=wave(2.5, .4, mid=-13), z=-2.5).turn('waist', x=wave(2, .3, mid=-2)).turn('chest', x=wave(3, .25, mid=3))
a.turn('neck', x=5).turn('head', x=wave(-2, .25, mid=6)).move('moon', z=2, y=wave(-1, .45)).turn('moon', x=9)
a.turn('arm_r', x=wave(5, .4, mid=16), z=wave(4, .5, mid=14)).turn('fore_r', x=wave(5, .3, mid=12)).turn('hand_r', x=wave(7, .2, mid=-6))
a.turn('arm_l', x=wave(4, .4, mid=-6), z=wave(-4, .5, mid=-6)).turn('fore_l', x=wave(3, .3)).turn('hand_l', x=wave(5, .2))
legs(a, lambda t, n: ((-9 if n == 'r' else -2) + 1.6 * math.sin(2 * math.pi * (t + .3)), (6 if n == 'r' else 12.5) + math.sin(2 * math.pi * (t + .1)), -58 if n == 'r' else -52, 38))
swing(a, 6, 1, (8, 3), .2)
strands(a, 6, 1, -3, .3)


def beat(t, s):
    m = [math.sin(2 * math.pi * (t - .055 * i)) for i in range(5)]
    return fan([v + 9 * m[i + 1] + 2 for i, v in enumerate(OPEN)], WRIST + V(-abs(m[0]) * .6, 2.6 * m[0], -3 - 4 * m[0]), [6 + 24 * m[i + 1] for i in range(4)])


wings(a, beat)

# attack: the cloak bursts open, they rise over the prey, then hand and wings come down together
a = f.anim('attack', .5, loop=False, keys=20)
hit = lambda up, down, late=0.: ease([(0, 0), (.28 + late, up), (.45 + late, down), (.62 + late, down), (1, 0)])
a.move('hips', z=hit(1.5, -3), y=hit(0, -.6)).turn('hips', x=hit(3, -8), y=hit(-8, 6)).turn('waist', x=hit(3, -5)).turn('chest', x=hit(6, -8), y=hit(-16, 25), z=hit(4, -5))
a.turn('neck', y=hit(9, -12), x=hit(-2, 6)).turn('head', y=hit(12, -17), x=hit(-4, 9))
legs(a, lambda t, n: (STAND_AT[n][0] - hit(-1.5, 3)(t), STAND_AT[n][1], STAND_AT[n][2], 38 + hit(0, -.6)(t)), 0)
CLAW_UP = ((.75, .35, .5), (.25, .95, -.25), (.1, .9, -.45), (.95, -.1, .1))
CLAW_ON = ((-.3, -.3, -.9), (-.62, -.6, -.5), (-.62, -.74, -.25), (-.1, .4, -.91))
reach(a, 'r', [(.28, CLAW_UP), (.45, CLAW_ON), (.62, CLAW_ON)])
LOW = ((-.55, -.62, .56), (-.5, -.85, .15), (-.45, -.88, -.1), (-.3, .1, .95))
reach(a, 'l', [(.28, ((-.75, -.55, -.2), (-.6, -.15, -.75), (-.5, .15, -.85), (.2, -.95, -.2))), (.45, LOW), (.62, LOW)])
for k in range(4):  # the fingers of the striking hand spread and hook
    way, side = (unit(v) for v in PALM['r'])
    rows = [(t, degrees(spin(np.cross(way, side), (k - 1.5) * wide) @ spin(side, hook))) for t, wide, hook in ((0, 0, 0), (.24, 11, 14), (.45, 9, 34), (.62, 9, 34), (1, 0, 0))]
    a.turn(f'finger{k}_r', *[[(t, v[i]) for t, v in rows] for i in range(3)])
a.move('moon', y=hit(1, -1), z=hit(1, 2)).size('moon', *[ease([(0, 1), (.32, 1.1), (1, 1)])] * 3)
for ang, names in coats:
    for i, b in enumerate(names):
        a.turn(b, x=hit(-3, 9, .04 + .03 * i))
for names in back:
    for i, b in enumerate(names):
        a.turn(b, x=hit(-4, -5, .04 * i), y=hit(4, -6, .04 * i))
for s, n in SIDES:
    for i, b in enumerate(lock[n]):
        a.turn(b, x=hit(-4, 7, .03 * i))
unfold, strike = ease([(0, 0), (.24, 1), (.64, 1), (1, 0)]), ease([(0, 0), (.28, -1), (.46, 1), (.62, 1), (1, 0)])


def burst(t, s):
    """Thrown open, then closing round the prey from both sides. In the air this comes on top of the wings that are open already, so the
    wrists stay low and the strike is kept where no skin passes before the chest there."""
    w = [(1 + strike(max(0, t - .02 * i))) / 2 for i in range(4)]  # 0 thrown open, 1 closed in
    turned = 22 * s  # the chest turns after the claw: the one wing has to reach further than the other
    p = between(REST, fan([v + 14 - (4 - turned * .2) * k for v, k in zip(OPEN, w)], WRIST, [-22 + (39 - turned) * k for k in w]), .88 * unfold(t))
    return {**p, 'W': REST['W'] + (V(3.6, 6, 3) * (1 - w[0]) + V(5.5, 2, 2.5) * w[0]) * unfold(t)}


wings(a, burst, flat=.62)

# appear: a closed cocoon, the moon grows behind it, the wings fly open and fold into the cloak
a = f.anim('appear', 1.3, loop=False, keys=32)
rise = lambda low, over=0., t0=.3, t1=.56: ease([(0, low), (t0, low), (t1, over), (.7, over * .9), (1, 0)])
a.turn('waist', x=rise(-2, 3)).turn('chest', x=rise(-4, 6)).turn('neck', x=rise(-10, 5)).turn('head', x=rise(-20, 8, .34, .6))
a.size('moon', *[ease([(0, .05), (.12, .05), (.5, 1.12), (.7, 1.06), (1, 1)])] * 3).move('moon', y=ease([(0, -14), (.12, -14), (.5, 1), (1, 0)]))
a.turn('arm_r', x=rise(-4, 12), y=rise(0, -10), z=rise(-3, 34)).turn('fore_r', x=rise(8, 16)).turn('arm_l', x=rise(-14, 6), z=rise(4, -28)).turn('fore_l', y=rise(0, 34)).turn('hand_l', x=rise(8, 10))
strew = ease([(0, 0), (.32, 0), (.56, 1), (.7, .97), (1, 0)])
part = ease([(0, 1), (.32, 1), (.5, 0), (1, 0)])
for names in back:
    for i, b in enumerate(names):
        a.turn(b, x=rise(3, -4, .32 + .03 * i, .58 + .03 * i))


def hatch(t, s):
    cocoon = cloak([(9, 12, 8), (15, 9, -3), (10, 10, -14), (-2, 15, -16 - s)], (11.5, 65, -5))
    wide = fan([v + 5 * strew(t) for v in OPEN], WRIST + V(1, 2, -2), [-6 + 20 * (1 - strew(t)) - 3 * i for i in range(4)])
    return between(between(REST, cocoon, part(t)), wide, strew(t))


wings(a, hatch)
f.export()
