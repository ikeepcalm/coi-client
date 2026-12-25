"""Abyss: the Devil. A gigantic goat-faced body in deep black skin, two heavy ram horns, pale blue sulphur flames in its eyes, throat
and cracks, congealed blood that runs down arms and wings, and hooves and claws."""
import math

import numpy as np

from kit import Form, Mat, wave, ease, matrix


def muscle(self, face, w, h, x, y, rnd):
    """Smooth hard hide over muscle: round, lit high on its swell and dark below, broken into a few flat facets."""
    n = self._noise(w, h, rnd, 6) + .35 * self._noise(w, h, rnd, 3)
    q = np.floor(n * 5) / 5
    up = np.vstack([q[:1], q[:-1]])
    t = .17 * q + .06 * (q > up) - .05 * (q < up)
    u, v = (x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1
    return t + .2 * (.45 - u * u) + (.16 * (.3 - np.abs(v + .35)) * 1.6 if face not in ('top', 'bottom') else 0)


def pelt(self, face, w, h, x, y, rnd):
    """Clumps of hair, four or five pixels wide: a lit ridge, a dark parting, tips at uneven heights. `slant`: how far (pixels per
    row) they are swept to the back on the way down."""
    lean = {'right': 1, 'left': -1}.get(face, 0) * self.opt.get('slant', 0)
    long_w = w + int(abs(lean) * h) + 1
    t, left = np.zeros((h, long_w)), -rnd.randrange(4)
    while left < long_w:
        wide, top = rnd.choice((4, 5)), -rnd.randrange(self.size * 2)
        while top < h:
            long = rnd.randrange(self.size + 2, self.size * 2 + 3)
            for k in range(max(0, -top), min(long, h - top)):
                for d in range(max(0, -left), min(wide, long_w - left)):
                    tone = (0, .11, .07, -.02, -.09)[d if d < wide - 1 else 4]
                    t[top + k, left + d] = tone + .1 * k / long - .15 * (k < 2) - .14 * (k > long * .8 and d in (0, wide - 1))
            top += long
        left += wide
    col = (x + lean * y + (0 if lean >= 0 else -lean * h)).astype(int)
    return np.take_along_axis(t, np.clip(col, 0, long_w - 1), 1)


Mat._muscle, Mat._pelt = muscle, pelt

# cold black: wine in the shadows, blue-violet on the lit planes
HIDE = Mat(['#08050a', '#110a12', '#19131f', '#242236', '#353957', '#505b84', '#8090b8'], 'muscle', soft=.1, lit=.42, edge=1.6)
DARK = HIDE.but(lit=.3)
PALE = HIDE.but(lit=.58)
FUR = Mat(['#07060b', '#100e18', '#1a1a29', '#272b40', '#3b4561', '#5a6888'], 'pelt', size=5, lit=.46, soft=.1)
HORN = Mat(['#12111a', '#23222e', '#3b3b49', '#5d5d68', '#8a8786', '#bab3a4', '#e6dfc9'], 'plain', soft=.15, contrast=.7)
GUM = Mat(['#120208', '#290610', '#470c19', '#6b1523', '#93303a'], 'flesh', size=4, lit=.45)
WEB = Mat(['#070813', '#0d1122', '#141c37', '#1f2c54', '#2f4476', '#4b68a2'], 'plain', soft=.25)
BLOOD = ('#16030a', '#300711', '#4f0c1a', '#741827', '#9c3b47')
BLUE = ('#16246c', '#2d55b4', '#4a90e0', '#62b6f3', '#aee7fb', '#f1fdff')  # the flame, from its root to its tips
SULPHUR = '#dde39a'
FIRE = Mat(BLUE, 'flame', glow=True, edge=0, soft=.2, lit=.68, contrast=.8)

f = Form('abyss', scale=.81, stride=2.85, look={'neck': .35, 'head': .65})
SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- painting helpers

def sym(s, draw):
    """The same drawing on the left half of the body, mirrored."""
    if s == 1:
        return draw

    def flipped(face, c):
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
        draw({'right': 'left', 'left': 'right'}.get(face, face), c)
        c.px, c.lit = c.px[:, ::-1], c.lit[:, ::-1]
    return flipped


def crack(c, *path, hot=.35, branch=None):
    """Fire where the hide has split: two pixels wide and white at its hottest place (`hot`, a share of its length), thinning to a dark
    blue hair at both ends. `branch`: (share, dx, dy) of one short side crack."""
    run = []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        run += [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)]
    run = list(dict.fromkeys(q for p, o in zip(run, run[:1] + run) for q in ((p[0], o[1]), p)))  # no diagonal steps
    level = lambda k: 1 - abs(k / max(len(run) - 1, 1) - hot) / max(hot, 1 - hot)
    down = abs(path[-1][1] - path[0][1]) >= abs(path[-1][0] - path[0][0])
    twig = []
    if branch:
        x, y = run[int(branch[0] * (len(run) - 1))]
        n = max(abs(branch[1]), abs(branch[2]))
        twig = [(round(x + branch[1] * k / n), round(y + branch[2] * k / n), .5 - .5 * k / n) for k in range(1, n + 1)]
    lines = [(x, y, level(k)) for k, (x, y) in enumerate(run)] + twig
    lines += [(x + down, y + (not down), v - .3) for x, y, v in lines if v > .72]
    for x, y, v in lines:
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            c.set(x + dx, y + dy, '#0a0a1c')
    for x, y, v in lines:
        c.set(x, y, BLUE[int(np.searchsorted((.12, .3, .5, .7, .88), v))], glow=v > .12)


def bleed(c, *runs):
    """Congealed blood: (x, y, how long, wide) runs that end in a thick drop with one wet light."""
    for x, y, long, wide in runs:
        for k in range(long):
            c.rect(x, y + k, wide, 1, BLOOD[2])
            c.set(x + wide, y + k, BLOOD[0])
            c.set(x, y + k, BLOOD[3]) if k % 6 in (2, 3) else None
        c.rect(x, y + long, max(wide, 2), 2, BLOOD[2])
        c.set(x, y + long, BLOOD[4])
        c.set(x + 1, y + long + 1, BLOOD[1])


def surface(root):
    """(canvas, place of every pixel, normal) of each lightless face on a bone, in the space of that bone unturned."""
    world = f.world()
    home = np.linalg.inv(world[root])
    shift = f.bones[root]['at']
    for name, b in f.bones.items():
        if name.split('~')[0] != root:
            continue
        m = home @ world[name]
        for cube in b['cubes']:
            lo = cube['at'] - b['at']
            hi = lo + cube['size']
            for face, c in cube['pictures'].items():
                if c.lit.all() or not cube['all']:
                    continue
                j, i = np.mgrid[0:c.h, 0:c.w] + .5
                same = lambda v: np.full(i.shape, float(v))
                p = {'front': (hi[0] - i, hi[1] - j, same(lo[2])), 'back': (lo[0] + i, hi[1] - j, same(hi[2])), 'right': (same(hi[0]), hi[1] - j, hi[2] - i),
                     'left': (same(lo[0]), hi[1] - j, lo[2] + i), 'top': (hi[0] - i, same(hi[1]), hi[2] - j), 'bottom': (hi[0] - i, same(lo[1]), hi[2] - j)}[face]
                n = {'front': (0, 0, -1), 'back': (0, 0, 1), 'right': (1, 0, 0), 'left': (-1, 0, 0), 'top': (0, 1, 0), 'bottom': (0, -1, 0)}[face]
                yield c, np.stack(p, -1) @ m[:3, :3].T + m[:3, 3] + shift, m[:3, :3] @ n


