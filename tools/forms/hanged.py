"""Hanged Man: the True Creator, 'the Hanged Giant', 'the Eyes behind the Shadow Veil'. A curtain of black shadow hangs from nothing
round a dim giant; eyes stare between its folds, twisted flesh swells out under it, and the fallen flesh kneels and prays to it.
The curtain is a zigzag of pleats between rings of points (`edge`), so its folds stay closed at every height."""
import math
import random

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, wave

V = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


# ---------------------------------------------------------------- materials

def flow(self, face, w, h, x, y, rnd):
    """Shadow that runs like smoke: long wandering streams."""
    n = self._noise(w, h, rnd, 6)
    return .2 * np.sin((x + 5 * n) * .95 + rnd.random() * 6) + .1 * np.sin((x - 4 * n) * 2.1 + y * .12)


def sinew(self, face, w, h, x, y, rnd):
    """Wound strands of flesh: soft round ridges, a dark cleft between them, one wet streak on the side that sees the sky (`wet`)."""
    size = max(self.size, 3)
    way = self.opt.get('wind', .5) * (1 if face not in ('top', 'bottom') else .3)
    n = self._noise(w, h, rnd, 6)
    s = np.sin(x * 6.28 / size + way * y + 4 * n + rnd.random() * 6)
    t = .13 * s - .2 * (s < -.86) + .3 * self._noise(w, h, rnd, 5)
    if w > 4 and h > 4:  # rounder: the borders fall away
        u, v = x / (w - 1) * 2 - 1, y / (h - 1) * 2 - 1
        t -= .17 * np.maximum(np.abs(u) ** 4, np.maximum(v, 0) ** 3)
        if face == self.opt.get('wet', 'top'):
            a, b = rnd.randrange(1, max(2, h - 5)), w // 2 - rnd.randrange(2)
            for k in range(min(h - 2, rnd.choice((3, 4, 5)))):
                b = int(np.clip(b + (k == 3), 1, w - 2))
                t[a + k, b] = 1 if k == 1 else .78
    return t


Mat._flow, Mat._sinew = flow, sinew

CLOTH = Mat(['#0b080c', '#16111a', '#241d29', '#352c3b', '#4b4252', '#6a6070', '#968b9b'], soft=.04)
SOAKED = Mat(['#0d0408', '#1d0911', '#32101b', '#4c1926', '#692a35', '#8b454c', '#ae6b6f'], soft=.04)
LINING = Mat(['#080306', '#12060c', '#210a13', '#35111c', '#4c1b27'], soft=.04)
GLOOM = Mat(['#08050a', '#110b15', '#1d1421', '#2c1f30', '#402f42', '#5b465a'], 'flow', soft=.25, lit=.4, edge=.6)
MEAT = Mat(['#1a050c', '#340a15', '#54111d', '#781b26', '#9c3032', '#b9503f', '#dc8a70'], 'sinew', soft=.2, lit=.47, size=5)
BRUISE = Mat(['#140816', '#251024', '#3a1a35', '#542945', '#744057', '#94606f', '#c696a2'], 'sinew', soft=.2, lit=.42, size=6)
SKIN = Mat(['#1f0f15', '#3a2027', '#58383b', '#765352', '#93706a', '#ae8f85', '#c8afa1'], 'flesh', soft=.12, lit=.44, contrast=.5)  # ashen: the fallen are paler than the mass
SHADE = GLOOM.but(ramp=['#0b070e', '#150e19', '#221727', '#322336', '#47344a', '#625066', '#83728a'])  # the arm and whatever of the giant faces the light

f = Form('hanged', scale=.9, stride=2., look={'torso': .1, 'head': .3, 'iris0': .1, 'iris1': .1})


# ---------------------------------------------------------------- helpers

def path(name, parent, pts, side, down=False):
    """Bones along `pts` (in the parent's frame), each one's +y (or -y if `down`) on its piece. Returns (bone, joint, length) of each."""
    out, now, at = [], np.eye(3), V(*pts[0])
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = V(*q) - V(*p)
        long = np.linalg.norm(d)
        r = matrix(aim(-d if down else d, side))
        out.append((f.bone(f'{name}{i}', out[-1][0] if out else parent, at, degrees(now.T @ r)), at.copy(), long))
        now, at = r, at + V(0, -long if down else long, 0)
    return out


def rope(name, parent, pts, wide, mat, side=(0, 1, 0), twist=24):
    """A strand of twisted flesh."""
    bones = []
    for i, (b, at, long) in enumerate(path(name, parent, pts, side)):
        w = wide[i] if isinstance(wide, tuple) else wide
        m = (mat[i % len(mat)] if isinstance(mat, tuple) else mat).but(wet=('right', 'back', 'left', 'front')[round(twist * i / 90) % 4])  # the side that lies on top
        f.box(b, at + V(0, long / 2, 0), (w, round(long + w * .5), max(1, w - (i % 2 and w > 3))), m, turn=(0, twist * i, 0), grow=.02 * i)
        bones.append(b)
    return bones


INK = dict(d='#22040b', r='#6d0e18', R='#c42f2b', w='#ddd0b6', W='#f8f2e0', y='#a8957c', v='#b3604f', a='#3a0510', b='#8a1019', c='#d9402b', k='#0a0306')
EYES = {
    'big': ['....ddddd....', '..ddrRRRrdd..', '.drRywwwyRrd.', 'drRywWWWwyRrd', 'dvwWWWWWWWwvd', 'dvwwWWWWWwwvd', '.drywWWWwyrd.', '..ddryyyrdd..', '....ddddd....'],
    'mid': ['...ddddd...', '.ddrRRRrdd.', 'drRwwWwwRrd', 'dvwWWWWWwvd', '.ddryyyrdd.', '...ddddd...'],
    'far': ['....ddddd....', '..ddrRRRrdd..', '.drRwbkbwRrd.', 'drvwWckcWwvrd', '.drywbkbwyrd.', '..ddrrrrrdd..', '....ddddd....'],
    'low': ['...ddddd...', '.ddrRRRrdd.', 'drywbkbwyrd', 'dvwWckcWwvd', '.ddrrrrrdd.', '...ddddd...'],
    'sly': ['..ddddddd..', '.drrRRRrrd.', 'drwwbkbwwrd', '.ddrrrrrdd.', '...ddddd...'],
    'bud': ['..ddd..', '.dRRRd.', 'dRwkwRd', 'dWckcWd', '.dyky d.'.replace(' ', ''), '..ddd..'],
    'two': ['...ddddddd...', '.ddrRRrRRrdd.', 'drwbkbwbkbwrd', 'dvWckcWckcWvd', '.drwbywybwrd.', '..ddrrrrrdd..', '....ddddd....'],
}
IRIS = {'big': ['.bbb.', 'bWkcb', 'bckcb', 'bckcb', '.bbb.'], 'mid': ['bkb', 'ckc', 'bkb']}
eyes, front = [], []  # `front`: those that lose their fold when the curtain opens


def eye(name, parent, at, kind, yaw=0., pitch=0., roll=0., iris=None, dull=False):
    """A red-rimmed eye looking out of the dark; its bone is squeezed to a slit when it shuts.
    `dull`: one that grew in the flesh; only its iris shines."""
    rows, ink = EYES[kind], dict(INK, w='#a8876c', W='#cdb391', y='#80604f', R='#8f2a2c') if dull else INK
    f.bone(name + '_out', parent, at, (pitch, yaw, roll))  # sizes of two animations add up, so blinking and hiding need a bone each
    b = f.bone(name, name + '_out', at)
    w, h = len(rows[0]), len(rows)
    f.box(b, V(*at) + V(0, 0, .5), (w, h, 1), {}, only='front', draw=lambda face, c: c.art(rows, ink, glow='bc' if dull else 'RwWyvbc'))
    if dull:  # the lid it sits in, so that no edge hangs in the air
        f.box(b, V(*at) + V(0, 0, 1.9), (w, h - 1, 3), MEAT.but(lit=.26, contrast=.5, wet=''))
    if iris:
        i = f.bone(iris, b, V(*at) + V(0, 0, 9))
        f.box(i, V(*at) + V(0, 0, .2), (len(IRIS[kind][0]), len(IRIS[kind]), 1), {}, only='front', draw=lambda face, c: c.art(IRIS[kind], INK, glow='bcW'))
    eyes.append(b)
    return b


