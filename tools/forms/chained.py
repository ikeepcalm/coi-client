"""Chained: a mummy in yellowed bandages and the rags of a black robe, hung in the air on the branches that pierce it, bound by
thorns, roses and iron. It is only the vessel: what it holds pushes out of its tears as tar-black arms, and the chains haul them back.
Chains, black arms and rags are bones along points (`path`); `drive` turns them in an animation so that they follow points again."""
import math
import random

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, rgb, wave

V = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
UP = V(0, 1, 0)


# ---------------------------------------------------------------- materials

def tar(self, face, w, h, x, y, rnd):
    """Wet pitch: warm black, slow runs, a few short broken lights."""
    t = .12 * self._noise(w, h, rnd, 3) + .04 * np.sin(x * 1.9 + rnd.random() * 6)
    if face not in ('top', 'bottom') and w > 2 and h > 4:
        for _ in range(max(1, w * h // 22)):
            row, col, n = rnd.randrange(h - 2), rnd.randrange(w), rnd.choice((1, 2, 2, 3))
            t[row:row + n, col] += .3
            t[row, col] += rnd.choice((0, .2))
    return t


Mat._tar = tar

LINEN = Mat(['#33241a', '#5a4429', '#8a7044', '#af9259', '#cab17a', '#dfcd9d', '#efe5c2'], soft=.06)
STAIN = Mat(['#281911', '#432b1b', '#6a4b30', '#866647', '#a08262', '#b99d79', '#cfba98'], soft=.06)
FLESH = Mat(['#120a08', '#24140e', '#3a2216', '#553421', '#744a2f', '#946742'], 'flesh', soft=.2, lit=.45, size=3)
PIT = Mat(['#050304', '#0c0607', '#170c0c', '#26130f'], soft=.1, lit=.2, edge=0)
ROBE = Mat(['#08070a', '#110f14', '#1b181f', '#28232b', '#39323d', '#544a51', '#776a6b'], 'cloth', soft=.1, lit=.42, size=4)
BARK = Mat(['#1a0f0b', '#2f1c12', '#49301d', '#67462a', '#86613a', '#a68252', '#c6a673'], 'bark', soft=.1, lit=.53, size=3, contrast=.72)
WOOD = BARK.but(ramp=['#5b3a20', '#8a6136', '#b48a53', '#d6b27a', '#ecd3a0'], lit=.6)
TAR = Mat(['#060504', '#0d0b0a', '#14110f', '#211c1a', '#35302e', '#6e6660', '#aaa299'], 'tar', soft=.1, lit=.32, edge=.8)
IRON = Mat(['#141418', '#1f2025', '#2e2f35', '#404147', '#55565c', '#6d6c70', '#94939a'], 'metal', soft=.15, lit=.5)
VINE = Mat(['#0b140e', '#14241a', '#1d3322', '#2b4a2d', '#41663a', '#668a4b'], 'plain', soft=.15, lit=.5)
THORN = Mat(['#2c2a16', '#5a5228', '#94864a', '#cfc083'], soft=.1, lit=.6, edge=0)
BONE = Mat(['#33251c', '#5f4a37', '#8f7656', '#bca37c', '#dccaa2', '#f3e9cd'], 'bone', soft=.1, lit=.62)
GORE = Mat(['#1d0507', '#3b0a0d', '#611316', '#8b2321', '#b2443a'], 'flesh', soft=.2, lit=.45)

f = Form('chained', scale=.83, stride=2.2, look={'neck': .3, 'head': .7})


# ---------------------------------------------------------------- helpers

def minrot(a, b):
    """The shortest turn from direction a to direction b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -.9999:
        return matrix((180, 0, 0))
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


PATHS = {}


def path(name, parent, pts, side, down=False):
    """Bones along `pts` (in the parent's frame), without twist; each one's +y (or -y if `down`) lies on its piece."""
    sign = -1 if down else 1
    out, frames, now, at = [], [], None, V(*pts[0])
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = V(*q) - V(*p)
        long = float(np.linalg.norm(d))
        r = matrix(aim(d * sign, side)) if now is None else minrot(now[:, 1] * sign, d) @ now
        local = r if now is None else now.T @ r
        out.append((f.bone(f'{name}{i}', out[-1][0] if out else parent, at, degrees(local)), at.copy(), long))
        now, at = r, at + V(0, sign * long, 0)
        frames.append(r)
    PATHS[name] = dict(parent=parent, bones=[b for b, *_ in out], longs=[n for *_, n in out], sign=sign, frames=frames, end=at)
    return out


def looking(out, up=(0, 1, 0)):
    """The turn that points a box's front along `out`."""
    z = -unit(out)
    x = unit(np.cross(up, z)) if abs(unit(up) @ z) < .98 else V(1, 0, 0)
    return degrees(np.stack([x, np.cross(z, x), z], 1))


def limb(bone, pts, wide, mat, twist=33, extra=1.5, **more):
    """Beams along `pts`, each spun a little further round its own length: branches, vines."""
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        w = wide[i]
        d = V(*q) - V(*p)
        a = math.radians(twist * i)
        s = matrix(aim(d)) @ V(math.cos(a), 0, math.sin(a))
        f.beam(bone, p, q, w, max(1, w - i % 2), mat, side=s, extra=extra if i < len(pts) - 2 else extra * .5, **more)


def cloth_tone(rnd, w, h, cell):
    return Mat._noise(None, w, h, rnd, cell)


def linen(size, band=4, turns=1, lit=.6, cross=.3, soil=.2, seed=0, gaps=.22):
    """Bandage wound round a box: laps that run on round its corners, a few crossing the other way, whole laps gone brown, and
    gaps where the withered flesh shows. Painted once unrolled (right, front, left, back), then cut into faces."""
    w, h, d = size
    r = random.Random(f'{size}{seed}')
    P = 2 * (w + d)
    y, u = np.mgrid[0:h, 0:P].astype(float)
    pick = np.vectorize(lambda k: random.Random(f'{seed}{size}{int(k)}').random())
    down = .16 * (.5 - y / max(h - 1, 1))

    def lap(s, light):
        n = np.floor(s / band)
        v = np.floor(s - n * band)
        return n, light + .09 * (pick(n + 90) - .5) + down + .07 * (v == 0) - .17 * (v == band - 1), v

    n, t, v = lap(y + u / P * turns * band + r.random() * band, lit)
    n2, t2, v2 = lap(y - u * .3 + r.random() * band + 40 * band, lit + .08)
    over = pick(n2 + 500) < cross
    t, n, v = np.where(over, t2, t), np.where(over, n2, n), np.where(over, v2, v)
    cloud = cloth_tone(r, P, h, 8)
    brown = (pick(n + 7) < soil) & (cloud > -.12) | (cloud > .36)
    gap = (v == band - 1) & ~over & (cloth_tone(r, P, h, 5) > gaps)

    def draw(face, c):
        if face in ('top', 'bottom'):
            c.px[...] = LINEN.ink(LINEN.but(lit=lit).tone(face, c.w, c.h, c.rnd) - .16 * (np.mgrid[0:c.h, 0:c.w][0] % band == band - 1), c.w, c.h)
            return
        at = {'right': 0, 'front': d, 'left': d + w, 'back': 2 * d + w}[face]
        cut = slice(at, at + c.w)
        x = np.abs(np.arange(c.w) / max(c.w - 1, 1) * 2 - 1)
        tone = t[:, cut] - .1 * x ** 4 * (c.w > 4)
        px, old = LINEN.ink(tone, c.w, c.h), STAIN.ink(tone, c.w, c.h)
        px[brown[:, cut]] = old[brown[:, cut]]
        px[gap[:, cut]] = (36, 20, 14, 255)
        c.px[...] = px
    return draw


def wrapped(bone, middle, size, turn=None, grow=0., extra=None, **how):
    paint = linen(size, **how)

    def draw(face, c):
        paint(face, c)
        if extra:
            extra(face, c)
    return f.box(bone, middle, size, LINEN, turn=turn, grow=grow, draw=draw)


def strap(bone, middle, size, turn, seed=0, lit=.66, grow=.1):
    """One loose lap standing off the body."""
    return wrapped(bone, middle, size, turn, grow, band=size[1], turns=0, cross=0, lit=lit, seed=seed, soil=.1, gaps=9)


def torn(c, deep, r, holes=0):
    """A hem of long uneven tongues, and moth holes."""
    x = 0
    while x < c.w:
        n = r.choice((1, 2, 2, 3))
        k = r.randrange(0, deep + 1)
        for i in range(n):
            for j in range(c.h - k - (i != n // 2) * r.randrange(0, 3), c.h):
                c.set(x + i, j, None)
        x += n
    for _ in range(holes):
        a, b = r.randrange(1, max(2, c.w - 1)), r.randrange(c.h // 3, max(c.h // 3 + 1, c.h - 3))
        c.rect(a, b, 1, r.randrange(2, 4), None)
    whole(c)


def whole(c):
    """Drop every pixel that no longer hangs on the cloth's upper edge."""
    held, todo = set(), [(x, 0) for x in range(c.w)]
    while todo:
        x, y = todo.pop()
        if (x, y) not in held and 0 <= x < c.w and 0 <= y < c.h and c.px[y, x, 3]:
            held.add((x, y))
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(c.h):
        for x in range(c.w):
            if (x, y) not in held:
                c.set(x, y, None)


def frayed(c, r):
    """A loose end of bandage."""
    c.px[...] = 0
    x = np.arange(c.w)
    for j in range(c.h):
        for i in range(c.w):
            tone = .62 - .2 * j / c.h + (.12 if i == 0 else -.12 if i == c.w - 1 else 0) - .2 * (j % 6 == 5)
            c.set(i, j, LINEN.ramp[min(6, max(0, int(tone * 7)))])
    for i in range(c.w):
        for j in range(c.h - r.randrange(0, 4), c.h):
            c.set(i, j, None)


LINK = ['.Hh.', 'h!!h', 'h!!m', 'm!!m', 'm!!d', '.dd.']
HEAVY = ['.Hhh.', 'Hh!hm', 'h!!!m', 'h!!!m', 'm!!!m', 'm!!!d', 'mm!dd', '.ddd.']
IRONS = dict(H='#9c9ba3', h='#6d6c70', m='#494a51', d='#26272c', r='#8a4a24', o='#5e3420')


def link(bone, middle, spin=0., heavy=False, rusty=False):
    """One chain link along y: 4 wide and 6 long, or 5 by 8 and twice as thick."""
    rows = HEAVY if heavy else LINK

    def draw(face, c):
        if face in ('front', 'back'):
            c.px[...] = 0
            c.art([row.replace('!', '.') for row in rows], IRONS)
            if rusty:
                c.art(['....', '...r', '...o'] if not heavy else ['.....', '....r', '....r', '....o', '.....', 'r....', 'o....'], IRONS)
        elif face in ('left', 'right'):
            for y in range(c.h):
                c.rect(0, y, c.w, 1, IRONS['hhhmmd'[y * 6 // c.h]])
            if rusty:
                c.set(0, 2, IRONS['r'])
    f.box(bone, middle, (5, 8, 2) if heavy else (4, 6, 1), IRON, turn=(0, spin, 0), grow=.05 if heavy else .12, draw=draw)


PITCH, HEAVE = 4.4, 6.9


def chain(name, parent, pts, side, flat=99, heavy=False):
    """A chain of links along `pts`; from link `flat` on it lies on the ground."""
    for i, (b, at, long) in enumerate(path(name, parent, pts, side, down=True)):
        link(b, at - V(0, long / 2, 0), (135 if i % 2 else 45) if heavy else (90 if i % 2 else 0) if i < flat else (8 if i % 2 else -6), heavy, i % 3 == 1)


def along(curve, n, step):
    """n + 1 points `step` apart on a dense curve."""
    out, k = [curve[0]], 0
    for _ in range(n):
        while k < len(curve) - 1 and np.linalg.norm(curve[k] - out[-1]) < step:
            k += 1
        d = curve[k] - out[-1]
        out.append(out[-1] + unit(d) * step)
    return out


def bezier(a, b, c, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return list((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)


def slack(a, b, n, step, sag=UP * -1):
    """A chain of n links hung between two points."""
    d = np.linalg.norm(b - a)
    depth = math.sqrt(max((n * step) ** 2 - d * d, 0)) * .62
    t = np.linspace(0, 1, n + 1)[:, None]
    p = a + (b - a) * t + unit(sag) * depth * 4 * t * (1 - t) * .8
    for _ in range(12):
        p[-1] = b
        for i in range(n - 1, -1, -1):
            p[i] = p[i + 1] + unit(p[i] - p[i + 1]) * step
        p[0] = a
        for i in range(n):
            p[i + 1] = p[i] + unit(p[i + 1] - p[i]) * step
    return list(p)


# ---------------------------------------------------------------- the vessel: tall and starved

HANG = V(0, 55, 5)
GROUND = -5.6  # it hangs this much higher than it is drawn; the shift comes just before the export
f.bone('base', None, (0, 0, 0))
f.bone('hook', 'base', HANG)
f.bone('chest', 'hook', HANG, (-9, 0, 3))

# thorn vines, wound steeply; needed before the linen, which they cut
COIL = [V(-4.6, 57.6, 4.6), V(-6.6, 58.2, 0), V(-5.4, 55.8, -5), V(-2, 52.8, -6), V(2.6, 50.4, -6), V(6.4, 48.8, -4.4), V(7.4, 47.6, .4),
        V(5.4, 46, 5.2), V(.6, 43.6, 5.6), V(-4.2, 41, 5.2), V(-6.4, 39.4, 1.2), V(-5.6, 37.6, -3.4)]


def wound(middle, half, y0, y1, turns, n, start):
    """A steep spiral round a limb; `half`: half width and depth of what it lies on."""
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * (start + turns * k / n)
        c, s = math.cos(a), math.sin(a)
        pts.append(V(middle[0] + half[0] * math.copysign(abs(c) ** .6, c), y0 + (y1 - y0) * k / n, middle[1] + half[1] * math.copysign(abs(s) ** .6, s)))
    return pts


VINES = dict(arm_r=wound((7.2, 0), (3.6, 3.6), 43, 55.5, 1., 7, .55), fore_r=wound((7.4, 0), (2.4, 2.6), 33.6, 44, .9, 6, .12), fore_l=wound((-7.4, 0), (2.4, 2.6), 33.6, 45, -1., 6, .4))


def cuts(middle, size, vines, line='#6b1a16', below='#8a3a2a', above=None):
    """The blood line under each vine, on the faces of an unturned box; `above`: cloth that bulges beside it."""
    (mx, my, mz), (w, h, d) = middle, size

    def extra(face, c):
        if face in ('top', 'bottom'):
            return
        k, sign, mid, half = dict(front=(2, -1, mz, d), back=(2, 1, mz, d), right=(0, 1, mx, w), left=(0, -1, mx, w))[face]
        across = dict(front=lambda p: mx + w / 2 - p[0], back=lambda p: p[0] - mx + w / 2, right=lambda p: mz + d / 2 - p[2], left=lambda p: p[2] - mz + d / 2)[face]
        for vine in vines:
            for p, q in zip(vine, vine[1:]):
                if ((p + q)[k] / 2 - mid) * sign > half / 2 - .4:
                    a, b = my + h / 2 - p[1] + .9, my + h / 2 - q[1] + .9
                    if above:
                        c.line(across(p) - .5, a - 2, across(q) - .5, b - 2, above)
                        c.line(across(p) - .5, a + 2, across(q) - .5, b + 2, below)
                    c.line(across(p) - .5, a, across(q) - .5, b, line)
                    if not above:
                        c.set(across(p) - .5, a + 1, below)
    return extra


def soak(colour, deep, side='top', share=.55, seed=0):
    """A stain that has crept into the linen from one end."""
    tint = np.array(rgb(colour))

    def extra(face, c):
        q = random.Random(f'{face}{seed}')
        n = deep
        for x in range(c.w):
            n = max(1, min(deep + 2, n + q.choice((-2, -1, 0, 1, 2))))
            rows = slice(0, c.h) if face in ('top', 'bottom') else slice(0, n) if side == 'top' else slice(max(0, c.h - n), c.h)
            c.px[rows, x, :3] = (c.px[rows, x, :3] * (1 - share) + tint * share).astype(np.uint8)
    return extra


def all_of(*extras):
    return lambda face, c: [e(face, c) for e in extras]


RUSTY, PITCHY = '#5a2f1a', '#17110e'

# trunk: a narrow cage of ribs, a long waist one could close two hands round
f.bone('ribs', 'chest', (0, 49, 0))
wrapped('ribs', (0, 48.8, 0), (11, 12, 8), seed=1, cross=.45)
wrapped('chest', (0, 54.6, .4), (9, 3, 6), seed=2, grow=.1)
wrapped('chest', (0, 42.2, 0), (9, 4, 7), seed=3, lit=.5)
for k in range(2):
    f.bone(f'lap{k}', 'ribs', (0, 48, 0))
strap('lap0', (0, 51.4, 0), (11, 3, 8), (0, 0, 13), 4, grow=.3)
strap('lap1', (0, 45.4, 0), (10, 3, 8), (3, 0, -12), 5, grow=.35)
f.bone('waist', 'chest', (0, 41, 1), (8, 0, -2))
wrapped('waist', (0, 37, .6), (7, 10, 5), seed=6, lit=.46)
strap('waist', (0, 38.4, .6), (7, 3, 5), (0, 0, 13), 7, grow=.35)
f.bone('hips', 'waist', (0, 34, .6), (4, 0, -2))
wrapped('hips', (0, 31.4, .6), (9, 5, 6), seed=8, lit=.5, extra=soak(PITCHY, 3, 'top', .75))

# legs: hang dead, one drawn up higher, toes straight down
for s, n in ((1, 'r'), (-1, 'l')):
    x = s * 2.5
    f.bone('leg_' + n, 'hips', (x, 31.4, .6), (36 if s == 1 else 6, 0, -s * 1.5))
    wrapped('leg_' + n, (x, 26, .6), (4, 13, 5), seed=10 + s)
    f.bone('shin_' + n, 'leg_' + n, (x, 20, .6), (-72 if s == 1 else -18, 0, -s))
    wrapped('shin_' + n, (x, 19.8, .2), (4, 4, 5), seed=12 + s, grow=.2, lit=.62)
    wrapped('shin_' + n, (x, 13.8, .6), (3, 11, 4), seed=14 + s, extra=soak('#3a2417', 3, 'bottom', .4, s))
    strap('shin_' + n, (x, 14.4, .6), (3, 3, 4), (0, 0, s * 16), 16 + s, grow=.4)
    f.bone('foot_' + n, 'shin_' + n, (x, 8.8, .7), (-52 if s == 1 else -74, 0, 0))
    wrapped('foot_' + n, (x, 8.2, -.4), (3, 3, 5), seed=18 + s, grow=.15, extra=soak('#3a2417', 1, 'bottom', .4, s))
    f.box('foot_' + n, (x, 7.7, -4.2), (3, 2, 5), FLESH, draw=lambda face, c: c.rect(1, 0, 1, 99, '#24140e') if face in ('top', 'front') else None)

# head: a long narrow skull. Sockets and mouth are cut out of a thin shell of linen in front of a dark core
f.bone('neck', 'chest', (0, 54, -.6), (-14, 0, 8))
wrapped('neck', (0, 60, -.6), (4, 13, 4), gaps=9, seed=20, lit=.46, band=3)
f.bone('head', 'neck', (0, 65.5, -1.5), (22, -4, 13))
FACE = {'1': '#4a3524', '2': '#8a7044', '3': '#af9259', '4': '#cab17a', '5': '#dfcd9d', 'K': '#0c0807', 'k': '#241812', 't': '#2b1f17'}
UPPER = ['23455432',
         '!!!54!!!',
         '!!!54!!!',
         '!!!43!!!',
         '55k43k55',
         '343!!343']
LOWER = ['43!!!!34',
         '4K!!!!K3',
         '3K!!!!K4',
         '4K!!!!K4',
         '34!!!!43',
         '!3!!!!4!',
         '!4!!!!3!',
         '!45!!54!',
         '!3t44t3!',
         '!!t34t!!']


def shell(rows, side):
    """The front of the face as pixel art with holes; `side`: rows open to the side as well."""
    def draw(face, c):
        if face == 'front':
            c.art(rows, FACE)
        elif face in ('right', 'left'):
            for y in range(c.h):
                for x in range(c.w):
                    c.set(x, y, None if y in side else FACE['4323'[y % 4]])
        else:
            for x, k in enumerate(rows[0 if face == 'top' else -1]):
                if k == '!':
                    c.rect(x, 0, 1, c.h, None)
    return draw


SHELL = 'front right left top bottom'
wrapped('head', (0, 74, -.8), (8, 5, 9), gaps=9, seed=21, cross=.5, lit=.62)
f.box('head', (0, 76.8, -.6), (6, 1, 7), LINEN.but(lit=.62), grow=.2)
wrapped('head', (0, 68.4, 1), (7, 7, 6), gaps=9, seed=23, lit=.5, cross=0, soil=.12, band=3)
f.box('head', (0, 67.6, -3), (7, 9, 3), PIT)
f.box('head', (0, 69, -5.2), (8, 6, 2), LINEN, only=SHELL, draw=shell(UPPER, (1, 2, 3)))
wrapped('head', (0, 74, -.8), (8, 3, 9), (4, 0, -12), .1, band=3, turns=0, cross=0, gaps=9, seed=33, lit=.6, soil=0)
for s in (1, -1):
    wrapped('head', (s * 1.9, 72.1, -5.3), (5, 2, 2), (-12, 0, -s * 13), .12 + .02 * s, band=2, gaps=9, seed=25 + s, lit=.68, soil=0)  # the brows, drawn up in the middle
    wrapped('head', (s * 3.3, 69, -3), (1, 7, 2), None, .1, band=3, gaps=9, seed=29 + s, lit=.5, soil=0, cross=0)
    f.box('head', (s * 2.5, 69.5, -4.7), (3, 3, 0), {}, only='front', draw=lambda face, c: c.art(['...', '.o.', '.r.'], dict(o='#de4424', r='#6e1812'), glow='or'))
f.bone('jaw', 'head', (0, 67, -.5), (-11, 0, 0))
f.box('jaw', (0, 62, -2.6), (7, 9, 3), PIT)
f.box('jaw', (0, 63.6, .2), (7, 5, 3), PIT, grow=-.05)


def cheek(face, c):
    """Stained linen from the ear to the chin, eaten away towards the throat, slit twice."""
    if face in ('right', 'left'):
        for y in range(c.h):
            for x in range(c.w):
                front = c.w - 1 - x if face == 'right' else x
                if front >= c.w - max(0, y - 4) or front in (1, 3) and 1 + front // 3 < y < 7 - front // 3:
                    c.set(x, y, '#120a09' if front in (1, 3) and y < 7 else None)
                elif front in (2, 4) and 1 < y < 7:
                    c.set(x, y, STAIN.ramp[4 - (y > 4)])
    elif face == 'back':
        c.rect(0, 5, c.w, 9, None)


for s in (1, -1):
    f.box('jaw', (s * 3.5, 62, -1), (1, 8, 6), STAIN.but(lit=.5), grow=.04, draw=cheek)
f.box('jaw', (0, 61.7, -4.9), (8, 10, 2), LINEN, only=SHELL, draw=shell(LOWER, ()))
f.box('jaw', (0, 57.6, -3), (4, 2, 3), LINEN.but(lit=.42), grow=.1)
IVORY = BONE.but(lit=.8, edge=0)
for bone, x, y, long in (('head', 1.4, 65.2, 2), ('head', -1.5, 65.2, 2), ('head', -.4, 65.7, 1), ('jaw', -.9, 59.9, 2), ('jaw', 1.2, 59.5, 1)):
    f.box(bone, (x, y, -5.5), (1, long, 1), IVORY, grow=-.06)
f.beam('head', (2.8, 65.6, -5.9), (-2.4, 61.6, -5.8), 1, 1, LINEN.but(lit=.55), grow=-.3, extra=1)  # torn threads over the mouth
f.beam('head', (1, 65.4, -6.1), (.6, 62.6, -6.3), 1, 1, LINEN.but(lit=.45), grow=-.3)

# arms, dragged down by their irons
for s, n in ((1, 'r'), (-1, 'l')):
    f.bone('arm_' + n, 'chest', (s * 6.8, 53.6, 0), (16 if s == 1 else 8, 0, s * 15))
    wrapped('arm_' + n, (s * 7, 53, 0), (5, 5, 5), seed=40 + s, grow=.1)
    wrapped('arm_' + n, (s * 7.2, 46.8, 0), (4, 12, 4), seed=42 + s, lit=.52, extra=cuts((7.2, 46.8, 0), (4, 12, 4), [VINES['arm_r']]) if s == 1 else None)
    f.bone('fore_' + n, 'arm_' + n, (s * 7.4, 41, 0), (14 if s == 1 else 22, 0, s * -8))
    wrapped('fore_' + n, (s * 7.4, 41, .1), (4, 4, 4), seed=44 + s, lit=.6, grow=.12)
    wrapped('fore_' + n, (s * 7.4, 34.6, 0), (3, 12, 4), seed=46 + s, extra=all_of(soak(RUSTY, 4, 'bottom', .6, s), cuts((s * 7.4, 34.6, 0), (3, 12, 4), [VINES['fore_' + n]])))
    strap('fore_' + n, (s * 7.4, 37.4, 0), (3, 3, 4), (0, 0, s * -16), 48 + s, grow=.35)
    f.bone('hand_' + n, 'fore_' + n, (s * 7.4, 28.8, 0), (4, s * 18, 0))
    wrapped('hand_' + n, (s * 7.4, 27, 0), (3, 4, 4), seed=50 + s, band=3, lit=.6, extra=soak(RUSTY, 2, 'top', .6, s + 5))
    for i, z in enumerate((-1.8, -.6, .6, 1.7)):
        long = (6, 7, 6, 5)[i]
        f.beam('hand_' + n, (s * 7.5, 25.8, z), (s * 6.6, 25.8 - long, z * 1.5 - .6), 1, 1, FLESH.but(lit=.62), extra=0)
    f.beam('hand_' + n, (s * 6.4, 27.4, -2), (s * 5.2, 23, -3.8), 1, 1, FLESH.but(lit=.62))
    f.item('right' if s == 1 else 'left', 'hand_' + n, (s * 6.8, 23.8, -1), size=1.15)

# ---------------------------------------------------------------- the rags of the robe

def coat(face, c):
    """The robe's body: open down the front."""
    if face == 'bottom':
        c.px[...] = 0
    elif face == 'front':
        c.rect(c.w // 2 - 4, 0, 8 + c.w % 2, c.h, None)
    elif face != 'top':
        torn(c, 4, c.rnd, 2)


def pressed(face, c):
    """The robe's body where the vine has sunk into it."""
    cuts((0, 48.8, .2), (13, 14, 9), [COIL], ROBE.ramp[0], ROBE.ramp[5], ROBE.ramp[5])(face, c)
    coat(face, c)


def sleeve(face, c):
    if face == 'bottom':
        c.px[...] = 0
    elif face != 'top':
        torn(c, 5, c.rnd, 1)


def collar(face, c):
    """Lies on the shoulders, whole above, torn below."""
    if face == 'bottom':
        c.px[...] = 0
    elif face != 'top':
        c.rect(0, 0, c.w, 1, ROBE.ramp[5])
        c.ragged(2)


f.box('ribs', (0, 48.8, .2), (13, 14, 9), ROBE, draw=pressed)
f.box('waist', (0, 37.4, .7), (9, 11, 7), ROBE.but(lit=.38), grow=.2, draw=coat)
f.box('chest', (0, 56, .2), (10, 4, 9), ROBE.but(lit=.56), draw=collar, grow=.1)
f.box('chest', (0, 57.2, .3), (7, 3, 7), ROBE.but(lit=.46), turn=(-6, 0, 5), draw=collar)
for s, n in ((1, 'r'), (-1, 'l')):
    f.box('chest', (s * 5.8, 54.7, .2), (7, 4, 8), ROBE.but(lit=.52), turn=(0, 0, -s * 22), draw=collar, grow=.1)
    f.box('arm_' + n, (s * 7.3, 49, 0), (6, 11 if s == 1 else 9, 6), ROBE.but(lit=.46), draw=sleeve, grow=.1)

RAGS = []


def strip(name, parent, pts, side, out, wide, seed, lit=.4, lapel=0):
    """A long rag of the robe on its own bones. `lapel`: which side has a turned, lighter edge."""
    bones = []
    for k, (b, at, n) in enumerate(path(name, parent, pts, side, down=True)):
        h, last = round(n + 1), k == len(pts) - 2
        r = random.Random(seed)
        ends = [r.randrange(3)] + [r.randrange(2, 8) for _ in range(wide + (not lapel) - 2)] + [r.randrange(3)]  # long at both edges, or it is a hair from the side

        def tails(c):
            for x, n in enumerate(ends):
                c.rect(c.w - 1 - x if c.face == 'back' else x, c.h - n, 1, n, None)

        def draw(face, c):
            if face in ('front', 'back'):
                if lapel and face == 'front':
                    c.rect(c.w - 1 if lapel > 0 else 0, 0, 1, c.h, ROBE.ramp[5])
                    c.rect(c.w - 2 if lapel > 0 else 1, 0, 1, c.h, ROBE.ramp[1])
                if last:
                    tails(c)
            elif last and face in ('right', 'left'):
                c.px[c.h - ends[0 if face == 'right' else -1]:] = 0
            elif last:
                c.px[...] = 0
        f.box(b, at + V(0, -h / 2 + .6, 0), (wide + (last and not lapel), h, 1), ROBE.but(lit=lit - .02 * k), grow=.05 + .02 * (seed % 3), draw=draw)
        bones.append(b)
    return bones


for s in (1, -1):  # from the shoulder down over the waist to the knee
    pts = [(s * 4.7, 56, -4.4), (s * 4.7, 42.4, -5.4), (s * 4.5, 31.5, -5.6), (s * 5.2, 23 + 2 * s, -7.2)]
    if s == 1:  # torn off short, over the pierced thigh
        pts = [pts[0], pts[1], (4.6, 30, -5.8)]
    RAGS.append((strip('front_r' if s == 1 else 'front_l', 'chest', pts, (1, 0, 0), None, 5, 60 + s, .5, s)[1:], V(1, 0, 0), V(0, 0, -1)))
for i, (a, long, wide) in enumerate(((74, 21, 5), (-76, 19, 5), (110, 20, 5), (-112, 23, 5), (146, 24, 5), (-148, 20, 5), (180, 25, 6))):
    a = math.radians(a)
    out = V(math.sin(a), 0, -math.cos(a))
    side = np.cross(UP, -out)
    top = V(4.9 * math.sin(a), 41.5, .7 - 3.9 * math.cos(a))
    RAGS.append((strip(f'rag{i}_', 'waist', [top, top + out * 1.6 - UP * long * .45, top + out * 4 - UP * long], side, out, wide, i + 40, .42 + .06 * (i % 2)), side, out))

# ---------------------------------------------------------------- branches: broken wings

def twigs(bone, *all, up=0.):
    for wide, *pts in all:
        limb(bone, [V(*p) + V(0, up, 0) for p in pts], wide, BARK.but(lit=.56 if wide[0] < 3 else .5))


UP5 = 5
f.bone('wing_r', 'hook', (3, 52, 4))
twigs('wing_r', ((5, 6, 5), (2.6, 46, 0), (7, 51, 8), (12, 57, 12), (17, 63, 12)), up=UP5)
f.bone('span_r', 'wing_r', (17, 68, 12), (0, 0, -9))
twigs('span_r', ((4, 3, 3, 1), (16, 62, 12), (25, 67, 11), (33, 65, 12), (39, 69, 11), (44, 66, 10)), ((2, 1), (27, 65, 11), (31, 69, 9), (35, 69, 9)), ((2, 1), (34, 65, 12), (39, 62, 14), (42, 58, 14)), up=UP5)
f.bone('span2_r', 'wing_r', (14, 65, 12))
twigs('span2_r', ((4, 3, 2, 1), (13, 59, 12), (24, 57, 14), (32, 52, 13), (40, 52, 14), (45, 46, 13)), ((2, 1), (25, 57, 14), (31, 60, 16), (35, 59, 17)), ((2, 1), (33, 52, 13), (36, 46, 12), (40, 43, 12)), up=UP5)
f.bone('span3_r', 'wing_r', (11, 60, 11))
twigs('span3_r', ((3, 3, 2, 1), (10, 54, 11), (20, 48, 14), (25, 41, 13), (32, 38, 14), (33, 31, 13)), ((2, 1), (21, 47, 14), (28, 47, 16), (31, 44, 17)), up=UP5)

f.bone('wing_l', 'hook', (-3, 52, 4), (0, 0, 17))
twigs('wing_l', ((5, 6, 5, 4), (-3, 46, 0), (-8, 51, 8), (-13, 56, 12), (-19, 60, 11), (-22, 64, 10)), up=UP5)
for q in ((-24, 74, 9), (-21, 73, 11), (-25, 71, 11)):
    f.beam('wing_l', (-21.5, 68, 10), q, 1, 2, WOOD)
f.bone('span_l', 'wing_l', (-20, 66, 11), (0, 0, -15))
twigs('span_l', ((4, 3, 3, 1), (-20, 60, 12), (-28, 54, 13), (-31, 45, 14), (-37, 38, 13), (-37, 29, 14)), ((3, 2, 1), (-28, 54, 13), (-36, 54, 14), (-42, 48, 13), (-45, 49, 12)), ((2, 1), (-29.6, 49, 14), (-35, 46, 16), (-38, 47, 17)), up=UP5)
f.bone('span2_l', 'wing_l', (-11, 59, 11), (0, 0, -12))
twigs('span2_l', ((3, 3, 2, 1), (-10, 53, 11), (-17, 46, 15), (-19, 37, 16), (-17, 29, 17), (-20, 22, 17)), up=UP5)

# and where they come out in front: three stakes, broken off, each with the rest of its branch behind it
BLOOD = dict(a='#6e3a26', b='#4e1d15', c='#2a0d0a')


def bent_open(bone, at, out, spins, long=4):
    """Ends of torn bandage that the wood has pushed outwards."""
    turn = matrix(looking(out))
    for k, spin in enumerate(spins):
        root = V(*at) + turn @ matrix((0, 0, spin)) @ V(0, 1.9, 0)
        f.box(bone, root + V(0, long / 2, 0), (4, long, 0), {}, turn=degrees(turn @ matrix((0, 0, spin)) @ matrix((-38 - 8 * k, 0, 0))), pivot=root,
              draw=lambda face, c: (frayed(c, c.rnd), c.px.__setitem__(slice(None), c.px[::-1].copy())))


def stake(bone, at, way, long, back, spins, flat=(0, 0, -1)):
    at, way = V(*at), unit(way)
    tip = at + way * long
    f.beam(bone, at - way * 3, tip, 3, 3, BARK.but(lit=.42))
    m = matrix(aim(way))
    for x, z, n in ((-.9, -.5, 3), (.6, .8, 2), (.9, -.9, 1.4)):
        f.beam(bone, tip + m @ V(x, -1.4, z), tip + m @ V(x * .7, n, z * .7), 1, 1 + (n == 2), WOOD, side=m[:, 0], grow=.12)
    f.sheet(bone, at + V(*flat) * .3, (7, 8), lambda c: c.art(['..aba..', '.abbbba', 'abbccba', 'abcccbb', 'bbcccba', '.abbbb.', '..ab.b.', '...a...'], BLOOD), turn=looking(flat))
    bent_open(bone, at, flat, spins)
    twigs(bone, ((3, 2), *back))


stake('chest', (4.4, 52.6, -5.4), (.42, .5, -1), 9, ((2.4, 50, 0), (6, 47.6, 10.4), (10, 47.4, 15)), (80, 175))
stake('waist', (-1.4, 41.4, -2.8), (-.36, .4, -1), 9, ((-.4, 40, 1), (-2.6, 35, 10.6), (-6.6, 32.4, 13)), (-80, 160))
stake('leg_r', (3.3, 21.8, -2), (.5, -.66, -1), 7, ((1.6, 25, 2), (.4, 28.6, 9), (2.6, 29, 13)), (70, 185))  # level, the thigh is drawn up
for s in (1, -1):
    bent_open('chest', (s * 5, 54 - 2.5 * (s < 0), 4.8), (s * .4, .5, .75), (-70 * s, 170))

# ---------------------------------------------------------------- thorns and roses

def rose(bone, at, out, size=0.):
    red = dict(D='#1f050b', d='#3a0c14', r='#5a121d', R='#7c1c2a', H='#a43a40')
    turn = matrix(looking(out))
    at, out = V(*at), unit(out)
    for k, (w, rows) in enumerate(((5, ['rRRRr', 'RDDDr', 'rDDDr', 'rDDDd', 'drrdd']), (4, ['RRRr', 'RDDr', 'rDDd', 'rrdd']), (2, ['HR', 'rD']))):
        f.box(bone, at + out * (k * .8), (w, w, 1), GORE, turn=degrees(turn @ matrix((0, 0, (0, 45, 20)[k]))), grow=size + (.05, .05, .3)[k],
              draw=lambda face, c: c.art(rows, red) if face == 'front' else c.rect(0, 0, 99, 99, red[dict(top='R', right='r', left='d', bottom='D', back='D')[face]]))
    for a in (-1, 1):
        f.box(bone, at + turn @ V(a * 3.2, -1.8, .8), (3, 2, 0), {}, turn=degrees(turn @ matrix((20, 0, a * 24))), draw=lambda face, c: c.art(['gGg', '.gd'], dict(g='#2b4a2d', G='#41663a', d='#14241a'), flip=a == 1))


def vine(bone, pts, thorns, size=.15, wide=1):
    """A dark vine along `pts` (their middle is what it winds round); `thorns`: (piece, length, lean up)."""
    core = sum(pts) / len(pts)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        f.beam(bone, a, b, wide, wide, VINE.but(lit=.46 + .16 * (k % 2)), side=UP, extra=.8, grow=size)
    for k, long, lean in thorns:
        m = (pts[k] + pts[k + 1]) / 2
        out = unit((m - core) * V(1, 0, 1)) + UP * lean
        tip = lambda face, c: [c.rect(0, y, 99, 1, ('#e2d8a6', '#b3a468', '#6b5f34', '#33301a')[min(3, y * 4 // c.h)]) for y in range(c.h)] if face not in ('top', 'bottom') else None
        f.beam(bone, m, m + unit(out) * long, 1, 1, THORN, extra=0, grow=-.14, draw=tip)


vine('chest', COIL, tuple((k, 4, .7 if k % 2 else -.6) for k in range(1, 11)), -.15, 2)
vine('arm_r', VINES['arm_r'], ((1, 4, .3), (3, 4, .4), (6, 4, .5)))
vine('fore_r', VINES['fore_r'], ((0, 4, -.2), (2, 3, .3), (5, 4, .3)))
vine('fore_l', VINES['fore_l'], ((1, 4, .3), (3, 4, -.2), (5, 4, .4)))
rose('chest', (-4.4, 52, -7.2), (-.35, .15, -1), .25)
rose('arm_r', (10.6, 47.6, -1.6), (1, .15, -.5))
rose('fore_l', (-9, 37, -2.6), (-.6, .2, -1))

# ---------------------------------------------------------------- what is inside

def gut(name, parent, pts, wide, drips, side=(1, 0, 0)):
    """A tar-black arm: slack runs of pitch, now thick, now thin, that drip. `drips`: (piece, share along it, length)."""
    parts = path(name, parent, pts, side)
    for i, (b, at, long) in enumerate(parts):
        w = wide[i]
        f.box(b, at + V(0, long / 2, 0), (w, round(long + 2), w), TAR, turn=(0, 24 * i, 0), grow=.02 * i)
        f.box(b, at + V(0, .4, 0), (w, 3, w), TAR, turn=(20, 45 + 20 * i, 10), grow=.35)
    for i, share, long in drips:
        b, at, whole = parts[i]
        down = PATHS[name]['frames'][i].T @ -UP
        a = at + V(0, whole * share, 0) + unit(down * V(1, 0, 1)) * (wide[i] / 2 - .4)
        f.beam(b, a + down * long, a, 1, 1, TAR.but(lit=.36), extra=.4, grow=.05)
        f.box(b, a + down * .6, (2, 2, 2), TAR, turn=aim(-down), grow=.1)


def palm(name, fingers, front):
    """The hand's bone at the end of the arm `name`: +y where the fingers point, its front towards `front`. Returns its joint."""
    p = PATHS[name]
    y = unit(fingers)
    z = -unit(V(*front) - (V(*front) @ y) * y)
    f.bone('palm_' + name, p['bones'][-1], p['end'], degrees(p['frames'][-1].T @ np.stack([np.cross(y, z), y, z], 1)))
    p['bones'].append('palm_' + name)
    p['frames'].append(np.stack([np.cross(y, z), y, z], 1))
    return p['end']


def spot(name, i, share, out, off=0.):
    """A place on piece `i` of a black arm and the direction `out` as that piece sees it."""
    p = PATHS[name]
    o = p['frames'][i].T @ unit(out)
    o = unit(o * V(1, .3, 1))
    return p['bones'][i], f.bones[p['bones'][i]]['at'] + V(0, p['longs'][i] * share, 0) + o * off, o


def tear(name, bone, at, out, size=(6, 7)):
    """Where an arm comes out: pitch in the hole and the bandages bent open round it."""
    turn = matrix(looking(out))
    f.box(bone, V(*at), (*size, 3), TAR, turn=degrees(turn))
    for k, (x, y, spin) in enumerate(((1, .2, -74), (-1, .3, 70), (.3, 1, 8), (-.3, -1, 168))):
        root = V(*at) + turn @ V(x * size[0] / 2, y * size[1] / 2, -1.2)
        b = f.bone(f'{name}_flap{k}', bone, root, degrees(turn @ matrix((0, 0, spin)) @ matrix((-34 - 9 * (k % 3), 0, 0))))
        f.box(b, root + V(0, 3, 0), (4, 7, 0), {}, draw=lambda face, c: (frayed(c, c.rnd), c.px.__setitem__(slice(None), c.px[::-1].copy())))


def spill(bone, middle, size, axis):
    """Pitch that has run down from a tear, flat on the cloth."""
    def draw(c):
        q = random.Random(f'{middle}')
        for x in range(c.w):
            n = round(c.h * q.uniform(.35, 1))
            c.rect(x, 0, 1, n, TAR.ramp[2])
            c.rect(x, 0, 1, max(1, n // 3), TAR.ramp[1])
            c.set(x, n - 1, TAR.ramp[4])
            if q.random() < .5:
                c.set(x, n // 2, TAR.ramp[5])
    f.sheet(bone, middle, size, draw, axis=axis)


def claw(bone, at, dirs, long=(5, 4), wide=1):
    """Thin fingers of two bones; `dirs`: (where it stands, where it points, how far the tip bends in)."""
    for spot, way, bend in dirs:
        a = V(*at) + V(*spot)
        m = a + unit(way) * long[0]
        f.beam(bone, a, m, wide, wide, TAR, extra=.6)
        f.beam(bone, m, m + unit(unit(way) + V(*bend)) * long[1], 1, 1, TAR.but(lit=.4), extra=.3)


def eyeball(bone, at, out, w=4):
    """A bulging red eyeball that stares."""
    red = dict(d='#3a0a0d', r='#8f1711', R='#cf2f1b', w='#ffb197', k='#120204')
    turn = matrix(looking(out))
    rows = {4: ['drRd', 'RwkR', 'RkkR', 'drrd'], 5: ['drRRd', 'rRRRR', 'RwkRR', 'RkkRr', 'drRrd']}[w]
    f.box(bone, V(*at), (w, w, 3), GORE, turn=degrees(turn), draw=lambda face, c: c.art(rows, red, glow='Rw' if w == 5 else 'R') if face == 'front' else None)
    f.box(bone, V(*at) + turn @ V(0, w / 2 - .2, .2), (w + 1, 1, 3), TAR.but(lit=.42), turn=degrees(turn @ matrix((-14, 0, 9))), grow=.2)  # a heavy lid of pitch


# the arm of eyes: out of the back, over the left shoulder
gut('eyes', 'chest', [(-2, 50, 4), (-10.5, 57, 10), (-18.5, 67, 6), (-25, 70, -1), (-31, 66, -7)], (6, 4, 5, 3), ((2, .3, 4), (2, .85, 3), (3, .6, 5)))
tear('eyes', 'chest', (-1.6, 49, 5), (0, .3, 1))
q = palm('eyes', (-.75, .45, -.4), (-.2, -.3, -1))
f.box('palm_eyes', q + V(0, 1.6, 0), (5, 5, 3), TAR)
claw('palm_eyes', q + V(0, 3, 0), [((-2.2, 0, 0), (-.7, 1, 0), (.3, -.1, -.8)), ((-.8, .8, 0), (-.2, 1, 0), (.1, -.1, -.8)), ((.8, .8, 0), (.25, 1, 0), (-.1, -.1, -.8)), ((2.2, -.4, 0), (.8, .9, 0), (-.3, -.1, -.8))], (6, 5))
eyeball('palm_eyes', q + V(0, 1.6, -1.8), (0, 0, -1), 5)
for i, share, out in ((3, .45, (-.2, .5, -1)), (2, .66, (-.1, .3, -1))):
    b, at, out = spot('eyes', i, share, out, 2)
    eyeball(b, at, out)

# the arm of the skull: out of the left flank
gut('skull', 'chest', [(-4, 44, 2), (-11, 43, 8.5), (-17.5, 37.5, 7), (-22.5, 37, -.5), (-27, 40, -6)], (5, 4, 5, 3), ((1, .6, 4), (2, .4, 5), (3, .5, 3)))
tear('skull', 'chest', (-5.4, 44.6, 2.6), (-1, 0, .5), (5, 6))
q = palm('skull', (-.4, .9, -.2), (-.3, .05, -1))
f.box('palm_skull', q + V(0, 1.4, .6), (5, 5, 3), TAR)
f.bone('skull', 'palm_skull', q + V(0, 2, -1), (26, 8, -14))
f.box('skull', q + V(0, 3.8, -2.8), (5, 5, 6), BONE, grow=.35, draw=lambda face, c: c.art(
    {'front': ['.....', 'kk.kk', 'kk.kk', '..k..', 'b...b'], 'top': ['......', '..b...', '..bb..', '...b..', '......']}.get(face, ['......', '......', 'k.bb..', '.bbbb.', '..kkbb'] if face != 'bottom' else ['bbbbb'] * 6), dict(k='#160a08', b='#8f7656'), flip=face == 'right'))
f.bone('bite', 'skull', q + V(0, 1.4, -1.6), (-14, 0, 0))
f.box('bite', q + V(0, .5, -3.8), (3, 2, 4), BONE.but(lit=.5), grow=.3, draw=lambda face, c: face == 'front' and c.art(['tkt', 'bbb'], dict(k='#33251c', t='#f3e9cd', b='#8f7656')))
claw('palm_skull', q + V(0, 3, .6), [((-2.4, -1, 0), (-1, .5, .1), (.8, .2, -.9)), ((-1.2, 1, 0), (-.4, 1, .2), (.2, -.2, -1)), ((1.2, 1, 0), (.4, 1, .2), (-.2, -.2, -1)), ((2.4, -1, 0), (1, .5, .1), (-.8, .2, -.9))], (6, 5))

# the arm of the mouth: out of the right flank
gut('maw', 'chest', [(4, 43, 2), (10.5, 41, 9), (18, 37, 8.5), (25, 38.5, 1), (28.5, 43, -4.5)], (6, 4, 5, 4), ((1, .5, 5), (2, .35, 3), (2, .8, 5)))
tear('maw', 'chest', (5.4, 43.6, 2.6), (1, 0, .6), (5, 6))
q = palm('maw', (.3, .2, -1), (0, 1, .2))
f.box('palm_maw', q + V(0, .6, 0), (5, 4, 5), TAR)
TOOTH = dict(t='#f3e9cd', y='#bca37c')
f.box('palm_maw', q + V(0, 3, 0), (4, 1, 4), GORE.but(lit=.2))
for s, n in ((-1, 'upper'), (1, 'lower')):  # the jaws: above and below the palm's own middle
    f.bone(n, 'palm_maw', q + V(0, 1, s * .5), (s * 24, 0, 0))
    f.box(n, q + V(0, 5, s * 1.8), (6, 8, 2), TAR, draw=lambda face, c: c.rect(1, 1, c.w - 2, c.h - 1, '#6d1716') if face == ('back' if s == -1 else 'front') else None)
    f.sheet(n, q + V(0, 8.7, -s * .2), (6, 2), lambda c: c.art(['tytyty', 't.t.t.'] if s == 1 else ['.t.t.t', 'ytytyt'], TOOTH), axis='y')
    for x in (-2.7, 2.7):
        f.sheet(n, q + V(x, 5.6, -s * .2), (2, 6), lambda c: c.art(['t.', 'yt', 't.', 'yt', 't.', 'yt'], TOOTH, flip=s == 1), axis='x')
for x, y, long in ((-1.8, 8.4, 4), (1, 7.6, 3), (2.4, 4.6, 5)):  # spittle of pitch from the lower lip
    f.box('lower', q + V(x, y, 2.6 + long / 2), (1, 1, long), TAR.but(lit=.36), grow=.05)
f.bone('tongue', 'palm_maw', q + V(0, 2, 0))
f.box('tongue', q + V(0, 6, 0), (2, 9, 1), GORE.but(lit=.66))
claw('palm_maw', q + V(0, 1, 0), [((-2.6, 0, 0), (-1, .5, 0), (.9, .5, 0)), ((2.6, 0, 0), (1, .5, 0), (-.9, .5, 0))], (5, 5))

spill('chest', (-1.6, 41, 5.3), (5, 11), 'z')
spill('waist', (-.6, 31.6, 6.6), (4, 12), 'z')
for s in (1, -1):
    spill('waist', (s * 4.95, 37, 1.6), (4, 10), 'x')

# ---------------------------------------------------------------- chains

def cuff(bone, at, w):
    f.box(bone, at, (w, 3, w), IRON, grow=.3, draw=lambda face, c: (c.rect(0, 0, c.w, 1, IRONS['H']), c.rect(0, 2, c.w, 1, IRONS['d']), c.set(c.w // 2, 1, '#1c1410')) if face not in ('top', 'bottom') else None)


def chained_band(bone, middle, size, turn, grow=.6):
    """A chain laid tight round the body, painted on a clear box."""
    def draw(face, c):
        c.px[...] = 0
        if face in ('top', 'bottom'):
            return
        for x in range(c.rnd.randrange(-4, 0), c.w, 7):
            c.art(['.hHh...', 'h...hmm', 'm...mdd', '.ddd...'], IRONS, x)
    f.box(bone, middle, size, {}, turn=turn, grow=grow, draw=draw)


chained_band('waist', (0, 36.4, .6), (9, 4, 7), (0, 0, 7))


def lying(s, t, start, sway=0., pull=0., lift=0.):
    """From the wrist to the ground and along it."""
    end = REST[s] + V(0, lift, pull)
    ground = [end + V(s * 4 * k - s * sway * math.sin(5 * k - 2 * math.pi * t) * k, 0, (14 if s == 1 else 18) * k) for k in np.linspace(0, 1, 30)]
    last = ground[-1]
    ground += [last + V(-s * 14 * k * (1 - pull / 14), 0, 26 * k) for k in np.linspace(0, 1, 40)]
    return bezier(start, start + V(s * 2, -14 + pull * .7, 2 + pull * .4), end) + ground[1:]


for s, n in ((1, 'r'), (-1, 'l')):
    cuff('fore_' + n, (s * 7.4, 30.6, 0), 4)
W, REST = f.world(), {}
for s, n in ((1, 'r'), (-1, 'l')):
    fore, joint = W['fore_' + n], f.bones['fore_' + n]['at']
    start = (fore @ [*(V(s * 7.4, 30.6, 0) - joint), 1])[:3]
    REST[s] = V(s * 18, GROUND + 1.9, start[2] + 7)
    curve = lying(s, 0, start)
    pts = [fore[:3, :3].T @ (p - fore[:3, 3]) + joint for p in along([V(*p) for p in curve], 13, PITCH)]
    chain('drag_' + n, 'fore_' + n, pts, fore[:3, :3].T @ unit(V(REST[s][2] - start[2], 0, start[0] - REST[s][0])), flat=8)
    end = PATHS['drag_' + n]
    f.box(end['bones'][-1], end['end'] - V(0, 1, 0), (6, 6, 1), IRON, grow=.2, draw=lambda face, c: c.art(  # the ring it was torn from
        ['.Hhhm.', 'hhmmhm', 'hm..mm', 'mm..md', 'm...dd', '....d.'], IRONS) if face in ('front', 'back') and not c.px.__setitem__(slice(None), 0) else None)

# the irons on the black arms hang from one link each, laid round a branch
BOUND = dict(eyes=('wing_l', (-14.5, 61.4, 11), 4), skull=('wing_l', (-9.6, 57.6, 9.4), 4), maw=('wing_r', (9.6, 58.8, 9.8), 4))
for branch, at, _ in BOUND.values():
    s = 1 if branch == 'wing_r' else -1
    f.box(branch, at, (7, 7, 2), IRON, grow=.1, turn=degrees(matrix(aim((s * 5, 5.4, 5 if at[2] < 11 else 0))) @ matrix((90, 0, 0))), draw=lambda face, c: (
        c.rect(1, 1, 5, 5, None), c.rect(0, 0, 7, 1, IRONS['h']), c.rect(0, 6, 7, 1, IRONS['d']), c.rect(5, 0, 2, 1, IRONS['r'])) if face in ('front', 'back') else None)
for name, (branch, at, n) in BOUND.items():
    p = PATHS[name]
    cuff(p['bones'][3], f.bones[p['bones'][3]]['at'] + V(0, .6, 0), 4)
    wrist = sum((p['frames'][i][:, 1] * p['longs'][i] for i in range(3)), f.bones[p['bones'][0]]['at'].copy())
    wood, joint = W[branch], f.bones[branch]['at']
    pts = slack((wood @ [*(V(*at) - joint), 1])[:3], (W['chest'] @ [*(wrist - HANG), 1])[:3], n, HEAVE)
    pts = [wood[:3, :3].T @ (q - wood[:3, 3]) + joint for q in pts]
    chain('bind_' + name, branch, pts, np.cross(pts[1] - pts[0], (0, 0, 1)), heavy=True)  # its x far from the parent's z, where turns lock

LOOSE = []
for i, (bone, pts, wide) in enumerate((('fore_r', [(9.4, 34, 2), (10.8, 28, 3), (10.2, 21, 4)], 2), ('fore_l', [(-5.8, 34, 2), (-5, 28, 3.4), (-5.6, 23, 4)], 2),
                                       ('head', [(-3.8, 69, 3), (-5.4, 63, 5), (-5, 55, 6)], 2), ('shin_r', [(3.8, 17, 2.6), (5, 12, 4.4), (5, 7, 5.4)], 2))):
    names = []
    parts = path(f'loose{i}_', bone, pts, (1, 0, 0), down=True)
    for k, (b, at, long) in enumerate(parts):
        f.box(b, at - V(0, long / 2, 0), (wide, round(long + .6), k), LINEN.but(lit=.45), draw=lambda face, c: (frayed(c, c.rnd), c.w == 1 and c.px.__setitem__(slice(-3, None), 0) if k else c.px.__setitem__(slice(-3, None), c.px[:3])) if face not in ('top', 'bottom') else None)
        names.append(b)
    LOOSE.append(names)


# ---------------------------------------------------------------- motion

def pose(a, t, bone, seen):
    """World matrix of a bone at time t of an animation, from the tracks it has so far."""
    if bone not in seen:
        b = f.bones[bone]
        turn, at = np.array(b['turn']), b['at'] - (f.bones[b['parent']]['at'] if b['parent'] else 0)
        for kind in ('turn', 'move'):
            rows = a.tracks.get((kind, bone))
            if rows:
                v = np.array([np.interp(t, [q[0] for q in rows], [q[i] for q in rows]) for i in (1, 2, 3)])
                turn, at = (turn + v, at) if kind == 'turn' else (turn, at + v)
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = matrix(turn), at
        seen[bone] = pose(a, t, b['parent'], seen) @ m if b['parent'] else m
    return seen[bone]


def drive(a, name, ways):
    """Turn a path's bones so that its pieces point along `ways(t, joint, frame, seen)`, a list of world directions."""
    p = PATHS[name]
    rows = {b: [] for b in p['bones']}
    for k in range(a.keys + 1):
        seen = {}
        m = pose(a, k / a.keys, p['parent'], seen)
        now = whole = m[:3, :3]
        first = m @ [*(f.bones[p['bones'][0]]['at'] - f.bones[p['parent']]['at']), 1]
        for b, d in zip(p['bones'], ways(k / a.keys, first[:3], now, seen)):
            rest = np.array(f.bones[b]['turn'])
            r = now @ matrix(rest)
            r = minrot(r[:, 1] * p['sign'], d) @ r
            if b.startswith('palm'):  # a hand keeps its face to the front
                r = whole @ minrot(p['frames'][-1][:, 1], whole.T @ d) @ p['frames'][-1]
            rows[b].append(np.array(degrees(now.T @ r)) - rest)
            now = r
    for b, v in rows.items():
        rest, last = np.array(f.bones[b]['turn']), np.zeros(3)
        for k in reversed(range(len(v))):  # of all the ways to write a turn, the one nearest to the next key; the last key is the rest
            x, y, z = v[k] + rest
            last = v[k] = min(((np.array(e) - rest - last + 180) % 360 - 180 + last for e in ((x, y, z), (x + 180, 180 - y, z + 180))), key=lambda q: np.abs(q - last).sum())
        assert a.loop or np.abs(v[0]).max() < 360 and (a.seconds > 1 or np.abs(v[0]).max() < .1), f'{b} winds up: {v[0]}'
        x, y, z = (lambda t, i=i: v[round(t * a.keys)][i] for i in range(3))
        a.turn(b, x, y, z)


def reach(a, name, poses, sway=.1, slow=1):
    """A black arm between poses: `poses`: [(share as a function of t, directions in the chest's frame)]; the rest is its rest pose."""
    p = PATHS[name]
    rest = [q[:, 1] for q in p['frames']]
    shift = dict(eyes=0, skull=.35, maw=.7)[name]

    def ways(t, first, frame, seen):
        out = []
        for i, d in enumerate(rest):
            late = [(share(t - (.03 if a.loop or a.seconds > 1 else .008) * i * (1 if a.loop else 1 - t)), way[i]) for share, way in poses]
            v = d * (1 - min(1, sum(q for q, _ in late))) + sum(q * unit(w) for q, w in late)
            w = 2 * math.pi * (slow * t + shift - .12 * i)
            v = v + sway * (.4 + .3 * i) * V(math.sin(w), math.cos(w), .6 * math.sin(2 * w + 1))
            out.append(frame @ unit(v))
        return out
    drive(a, name, ways)


def bind(a):
    """The chains follow the arms they hold; pulled past their length they strain, which shows as a slight stretch."""
    for name, (_, at, n) in BOUND.items():
        long = [1.] * (a.keys + 1)

        def ways(t, first, frame, seen):
            end = pose(a, t, PATHS[name]['bones'][3], seen)[:3, 3]
            long[round(t * a.keys)] = max(1., np.linalg.norm(end - first) / (n * HEAVE))
            pts = slack(first, end, n, HEAVE)
            return [q - p for p, q in zip(pts, pts[1:])]
        drive(a, 'bind_' + name, ways)
        if ('size', f'bind_{name}0') not in a.tracks:
            a.size(f'bind_{name}0', y=lambda t: long[round(t * a.keys)])


def drag(a, trail):
    """The chains on the wrists: `trail(s, t, start)`: the dense curve each one lies along."""
    for s, n in ((1, 'r'), (-1, 'l')):
        def ways(t, first, frame, seen):
            pts = along([V(*p) for p in trail(s, t, first)], len(PATHS['drag_' + n]['bones']), PITCH)
            return [q - p for p, q in zip(pts, pts[1:])]
        drive(a, 'drag_' + n, ways)


a = f.anim('idle', 6, keys=48)
snap = lambda at: lambda t: ease([(0, 0), (.02, .06), (.5, 1), (.62, 1.04), (.66, -.25), (.72, .12), (.8, 0), (1, 0)])((t - at) % 1)
twitch = lambda at, size: lambda t: size * ease([(0, 0), (.02, 1), (.05, -.5), (.09, .25), (.14, 0), (1, 0)])((t - at) % 1)
both = lambda *fns: lambda t: sum(fn(t) for fn in fns)
a.move('hook', y=wave(.6, 0, 2)).turn('hook', z=wave(1, .1))
a.turn('chest', x=both(wave(1.4, .05), twitch(.63, 3)), z=both(wave(1.8, 0), twitch(.98, 2.4)), y=wave(2, .2))
a.size('ribs', x=wave(.018, .1, 2, 1), z=wave(.045, .1, 2, 1)).size('lap0', x=wave(.02, 0, 2, 1.01), z=wave(.05, 0, 2, 1.02)).size('lap1', x=wave(.02, -.12, 2, 1.01), z=wave(.05, -.12, 2, 1.02))
a.turn('waist', x=wave(1.6, -.1), z=wave(1.6, -.1)).turn('hips', x=wave(2, -.2), z=wave(1.6, -.2), y=wave(2, .05))
a.turn('neck', x=both(wave(2, .3), twitch(.65, -7)), z=both(wave(1.5, .25), twitch(.65, 6))).turn('head', x=both(wave(2, .2), twitch(.665, 6)), z=both(wave(2.5, .15), twitch(.665, 9)), y=wave(3, .4))
a.turn('jaw', x=both(wave(2.5, .1, 2, -1), twitch(.66, -9)))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=both(wave(2, .15), twitch(.64, 5)), z=wave(1.6 * s, .1)).turn('fore_' + n, x=both(wave(2.4, 0), twitch(.65, 9)))
    a.turn('hand_' + n, x=both(wave(4, -.1), twitch(.66, 16)), y=wave(5, .1))
    a.turn('leg_' + n, x=wave(2.4, -.3 + .05 * s), z=wave(1.4, -.3)).turn('shin_' + n, x=both(wave(3, -.42 + .05 * s), twitch(.67, -5))).turn('foot_' + n, x=wave(4, -.5))
    a.turn('wing_' + n, z=wave(1.2 * s, .1), y=wave(1.5 * s, .2))
    for k, b in enumerate(('span_', 'span2_', 'span3_')):
        if b + n in f.bones:
            a.turn(b + n, z=wave(1.8 * s, -.08 * k), y=wave(2 * s, .1 - .08 * k))
for i, (bones, side, out) in enumerate(RAGS):
    for k, b in enumerate(bones):
        a.turn(b, x=wave(2.5 + 2 * k, -.13 * k + .11 * i, 2, 1), z=wave(1.5 + k, -.13 * k + .3 * i))
for i, bones in enumerate(LOOSE):
    for k, b in enumerate(bones):
        a.turn(b, x=wave(5 + 5 * k, -.15 * k + .2 * i, 2), z=wave(5 + 3 * k, -.15 * k + .3 * i))
OUTWARD = dict(eyes=[(-.75, .6, .3), (-.75, .7, -.3), (-.95, .1, -.4), (-.9, .1, -.5), (-.8, .55, -.4)],
               skull=[(-1, .05, .5), (-.95, -.3, -.1), (-.8, -.2, -.6), (-.7, .1, -.75), (-.6, .8, -.3)],
               maw=[(1, 0, .55), (.95, -.15, -.1), (.8, .1, -.6), (.6, .25, -.8), (.55, .15, -.85)])
for name, at in (('eyes', .02), ('skull', .36), ('maw', .68)):
    reach(a, name, [(snap(at), OUTWARD[name])])
    for k in range(4):
        a.turn(f'{name}_flap{k}', x=both(wave(4, .2 * k, 2), twitch(at + .64, -18)))
a.turn('bite', x=wave(9, 0, 3, -5)).turn('tongue', x=wave(12, 0, 2), z=wave(8, .2, 1))
for s, n in ((-1, 'upper'), (1, 'lower')):
    a.turn(n, x=lambda t: s * (-10 + 12 * math.sin(4 * math.pi * t) - 14 * ease([(0, 0), (.03, 1), (.06, 0), (.09, 1), (.13, 0), (1, 0)])((t - .3) % 1)))
bind(a)
drag(a, lying)


# drawn on by something in front of it: it lags behind its own chest, and the irons plough the ground
a = f.anim('walk', 1.6)
pull = lambda t: ease([(0, 0), (.3, 1), (.55, .35), (.8, .1), (1, 0)])(t % 1)  # each step is a heave
a.move('hook', y=lambda t: 1.2 * pull(2 * t), z=lambda t: -1.4 * pull(2 * t)).turn('hook', y=wave(4), z=wave(2, .2))
a.turn('chest', x=lambda t: -11 - 6 * pull(2 * t), y=wave(-6, .05), z=wave(3, .1))
a.turn('waist', x=lambda t: -1 - 4 * pull(2 * t - .12)).turn('hips', x=lambda t: -5 - 5 * pull(2 * t - .2), z=wave(4, -.1), y=wave(5, -.1))
a.turn('neck', x=lambda t: 6 + 4 * pull(2 * t - .1)).turn('head', x=lambda t: 2 + 5 * pull(2 * t - .15), z=wave(5, -.05)).turn('jaw', x=lambda t: -4 * pull(2 * t - .1))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=lambda t, s=s: -20 - 9 * pull(2 * t - .1) - 5 * s * math.sin(2 * math.pi * t), z=4 * s).turn('fore_' + n, x=lambda t: -4 - 6 * pull(2 * t - .18)).turn('hand_' + n, x=lambda t: -8 - 10 * pull(2 * t - .25))
    a.turn('leg_' + n, x=wave(6, -.1 + .25 * s, 1, -7), z=wave(3, -.2)).turn('shin_' + n, x=wave(7, -.24 + .25 * s, 1, -5)).turn('foot_' + n, x=wave(7, -.4 + .25 * s, 1, -4))
    a.turn('wing_' + n, z=lambda t, s=s: 3 * s * pull(2 * t), y=lambda t, s=s: 5 * s * pull(2 * t - .1))
    for k, b in enumerate(('span_', 'span2_', 'span3_')):
        if b + n in f.bones:
            a.turn(b + n, z=lambda t, s=s, k=k: 4 * s * pull(2 * t - .1 - .06 * k), y=lambda t, s=s, k=k: 6 * s * pull(2 * t - .16 - .06 * k))
for i, (bones, side, out) in enumerate(RAGS):
    for k, b in enumerate(bones):
        q = max(out[2], -.12 * (k == 0))
        a.turn(b, x=wave(3 + 2 * k, -.13 * k + .11 * i, 2, 7 * q + 1), z=wave(3 + k, -.13 * k + .3 * i, 2, 6 * side[2]))
for i, bones in enumerate(LOOSE):
    for k, b in enumerate(bones):
        a.turn(b, x=wave(5 + 2 * k, -.15 * k + .2 * i, 2, 6 - 12 * k), z=wave(5 + 3 * k, -.15 * k + .3 * i))
reach(a, 'eyes', [(lambda t: .35 + .3 * pull(2 * t - .1), [(-.75, .6, .2), (-.7, .7, -.3), (-.65, .1, -.8), (-.5, -.1, -.9), (-.5, .35, -.8)])], .12)
reach(a, 'skull', [(lambda t: .4 + .3 * pull(2 * t - .1), [(-1, .1, .2), (-.8, 0, -.6), (-.5, .1, -.9), (-.4, .2, -.9), (-.4, .7, -.5)])], .12)
reach(a, 'maw', [(lambda t: .85 + .15 * pull(2 * t - .1), [(1, 0, .5), (1, .05, -.1), (.95, .15, -.4), (.8, .4, 0), (-.35, .8, .35)])], .12)
bind(a)
drag(a, lambda s, t, start: lying(s, t, start, sway=3, pull=9 + 1.5 * math.sin(4 * math.pi * t), lift=1.4))

# in the air: nothing to drag, everything trails and gropes for a hold
a = f.anim('air', 1.8, keys=20)
a.move('hook', y=wave(1, 0, 1, 2)).turn('hook', z=wave(3)).turn('chest', x=wave(3, .1, 1, -11), z=wave(3, -.1)).turn('waist', x=wave(3, 0, 1, -6)).turn('hips', x=wave(4, -.1, 1, -8), y=wave(5, .1))
a.turn('neck', x=8).turn('head', x=wave(4, 0, 1, 12), z=wave(6, .2)).turn('jaw', x=wave(4, 0, 2, -8))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=wave(6, .2 + .25 * s, 1, -10), z=wave(5 * s, .1, 1, 20 * s)).turn('fore_' + n, x=wave(6, .1 + .25 * s, 1, 6), z=-10 * s).turn('hand_' + n, x=wave(9, 0, 1, -6))
    a.turn('leg_' + n, x=wave(9, .25 * s, 1, -10), z=3 * s).turn('shin_' + n, x=wave(9, .25 * s - .15, 1, -12)).turn('foot_' + n, x=wave(8, .25 * s - .3))
    a.turn('wing_' + n, y=wave(9 * s, .3, 1, 8 * s), z=wave(12 * s, 0, 1, 6 * s))
    for k, b in enumerate(('span_', 'span2_', 'span3_')):
        if b + n in f.bones:
            a.turn(b + n, z=wave(12 * s, -.14 - .05 * k, 1, 3 * s), y=wave(6 * s, .1 - .05 * k))
for i, (bones, side, out) in enumerate(RAGS):
    for k, b in enumerate(bones):
        a.turn(b, x=wave(6 + 4 * k, -.18 * k + .09 * i, 2, 9 + 8 * max(out[2], 0)), z=wave(5, -.18 * k + .2 * i, 2, 6 * side[2]))
for i, bones in enumerate(LOOSE):
    for k, b in enumerate(bones):
        a.turn(b, x=wave(14, -.15 * k + .2 * i, 2, -28), z=wave(12, -.15 * k + .3 * i, 2))
one = lambda t: 1.
reach(a, 'eyes', [(one, [(-.75, .6, .3), (-.9, .5, -.2), (-1, .1, -.3), (-.9, .3, -.3), (-.7, .8, -.3)])], .3)
reach(a, 'skull', [(one, [(-1, -.15, .5), (-1, -.45, 0), (-.8, -.3, -.6), (-.7, .1, -.6), (-.6, .8, -.3)])], .3)
reach(a, 'maw', [(one, [(1, .3, .5), (1, .1, 0), (.75, .1, -.6), (.7, .4, -.6), (.5, .3, -.9)])], .3)
bind(a)


def dangling(s, t, start):
    """Free of the ground: the chain hangs and swings, each link a little later than the one above."""
    pts = [start]
    for k in range(60):
        w = 2 * math.pi * (t - .012 * k)
        pts.append(pts[-1] + unit((s * .16 + .22 * math.sin(w) * k / 60, -1, .22 + .5 * k / 60 + .22 * math.cos(w + .6) * k / 60)))
    return pts


drag(a, dangling)

# attack: it cramps, the bandages burst, three arms strike past it, and the chains tear them back
a = f.anim('attack', .5, loop=False, keys=25)
beat = lambda cramp, burst, back=0.: [(0, 0), (.2, cramp), (.42, burst), (.6, burst * .95), (.8, back), (1, 0)]
jerk = ease([(0, 0), (.42, 0), (.47, -2.5), (.55, 1), (.62, 0), (1, 0)])  # the chains run out
a.move('hook', z=beat(1.5, -6, 1), y=beat(-1, 1.5, -.6))
a.turn('chest', x=both(ease(beat(-14, 12, -8)), jerk), y=beat(-4, 5)).turn('waist', x=beat(-10, 8, -4)).turn('hips', x=beat(-6, 10, -6))
a.turn('neck', x=beat(-12, -4, -4)).turn('head', x=beat(-12, 0, -6), z=beat(6, -8, 4)).turn('jaw', x=beat(7, -17)).move('jaw', y=beat(1, -1.6))
a.size('ribs', x=[(0, 1), (.2, .95), (.42, 1.07), (.6, 1.06), (1, 1)], z=[(0, 1), (.2, .93), (.42, 1.12), (.6, 1.1), (1, 1)])
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=beat(14, -30, 6), z=beat(-9 * s, 27 * s, -3 * s)).turn('fore_' + n, x=beat(30, -6, 8)).turn('hand_' + n, x=beat(16, -12))
    a.turn('leg_' + n, x=beat(16, -16, 6)).turn('shin_' + n, x=beat(-24, -12, -4)).turn('foot_' + n, x=beat(-6, -14))
    a.turn('wing_' + n, y=beat(14 * s, -14 * s, 5 * s), z=beat(-6 * s, 10 * s, -3 * s))
    for k, b in enumerate(('span_', 'span2_', 'span3_')):
        if b + n in f.bones:
            a.turn(b + n, y=beat(10 * s, -14 * s, 6 * s), z=beat(-8 * s, 12 * s, -4 * s))
for i, (bones, side, out) in enumerate(RAGS):
    for k, b in enumerate(bones):
        a.turn(b, x=beat(-3, 10 + 6 * k, -4), z=beat(0, 5 * side[2]))
for i, bones in enumerate(LOOSE):
    for k, b in enumerate(bones):
        a.turn(b, x=beat(8, -12, 8))
CURLED = dict(eyes=[(-.5, .6, .7), (-.4, .8, .5), (-.6, .5, .3), (-.7, .1, -.2), (-.7, .6, -.3)],
              skull=[(-.7, -.4, .8), (-.8, -.1, .5), (-.6, .5, .1), (-.3, .4, -.7), (-.3, .9, -.2)],
              maw=[(.7, -.1, .8), (.7, .4, .5), (.4, .8, -.1), (.2, .3, -.8), (.4, .3, -.8)])
STRUCK = dict(eyes=[(-.75, .85, .1), (-.2, .3, -1), (.05, 0, -1), (.05, -.12, -1), (-.15, .9, -.3)],
              skull=[(-.95, -.25, -.4), (-.05, -.1, -1), (.05, .05, -1), (.05, .1, -1), (-.1, .95, -.25)],
              maw=[(1, -.1, -.3), (-.1, 0, -1), (-.8, .2, -1), (-.55, .25, -1), (-.2, .15, -1)])
HIT = dict(eyes=.36, skull=.4, maw=.44)
for name in BOUND:
    reach(a, name, [(ease([(0, 0), (.2, 1), (.34, 0), (1, 0)]), CURLED[name]), (ease([(0, 0), (.2, 0), (HIT[name], 1), (.62, 1), (.82, -.12), (1, 0)]), STRUCK[name])], 0)
    for k in range(4):
        a.turn(f'{name}_flap{k}', x=beat(26, -44, 12))
a.size('palm_maw', *[[(0, 1), (.2, .9), (.42, 1.25), (.6, 1.22), (.8, 1), (1, 1)]] * 3)
a.turn('bite', x=beat(12, -48)).turn('tongue', x=beat(0, 16))
for s, n in ((-1, 'upper'), (1, 'lower')):
    a.turn(n, x=beat(-20 * s, 20 * s, -22 * s))
bind(a)
drag(a, lambda s, t, start: lying(s, t, start, lift=1.2 * math.sin(math.pi * t)))

# appear: a bound corpse falls into its noose, the branches break out of its back, then what is inside
a = f.anim('appear', 1.3, loop=False, keys=26)
a.move('hook', y=[(0, 9), (.22, -2.5), (.36, .8), (.5, 0), (1, 0)]).turn('hook', z=[(0, 0), (.3, 4), (.5, -3), (.7, 1.5), (1, 0)])
a.turn('chest', x=[(0, -16), (.2, -24), (.42, 12), (.62, -5), (1, 0)]).turn('waist', x=[(0, -8), (.42, 8), (.65, -3), (1, 0)]).turn('hips', x=[(0, -6), (.24, -12), (.46, 10), (.7, -3), (1, 0)])
a.turn('neck', x=[(0, -16), (.3, -22), (.5, 6), (1, 0)]).turn('head', x=[(0, -18), (.3, -22), (.5, 14), (.8, -3), (1, 0)]).turn('jaw', x=[(0, 14), (.34, 14), (.5, -12), (1, 0)])
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=[(0, 24), (.3, 30), (.5, -16), (.75, 4), (1, 0)], z=[(0, -14 * s), (.3, -16 * s), (.5, 10 * s), (1, 0)]).turn('fore_' + n, x=[(0, 60), (.3, 66), (.52, 0), (1, 0)], y=[(0, 30 * s), (.3, 30 * s), (.5, 0), (1, 0)])
    a.turn('leg_' + n, x=[(0, 8), (.28, 16), (.5, -12), (.75, 4), (1, 0)]).turn('shin_' + n, x=[(0, -10), (.32, -22), (.55, 6), (1, 0)])
    grown = [(0, .03), (.3, .03), (.5, 1.1), (.62, .97), (.75, 1), (1, 1)]
    a.size('wing_' + n, grown, grown, grown).turn('wing_' + n, y=[(0, 40 * s), (.3, 40 * s), (.52, -10 * s), (.75, 3 * s), (1, 0)])
    for k, b in enumerate(('span_', 'span2_', 'span3_')):
        if b + n in f.bones:
            a.turn(b + n, z=[(0, -50 * s), (.36, -50 * s), (.6, 9 * s), (.8, -3 * s), (1, 0)])
for name, at in (('eyes', .44), ('maw', .52), ('skull', .6)):
    grown = [(0, .03), (at, .03), (at + .16, 1.08), (at + .26, 1), (1, 1)]
    a.size(name + '0', grown, grown, grown).size(f'bind_{name}0', grown, grown, grown)
    reach(a, name, [(ease([(0, 1), (at, 1), (at + .2, 0), (1, 0)]), CURLED[name]), (ease([(0, 0), (at, 0), (at + .2, .8), (1, 0)]), OUTWARD[name])], 0)
bind(a)
drag(a, lying)

for name, b in f.bones.items():
    if name != 'base':
        b['at'] = b['at'] - UP * GROUND
        for c in b['cubes']:
            c['at'] = c['at'] - UP * GROUND
f.export()