def flow(root, out, path):
    """One stream of congealed blood over all cubes of a bone, so that it runs on across their edges. `path`: (x, y, z, wide);
    `out`: the side it is seen from. Dark on its shaded edge, a wet light on the other."""
    out = np.array(out, float) / np.linalg.norm(out)
    flat = np.eye(3) - np.outer(out, out)
    for c, p, n in surface(root):
        if n @ out < .25:
            continue
        p, near, side, size, down = p @ flat, np.full(p.shape[:2], 99.), np.zeros(p.shape[:2]), np.ones(p.shape[:2]), np.zeros(p.shape[:2])
        for k, (a, b) in enumerate(zip(path, path[1:])):
            q, r = np.array(a[:3], float) @ flat, np.array(b[:3], float) @ flat
            u = np.clip((p - q) @ (r - q) / ((r - q) @ (r - q)), 0, 1)
            off = p - q - u[..., None] * (r - q)
            d = np.linalg.norm(off, axis=-1)
            new = d < near
            near = np.where(new, d, near)
            side = np.where(new, off @ np.cross(out, r - q) / np.linalg.norm(r - q), side)
            size, down = np.where(new, (a[3] + (b[3] - a[3]) * u) / 2, size), np.where(new, k * 9 + u * 9, down)
        side *= np.sign(out[0]) or 1
        for j, i in np.argwhere(near < size + .7):
            if near[j, i] < size[j, i]:
                wet = side[j, i] < -size[j, i] * .3 and int(down[j, i] + 1) % 6 == 0
                c.set(i, j, BLOOD[3 if wet else 2 if side[j, i] < 0 else 1])
            elif side[j, i] > 0:
                c.set(i, j, BLOOD[0])


def coat(root, edge):
    """A thick, glossy coat over everything above `edge(x, z)`."""
    for c, p, n in surface(root):
        x, y, z = np.moveaxis(p, -1, 0)
        over = y - edge(np.abs(x), z)
        for j, i in np.argwhere(over > -.8):
            v = over[j, i]
            gloss = n[1] > .6 and np.sin(abs(x[j, i]) * .9 + z[j, i] * .5) > .86
            c.set(i, j, BLOOD[0] if v < 0 else BLOOD[3] if gloss else BLOOD[2] if v < .9 or n[1] > .8 else BLOOD[1])


def shade(c, x, y, k):
    if 0 <= x < c.w and 0 <= y < c.h:
        c.px[y, x, :3] = np.minimum(255, c.px[y, x, :3] * k)


def rings(face, c):
    """A growth ring of a horn: a dark groove with a lit lip under it."""
    if face not in ('top', 'bottom'):
        for x in range(c.w):
            shade(c, x, 1, .62)
            shade(c, x, 2, 1.18)


def spike(bone, a, b, wide, lit=(.3, .88), side=(1, 0, 0), bend=(0, 0, 0)):
    """A pointed thing in up to four tapering pieces, dark at the root and pale at the tip; `bend` pushes its middle aside."""
    a, b, bend = np.array(a, float), np.array(b, float), np.array(bend, float)
    at = lambda t: a + (b - a) * t + bend * 4 * t * (1 - t)
    for k in range(wide):
        f.beam(bone, at(max(0, k / wide - .08)), at((k + 1) / wide), wide - k, wide - k, HORN.but(lit=lit[0] + (lit[1] - lit[0]) * k / max(wide - 1, 1)), side=side)


PHI, DRIFT = 46, 6  # which way the horns' curls face, and how far they screw outwards


def fang(bone, a, b, wide=2):
    """A bone-white tooth, dark at the gum."""
    a, b, n = np.array(a, float), np.array(b, float), max(wide, 2)
    for k in range(n):
        f.beam(bone, a + (b - a) * max(0, k / n - .08), a + (b - a) * (k + 1) / n, max(1, wide - k), max(1, wide - k), HORN.but(lit=.74 + .26 * k / (n - 1), contrast=.3))


def fringe(bone, middle, size, axis='z', turn=None, deep=5, mat=FUR):
    """A sheet of hanging hair with an uneven end."""
    def draw(c):
        c.fill(mat)
        c.ragged(deep)
    f.sheet(bone, middle, size, draw, axis=axis, turn=turn)


def burn(c, tongues, seed=0):
    """Sulphur flame on a sheet. `tongues`: (foot, height, half width, lean) in pixels; deep blue at the root, almost white at the tip,
    here and there a sulphur-yellow edge."""
    y, x = np.mgrid[0:c.h, 0:c.w] + .5
    tone = np.full((c.h, c.w), -1.)
    for foot, high, half, lean in tongues:
        v = (c.h - y) / high
        mid = foot + lean * np.clip(v, 0, 1) ** 1.6 + .9 * np.sin(v * 5 + foot + seed)
        wide = half * np.where(v < .3, .72 + .28 * v / .3, np.clip((1 - v) / .7, 0, 1) ** .85)
        inside = (v <= 1) & (np.abs(x - mid) < wide + .25)
        tone = np.where(inside, np.maximum(tone, v * .92 - .14 * np.abs(x - mid) / (wide + .3)), tone)
    for j, i in np.argwhere(tone >= 0):
        k = int(np.searchsorted((.03, .11, .2, .47, .74), tone[j, i] + .04 * ((i + j) % 2)))
        out = i in (0, c.w - 1) or tone[j, i - 1] < 0 or tone[j, i + 1] < 0
        c.set(i, j, SULPHUR if out and k == 4 and (i * 3 + j + seed) % 4 == 0 else BLUE[k], glow=True)


FLAMES = []  # the bones that flicker


def flame(name, parent, at, size, turn=(0, 0, 0), spin=20, small=True):
    """Two crossed sheets of fire on one bone and a smaller tongue beside them on another."""
    w, h = size
    at, seed = np.array(at, float), len(FLAMES)
    b = f.bone(name, parent, at, turn)
    big = [(w * .5, h, w * .27, w * .14), (w * .22, h * .62, w * .17, -w * .1), (w * .8, h * .74, w * .17, w * .1)]
    f.sheet(b, at + [0, h / 2, 0], (w, h), lambda c: burn(c, big, seed), turn=(0, spin, 0), pivot=at)
    f.sheet(b, at + [0, h / 2, 0], (w, h), lambda c: burn(c, [(w - p, q * .94, r, -l) for p, q, r, l in big], seed + 2), turn=(0, spin + 90, 0), pivot=at)
    FLAMES.append(b)
    if small:
        t = f.bone(name + '_t', parent, at, turn)
        w2, h2 = max(3, round(w * .55)), round(h * .7)
        f.sheet(t, at + [0, h2 / 2, 0], (w2, h2), lambda c: burn(c, [(w2 * .5, h2, w2 * .4, w2 * .2)], seed + 4), turn=(0, spin + 45, 0), pivot=at)
        FLAMES.append(t)


# ---------------------------------------------------------------- hips and tail

HIP, KNEE, HOCK = (2, 29), (-4.5, 19.5), (6.5, 11.5)  # (z, y) of the leg's joints; the walk is solved from these

f.bone('hips', None, (0, 29, 2))
f.box('hips', (0, 29.4, 3), (13, 9, 10), FUR.but(lit=.46))
fringe('hips', (0, 24.6, -2.4), (10, 7), deep=5, turn=(6, 0, 0))