# ---------------------------------------------------------------- the giant behind the curtain

f.bone('base', None, (0, 0, 0))
f.bone('body', 'base', (0, 6, 0))
f.box('body', (0, 10, 0), (16, 14, 14), MEAT.but(lit=.24, contrast=.7, wet=''))
f.box('body', (0, 11, 0), (13, 14, 13), BRUISE.but(lit=.3, contrast=.8), turn=(0, 45, 0))
f.box('body', (0, 18, 0), (12, 10, 9), GLOOM.but(lit=.36), turn=(0, 8, 0))
f.bone('torso', 'body', (0, 20, 0))
f.box('torso', (0, 24, 0), (13, 7, 9), GLOOM.but(lit=.4), turn=(0, -6, 0))
f.box('torso', (0, 29, .3), (16, 8, 9), GLOOM.but(lit=.42), turn=(-4, 0, 0))
for s in (1, -1):  # shoulders that slope down from a thin neck, a little lighter than the rest: one guesses them through the veil
    f.beam('torso', (s * .6, 36, -.2), (s * 7, 32, -.6), 9, 4, SHADE.but(lit=.66), side=(0, 0, 1), extra=1)
    f.beam('torso', (s * 5, 33, 0), (s * 10, 29.6, -.4), 6, 5, SHADE.but(lit=.5), side=(0, 0, 1), grow=.1)
f.beam('torso', (0, 33, .4), (0, 41.4, -1.8), 4, 4, GLOOM.but(lit=.36))
f.bone('head', 'torso', (.5, 39.4, -.6), (-18, 0, 3))  # it hangs
f.box('head', (0, 40.6, -2.8), (5, 4, 5), SHADE.but(lit=.4), turn=(-10, 0, 0))
f.box('head', (0, 42.6, -2.2), (8, 4, 7), SHADE.but(lit=.36), turn=(-6, 0, 0))
f.box('head', (0, 45.8, -1.6), (11, 6, 8), GLOOM.but(lit=.42), turn=(0, 0, -3))
f.box('head', (.4, 49.2, -1.6), (9, 4, 8), SHADE.but(lit=.44), turn=(6, 0, 3))
f.box('head', (.4, 51.4, -1), (6, 3, 6), SHADE.but(lit=.5), turn=(-4, 10, 4))

eye('eye0', 'head', (.8, 45.2, -6.6), 'big', roll=-9, iris='iris0')
eye('eye1', 'torso', (-4.2, 33.4, -7), 'mid', pitch=4, roll=16, iris='iris1')
eye('eye2', 'torso', (3.6, 29.4, -6.6), 'bud', yaw=-6, roll=-14)