BEND = [(38, -14), (-4, -8), (-14, -8), (-16, -6), (-16, -4), (-14, 2), (-10, 8), (-4, 12), (6, 14)]
tail = f.chain('tail', 'hips', (0, 29, 6.5), [((0, 0, 5.5), (x, y, 0)) for x, y in BEND],
               lambda i, b, at, step: f.box(b, at + step / 2 + [0, 0, .3], (w := (7, 6, 5, 5, 4, 4, 3, 3, 2)[i], w, 7), HIDE.but(lit=.48 - i * .01)))
end = f.bones[tail[-1]]['at'] + [0, 0, 5.5]
f.bone('barb', tail[-1], end, (0, 0, 35))
for x, y in ((5, 0), (-5, 0), (0, 3.6), (0, -3.6)):  # an arrowhead from every side
    f.beam('barb', end + [0, 0, 6], end + [x, y, -2.5], 2, 2, HORN.but(lit=.36), side=(y, x, 0))
f.beam('barb', end + [0, 0, -1], end + [0, 0, 9], 2, 2, HORN.but(lit=.7), side=(0, 1, 0))
f.sheet('barb', end + [0, 0, 2.5], (7, 6), lambda c: c.shape([(3.5, 0), (7, 6), (0, 6)], HORN.but(lit=.2)), axis='y', turn=(180, 0, 0))

# ---------------------------------------------------------------- belly and chest

f.bone('belly', 'hips', (0, 34, 3))
f.box('belly', (0, 43.5, 3.4), (14, 9, 10), HIDE)


def wool(face, c, high):
    """The fur of the hips climbs up the lower edge, `high` pixels in each column."""
    y, x = np.mgrid[0:c.h, 0:c.w]
    up = c.h - np.array(high)[x]
    c.fill(FUR.but(lit=.6), y >= up)
    for i in range(c.w):
        shade(c, i, up[0, i], 1.35)


f.box('belly', (0, 36.6, 3.2), (11, 9, 10), HIDE.but(lit=.4), grow=.05, draw=lambda face, c: face not in ('top', 'bottom') and wool(
    face, c, [3 + (x * 7 + 3 * len(face)) % 4 for x in range(c.w)]))


def abs_(face, c):
    """Three pairs of hard muscle: a lit upper edge, a dark cleft under each, and the fire running out between them."""
    if face != 'front':
        return
    for y in (1, 5, 9):
        for s in (0, 1):
            x = 1 if s == 0 else 7
            for i in range(x, x + 4):
                shade(c, i, y, 1.5)
                shade(c, i, y + 3, .5)
            shade(c, 0 if s == 0 else 11, y + 1, .6)
    crack(c, (6, 0), (6, 4), (5, 5), (5, 8), hot=.35)  # wide under the split of the chest, a hair at the navel
    wool(face, c, [max(1, round(7 - abs(x - 5.5))) + (x * 5 % 3 == 0) for x in range(c.w)])


f.box('belly', (0, 40.6, -2.4), (12, 13, 3), HIDE.but(lit=.46), turn=(3, 0, 0), draw=abs_)
for s, n in SIDES:
    f.beam('belly', (s * 4.2, 34.6, 1.8), (s * 9, 48, 1.4), 5, 9, HIDE.but(lit=.38))

f.bone('chest', 'belly', (0, 47, 3))


def under(face, c):
    """The line under a breast, hottest beside the breastbone."""
    if face == 'front':
        crack(c, (8, 1), (5, 2), (3, 1), (0, 2), hot=.1, branch=(.45, -1, 2))


f.bone('ribs', 'chest', (0, 52, 2))  # on its own, so that breathing does not stretch arms and wings
f.box('ribs', (0, 54, 1.6), (21, 13, 12), HIDE, turn=(-12, 0, 0))
f.box('ribs', (0, 53.4, -4.6), (4, 13, 4), FIRE, turn=(-12, 0, 0))  # the split between the breasts, seen from any side
for s, n in SIDES:
    f.box('ribs', (s * 6.2, 54.6, -5.6), (10, 9, 5), HIDE.but(lit=.44), turn=(-12, s * -12, s * 7))
    f.box('ribs', (s * 5.4, 47.4, -3.4), (9, 5, 5), HIDE.but(lit=.36), turn=(-6, s * -14, s * 4), draw=sym(s, under))
    f.beam('ribs', (s * 7, 45.6, 2), (s * 11, 57, 1.5), 6, 10, HIDE)
    f.beam('ribs', (s * 1.6, 62, 1), (s * 14, 56.8, 1), 6, 10, PALE, side=(0, 1, 0))
    f.box('ribs', (s * 5.8, 54.6, 7.4), (10, 13, 3), HIDE.but(lit=.46), turn=(-14, s * 10, s * 8))
f.box('ribs', (0, 54, 7.4), (3, 12, 3), FIRE, turn=(-14, 0, 0))
for y, z in ((60, 6.2), (55.6, 8.4), (51, 9)):
    f.box('ribs', (0, y, z), (4, 3, 4), PALE, turn=(30, 0, 0))
for y, z in ((45.6, 8.2), (41, 8.2), (36.4, 8)):
    f.box('belly', (0, y, z), (4, 3, 3), HIDE, turn=(24, 0, 0))

# ---------------------------------------------------------------- neck and head

f.bone('neck', 'chest', (0, 58, -1))
f.beam('neck', (0, 55, 1), (0, 63, -7), 10, 9, DARK, extra=1)
for s, n in SIDES:
    f.box('neck', (s * 5.6, 59.6, -2.5), (4, 8, 9), FUR, turn=(-30, s * 14, s * 20))
f.box('neck', (0, 62, 1), (10, 7, 6), FUR, turn=(-36, 0, 0))
f.box('neck', (0, 57, -6.6), (8, 7, 3), FUR, turn=(-24, 0, 0))
fringe('neck', (0, 52.4, -9), (8, 6), deep=5)

f.bone('head', 'neck', (0, 62, -6), (-6, 0, 0))
f.box('head', (0, 65.5, -8.8), (10, 9, 9), HIDE)
# a goat's face: a high forehead, a bridge that bulges like a ram's, and a narrow tip
f.box('head', (0, 65, -15), (6, 8, 7), HIDE.but(lit=.5), turn=(-12, 0, 0))
f.box('head', (0, 63.7, -19.2), (5, 6, 6), HIDE.but(lit=.62), turn=(-24, 0, 0))
f.box('head', (0, 62, -22), (4, 4, 4), HIDE.but(lit=.78), turn=(-14, 0, 0), draw=lambda face, c: c.art(
    *{'front': (['....', 'k..k', '.kk.', '.kk.'],), 'right': (['....', '...k', '..kk', '....'],), 'left': (['....', 'k...', 'kk..', '....'],)}.get(face, ([],)), dict(k='#040308')))
for s in (1, -1):  # the split upper lip
    f.box('head', (s * 1.3, 59.8, -21.8), (2, 3, 4), HIDE.but(lit=.72), turn=(-14, s * -12, s * 6))
for a, b, wide in (((0, 70, -11.4), (0, 69.4, -16.2), 4), ((0, 69.6, -15.8), (0, 66.8, -20.4), 4), ((0, 67.1, -20), (0, 63.4, -23.9), 3)):
    f.beam('head', a, b, wide, 3, PALE.but(lit=.72))
f.box('head', (0, 61.4, -11.5), (6, 3, 6), FIRE)  # the throat