def wisp(name, parent, pts, wide, seed):
    """Shadow that streams off the giant like smoke, thinner towards its end."""
    names, parts = [], path(name, parent, pts, (1, 0, 0))
    for i, (b, at, long) in enumerate(parts):
        h = round(long + .4)

        def draw(face, c, i=i):
            r = random.Random(seed)
            for y in range(c.h):
                u = (i + 1 - y / c.h) / len(parts)  # 0 root, 1 tip
                mid = c.w / 2 + .8 * math.sin(u * 7 + seed)
                for x in range(c.w):
                    if abs(x + .5 - mid) < c.w / 2 * (1.25 - u):
                        c.set(x, y, ('#3b2a40', '#544058', '#705a72')[(x + y // 3 + r.randrange(2)) % 3], alpha=round(200 - 150 * u))
        f.box(b, at + V(0, long / 2, 0), (wide, h, 1), {}, only='front', draw=draw)
        names.append(b)
    return names


wisps = [wisp('wisp0_', 'head', ((2, 52, -1), (4.2, 54.4, 2), (4.4, 55, 6.4)), 3, 1), wisp('wisp1_', 'head', ((-2.2, 51.6, 0), (-4.4, 53, 3.4), (-5.6, 52.6, 7.6)), 3, 2)]
for s in (1, -1):
    wisps += [wisp(f'wisp{3 - s}_', 'torso', ((s * 6.5, 34.6, -2), (s * 8.6, 38.6, -2.6), (s * 7.4, 43.2, -1)), 3, 3 + s), wisp(f'wisp{4 - s}_', 'torso', ((s * 9.6, 31.6, 2), (s * 10.4, 36, 3), (s * 9, 40, 4.4)), 2, 6 + s)]

# ---------------------------------------------------------------- the curtain: gathered at one point in the air, drawn over head and shoulders

TOP = 62.
f.bone('curtain', 'body', (0, TOP, 0))
# height, half width, half depth, where the front gap ends on its right and its left (degrees)
LEVELS = ((TOP, 1.4, 1.4, 20, 20), (57.4, 4.4, 4.4, 24, 24), (52.4, 7.6, 8.8, 31, 27), (45.5, 9.6, 10.6, 38, 34), (40, 10.8, 11.2, 36, 33), (34, 12.4, 11.6, 32, 28), (24, 12.6, 11.8, 24, 22), (12.5, 13.6, 13, 32, 28), (3, 18, 17, 36, 28))
STRIPS = 12
CUT = {0: 3, 5: 4, 8: 3, 11: 5}  # strips that end a little higher than the rest
SHORT = {2: 20, 4: 15, 6: 20, 7: 14, 9: 18}  # torn off high above the ground: the flesh swells out there
THIN = (5, 8, 10)  # worn thin from the breast down: sky and flesh show through
UNEVEN = [random.Random(j + 40) for j in range(STRIPS + 1)]
UNEVEN = [(0 if j in (0, STRIPS) else r.uniform(-.3, .3), r.uniform(.6, 1.5)) for j, r in enumerate(UNEVEN)]  # no two folds alike


def ellipse(level, t, out=0.):
    y, a, b = LEVELS[level][:3]
    n = unit((math.sin(t) / a, 0, -math.cos(t) / b))
    return V(a * math.sin(t), y, -b * math.cos(t)) + n * out


def even(level):
    """Angles that cut the ring into equally long pieces, from one side of the front gap to the other."""
    ts = np.linspace(math.radians(LEVELS[level][3]), 2 * math.pi - math.radians(LEVELS[level][4]), 400)
    p = np.array([ellipse(level, t) for t in ts])
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return [float(np.interp((k + UNEVEN[k][0]) / STRIPS * long[-1], long, ts)) for k in range(STRIPS + 1)]


ANGLES = [even(level) for level in range(len(LEVELS))]
FOLD = (.3, .7, 1, 1.1, 1.4, 1.5, 1.8, 2.1, 2.4)
# eyes that look out where two folds meet: valley, level, how far down to the next one, how far to the side, kind, roll, height over the middle of the folds
PEEK = ((1, 5, .55, -1.4, 'low', 8, .3), (11, 6, .25, 1.2, 'far', -12, 0), (3, 3, .7, 1.6, 'sly', -8, .2), (9, 5, .3, -1.6, 'two', 9, .5), (5, 6, .1, 1.5, 'far', -7, -.4), (7, 3, .6, -1, 'bud', 6, .7))
SLITS = {j: LEVELS[lv][0] * (1 - d) + LEVELS[lv + 1][0] * d for j, lv, d, *_ in PEEK}  # where the cloth parts for them


def edge(level, j, out=0.):
    """The line between strip j - 1 and strip j: even ones are ridges, odd ones valleys."""
    deep = FOLD[level] * UNEVEN[j][1] * (.3 if j in (1, 11) and level in (2, 3, 4) else 1)  # shallow beside the head, which would poke through
    return ellipse(level, ANGLES[level][j], out + deep * (1 if j % 2 == 0 else -1))


def drape(k, y0, left, at, high0=TOP):
    """Paint of one strip: light on its ridge (`left`: on the picture's left), dark in the valley, long folds that run on from
    piece to piece, soaked red at the hem. `at(y)`: left and right end of the cloth in pixels, row by row."""
    r = random.Random(100 + k)
    p, q = r.random() * 6, r.random() * 6
    slit = SLITS.get(k if k % 2 else k + 1)
    stain = np.array([8 + r.choice((0, 1, 1, 2, 4, 7)) for _ in range(20)])  # how high the red has crept up

    def draw(face, c):
        yy, xx = np.mgrid[0:c.h, 0:c.w].astype(float)
        high = y0 - yy
        if face in ('top', 'bottom', 'right', 'left'):
            t = np.full((c.h, c.w), .1 if face in ('top', 'bottom') else .66 if (face == 'right') == left else .2) - .003 * (57 - high)
            c.px[...] = CLOTH.ink(t, c.w, c.h)
            return
        a, b = at(yy)
        u = (xx + .5 - a) / np.maximum(b - a, .5)
        ink = u.clip(0, 1)
        ink = 1 - ink if left == (face == 'front') else ink  # 0 valley, 1 ridge
        t = .13 + .46 * ink ** 1.3 + .07 * np.sin(ink * 8 + p + .05 * high) + .05 * np.sin(ink * 15 + q - .08 * high)
        t = t + .08 * np.exp(-((high - 53) / 5) ** 2) - .08 * (1 - high / 57)
        t = t + .16 * (ink > .9) - .08 * (ink < .1)
        if face == 'back':
            px = LINING.ink(t, c.w, c.h)
        else:
            px, red = CLOTH.ink(t, c.w, c.h), SOAKED.ink(t, c.w, c.h)
            wet = high < stain[:c.w] + 7 * (1 - ink)
            px[wet] = red[wet]
            if slit:
                px[(ink * np.maximum(b - a, 1) < 2.2 * (1 - np.abs(high - slit) / 8)) & (np.abs(high - slit) < 8)] = (4, 1, 5, 255)
        px[(u < 0) | (u > 1)] = 0
        c.px[...] = px
    return draw


def tatter(c, r, deep):
    """Cut the lower edge into long uneven tongues."""
    x = 0
    while x < c.w:
        n = r.choice((2, 3, 3, 4))
        d = r.randrange(0, deep + 1)
        for i in range(n):
            for y in range(c.h - d - abs(i - n // 2) * r.choice((1, 2)), c.h):
                c.set(x + i, y, None)
        x += n


strips = []
for k in range(STRIPS):
    ends = [(edge(lv, k), edge(lv, k + 1)) for lv in range(len(LEVELS))]
    pts = [(a + b) / 2 for a, b in ends]
    wides = [np.linalg.norm((b - a) * V(1, 0, 1)) + .9 for a, b in ends]
    side = unit((ends[5][1] - ends[5][0]) * V(1, 0, 1))
    left = k % 2 == 1  # the picture's left is the far end
    bones, y = [], TOP
    for i, (b, at, long) in enumerate(path(f'strip{k}_', 'curtain', pts, side, down=True)):
        w, h = math.ceil(max(wides[i], wides[i + 1])), round(long + 1)
        lean = lambda yy, i=i, h=h, w=w: ((w - wides[i] - (wides[i + 1] - wides[i]) * yy / h) / 2, (w + wides[i] + (wides[i + 1] - wides[i]) * yy / h) / 2)
        full = lambda yy, w=w: (0, w)
        if i < 3:
            f.box(b, at + V(0, -h / 2 + .6, 0), (w, h, 1), {}, only='front back', draw=drape(k, y, left, lean))
        elif i < 6:
            def cloth(face, c, paint=drape(k, y, left, full), thin=k in THIN and i == 5):
                paint(face, c)
                if thin:
                    c.px[..., 3] = np.minimum(c.px[..., 3], np.linspace(250, 175, c.h)[:, None])
            f.box(b, at + V(0, -h / 2 + .6, 0), (w, h, 1), {}, only='front' if k in THIN and i == 5 else None, draw=cloth, grow=.02 * i)
        elif i == 6 and k in SHORT:
            def torn(face, c, paint=drape(k, y, left, full), k=k):
                paint(face, c)
                c.px[..., 3] = np.minimum(c.px[..., 3], np.clip((c.h - np.arange(c.h)) * 38 + 20, 0, 255)[:, None])
                if face in ('front', 'back'):
                    tatter(c, random.Random(k * 7), 5)
                else:
                    c.px[-6:] = 0
            h = round(y - SHORT[k]) + 2
            f.box(b, at + V(0, -h / 2 + .6, 0), (w, h, 1), {}, draw=torn, grow=.12)
        elif i == 6:
            def hem(face, c, paint=drape(k, y, left, full), k=k):
                paint(face, c)
                if k in THIN:
                    c.px[..., 3] = np.minimum(c.px[..., 3], np.linspace(175, 150, c.h)[:, None])
                if face in ('front', 'back'):
                    tatter(c, random.Random(k * 7), 9 - CUT.get(k, 0) // 3)
                else:
                    c.px[-11:] = 0
            h += 3 - CUT.get(k, 0)
            f.box(b, at + V(0, -h / 2 + .6, 0), (w, h, 1), {}, only='front' if k in THIN else None, draw=hem, grow=.12)
        elif k not in SHORT:
            start = math.ceil(max(wides[6], wides[7]))  # as wide as the cloth it runs out of
            widen = lambda yy, w=w, s=start: ((w - s) / 2 * (1 - yy / 14), w - (w - s) / 2 * (1 - yy / 14))

            def mist(face, c, paint=drape(k, y + 5, left, widen), k=k):
                paint('front', c)
                c.px[..., 3] = np.where(c.px[..., 3] > 0, np.linspace(150 if k in THIN else 245, 80, c.h)[:, None], 0)
                tatter(c, random.Random(k * 13 + 5), 7)
            h = 15
            f.box(b, at + V(0, -h / 2 + 5 + CUT.get(k, 0), .6), (w, h, 1), {}, only='front', draw=mist)
        bones.append(b)
        y -= long
    strips.append(bones)

# thinner veils over the folds, open at the hem

def sheer(name, pts, side, wide, thick, seed):
    """A see-through strip along `pts`, densest above."""
    names = []
    parts = path(name, 'curtain', pts, side, down=True)
    for i, (b, at, long) in enumerate(parts):
        h = math.ceil(long)  # never short of the next joint: no slit between two pieces

        def draw(face, c, i=i):
            r = random.Random(seed)
            p = r.random() * 6
            yy, xx = np.mgrid[0:c.h, 0:c.w].astype(float)
            y = (yy + sum(round(q[2]) for q in parts[:i])) / sum(round(q[2]) for q in parts)
            t = .36 + .2 * np.sin(xx * 1.5 + p + 3 * y) + .08 * np.sin(xx * 3.3 + p) - .1 * y
            px = CLOTH.ink(t, c.w, c.h)
            px[..., 3] = np.clip(thick * (1.15 - .75 * y) * (.75 + .5 * (np.sin(xx * 1.5 + p + 3 * y) > .2)), 45, 235)
            px[np.abs(xx + .5 - c.w / 2) > 1.5 + (yy + 9 * i) * .5] = 0  # begins as a point
            c.px[...] = px
            if i == len(parts) - 1:
                tatter(c, r, 9)
        f.box(b, at + V(0, -h / 2, .5), (wide, h, 1), {}, only='front', draw=draw)  # in the plane of the joints, as below
        names.append(b)
    return names


veils = []
VEILED = (4, 8)
for n, j in enumerate(VEILED):
    pts = [edge(5, j, .3) + V(0, 2, 0), edge(6, j, .9) + V(0, 2, 0), edge(7, j, 1.2) + V(0, 1, 0)]
    veils.append(sheer(f'veil{n}_', pts, edge(5, j + 1) - edge(5, j - 1), 9, 235, n + 60))

# the shadow veil itself: one sheer cloth across the gap, split down its middle so that it can part and tear
WEFT = [V(0, 57, -5.2)]
for long, way in ((7, (0, -6, -4.2)), (13, (0, -13, -2.2)), (14, (0, -14, -.6))):  # whole numbers, so that no gap shows; the joints lie in the dark between the eyes
    WEFT.append(WEFT[-1] + unit(way) * long)


def gauze(name, s):
    names, parts = [], path(name, 'curtain', WEFT, (1, 0, 0), down=True)
    for i, (b, at, long) in enumerate(parts):
        h = round(long)

        def draw(face, c, i=i):
            for y in range(c.h):
                high = WEFT[i][1] - y * (WEFT[i][1] - WEFT[i + 1][1]) / c.h
                for x in range(c.w):
                    mid = c.w - .5 - x if s > 0 else x + .5  # from the middle of the gap; the picture's left is +x
                    if mid > 1.5 + (57 - high) * .5:
                        continue
                    t = .5 + .13 * math.sin(s * mid * 1.25 + .05 * high) + .07 * math.sin(s * mid * 2.9 + 1) - .02 * (50 - high) * .5
                    n = min(5, max(1, int(t * 7)))
                    c.set(x, y, CLOTH.ramp[n], alpha=118 + 14 * (n > 3) - 10 * (n < 3))
            if i == len(parts) - 1:
                tatter(c, random.Random(31 + s), 7)
        f.box(b, at + V(s * 2.8, -h / 2, .5), (6, h, 1), {}, only='front', draw=draw, grow=.03)  # the picture lies in the plane of the joints: no gap when they bend
        names.append(b)
    return names


sheers = [gauze('gauze0_', 1), gauze('gauze1_', -1)]

for n, (j, lv, down, off, kind, roll, lift) in enumerate(PEEK):
    at0, at1 = (ellipse(q, ANGLES[q][j], lift) for q in (lv, lv + 1))  # behind the ridges, so that the folds cover its corners
    out = unit(ellipse(lv, ANGLES[lv][j], 1) - ellipse(lv, ANGLES[lv][j]))
    at = at0 * (1 - down) + at1 * down + np.cross(out, (0, 1, 0)) * off
    fall = at1 - at0
    lean = math.degrees(math.atan2(fall @ out, -fall[1]))
    home = strips[j - 1][lv]  # it moves with its fold
    m = f.world()[home]
    b = eye(f'peek{n}', home, f.bones[home]['at'] + m[:3, :3].T @ (at - m[:3, 3]), kind)
    f.bones[b + '_out']['turn'] = degrees(m[:3, :3].T @ matrix((0, math.degrees(math.atan2(-out[0], -out[2])), 0)) @ matrix((lean, 0, roll)))
    if j in (1, 11):
        front.append(b + '_out')

# the gathered top: a cord of the cloth itself, pulled up into nothing
KNOT = CLOTH.but(grain='sinew', size=3, wind=1.1, contrast=.8, lit=.46)
f.box('curtain', (0, TOP - .6, 0), (4, 3, 4), KNOT, turn=(4, 25, -5))
f.bone('cord', 'curtain', (0, TOP, 0))
for s in (1, -1):
    turns = [V(s * r * math.cos(q), TOP + y, s * r * math.sin(q)) for y, r, q in ((-1, 1.4, 0), (2.4, 1.2, 1.3), (5.6, .9, 2.6), (8.6, .5, 3.9))]
    for i, (p, q) in enumerate(zip(turns, turns[1:])):
        f.beam('cord', p, q, 3 if i < 1 else 2, 3 if i < 1 else 2, KNOT.but(lit=.5 + .06 * s), extra=1)


def fray(face, c):
    """The end of the cord fades into the air it hangs from."""
    for x in range(c.w):
        for y in range(c.h):
            c.set(x, y, ('#0f0b12', '#2a2230', '#1b1520')[(x + y) % 3], alpha=round(235 * ((y + .6) / c.h) ** .8))


for turn in (20, 110):
    f.box('cord', (0, TOP + 10.4, 0), (2, 5, 1), {}, turn=(0, turn, 0), only='front', draw=fray)

# ---------------------------------------------------------------- the flesh

f.bone('mass', 'base', (0, 0, 0))
f.bone('pool', 'mass', (0, 0, 0))
KNEEL = ((21, -20), (-21, -17), (23, 14), (-20, 20))


def pool(size, low, lit):
    """The flesh has run out over the ground, furthest where the believers kneel in it."""
    def draw(face, c):
        yy, xx = np.mgrid[0:c.h, 0:c.w] + .5
        x, z = c.w / 2 - xx, c.h / 2 - yy  # the picture's left is +x, its lower edge the front
        a, r = np.arctan2(x, -z), np.hypot(x, z)
        reach = low + 1.5 * np.sin(a * 5 + 1) + 1.2 * np.sin(a * 9 + 2)
        for kx, kz in KNEEL:
            off = np.abs((a - math.atan2(kx, -kz) + math.pi) % (2 * math.pi) - math.pi)
            reach = reach + (size - 1.5 - low) * np.exp(-(off / .3) ** 2)
        c.fill(MEAT.but(lit=lit), r < reach)
        rim = (r < reach) & (r > reach - 1.6)
        c.px[rim] = (*(0x52, 0x12, 0x1e), 255)
    f.box('pool', (0, .1 if low > 20 else .9, 0), (size * 2, 1, size * 2), {}, only='top', draw=draw)


pool(31, 20.5, .3)
pool(29, 18, .38)
f.box('mass', (0, 4, 0), (27, 8, 24), MEAT.but(lit=.28))

def blob(bone, middle, size, mat, seed, tilt=7):
    """A rounder lump: two boxes through each other."""
    r = random.Random(seed)
    w, h, d = size
    a, b, c = r.uniform(-tilt, tilt), r.uniform(-20, 20), r.uniform(-tilt, tilt)
    f.box(bone, middle, size, mat, turn=(a, b, c))
    f.box(bone, middle, (round(w * .82), h + 1, round(d * .82)), mat.but(lit=mat.lit + .04), turn=(a, b + 45, c))


LUMPS = [(12, 5, -12, 9, 8, 8, MEAT), (-12, 6, -12, 10, 9, 9, BRUISE), (-1, 5, -14, 9, 8, 8, MEAT), (17, 5, -3, 8, 8, 9, BRUISE), (-17, 5, -1, 8, 8, 9, MEAT),
         (13, 6, 10, 9, 9, 9, MEAT), (-13, 5, 11, 9, 8, 9, BRUISE), (0, 6, 15, 10, 9, 8, MEAT)]
HOLES = {k: math.degrees(ANGLES[6][k] + ANGLES[6][k + 1]) / 2 for k in SHORT}
for k, r, y in ((2, 10.6, 13.5), (6, 10.6, 14), (9, 10.6, 13)):  # what swells out where the cloth is torn off
    t = math.radians(HOLES[k])
    LUMPS.append((r * math.sin(t), y, -r * math.cos(t), 8, 9, 8, (BRUISE, MEAT)[k == 9]))
for i, (x, y, z, w, h, d, m) in enumerate(LUMPS):
    f.bone(f'lump{i}', 'mass', (x * .6, 3, z * .6))
    blob(f'lump{i}', (x, y, z), (w, h, d), m.but(lit=m.lit - .1, contrast=.75), i + 3, 7 if i < 8 else 16)


def coil(name, start, stop, r, ys, wide, mat):
    """A thick strand lying round the foot of the curtain."""
    n = len(ys)
    pts = [(r[i % len(r)] * 1.08 * math.sin(math.radians(start + (stop - start) * i / (n - 1))), ys[i], -r[i % len(r)] * .95 * math.cos(math.radians(start + (stop - start) * i / (n - 1)))) for i in range(n)]
    return rope(name, 'mass', pts, wide, mat)


coils = [coil('coil0_', -84, 96, (16, 14.5, 17), (4, 7.5, 9.5, 8, 4.5, 6, 9.5, 9, 6.5, 4.6), (5, 6, 6, 5, 4, 5, 6, 7, 5), (MEAT, MEAT, BRUISE)),
         coil('coil1_', 104, 262, (16.5, 15, 17), (4, 8, 9.5, 6, 4, 7, 9.5, 7.5, 3.5), (5, 6, 7, 5, 5, 6, 6, 5), (BRUISE, MEAT, MEAT))]


for n, k in enumerate((4, 7)):  # a loop that comes out of the hole and dives back
    pts = [V(r * math.sin(math.radians(HOLES[k] + a)), y, -r * math.cos(math.radians(HOLES[k] + a))) for a, r, y in ((-22, 12, 5), (-11, 14, 11), (4, 14, 14.5), (20, 14, 11), (32, 12, 5))]
    coils.append(rope(f'loop{n}_', 'mass', pts, (5, 6, 6, 5), (MEAT, BRUISE)[n]))


def arc(root, tip, n, long, pole):
    """`n` equal pieces from `root` to `tip`, bowed towards `pole`: the points between them."""
    chord = V(*tip) - V(*root)
    d = min(np.linalg.norm(chord), n * long * .995)
    lo, hi = 1e-4, 1.9 * math.pi / n
    for _ in range(40):
        b = (lo + hi) / 2
        lo, hi = (b, hi) if long * math.sin(n * b / 2) / math.sin(b / 2) > d else (lo, b)
    u = unit(chord)
    p = unit(V(*pole) - (V(*pole) @ u) * u)
    pts = [V(*root)]
    for i in range(n):
        q = ((n - 1) / 2 - i) * lo
        pts.append(pts[-1] + (math.cos(q) * u + math.sin(q) * p) * long)
    return pts


# where a limb of flesh starts, where its tip rests, which way it bows
LIMBS = [((4, 6, -12), (3, 1.4, -37), (1, .8, 0)), ((-7, 6, -12), (-9, 1.4, -36), (-.5, .8, 0)), ((9, 5, 13), (7, 1.4, 36), (-.3, 1, 0)), ((-8, 5, 13), (-13, 1.4, 35), (-.5, 1, 0))]  # none beside a believer
LONG = 5.6
ropes = [rope(f'rope{i}_', 'mass', arc(root, tip, 5, LONG, pole), (6, 5, 4, 3, 2), (MEAT, BRUISE)[i % 2]) for i, (root, tip, pole) in enumerate(LIMBS)]

# mutated eyes in the flesh: on a lump, seen from the middle of the creature towards (angle, height)
for n, (lump, a, high, kind, roll) in enumerate(((0, 18, 7, 'low', -9), (1, -30, 7.4, 'low', 10), (2, -4, 5.6, 'bud', -20), (3, 98, 7, 'low', 10), (4, -92, 7.4, 'bud', -8),
                                                 (5, 168, 5.6, 'bud', -12), (6, -150, 6.6, 'bud', 8), (7, 180, 8, 'low', -14),
                                                 (8, HOLES[2] + 8, 14.5, 'bud', 12), (9, HOLES[6] - 8, 15, 'bud', -10), (10, HOLES[9] - 9, 14, 'bud', 14))):
    x, y, z, w, h, d, m = LUMPS[lump]
    out = V(math.sin(math.radians(a)), 0, -math.cos(math.radians(a)))
    eye(f'sore{n}', f'lump{lump}', V(x, high, z) + out * (max(w, d) / 2 + 1.7), kind, yaw=-a, pitch=14, roll=roll, dull=True)

# strands winding up the giant into the dark
winds = []
for n, (parent, a, da, y, dy, r, wide, m) in enumerate((('body', -80, 45, 6, 3.6, 8.8, (6, 6, 5, 5), MEAT), ('body', 85, -44, 7, 3.6, 8.5, (5, 5, 5, 4), BRUISE))):
    pts = [V(r * math.sin(math.radians(a + da * i)), y + dy * i, -r * .97 * math.cos(math.radians(a + da * i))) for i in range(5)]
    winds.append(rope(f'wind{n}_', parent, pts, wide, m))

# ---------------------------------------------------------------- the arm: strands of shadow and flesh wound round each other

SHOULDER, ELBOW, WRIST = V(8.6, 31.6, 0), V(8.4, 19.4, 1), V(5, 22.6, -11.6)
arm = path('arm', 'torso', (SHOULDER, ELBOW, WRIST, WRIST + V(.4, -5.2, -3.2)), (1, 0, 0))  # the hand hangs down at the edge of the gap
f.bones[arm[2][0]]['turn'] = degrees(matrix(f.bones[arm[2][0]]['turn']) @ matrix((0, 20, 0)))
f.box(arm[0][0], arm[0][1] + V(0, 5.5, 0), (5, 13, 5), SHADE.but(lit=.44))
b, at, long = arm[1]
f.box(b, at + V(0, long / 2, 0), (4, round(long) + 2, 4), SHADE.but(lit=.34))
for n, m in enumerate((SHADE.but(lit=.6), MEAT.but(lit=.38, wet=''), SHADE.but(lit=.52), BRUISE.but(wet=''))):
    spot = lambda s: at + V((3 - 1.5 * s) * math.cos(n * 1.57 + 3.4 * s), -1 + long * s, (3 - 1.5 * s) * math.sin(n * 1.57 + 3.4 * s))
    w = 4 if n % 2 == 0 else 3
    for i in range(3):
        f.beam(b, spot(i / 3), spot((i + 1) / 3), w - (i == 2), w - (i == 2), m, extra=1.4)
b, at, long = arm[2]
f.box(b, at + V(0, -.4, -.4), (5, 5, 5), SHADE.but(lit=.5), turn=(30, 0, 0))  # the wrist, over the ends of the strands
f.box(b, at + V(0, 3, 0), (6, 6, 3), SHADE.but(lit=.56))
f.box(b, at + V(0, 5.4, .3), (8, 3, 3), SHADE.but(lit=.66), grow=.1)

f.beam(b, at + V(-2.4, -1, 1.5), at + V(-2, 5, 1.6), 1, 1, BRUISE.but(wet=''))
fingers = []


def side_dark(face, c):
    """One dark column along each finger keeps them apart when they lie closed."""
    if face in ('back', 'front'):
        c.rect(c.w - 1 if face == 'back' else 0, 0, 1, c.h, '#221727')


for i, (x, spread, m) in enumerate(((-3.2, -3, 4), (-1.1, -1, 5), (1.1, 1, 5), (3.2, 3, 4))):  # closed
    a = f.bone(f'finger{i}', b, at + V(x, 6.4, 0), (-6 - 3 * i, 0, spread))
    f.box(a, at + V(x, 6 + m / 2, 0), (2, m + 1, 2), SHADE.but(lit=(.78, .66)[i % 2]), grow=.05, draw=side_dark)
    c = f.bone(f'tip{i}', a, at + V(x, 6 + m, 0), (-26, 0, 0))
    f.box(c, at + V(x, 7.6 + m, 0), (2, 4, 2), SHADE.but(lit=(.72, .6)[i % 2]), grow=-.1, draw=side_dark)
    f.box(c, at + V(x, 10.6 + m, 0), (1, 4, 1), MEAT.but(lit=.46, wet=''))
    fingers += [a, c]
a = f.bone('thumb', b, at + V(-3.2, 1.4, -.6), (-20, 0, 12))
f.box(a, at + V(-3.2, 4, -.6), (2, 6, 2), SHADE.but(lit=.56))
f.box(a, at + V(-3.2, 8, -.6), (1, 4, 1), MEAT.but(lit=.46, wet=''))
fingers.append(a)

# ---------------------------------------------------------------- believers

def spine(face, c):
    """A few single vertebrae show through the skin of the bent back."""
    if face == 'back':
        for y in (1, 4):
            c.set(c.w // 2, y, '#ae8f85')
            c.set(c.w // 2, y + 1, '#58383b')


def melt(face, c):
    """The thigh runs into the pool: its knee end takes the colour of the flesh on the ground."""
    pool = MEAT.but(lit=.4, wet='').paint(face, c.w, c.h, c.rnd)
    for y in range(c.h):
        for x in range(c.w):
            if face in ('top', 'bottom') or y + (x % 2) < c.h - 3:
                c.px[y, x] = pool[y, x]


def skull(face, c):
    if face == 'front':
        c.art(['....', 'k..k', '....', '.kk.', '.kk.'], dict(k='#24141a'))


# shoulders, head, its pitch, elbow, hand (right side; the left mirrors it)
POSES = {'pray': ((0, 13, 0), (0, 17, -3.6), -36, (5.4, 8, -4.4), (.9, 12, -8)),
         'bow': ((0, 9.4, -3.6), (0, 7.6, -9.2), -70, (5.4, 5.4, -8.6), (3.4, 2.6, -14)),
         'cry': ((0, 13.4, 1.8), (0, 18.6, .4), 24, (7.4, 16, -1.4), (7, 22.4, -3))}


def believer(n, at, yaw, pose):
    """Kneels with a bent back, half melted into the mass."""
    k, (x, y, z), m = f'k{n}', at, SKIN
    P = lambda a, b, c: V(x + a, y + b, z + c)
    S, H, pitch, E, W = POSES[pose]
    f.bone(k, 'mass', at, (0, yaw, 0))
    for s in (1, -1):
        f.beam(k, P(s * 3.2, 1.4, -2.6), P(s * 2.8, 1.3, 9.4), 3, 3, MEAT.but(lit=.36, wet=''), side=(1, 0, 0), extra=1)
        f.beam(k, P(s * 3, 2.4, -2.4), P(s * 2, 5, 6.4), 3, 4, m, draw=melt)
    b = f.bone(k + '_back', k, P(0, 5, 5.4))
    mid = V(0, (5 + S[1]) / 2 + (.8 if pose == 'bow' else 0), (5.4 + S[2]) / 2 + 1.4)
    f.beam(b, P(0, 4, 5.6), P(*mid), 4, 4, m, extra=1, draw=spine)
    f.beam(b, P(*mid), P(*S), 6, 4, m.but(lit=m.lit + .06), extra=2, grow=.05, draw=spine)
    up = unit(V(*S) - mid)
    f.box(b, P(*S), (9, 3, 3), m.but(lit=m.lit + .12), turn=aim(up), grow=.1)
    h = f.bone(k + '_head', b, P(*S))
    f.beam(h, P(*S), P(*H), 2, 2, m.but(lit=.12))  # dark, so that the head stands clear of the shoulders
    f.box(h, P(*H), (4, 5, 4), m.but(lit=.68), turn=(pitch, 0, 0), draw=skull)
    for s, side in ((1, 'r'), (-1, 'l')):
        M = lambda q: P(s * q[0], q[1], q[2])
        a = f.bone(k + '_arm' + side, b, P(s * 3.8, S[1] - .4, S[2]))
        f.beam(a, P(s * 3.8, S[1], S[2]), M(E), 2, 2, m, extra=1)
        c = f.bone(k + '_hand' + side, a, M(E))
        f.beam(c, M(E), M(W), 2, 2, m, extra=1, grow=-.1)
        f.beam(c, M(W), M(V(*W) + unit(V(*W) - V(*E)) * 2.6), 1, 2, m.but(lit=.62), extra=1)
    f.beam(k, P(4.6, 0, 6), P(1.6, 7.4, 6.2), 2, 2, MEAT)
    f.beam(k, P(0, 1.4, 5), P(.6, 1.6, -6), 4, 3, BRUISE.but(wet=''))


for n, ((x, z), pose) in enumerate(zip(KNEEL, ('pray', 'cry', 'bow', 'pray'))):
    believer(n, (x, 0, z), math.degrees(math.atan2(x, z)), pose)

hold = np.eye(3)
for b, _, _ in arm:
    hold = hold @ matrix(f.bones[b]['turn'])
f.item('right', arm[2][0], arm[2][1] + V(0, 5, -1), degrees(hold.T), size=1.2)
f.bone('orbit', 'body', (-24, 36, -8))
f.item('left', 'orbit', (-24, 36, -8), size=1.2)

# ---------------------------------------------------------------- motion

MID = [(ANGLES[4][k] + ANGLES[4][k + 1]) / 2 for k in range(STRIPS)]  # where each strip hangs, 0 = front
SIDE = {0: 1, 1: .7, 2: .25, 11: -1, 10: -.7, 9: -.25}  # how far a strip belongs to the right (+) or left (-) front curtain
AWAKE = range(1, len(eyes) - 3)  # not shut while the loop starts: those that look out of the dark
ORDER = [8] + random.Random(5).sample([n for n in AWAKE if n != 8], 8)  # the great eye shuts when the curtain stands open
ORDER += random.Random(6).sample([n for n in range(len(eyes)) if n not in ORDER], len(eyes) - 9)


def lid(p, shut=.1, wide=1.12):
    """An eye that shuts at `p`, stays shut for a while and opens again, a little too wide at first."""
    points = [(0, 1), (.02, .002), (.02 + shut, .002), (.05 + shut, wide), (.1 + shut, 1), (1, 1)]
    return lambda t: ease(points)((t - p) % 1)


def curtain(a, sway, times=1, blow=0., trail=0., part=lambda t: 0., out=lambda t: 0., bare=.3, broad=lambda t: 0.):
    """Waves run down every strip and round the whole ring. `blow`: hem pushed outwards. `trail`: hem left behind.
    `part(t)`, `out(t)`: degrees by which the two front curtains swing apart and forwards. `bare`: how far
    the sheer veil goes with them. `broad(t)`: 0..1, the outermost strips turn their broad side to the front and their ends hang straight on."""
    for k, bones in enumerate(strips):
        t0 = MID[k]
        for i, b in enumerate(bones):
            low = i / 6
            push = (0, .1, .2, .3, .3, .65, 1.3, 1.5, 1.2)[i]  # soft over the shoulders, more below
            straight = -f.bones[b]['turn'][0] * .8 if i == 7 else 0
            w = sway * (.25 + low ** 1.5)
            x = wave(w, k / STRIPS - .11 * i, times, blow * low - trail * push * math.cos(t0) * (.35 if math.cos(t0) > 0 else 1))
            s = SIDE.get(k, 0)
            first = i == 0
            a.turn(b, x=lambda t, x=x, s=s, i=i, straight=straight: x(t) + abs(s) * out(t) * (i in (0, 4)) * .5 + straight * broad(t),
                   y=(lambda t, s=s: 30 * s * broad(t)) if i == 1 and abs(s) == 1 else 0,
                   z=lambda t, s=s, first=first, t0=t0, w=w, k=k, i=i, low=low: s * part(t) * (1 if first else .12) + trail * .5 * low * math.sin(t0)
                   + .4 * w * math.sin(2 * math.pi * (times * t + k * .37 - .1 * i)))
    for n, bones in enumerate(veils):
        t0 = ANGLES[4][VEILED[n]]
        for i, b in enumerate(bones):
            a.turn(b, x=wave(sway * (1.2 + i), n / 5 - .16 * i, times, blow * .7 - trail * math.cos(t0) * .6), z=wave(sway * .8, n * .3 - .12 * i, times, trail * .5 * math.sin(t0)))
    for n, bones in enumerate(sheers):
        for i, b in enumerate(bones):
            a.turn(b, x=wave(sway * .9, n * .4 - .15 * i, times, blow * .5 - trail * .35), z=lambda t, n=n, i=i: (1 - 2 * n) * part(t) * (bare if i == 0 else 0) + sway * .8 * math.sin(2 * math.pi * (times * t + n * .5 - .13 * i)))


def smoke(a, size, times=1, x=0., z=0.):
    """The shadow streaming off the giant; `x`, `z`: which way it is blown."""
    for n, bones in enumerate(wisps):
        for i, b in enumerate(bones):
            a.turn(b, x=wave(size, n * .23 - .2 * i, times, x), z=wave(size, n * .31 - .2 * i, times, z))


def writhe(a, size, times=1):
    """The strands turn in themselves and the lumps swell, one after the other. What lies on the ground only shifts sideways."""
    for n, bones in enumerate(winds):
        for i, b in enumerate(bones):
            a.turn(b, x=wave(size * .3, n * .21 - .2 * i, times), y=wave(size * 1.2, n * .27 - .17 * i, times))
    for n, bones in enumerate(coils):
        for i, b in enumerate(bones):
            a.turn(b, x=wave(size * .7, n * .3 - .23 * i, times))
    for n in range(len(LUMPS)):
        a.size(f'lump{n}', x=wave(size * .009, n * .37, times, 1), y=wave(size * .013, n * .37 - .1, times, 1), z=wave(size * .009, n * .37, times, 1))


# idle: the curtain breathes and parts, the eyes open one after the other, the believers rock in prayer
a = f.anim('idle', 8)
a.turn('torso', x=wave(1.4), z=wave(.8, .2)).move('body', y=wave(.5, .1)).turn('head', x=wave(1.6, -.1), y=wave(3, .3), z=wave(2, -.05))
a.turn('curtain', x=wave(.7, .1), z=wave(.9, .35)).turn('cord', x=wave(-.7, .1), z=wave(-.9, .35))
curtain(a, 2.2, part=ease([(0, 0), (.3, 8), (.55, 7), (.85, -1), (1, 0)]))
smoke(a, 7)
writhe(a, 4)
for n, b in enumerate(eyes):
    p, shut = (ORDER[n] + .3) / len(eyes), .1 if n else .035
    gone = ease([(0, 1), (.02, 1), (.03, .002), (.01 + shut, .002), (.02 + shut, 1), (1, 1)])  # once shut, not even a bright line is left
    a.size(b, x=lambda t, p=p, gone=gone: gone((t - p) % 1), y=lid(p, shut, 1.15 if n == 0 else 1.12), keys=80)
a.move('iris0', x=ease([(0, 0), (.12, 0), (.14, 1.8), (.34, 1.8), (.36, -2), (.58, -2), (.6, .2), (1, 0)]), y=ease([(0, 0), (.34, 0), (.36, -.4), (.58, -.4), (.6, 0), (1, 0)]), keys=80)
a.move('iris1', x=ease([(0, 0), (.22, 0), (.24, -1.4), (.5, -1.4), (.52, 1.2), (.8, 1.2), (.82, 0), (1, 0)]), keys=80)
for n, bones in enumerate(ropes):
    for i, b in enumerate(bones):
        a.turn(b, x=wave(3 + i * 1.6, n * .3 - .16 * i))
for n, pose in enumerate(('pray', 'cry', 'bow', 'pray')):
    rock, p = {'pray': 8, 'cry': 5, 'bow': 11}[pose], n * .13
    a.turn(f'k{n}_back', x=wave(rock, p, 2, 3 if pose == 'bow' else -2)).turn(f'k{n}_head', x=wave(rock * .7, p - .08, 2))
    for s, side in ((1, 'r'), (-1, 'l')):
        held = pose == 'bow'  # these hands stay on the ground while the back goes up and down
        a.turn(f'k{n}_arm{side}', x=wave(-rock * 1.05, p, 2, -2) if held else wave(rock * .7, p - .06, 2), z=wave(3 * s, p, 2) if pose == 'cry' else 0)
        a.turn(f'k{n}_hand{side}', x=wave(1.5, p, 2, 2) if held else wave(rock * .5, p - .14, 2))
a.turn(arm[0][0], x=wave(2, .1)).turn(arm[1][0], x=wave(3, 0), z=wave(1.5, .2)).turn(arm[2][0], x=wave(5, -.1), z=wave(3, .1))
for n, b in enumerate(fingers):
    a.turn(b, x=wave(5, -.2 - .07 * n, 1 + n % 2))
a.move('orbit', y=wave(1.6), x=wave(1, .25)).turn('orbit', y=wave(8, .1))



def swing(p, q):
    """The smallest rotation that takes direction p to q."""
    p, q = unit(p), unit(q)
    v, c = np.cross(p, q), float(p @ q)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def follow(a, bones, ways, keys=16, roll=None):
    """Turn a chain so that each piece points along `ways(t)` (one direction per bone, in the frame the chain hangs in).
    `roll(t)`: degrees by which the last one turns about its own length."""
    rest, r = [], np.eye(3)
    for b in bones:
        r = r @ matrix(f.bones[b]['turn'])
        rest.append(r)
    rows, last = [], [np.zeros(3)] * len(bones)
    for k in range(keys + 1):
        up, row = np.eye(3), []
        for i, (b, way) in enumerate(zip(bones, ways(k / keys))):
            now = swing(rest[i][:, 1], way) @ rest[i]
            if roll and i == len(bones) - 1:
                now = now @ matrix((0, roll(k / keys), 0))
            d = np.array(degrees(up.T @ now)) - f.bones[b]['turn']
            row.append(d - 360 * np.round((d - last[i]) / 360))
            up = now
        rows.append(row)
        last = row
    for i, b in enumerate(bones):
        a.turn(b, *(lambda t, i=i, n=n: float(rows[round(t * keys)][i][n]) for n in range(3)), keys=keys)


def limb(a, n, tip, pole=None, keys=16):
    root, _, bow = LIMBS[n]

    def ways(t):
        p = arc(root, tip(t), 5, LONG, pole or bow)
        return [q - o for o, q in zip(p, p[1:])]
    follow(a, ropes[n], ways, keys)


# walk: the limbs of flesh reach out, hold on and drag the rest behind them; the believers crawl along
STEP = f.stride * 16 / f.scale / 2  # a limb holds the ground for half of the cycle
a = f.anim('walk', 1.2)
for n, (x, z, p) in enumerate(((4, -29, 0), (-8, -29, .5))):
    def tip(t, x=x, z=z, p=p):
        u = (t + p) % 1
        if u < .5:
            return V(x, 1.4, z - STEP / 2 + STEP * 2 * u)
        k = (u - .5) * 2
        return V(x, 1.4 + 8 * math.sin(math.pi * k), z + STEP / 2 - STEP * k * k * (3 - 2 * k))
    limb(a, n, tip, (.5 - .5 * n, 1, 0), 24)
limb(a, 2, lambda t: V(8 + 3 * math.sin(6.283 * t), 1.4, 37))
limb(a, 3, lambda t: V(-10 + 3 * math.sin(6.283 * t + 2), 1.4, 36))
a.move('body', z=wave(1.3, .1, 2), y=wave(.7, .3, 2)).turn('body', z=wave(1.6, .1), y=wave(3, .1)).turn('torso', x=wave(2, 0, 2, 3), y=wave(-4, .02)).turn('head', x=wave(2, -.1, 2, -5), y=wave(3, 0), z=wave(2, .2))
a.turn('curtain', x=wave(1, .1, 2, -1.5)).turn('cord', x=wave(-1, .1, 2, 1.5))
curtain(a, 2.6, 1, trail=9, part=wave(2.5, .1, 2, 2))
smoke(a, 8, 1, 8)
writhe(a, 6, 2)
for n in range(4):
    p = (.0, .5, .5, .0)[n]
    pose = ('pray', 'cry', 'bow', 'pray')[n]
    a.turn(f'k{n}', y=wave(5, p), z=wave(3, p + .1)).move(f'k{n}', y=wave(.4, p, 2, .4))
    a.turn(f'k{n}_back', x=wave(4, p + .1, 2, {'pray': -24, 'cry': -34, 'bow': 0}[pose]), y=wave(8, p)).turn(f'k{n}_head', x=wave(4, p, 2, {'pray': 26, 'cry': 0, 'bow': 24}[pose]))
    for s, side in ((1, 'r'), (-1, 'l')):
        q = p + (0 if s == 1 else .5)
        a.turn(f'k{n}_arm{side}', x=wave(18, q, 1, {'pray': 40, 'cry': -44, 'bow': 10}[pose])).turn(f'k{n}_hand{side}', x=wave(12, q + .22, 1, {'pray': -58, 'cry': -2, 'bow': 10}[pose]))
a.turn(arm[0][0], x=wave(6, .1)).turn(arm[1][0], x=wave(5, 0)).turn(arm[2][0], x=wave(8, -.15))
a.move('orbit', y=wave(1.5, 0, 2), z=wave(1.5, .2, 2))

# air: the veil billows out, the flesh hangs down from it and the believers cling on
a = f.anim('air', 1.6)
a.turn('base', x=wave(2, .1, 1, -12)).move('base', y=wave(1, 0, 1, 3))
curtain(a, 5, blow=11, trail=5, part=wave(3, 0, 1, 5))
smoke(a, 9, 1, 10)
for n in range(len(PEEK)):  # the cloth streams out flat: no folds left to look from
    a.size(f'peek{n}_out', x=.02, y=.02)
a.turn('torso', x=wave(2, 0, 1, -4)).turn('head', x=wave(2, -.1, 1, 8)).turn('cord', x=wave(3, .2, 1, 10), z=wave(4, 0))
for n, (root, _, _) in enumerate(LIMBS):
    limb(a, n, lambda t, n=n, root=root: V(root[0] * 1.2 + 3 * math.sin(6.283 * (t + n * .37)), -19 + 2 * math.sin(6.283 * (t + n * .21)), root[2] + 9 + 4 * math.cos(6.283 * (t + n * .29))), pole=(LIMBS[n][0][0] * .1, 0, LIMBS[n][0][2] * .1))
writhe(a, 6)
a.size('pool', x=.5, z=.5)
for n, (x, z) in enumerate(KNEEL):
    p = n * .29
    a.move(f'k{n}', x=-x * .3, z=-z * .3, y=wave(1, p, 1, 2)).turn(f'k{n}', x=wave(7, p, 1, 24), z=wave(5, p + .2))
    a.turn(f'k{n}_back', x=wave(5, p - .1, 1, -10)).turn(f'k{n}_head', x=wave(8, p - .2))
    for s, side in ((1, 'r'), (-1, 'l')):
        a.turn(f'k{n}_arm{side}', x=wave(8, p + .1 * s))
a.turn(arm[0][0], x=wave(5, .1, 1, 14)).turn(arm[1][0], x=wave(6, 0, 1, 4)).turn(arm[2][0], x=wave(8, -.1, 1, 10))
for n, b in enumerate(fingers):
    a.turn(b, x=wave(6, -.1 * n))

# attack: the curtain draws shut, then tears open and the arm shoots out
a = f.anim('attack', .5, loop=False)
E = lambda *v: ease(list(zip((0, .26, .46, .64, 1), (0, *v, 0))))
curtain(a, 0, part=E(-3, 23, 20), out=E(-2, 18, 15), bare=1.2, broad=ease([(0, 0), (.2, .3), (.34, 1), (.64, .9), (1, 0)]))
for n, bones in enumerate(wisps):
    for i, b in enumerate(bones):
        a.turn(b, x=E(-10, 16 + 8 * i, 26), z=E(0, (1 - 2 * (n in (1, 4, 5))) * -(12 + 9 * i), (2 * (n in (1, 4, 5)) - 1) * 8))
a.turn('torso', x=E(8, -16, -13), y=E(-16, 24, 20)).turn('head', x=E(4, 10, 8), z=E(4, -8, -6)).move('torso', z=E(2, -3, -2.6))
a.size('eye0_out', y=ease([(0, 1), (.26, .35), (.46, 1.3), (.64, 1.25), (1, 1)]), x=ease([(0, 1), (.26, 1), (.46, 1.1), (.64, 1.1), (1, 1)]))
for b in front:
    a.size(b, x=ease([(0, 1), (.28, 1), (.36, .02), (.8, .02), (1, 1)]), y=ease([(0, 1), (.26, .1), (.8, .02), (1, 1)]))
REST = [matrix(f.bones[arm[0][0]]['turn'])]
for b, _, _ in arm[1:]:
    REST.append(REST[-1] @ matrix(f.bones[b]['turn']))
REST = [r[:, 1] for r in REST]
BACK = [V(.02, -.85, .5), V(-.4, .16, -.8), V(-.15, .7, -.6)]
OUT = [unit(v) for v in (V(.04, .1, -1), V(0, .14, -1), V(-.06, .3, -1))]  # as the world sees it: level or a little upwards


def ways(t):
    k, q = E(1, 0, 0)(t), E(0, 1, 1)(t)
    chest = matrix((E(8, -16, -13)(t), E(-16, 24, 20)(t), 0))
    return [unit(r * (1 - k - q) + b * k + chest.T @ o * q) for r, b, o in zip(REST, BACK, OUT)]


follow(a, [b for b, _, _ in arm], ways, 24, E(0, 65, 55))  # the open hand turns its broad side out
for b, big in ((arm[0][0], 1.12), (arm[1][0], 1.2)):  # it swells as it shoots out
    a.size(b, *[ease([(0, 1), (.26, 1), (.46, big), (.64, big), (1, 1)])] * 3)
for n, b in enumerate(fingers):
    if b.startswith('finger'):
        a.turn(b, x=E(-20, 36, 0) if n % 2 == 0 else E(-10, 4, -18), z=E(0, (29, 10, -10, -28)[n // 2], (25, 8, -8, -24)[n // 2]))
    else:
        a.turn(b, x=E(-30, 34, -16), z=E(10, 56, 32))
for n in range(4):
    a.turn(f'k{n}_back', x=E(6, -14, -10)).turn(f'k{n}_head', x=E(4, -10, -8))
for side in 'rl':
    a.turn(f'k2_arm{side}', x=E(-6, 18, 14))
a.move('mass', z=E(1, -1.5, -1))

# appear: flesh runs out over the ground, the shadow surges up from it under its veil, the believers crawl from the flesh, the eyes open
a = f.anim('appear', 1.3, loop=False)
G = lambda start, end, low, over=1.: ease([(0, low), (start, low), (start + (end - start) * .7, over), (end, 1), (1, 1)])
a.size('curtain', y=G(.06, .6, .7, 1.07), x=G(.1, .7, .6, 1.08), z=G(.1, .7, .6, 1.08))
a.size('body', x=G(.05, .6, .35), y=G(.03, .55, .1, 1.05), z=G(.05, .6, .35)).move('body', y=ease([(0, -6), (.3, 0), (1, 0)]))
a.size('mass', x=G(0, .5, .35, 1.08), y=G(0, .55, .2, 1.12), z=G(0, .5, .35, 1.08))
for n, (x, z) in enumerate(KNEEL):
    late = .4 + .07 * n
    a.size(f'k{n}', x=G(late, .95, .2), y=G(late, .95, .1, 1.05), z=G(late, .95, .2))
    a.move(f'k{n}', x=ease([(0, -x * .4), (late, -x * .4), (.95, 0), (1, 0)]), z=ease([(0, -z * .4), (late, -z * .4), (.95, 0), (1, 0)]))
for n, b in enumerate(eyes):
    late = .5 + .4 * ORDER[n] / len(eyes) if n else .45
    a.size(b + '_out', x=ease([(0, .02), (late - .06, .02), (late, 1), (1, 1)]), y=ease([(0, .06), (late, .06), (late + .06, 1.2), (late + .1, 1), (1, 1)]), keys=40)
f.export()