def eye(face, c):
    """A slanted slit of fire, white hot towards the nose."""
    if face == 'front':
        c.art(['bb....', 'bccb..', 'acwwwc', '.abbcw'], dict(a=BLUE[1], b=BLUE[3], c=BLUE[4], w=BLUE[5]), glow='abcw')
    elif face == 'right':
        c.art(['wcb', 'wcb', 'wcb', 'ba.'], dict(a=BLUE[1], b=BLUE[2], c=BLUE[4], w=BLUE[5]), glow='abcw')


def lick(c):
    """The flame that trails from the corner of the eye; its root is at the right edge."""
    c.art(['w.......', '.cw.....', '..ccb...', 'y..cbba.', '.cccbbaa', '...bbaaa'], dict(w=BLUE[5], c=BLUE[4], b=BLUE[3], a=BLUE[2], y=SULPHUR), glow='wcbay')


f.bone('horns', 'head', (0, 67, -7))
for s, n in SIDES:
    f.box('head', (s * 5, 65.7, -14.1), (6, 4, 3), DARK, turn=(0, s * -26, s * 15), draw=sym(s, eye))
    f.bone('flame_' + n, 'head', (s * 7, 66.6, -13))
    f.sheet('flame_' + n, (s * 7.2, 69, -9), (8, 6), lick, axis='x', turn=(0, s * -35, 0))
    f.beam('head', (s * .4, 66.8, -16.8), (s * 8, 70, -12), 3, 5, PALE, side=(0, 1, 0))
    f.beam('head', (s * 5.4, 63.4, -8), (s * 2.6, 61.6, -19), 3, 3, PALE.but(lit=.52))
    fang('head', (s * 2.2, 61, -19.6), (s * 2.7, 55.6, -20.6), 2)
    # long goat ears that droop below and before the curl of the horn
    f.bone('ear_' + n, 'head', (s * 5, 65, -9))
    for a, b, wide, lit in (((4.6, 65.2, -9), (9, 63.6, -10.6), 3, .58), ((8.4, 64.2, -10.4), (12, 59.6, -11.8), 5, .66), ((11.6, 60.4, -11.6), (13, 55.6, -12), 4, .72),
                            ((12.8, 56.4, -12), (13.2, 53.2, -12), 2, .8)):
        f.beam('ear_' + n, np.array(a) * (s, 1, 1), np.array(b) * (s, 1, 1), wide, 2, FUR.but(lit=lit), side=(.6 * s, .2, -.8), draw=lambda face, c: face == ('back' if s == 1 else 'front') and c.w > 3 and c.rect(
            1, 0, c.w - 2, c.h, '#290610'))
    # ram horn: it rises out of the skull behind the brow, turns once in a shrinking spiral and ends in a point, forward and out
    f.box('head', (s * 5, 67.4, -6.6), (6, 5, 7), DARK, turn=(0, s * -20, s * -24))  # the bony boss it grows from
    phi, turns, step = math.radians(PHI), 15, 19
    h, up, out = np.array([math.sin(phi), 0, math.cos(phi)]), np.array([0, 1, 0]), np.array([math.cos(phi), 0, -math.sin(phi)])
    curl = lambda k: (r := 9.4 - .12 * k) * (-math.cos(a := math.radians(8 + step * k)) * h + math.sin(a) * up) + DRIFT * (k / turns) ** 1.3 * out
    path = [np.array([3.8, 65.6, -5])] + [np.array([5, 70.8, -4.2]) - curl(0) + curl(k) for k in range(turns + 1)]
    for k in range(6):  # the tip leaves the curl: forward, out and up
        t, last = min(1, (k + 1) / 4), path[-1] - path[-2]
        way = last / np.linalg.norm(last) * (1 - t) + np.array([.74, .6, -.3]) * t
        path.append(path[-1] + way / np.linalg.norm(way) * 2.7)
    for k, (p, q) in enumerate(zip(path, path[1:])):
        w = (9, 9, 8, 8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 3, 3, 2, 1)[k]
        f.beam('horns', p * (s, 1, 1), q * (s, 1, 1), w, w, HORN.but(lit=.34 + .028 * k), side=out * (s, 1, 1), extra=.5 + w * .33, draw=rings if w > 3 and k % 2 else None, grow=.06 * (k % 2))
f.bone('jaw', 'head', (0, 61.5, -8), (-17, 0, 0))
f.box('jaw', (0, 59.4, -13.4), (5, 3, 11), HIDE, top=GUM)
f.box('jaw', (0, 59.2, -19), (4, 3, 4), HIDE.but(lit=.5), grow=.05)
f.box('jaw', (0, 60.9, -12.6), (4, 2, 9), FIRE)
for s in (1, -1):
    fang('jaw', (s * 1.8, 60.2, -19.6), (s * 2.2, 64, -20.2), 1)
beard = f.chain('beard', 'jaw', (0, 59.4, -19.4), [((0, -4, 0), (20, 0, 0)), ((0, -3.5, 0), (-6, 0, 0)), ((0, -3.5, 0), (-4, 0, 0)), ((0, -3, 0), (6, 0, 0))],
                lambda i, b, at, step: f.box(b, at + step / 2, ((5, 4, 3, 1)[i], (5, 5, 5, 4)[i], (4, 3, 2, 1)[i]), FUR.but(lit=.6 + .05 * i)))
flame('brow', 'head', (0, 69, -11.6), (10, 14), turn=(20, 0, 0), spin=8)
for s, n in SIDES:
    flame('crown_' + n, 'head', (s * 3.4, 68.6, -11.8), (6, 9), turn=(12, 0, s * -14), spin=s * 30, small=False)
for s, n in SIDES:  # fire licks out of the corners of the mouth
    flame('breath_' + n, 'jaw', (s * 2.6, 60.4, -12.5), (6, 7), turn=(34, 0, s * -36), spin=s * 80, small=False)

# ---------------------------------------------------------------- arms

for s, n in SIDES:
    f.bone('arm_' + n, 'chest', (s * 14, 55, .5))
    # shoulder: a crust in two halves with the fire showing and rising between them
    joint, tip = (s * 15.4, 54.6, .5), (0, 0, s * -20)
    f.box('arm_' + n, joint, (9, 9, 9), FIRE, turn=tip)
    for z, tilt, lit in ((-3.4, -7, .58), (4.4, 7, .54)):
        f.box('arm_' + n, (s * 15.6, 57.4, z), (11, 6, 6), HIDE.but(lit=lit), turn=(tilt, 0, s * -20))
    f.box('arm_' + n, (s * 16, 51.4, .5), (10, 6, 10), HIDE, turn=tip, pivot=joint)
    f.beam('arm_' + n, (s * 20.4, 42.4, 3.6), (s * 17, 52.4, .5), 7, 8, HIDE.but(lit=.46))
    f.bone('fore_' + n, 'arm_' + n, (s * 20.4, 43, 3.6))
    f.box('fore_' + n, (s * 20.4, 42.8, 4), (6, 6, 6), DARK, turn=(30, 0, 0))
    f.beam('fore_' + n, (s * 19.8, 36.4, -3.6), (s * 20.4, 44, 4), 8, 8, HIDE.but(lit=.46), draw=sym(s, lambda face, c: face == 'right' and crack(
        c, (3, 0), (4, 3), (2, 6), (4, 10), hot=.4, branch=(.55, 3, 2))))
    f.beam('fore_' + n, (s * 19, 32, -8), (s * 19.8, 38, -2), 6, 6, HIDE.but(lit=.36))
    f.beam('fore_' + n, (s * 20.6, 43, 5), (s * 21.4, 47, 10), 3, 3, HORN.but(lit=.3))
    f.beam('fore_' + n, (s * 21.2, 46, 8.8), (s * 21.8, 49.6, 12.6), 2, 2, HORN.but(lit=.62))
    f.bone('hand_' + n, 'fore_' + n, (s * 19, 32.6, -7.8), (0, s * 32, 0))
    f.box('hand_' + n, (s * 18.8, 30, -9.6), (5, 6, 9), HIDE, turn=(30, 0, 0))
    for i, z in enumerate((-15, -11, -7.2)):
        f.beam('hand_' + n, (s * 19, 29, z), (s * 20.4, 24, z - 2.4), 3, 3, HIDE.but(lit=.5))
        spike('hand_' + n, (s * 20.4, 25, z - 2.2), (s * 16.8, 16.6, z - 3.6), 3, lit=(.3, .95), bend=(s * 1.4, 0, 0))
    f.beam('hand_' + n, (s * 17.4, 31, -13), (s * 14.4, 27.6, -15.4), 3, 3, HIDE.but(lit=.5))
    spike('hand_' + n, (s * 14.8, 28.4, -15), (s * 14.2, 22.4, -17.6), 2)
    f.item('right' if s == 1 else 'left', 'hand_' + n, (s * 16.8, 25.6, -11), turn=(12, s * -32, 0), size=1.45)
    flame('shoulder_' + n, 'arm_' + n, (s * 18.6, 56.4, .6), (12, 17), turn=(14, 0, s * -34), spin=s * 12)
    flame('forearm_' + n, 'fore_' + n, (s * 22.4, 40.4, 1), (8, 12), turn=(30, 0, s * -30), spin=s * 10)

    # blood: a coat over the crust, and two streams from it, one to the elbow and one over the forearm to the wrist
    coat('arm_' + n, lambda x, z: 57.6 + .35 * (x - 15) + 1.3 * np.sin(z * 1.1 + x * .4))
    behind = [(s * 20, 60, 2.4, 3.4), (s * 21, 53, 2.6, 2.4), (s * 21, 47, 4, 1.6), (s * 21, 41, 6.4, 1)]
    before = [(s * 14, 60, -5, 3.6), (s * 15.6, 54, -5, 2.6), (s * 18.4, 48, -3, 1.6), (s * 19, 42, -3, 2.4), (s * 20.4, 37, -8, 1.6), (s * 19, 31, -10, 1)]
    for bone in ('arm_' + n, 'fore_' + n):
        flow(bone, (s, 0, .15), behind)
        flow(bone, (s * .2, .1, -1), before)

# congealed blood melts, hangs in strings and falls; 'drop' leaves its string and is gone before it lands
CLOT = Mat(BLOOD, 'plain', soft=.1, lit=.5, contrast=.8)
STRINGS = [('fore_r', 21.6, 41, 7, 5), ('fore_l', -21.4, 41, 7, 4), ('fore_r', 18.6, 33.6, -4, 4), ('fore_l', -18.4, 35, -2.4, 6), ('arm_r', 20.2, 48.4, 2, 4), ('arm_l', -20, 48, -2, 3)]
for k, (bone, x, y, z, long) in enumerate(STRINGS):
    f.bone(f'drip{k}', bone, (x, y, z))
    f.box(f'drip{k}', (x, y - long / 2, z), (1, long, 1), CLOT)
    f.box(f'drip{k}', (x, y - long, z), (2, 2, 2), CLOT, grow=-.2)
    f.bone(f'drop{k}', bone, (x, y - long, z))
    f.box(f'drop{k}', (x, y - long, z), (1, 2, 1), CLOT, grow=.15)

PALM = np.array([18.8, 30, -9.6])


def claw(i):
    """The tip of a claw of the right hand, as built."""
    return np.array([16.8, 16.6, (-15, -11, -7.2)[i] - 3.6])


def trails():
    """What each claw leaves in the air: an arc about the shoulder that starts at its tip, white there and deep blue where it dies.
    Built in the hand as it is turned at the height of the strike."""
    fore, hand = matrix((FORE(STRIKE), 0, 0)), matrix((HAND(STRIKE), 32 + HANDY(STRIKE), 0))
    elbow, wrist, joint = (f.bones[b]['at'] for b in ('fore_r', 'hand_r', 'arm_r'))
    f.bone('heat', 'hand_r', claw(1))  # the claws themselves turn white hot
    f.bone('rake', 'hand_r', claw(1), (0, 180, 0))  # at rest tiny, at the claw, and turned inwards; the attack turns it out
    for i in range(3):
        f.beam('heat', claw(i), claw(i) + (3, 5.6, .9), 2, 2, FIRE.but(lit=.86, grain='plain'), grow=.15)
        tip = elbow + fore @ (wrist - elbow + hand @ (claw(i) - wrist)) - joint
        arc = [matrix((9 * k, 0, 0)) @ tip + ((1.7 * min(1, k) + .2 * k) * (i - 1), 0, 0) for k in range(TRAIL + 1)]
        arc = [wrist + hand.T @ (fore.T @ (p + joint - elbow) - (wrist - elbow)) for p in arc]
        for k, (p, q) in enumerate(zip(arc, arc[1:])):
            wide = (2, 3, 2, 2, 1, 1)[k]
            f.beam('rake', p, q, wide, max(1, wide - 1), FIRE.but(lit=.95 - .16 * k, grain='plain'), extra=.6)


# the attack's turns of the right forearm and hand; the trails are built from them
hit = lambda up, down, late=0.: ease([(0, 0), (.27 + late, up), (.5 + late, down), (.64 + late, down * .82), (1, 0)])
FORE, HAND, HANDY, STRIKE, TRAIL = hit(24, -10, .04), hit(-20, 16, .06), ease([(0, 0), (.22, 50), (.7, 50), (1, 0)]), .47, 6
trails()
f.bone('burst', 'hand_r', PALM)
for k in range(7):
    f.bone(f'burst{k}', 'burst', PALM, (-62 + 18 * (k % 2), 360 / 7 * k, 0))
    f.sheet(f'burst{k}', PALM + [0, 7, 0], (9, 16), lambda c: burn(c, [(4.5, 16, 3.4, 1), (2, 9, 1.8, -1), (7, 11, 1.8, 1)], k))

# ---------------------------------------------------------------- legs

LOCKS = FUR.but(slant=.6, size=6)
for s, n in SIDES:
    f.bone('leg_' + n, 'hips', (s * 6, HIP[1], HIP[0]))
    f.beam('leg_' + n, (s * 8.2, 23.6, -1.8), (s * 5, 33.6, 3.2), 8, 11, LOCKS)
    f.beam('leg_' + n, (s * 8.7, 20.6, -3.6), (s * 7.6, 28, 0), 8, 10, LOCKS.but(lit=.46))
    f.beam('leg_' + n, (s * 9, 17.6, -5.2), (s * 8.2, 25, -1.4), 7, 8, LOCKS.but(lit=.54))
    fringe('leg_' + n, (s * 8.8, 19.4, -8.6), (7, 6), turn=(-20, 0, 0), deep=4, mat=LOCKS.but(lit=.56))
    fringe('leg_' + n, (s * 12.4, 21.4, -2.6), (8, 7), axis='x', turn=(28, 0, s * 8), deep=4)
    fringe('leg_' + n, (s * 8, 20.6, 3.4), (7, 8), turn=(-24, 0, 0))
    f.bone('shin_' + n, 'leg_' + n, (s * 9, KNEE[1], KNEE[0]))
    f.beam('shin_' + n, (s * 8.9, 15, 1.4), (s * 9, 20.6, -5), 6, 7, LOCKS)
    f.beam('shin_' + n, (s * 8.8, 10.6, 7.4), (s * 8.9, 17, -.6), 5, 6, LOCKS.but(lit=.46))
    fringe('shin_' + n, (s * 8.8, 12, 8), (5, 7), turn=(-20, 0, 0))
    f.bone('foot_' + n, 'shin_' + n, (s * 8.8, HOCK[1], HOCK[0]))
    f.beam('foot_' + n, (s * 9, 3, .6), (s * 8.8, 12.6, 6.8), 4, 5, LOCKS.but(lit=.44))
    f.box('foot_' + n, (s * 9, 5.4, 1), (7, 4, 7), LOCKS.but(lit=.56), turn=(-24, 0, 0))
    fringe('foot_' + n, (s * 9, 4, 4.6), (6, 5), turn=(-14, 0, 0), deep=3)
    for t in (1, -1):
        f.box('foot_' + n, (s * 9 + t * 2.1, 2, -1.2), (4, 4, 8), HORN.but(lit=.36), turn=(0, t * -6, 0), draw=lambda face, c: face not in ('top', 'bottom') and [
            shade(c, x, c.h - 1, .6) for x in range(c.w)])

# ---------------------------------------------------------------- wings: flat webs between the fingers, folding at the fingers

A, B, E, W = (4, 52), (4, 36), (14, 58), (22, 71)
TIPS = [(15, 32), (30, 26), (44, 35), (51, 53)]


def arc(p, q, toward, deep, n=7):
    """A slack hem from p to q, drawn in towards the wrist."""
    m = [p[i] + q[i] - (p[i] + q[i]) / 2 + 2 * deep * (toward[i] - (p[i] + q[i]) / 2) for i in (0, 1)]
    return [tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * m[i] + t * t * q[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]


ROOT = 10.5  # how far behind the spine's middle the wings are hinged


def web(bone, s, points, struts, holes=(), runs=()):
    x0, x1 = math.floor(min(p[0] for p in points)), math.ceil(max(p[0] for p in points))
    y0, y1 = math.floor(min(p[1] for p in points)), math.ceil(max(p[1] for p in points))
    w, h = x1 - x0, y1 - y0
    px = lambda p: ((x1 - p[0]) if s == 1 else (p[0] - x0), y1 - p[1])

    def draw(c):
        inside = c.shape([px(p) for p in points], WEB)
        y, x = np.mgrid[0:h, 0:w] + .5
        near = np.full((h, w), 99.)
        for a, b in struts:
            (ax, ay), (bx, by) = px(a), px(b)
            k = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            near = np.minimum(near, np.hypot(x - ax - k * (bx - ax), y - ay - k * (by - ay)))
        # skin: dark beside the bones, light shining through the middle, black towards the hem
        tone = .3 + .62 * np.clip(near / 7, 0, 1) - .3 * (y / h) ** 2 + .26 * WEB._noise(w, h, c.rnd, 6)
        c.px[inside] = WEB.ink(tone, w, h)[inside]
        # veins fork off the bones and run down to the hem
        (a, b) = struts[-1]
        for t in (.3, .5, .7):
            x_, y_ = px((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            tx, ty = px((sum(p[0] for p in points) / len(points), y0 + 4))
            for k in range(26):
                if not (0 <= int(y_) < h and 0 <= int(x_) < w and inside[int(y_), int(x_)]):
                    break
                shade(c, int(x_), int(y_), .62)
                d = math.hypot(tx - x_, ty - y_) or 1
                x_, y_ = x_ + (tx - x_) / d, y_ + (ty - y_) / d + .25
                if d < 2:
                    break
        for hole in holes:
            gap = type(c)('front', w, h, c.rnd)
            c.px[gap.shape([px(p) for p in hole], WEB)] = 0
        # blood: a clotted hem, and runs that hang below it
        solid = np.pad(c.px[..., 3] > 0, 1)
        hem = solid[1:-1, 1:-1] & ~solid[2:, 1:-1] & (near > 1.2) & (y > h * .4)
        for j, i in np.argwhere(hem):
            c.set(i, j, BLOOD[1])
            c.set(i, j - 1, BLOOD[0]) if (i * 7) % 5 < 3 else None
        for u, up, down in runs:
            i = int(u * w) if s == 1 else w - 1 - int(u * w)
            rows = np.flatnonzero(hem[:, i])
            if len(rows):
                bleed(c, (i, rows[-1] - up, up + down, 1))
        c.lit[:] = False
    f.sheet(bone, (s * (x0 + x1) / 2, (y0 + y1) / 2, ROOT), (w, h), draw)


FOLD = (18, 20, 16)
# rips in the three outer webs: (share of the way from finger to finger, share of the way from the wrist to the hem)
RIPS = ([[(.4, 1), (.5, .68), (.66, 1)]], [[(.3, 1), (.42, .74), (.5, 1)], [(.6, .5), (.72, .64), (.55, .66)]], [[(.5, 1), (.56, .66), (.76, 1)]])
RUNS = ([(.3, 6, 3), (.62, 10, 2)], [(.25, 4, 3), (.55, 9, 4), (.8, 5, 2)], [(.3, 8, 3), (.7, 5, 3)])
for s, n in SIDES:
    at = lambda p, z=ROOT: (s * p[0], p[1], z)
    last = f.bone('wing_' + n, 'chest', (s * 4, 52, ROOT), (0, s * -34, 0))
    web(last, s, [A, E, W, *arc(TIPS[0], B, W, .2)], [(A, E), (E, W), (W, TIPS[0])], [[(8, 41), (10, 45), (10, 38)]], [(.35, 7, 3)])
    f.beam(last, at((3, 51)), at(E), 6, 6, HIDE.but(lit=.5))
    f.beam(last, at((13.4, 56.6)), at(W), 5, 5, HIDE.but(lit=.5))
    coat(last, lambda x, z: np.where(x > 14, 1.71 * (x - 14) + 60.6 + 1.6 * np.sin(x * 1.3), 99))
    spike(last, at((21.6, 70)), (s * 18, 75, ROOT - 4), 2, bend=(0, 1, -1))
    fingers = [last]
    for i in range(3):
        p, g = TIPS[i], math.degrees(math.atan2(TIPS[i][0] - W[0], W[1] - TIPS[i][1])) * s
        f.bone(f'fold{i}_{n}', last, at(W), (0, s * FOLD[i], g))  # turns about the finger itself
        last = f.bone(f'web{i}_{n}', f'fold{i}_{n}', at(W), (0, 0, -g))
        q = TIPS[i + 1]
        spot = lambda u, v: tuple(W[k] + v * ((1 - u) * p[k] + u * q[k] - W[k]) for k in (0, 1))
        web(last, s, [W, *arc(p, q, W, .13)], [(W, p), (W, q)], [[spot(u, v) for u, v in rip] for rip in RIPS[i]], RUNS[i])
        fingers.append(last)
    for i, (bone, p) in enumerate(zip(fingers, TIPS)):
        mid = [(W[k] + p[k]) / 2 for k in (0, 1)]
        w = 3 if i == 3 else 2
        f.beam(bone, at(mid), at(W), w, w, HIDE.but(lit=.5), extra=1)
        f.beam(bone, at(p), at(mid), w - 1, w - 1, HIDE.but(lit=.46), extra=1, grow=.1)
        d = np.array([p[0] - W[0], p[1] - W[1]]) / math.dist(p, W)
        f.beam(bone, at(np.array(p) + d * 4), at(p), 1, 1, HORN.but(lit=.7), extra=1)

# ---------------------------------------------------------------- motion


def leg(dz=0., lift=0., pitch=0., hz=0., hy=0.):
    """Turns of thigh, shin and foot that put the hoof `dz` behind and `lift` above its rest place, pitched by `pitch`, while the
    hips are moved by (hz, hy)."""
    turn = lambda v, a: (v[0] * math.cos(a) + v[1] * math.sin(a), v[1] * math.cos(a) - v[0] * math.sin(a))  # v = (z, y)
    ang = lambda v: math.atan2(v[0], v[1])
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    phi, edge = math.radians(pitch), 2.5 if pitch > 0 else -4.5  # it rolls over its heel or its toe
    v = turn((HOCK[0] - edge, HOCK[1]), phi)
    to = (edge + dz + v[0] - HIP[0] - hz, lift + v[1] - HIP[1] - hy)
    l1, l2 = math.dist(HIP, KNEE), math.dist(KNEE, HOCK)
    d = min(math.hypot(*to), l1 + l2 - .05)
    thigh = ang(to) + math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    knee = (math.sin(thigh) * l1, math.cos(thigh) * l1)
    a1 = wrap(thigh - ang((KNEE[0] - HIP[0], KNEE[1] - HIP[1])))
    a2 = wrap(ang((to[0] - knee[0], to[1] - knee[1])) - ang((HOCK[0] - KNEE[0], HOCK[1] - KNEE[1])))
    return [math.degrees(v) for v in (a1, a2 - a1, phi - a2)]


assert max(map(abs, leg())) < .01, f'the rest pose must solve to itself: {leg()}'


def legs(a, n, pose, keys=None):
    """`pose(t)`: the arguments of leg()."""
    for k, bone in enumerate(('leg_', 'shin_', 'foot_')):
        a.turn(bone + n, x=lambda t, k=k: leg(*pose(t))[k], keys=keys)


TAU = 2 * math.pi

# idle: slow heavy breath, an ear flicks
a = f.anim('idle', 4)
bob = wave(.6, .25)
a.move('hips', y=bob).turn('hips', y=wave(1.2, .1))
for s, n in SIDES:
    legs(a, n, lambda t: (0, 0, 0, 0, bob(t)))
a.turn('belly', x=wave(1.2, .15), y=wave(1, .2)).turn('chest', x=wave(2, .1), y=wave(1.4, .3)).size('ribs', *[wave(.02, .1, mid=1.02)] * 3)
a.turn('neck', x=wave(-2, .02), y=wave(3, .35)).turn('head', x=wave(-1.6, .92), y=wave(4, .28), z=wave(1.6, .5)).turn('jaw', x=wave(3, .95, mid=-3))
for i, b in enumerate(beard):
    a.turn(b, x=wave(4, .85 - .1 * i), z=wave(4, .2 - .1 * i))
for s, n in SIDES:
    a.turn('arm_' + n, x=wave(2.4, 0), z=wave(1.8 * s, .1)).turn('fore_' + n, x=wave(3.4, -.1)).turn('hand_' + n, x=wave(4, -.2), z=wave(3 * s, -.1))
    a.turn('wing_' + n, y=wave(3 * s, .08), z=wave(2.6 * s, .1))
    for i in range(3):
        a.turn(f'fold{i}_{n}', y=wave((3 + i) * s, -.02 - .07 * i))
    flick = [(0, 0), (.56, 0), (.59, 22), (.63, -6), (.66, 16), (.72, 0), (1, 0)] if s == 1 else [(0, 0), (.2, 0), (.23, 20), (.29, 0), (1, 0)]
    a.turn('ear_' + n, y=lambda t, s=s, g=ease(flick): g(t) * s, z=wave(3 * s, .6), keys=48)
    a.size('flame_' + n, x=1, y=wave(.16, .3, times=7, mid=1), z=wave(.2, 0, times=6, mid=1.05), keys=48)
for i, b in enumerate(FLAMES):  # every tongue flickers in its own time
    a.size(b, x=wave(.1, .37 * i, times=5 + i % 3, mid=1), y=wave(.17, .23 * i, times=7 + i % 4, mid=1), z=wave(.1, .61 * i, times=6 - i % 2, mid=1), keys=56)
    a.turn(b, x=wave(7, .19 * i, times=3 + i % 3), z=wave(7, .43 * i, times=4 + i % 2), keys=56)
for i in range(len(STRINGS)):  # a string swells, stretches, lets its drop go and draws back
    u = lambda t, i=i: (t + .37 * i) % 1
    a.size(f'drip{i}', y=lambda t, u=u: .55 + .85 * ease([(0, 0), (.6, .75), (.7, 1), (.78, .2), (1, 0)])(u(t)), keys=40)
    a.move(f'drop{i}', y=lambda t, u=u: -27 * ((u(t) - .7) / .27) ** 2 if .7 < u(t) < .97 else 0, keys=80)
    a.size(f'drop{i}', *[lambda t, u=u: 1 if .7 <= u(t) <= .94 else .02] * 3, keys=80)
a.size('rake', .02, .02, .02).size('heat', .02, .02, .02).size('burst', .02, .02, .02)
for i, b in enumerate(tail):
    a.turn(b, x=wave(2, .1 - .09 * i), y=wave(4 + .4 * i, -.1 * i))

# walk: a slow stamp on hooves that stay where they are set down
STEP, HOLD = f.stride * 16 / f.scale, .6  # units per cycle; share of it that a hoof carries


def tread(t, bob):
    """Set down in front, carried back by the ground, heel up, swung forward high."""
    u = t % 1
    if u < HOLD:
        k = u / HOLD
        return STEP * HOLD * (k - .5), 0, -26 * max(0, (k - .72) / .28) ** 1.6 + 12 * max(0, 1 - k / .12), 0, bob(t)
    k = (u - HOLD) / (1 - HOLD)
    e = k * k * (3 - 2 * k)
    return STEP * HOLD * (.5 - e), 6.5 * math.sin(math.pi * k) ** 1.1, -26 - 26 * math.sin(math.pi * min(1, k * 1.5)) + 38 * e ** 1.5, 0, bob(t)


a = f.anim('walk', 1.15, keys=24)
bob = wave(1.1, .57, times=2, mid=-1.6)
a.move('hips', y=bob).turn('hips', y=wave(5, .25), z=wave(2.6, .02))
for s, n in SIDES:
    p = 0 if s == 1 else .5
    legs(a, n, lambda t, p=p: tread(t + p, lambda _: bob(t)))
    a.turn('arm_' + n, x=wave(-19, .22 + p), z=wave(3 * s, .1, times=2)).turn('fore_' + n, x=wave(-11, .12 + p, mid=4)).turn('hand_' + n, x=wave(-9, .03 + p))
    a.turn('wing_' + n, y=wave(4 * s, .1, times=2), z=wave(4 * s, .3, times=2))
    for i in range(3):
        a.turn(f'fold{i}_{n}', y=wave(4 * s, .02 - .08 * i, times=2))
    a.turn('ear_' + n, z=wave(9 * s, .2, times=2))
a.turn('belly', x=-4, y=wave(-4, .23), z=wave(-1.6, .02)).turn('chest', x=wave(1.6, .5, times=2, mid=-5), y=wave(-7, .2), z=wave(-2, .02))
a.turn('neck', x=wave(1.6, .35, times=2, mid=4), y=wave(3, .2)).turn('head', x=wave(2.4, .25, times=2, mid=3), y=wave(4, .18)).turn('jaw', x=wave(3, .2, times=2, mid=-2))
for i, b in enumerate(beard):
    a.turn(b, x=wave(9, .1 - .12 * i, times=2))
for i, b in enumerate(tail):
    a.turn(b, x=wave(1.6, .3 - .06 * i, times=2), y=wave(7, .1 - .09 * i))

for i, b in enumerate(FLAMES):
    a.turn(b, x=wave(5, .3 + .1 * i, times=2, mid=18)).size(b, y=wave(.12, .21 * i, times=2, mid=1.1))

# air: great wing beats; the wings close on the way up and are flat and wide on the way down
a = f.anim('air', 1.1, keys=20)
a.move('hips', y=wave(2.4, .42)).turn('hips', x=wave(3, .1, mid=-30)).turn('belly', x=wave(3, .05, mid=-4)).turn('chest', x=wave(4, 0, mid=-4))
a.turn('neck', x=wave(-2, .05, mid=16)).turn('head', x=wave(-3, 0, mid=16)).turn('jaw', x=-6)
for s, n in SIDES:
    a.turn('wing_' + n, x=wave(6, .25, mid=20), y=wave(6 * s, .35, mid=-10 * s), z=wave(30 * s, 0, mid=4 * s))
    for i in range(3):
        a.turn(f'fold{i}_{n}', y=wave(10 * s, .78 - .05 * i, mid=-5 * s))
    a.turn('leg_' + n, x=wave(6, .1 * s, mid=4), z=4 * s).turn('shin_' + n, x=wave(8, .1 * s - .12, mid=-30)).turn('foot_' + n, x=wave(8, .1 * s - .2, mid=-8))
    a.turn('arm_' + n, x=wave(6, .55, mid=-12), z=wave(6 * s, .5, mid=20 * s)).turn('fore_' + n, x=wave(7, .45, mid=14)).turn('hand_' + n, x=wave(7, .35, mid=10))
    a.turn('ear_' + n, y=wave(8 * s, .3, mid=-16 * s))
for i, b in enumerate(tail):
    a.turn(b, x=wave(6, .3 - .08 * i, mid=(-16, 0, 6, 8, 8, 6, 4, 0, -4)[i]), y=wave(3, .1 - .08 * i, mid=3))

for i, b in enumerate(FLAMES):  # the wind lays the fire back along the body
    low = b.startswith('shoulder')  # flat along the arm, or they would stab the wing
    a.turn(b, x=wave(8, .3 + .1 * i, mid=58 if low else 22)).size(b, y=wave(.1 if low else .18, .21 * i, times=2, mid=.6 if low else 1.2))

# attack: rears back with the claw behind the horns, rakes down across the front in three arcs of fire, settles
a = f.anim('attack', .5, loop=False, keys=20)
hz, hy = hit(2.5, -5), hit(1, -3.5)
a.move('hips', y=hy, z=hz).turn('hips', y=hit(-8, 10))
for s, n in SIDES:
    legs(a, n, lambda t: (0, 0, 0, hz(t), hy(t)))
a.turn('belly', x=hit(8, -10), y=hit(-10, 9)).turn('chest', x=hit(10, -16), y=hit(-20, 18), z=hit(4, -6))
a.turn('neck', x=hit(4, 8), y=hit(12, -14)).turn('head', x=hit(8, 10), y=hit(14, -16)).turn('jaw', x=ease([(0, 0), (.3, -14), (.6, -18), (1, 0)]))
a.turn('arm_r', x=hit(150, 34), y=hit(-6, 10), z=hit(-30, -12)).turn('fore_r', x=FORE).turn('hand_r', x=HAND, y=HANDY)
a.turn('arm_l', x=hit(-14, -34), z=hit(-22, -26)).turn('fore_l', x=hit(16, 24, .04)).turn('hand_l', x=hit(-14, 10, .06))
flash = lambda up, top, off, high=1.: ease([(0, 0), (up, 0), (top, high), (off, 0), (1, 0)])
a.turn('rake', y=ease([(0, 0), (.2, 180), (.86, 180), (1, 0)])).size('rake', *[lambda t: 1 + flash(.3, .42, .62)(t)] * 3)
a.size('heat', *[lambda t: 1 + flash(.3, .4, .8)(t)] * 3).size('burst', *[lambda t: 1 + flash(.38, .54, .82)(t)] * 3).turn('burst', y=ease([(0, 0), (.4, 0), (.84, 70), (1, 0)]))
for i, b in enumerate(FLAMES):
    a.size(b, *[lambda t, g=ease([(0, 0), (.27, -.2), (.52, .2 if b.startswith('shoulder') else .4), (.75, .1), (1, 0)]): 1 + g(t)] * 3)
for s, n in SIDES:
    a.turn('wing_' + n, y=hit(-8 * s, -16 * s), z=hit(24 * s, -10 * s))
    for i in range(3):
        a.turn(f'fold{i}_{n}', y=hit(-14 * s, 4 * s, .03 * i))
    a.turn('ear_' + n, y=hit(-24 * s, -10 * s))
for i, b in enumerate(tail):
    a.turn(b, x=hit(3, -3, .03 * i), y=hit(7, -10, .03 * i))
for i, b in enumerate(beard):
    a.turn(b, x=hit(-12, 18, .04 * i))

# appear: a pool of blood that rises, sets into the devil wrapped in its wings, throws them open, catches fire and roars
a = f.anim('appear', 1.3, loop=False, keys=26)
rise = lambda low, over=0., t0=.24, t1=.62: ease([(0, low), (t0, low), (t1, over), (.78, over * .85), (1, 0)])
high = ease([(0, .2), (.04, .2), (.42, 1.07), (.54, .96), (.68, 1), (1, 1)])
wide = ease([(0, 1.3), (.04, 1.3), (.42, .92), (.54, 1.04), (.68, 1), (1, 1)])
a.size('hips', wide, high, wide).move('hips', y=lambda t: -29 * (1 - high(t)))
for s, n in SIDES:
    a.turn('wing_' + n, y=rise(40 * s, -8 * s, .34, .64), z=rise(-6 * s, 24 * s, .34, .66))
    for i in range(3):
        a.turn(f'fold{i}_{n}', y=rise((76, 60, 46)[i] * s, -14 * s, .32 + .03 * i, .66 + .03 * i))
    a.turn('arm_' + n, x=rise(14, -16, .34, .66), z=rise(-14 * s, 24 * s, .34, .66)).turn('fore_' + n, x=rise(50, 10, .36, .68)).turn('hand_' + n, x=rise(20, -18, .38, .7))
    a.turn('ear_' + n, y=rise(-10 * s, -26 * s))
a.turn('belly', x=rise(-14, 6, .3)).turn('chest', x=rise(-18, 12, .34, .66)).turn('neck', x=rise(-14, 8, .36, .7)).turn('head', x=rise(-14, 14, .38, .7))
a.turn('jaw', x=ease([(0, 18), (.46, 18), (.66, -20), (.82, -18), (1, 0)]))
for i, b in enumerate(FLAMES + ['flame_r', 'flame_l']):
    a.size(b, *[lambda t, g=ease([(0, -.8), (.5, -.8), (.66, .7), (.82, .3), (1, 0)]): 1 + g(t)] * 3)
for i, b in enumerate(tail):
    a.turn(b, x=rise(4, -3, .2 + .03 * i, .6 + .02 * i), y=rise(-16, 6, .2 + .03 * i, .6 + .02 * i))
f.export()
