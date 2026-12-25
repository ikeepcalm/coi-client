"""Paragon: a being made of depictions of civilisations. Huge parchment scrolls wind round each other from the ground into a
tall hooded figure; its history is painted on them from stone circles up to glass towers, and small models stand out of it."""
import math
import random

import numpy as np

from kit import Canvas, Form, Mat, aim, degrees, ease, matrix, rgb, wave

PAPER = Mat(['#7a4a22', '#a87238', '#cf9c50', '#e9c077', '#f6d89a', '#fdebbd', '#fff8df'], contrast=.55, lit=.66, soft=.3)
LINING = Mat(['#2c170d', '#53301a', '#85562b', '#b98a4a', '#e2bd7c'], contrast=.45, glow=True, soft=.15, edge=0)
AGED = Mat(['#744016', '#a3692c', '#c98f42', '#e2b05c', '#efc67a', '#f8dc9c', '#ffefc4'], contrast=.45, lit=.66, soft=.3)
INNER = Mat(['#24140f', '#3a2217', '#553521', '#74502f', '#94703f', '#b08c52'], contrast=.8, lit=.4, soft=.4)
BRASS = Mat(['#5a2c0e', '#8a4d14', '#ba7a22', '#dfa336', '#f6ce60', '#fff0ae'], 'metal', lit=.58)
BLUE = Mat(['#14265a', '#1b3a7e', '#2752a0', '#3a6dbd', '#5a8dd4'], contrast=.5, lit=.5, soft=.3)
STONE = Mat(['#3f3a40', '#5d565a', '#7f7776', '#a29a92', '#c4bcab', '#ded8c4'], 'stone', veins=False, contrast=.7, lit=.6)
SAND = Mat(['#8f5522', '#bd7a30', '#dd9f48', '#f2c36c', '#fce29c'], contrast=.45, lit=.6)
THATCH = Mat(['#3f2812', '#6b4a22', '#8a6433', '#a37c45', '#b8935a'], 'fur', size=3, lit=.6)
MARBLE = Mat(['#7c7384', '#a69da6', '#cbc4bf', '#e8e2d4', '#fbf8ec'], contrast=.5, lit=.66)
WALL = Mat(['#4a3a30', '#6c5644', '#8f765b', '#b09776', '#cdb794'], contrast=.7, lit=.58)
SLATE = Mat(['#232b3d', '#35425a', '#4d5f7a', '#6d829b', '#93a8b9'], contrast=.6, lit=.55)
BRICK = Mat(['#3f1712', '#64251a', '#8b3a26', '#ad5535', '#c97850'], contrast=.7, lit=.55)
GLASS = Mat(['#4a78b8', '#6793cc', '#86acd8', '#a9c6e2', '#cfe5f4'], contrast=.6, lit=.56)
SMOKE = Mat(['#8f8478', '#b5aa9a', '#d8cfbd'], veil=.6, contrast=.6, edge=.5)

INK = dict(e='#a39a90', E='#57494a', k='#50301c', b='#83542c', n='#a9763f', t='#cb9b5c', y='#d99a2e', Y='#f6cf62', w='#fffbe6', s='#8da3b8', S='#4b6282', r='#c4603a',
           R='#8a3a26', o='#ff8a1e', O='#ffd36e', g='#8a9447', B='#2752a0', D='#6793cc', c='#9fd0f2', q='#bfe6ff', C='#e6f6ff')

f = Form('paragon', stride=2., look={'neck': .4, 'head': .6})

# ---------------------------------------------------------------- the pictures on the scrolls
ART = dict(  # one field each: at most 10 x 8, 'o' 'O' 'q' shine at night
    stone=['wwwwwwww', 'eeeeeeeE', '.eE..eE.', '.eE..eE.', '.eE..eE.', '.eE..eE.', '.eE..eE.', 'geEggeEg'],
    pyramid=['....w....', '...wYn...', '...YYn...', '..wYYnn..', '..YYYnn..', '.wYYYnnn.', '.YYYYnnn.', 'wYYYYnnnn'],
    temple=['....r....', '..rrrrR..', 'rrrrrrrrR', 'bwwwwwwwb', '.wkkwkkw.', '.wkkwkkw.', '.wkkwkkw.', 'bbbbbbbbb'],
    arches=['wwwwwwwwwE', 'eeeeeeeeeE', 'eEE.eEE.eE', 'eE..eE..eE', 'eE..eE..eE', 'eE..eE..eE', 'eE..eE..eE', 'eEggeEggeE'],
    town=['.r.....r.', 'rrR...rrR', 'btb.r.btb', 'bobrrRbob', 'btrrrRRtb', 'btbwwwbtb', 'btbwkwbtb', 'bkbwkwbkb'],
    church=['.S.....S.', 'sSS.S.sSS', 'sSSsSSsSS', 'bwbsSSbwb', 'bobsSSbob', 'bwbwOwbwb', 'bwbwkwbwb', 'bwbwkwbwb'],
    works=['tt..tt...', '.rR..rR..', '.rR..rR..', '.rR..rR.S', '.rR.SrRsS', 'rrrrrrrrR', 'roRoRoRoR', 'rrrrrrrrR'],
    glass=['...s.....', '...s...s.', '..DcD..s.', '..DqDDcD.', 'DcDcDDqD.', 'DqDcDDcDD', 'DcDcDDcDc', 'DcDcDDcDD'],
    # for the cloth on the shoulders
    minster=['....S....', '....S....', '.S.sSS.S.', '.S.sSS.S.', 'wbsSSSSwb', 'wkwwoowwk', 'wbwoOOowb', 'wkwwoowwk', 'wbwwkkwwb', 'wbwwkkwwb'],
    mill=['..tt.....', 'tt..tt...', '.rR..rR..', '.rR..rR..', '.rR..rR.S', '.rR.SrRsS', 'rrrrrrrrR', 'roOroOroR', 'roOroOroR', 'rrrrrrrrR'])


def strip(long, high, mat, seed=1, border=True):
    """Clean parchment with a white rim, a sepia line under it and, at its foot, the shadow of the winding below."""
    c = Canvas('front', long, high, random.Random(seed), mat.paint('front', long, high, random.Random(seed)))
    for x in range(long if border else 0):
        c.set(x, 0, '#fff3d0' if x % 7 else '#e6c98c')
        c.set(x, 1, '#7a4b26')
        c.set(x, high - 2, '#7a4b26')
        c.set(x, high - 1, mat.ramp[2])
    return c


# ---------------------------------------------------------------- where the scrolls run
WIDE, PITCH, FLARE = 13, 23, 12  # the winding above starts 11.5 higher; every sheet leans outwards at its upper edge
TAU = 2 * math.pi
_y = [0, 8, 16, 24, 29, 36, 42, 50]
girth = lambda y: float(np.interp(y, _y, [12, 11.4, 10.2, 9, 8.6, 8.8, 9, 8]))
wider = lambda y: float(np.interp(y, _y, [1, 1, 1, 1, 1.05, 1.12, 1.14, 1.14]))
flat = lambda y: float(np.interp(y, _y, [1, 1, 1, .95, .9, .86, .84, .82]))
soft = lambda k: (lambda k: k * k * (3 - 2 * k))(min(1., max(0., k)))


class Pose:
    """The shape of the whole trunk at one moment: every value is a function of the height."""
    side = back = lift = twist = staticmethod(lambda y: 0.)
    swell = staticmethod(lambda y, s: 0.)
    run = (0., 0.)      # how far each scroll has run along its way
    feet = (None, None)  # x, y, z of the two rolls on the ground
    ribbon = None  # in the air: for each scroll (from where on it is unwound, length of the ribbon, its direction by the way along it)

    def __init__(self, **change):
        self.__dict__.update(change)

    def spine(self, y):
        return np.array([self.side(y), y + self.lift(y), self.back(y)])

    def frame(self, y):
        up = self.spine(y + .5) - self.spine(y - .5)
        up /= np.linalg.norm(up)
        m = matrix((0, self.twist(y), 0))
        z = m[:, 2] - (m[:, 2] @ up) * up
        z /= np.linalg.norm(z)
        return np.stack([np.cross(up, z), up, z], 1)

    def place(self, y, angle, r):
        return self.spine(y) + self.frame(y) @ np.array([r * wider(y) * math.sin(angle), 0, -r * flat(y) * math.cos(angle)])


REST = Pose()


class Scroll:
    """One scroll standing on its edge. It starts at the angle `start` (0 is the front, 90 the creature's right hand) and winds
    towards the creature's left; `rise`: height of its middle, `out`: distance added to the girth, both by the angle walked."""

    def __init__(self, k, start, rise, out):
        self.k, self.start, self.rise, self.out = k, math.radians(start), rise, out
        phi = np.linspace(-.6, 14, 3000)
        pts = np.array([REST.place(rise(p), self.start - p, girth(rise(p)) + out(p)) for p in phi])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        self.table = s - np.interp(0, phi, s), phi

    def at(self, degree):
        """Arc length where it has wound that far."""
        return float(np.interp(math.radians(degree), *self.table[::-1]))

    def spot(self, pose, s):
        phi = float(np.interp(s, *self.table))
        y = self.rise(phi)
        r = girth(y) + self.out(phi) + pose.swell(y, s)
        p = pose.place(y, self.start - phi, r)
        if pose.feet[self.k] is not None:
            share = soft(1 - max(phi, 0) / 1.6)
            begin = lambda shape: shape.place(y, self.start, girth(y) + self.out(0)) * [1, 0, 1]
            p = p + (np.array(pose.feet[self.k]) - FEET[self.k] - begin(pose) + begin(REST)) * share
        return p, y

    def leaf(self, pose, s):
        """Matrix (columns: x, y, z; z looks inwards) and middle of the piece at s."""
        s = s + pose.run[self.k]
        if pose.ribbon and s < pose.ribbon[self.k][0]:
            return self.loose(pose, s)
        p, y = self.spot(pose, s)
        d = self.spot(pose, s + 1.5)[0] - self.spot(pose, s - 1.5)[0]
        d /= np.linalg.norm(d)
        up = pose.frame(y)[:, 1]
        up = up - (up @ d) * d
        up /= np.linalg.norm(up)
        lean = math.radians(FLARE) * soft(s / 14)
        up = up * math.cos(lean) - np.cross(-d, up) * math.sin(lean)
        return np.stack([-d, up, np.cross(-d, up)], 1), p

    def loose(self, pose, s):
        """The unwound part streams away from the last winding: it turns over within 20 units and then lies flat on the wind."""
        begin, long, way = pose.ribbon[self.k]
        far = min(begin - s, long)
        first, p = self.leaf(pose, begin - pose.run[self.k])
        m = first
        for i in range(max(1, math.ceil(far))):
            g = way(i + .5)
            y = np.array([-1., 0, 0]) - -g[0] * g
            y /= np.linalg.norm(y)
            k = soft((i + .5) / 20)
            u, _, v = np.linalg.svd((1 - k) * first + k * np.stack([g, y, np.cross(g, y)], 1))
            m = u @ v
            p = p + m[:, 0] * min(1, far - i)
        return m, p


def climb(p):
    """Flat for a short way at the side, where the roll stands, then steadily up, right across the front."""
    return WIDE / 2 + PITCH / TAU * .2 * math.log1p(math.exp((p - .5) / .2))


off = lambda p: 4.6 * max(0, 1 - p / 1.15) ** 1.6  # the roll stands off the hip, a loose end in the outline
A, B = SCROLLS = [Scroll(0, 100, climb, off), Scroll(1, 280, climb, off)]
# what is painted where: degrees wound, picture, width of its field
FIELDS = [[(36, None, 10), (82, 'stone', 8), (133, 'stone', 8), (192, 'pyramid', 10), (253, 'arches', 10), (318, 'temple', 10), (390, None, 10), (480, 'town', 11), (552, 'church', 10)],
          [(36, None, 10), (90, 'stone', 8), (146, 'pyramid', 10), (208, 'arches', 10), (278, 'temple', 11), (347, 'town', 10), (420, 'church', 10), (495, 'works', 10), (568, 'glass', 10)]]
f.bone('root')
QUARTER = {'root': np.eye(3), 'quarter': matrix((0, 90, 0))}  # pieces that look sideways hang on a turned bone: their own angles stay far from the pole
f.bone('quarter', 'root', (0, 0, 0), (0, 90, 0))
leaves = [[], []]


def field(name, w, mat, seed):
    """A picture on calm parchment between two sepia lines; the stones stand in one long field."""
    c = strip(w, WIDE, mat.but(contrast=.25, lit=.8), seed)
    for x in (0, w - 1) if name != 'stone' else ():
        c.rect(x, 2, 1, WIDE - 4, '#b9854a')
    if name:
        rows = ART[name]
        c.art(rows, INK, (w - len(rows[0])) // 2, WIDE - 3 - len(rows), glow='oOq')
    return c


def paper(K, s, w, picture, deep=0.):
    """One stiff piece of a scroll."""
    m, p = K.leaf(REST, s)
    hub = 'quarter' if abs(degrees(m)[1]) > 45 else 'root'
    p = QUARTER[hub].T @ p
    b = f.bone(f'leaf{K.k}_{len(leaves[K.k])}', hub, p, degrees(QUARTER[hub].T @ m))

    def draw(face, c):
        if face == 'front':
            c.px[:], c.lit[:] = picture.px, picture.lit
        elif face in ('right', 'left'):
            c.px[:] = picture.px[:, 1 if face == 'right' else -2][:, None]
        if face in ('front', 'right', 'left'):  # it goes down behind the winding below, into its shadow
            for k, dim in enumerate((.3, .5, .82)):
                c.px[c.h - 1 - k, :, :3] = (c.px[c.h - 1 - k, :, :3] * [dim, dim * dim ** .2, dim * dim ** .4]).astype(np.uint8)
    f.box(b, p + [0, 0, deep], (w, WIDE, 1), (PAPER, AGED)[K.k], back=INNER, draw=draw)
    leaves[K.k].append((b, s))


for K in SCROLLS:
    mat, end = (PAPER, AGED)[K.k], 0.
    for n, (degree, name, w) in enumerate(FIELDS[K.k]):
        s = K.at(degree)
        gap = s - w / 2 - end
        parts = max(1, math.ceil(gap / 5.5))
        for i in range(parts):  # plain paper between two pictures, a little deeper
            w1 = math.ceil(gap / parts) + 2
            paper(K, end + gap * (i + .5) / parts, w1, strip(w1, WIDE, mat, 50 + n), .3 + .06 * (i % 2))
        paper(K, s, w + 1, field(name, w + 1, mat, n))
        end = s + w / 2


# ---------------------------------------------------------------- rolls
def spiral(c, mat=PAPER, line='#a8713a'):
    """The end of a rolled up scroll."""
    y, x = np.mgrid[0:c.h, 0:c.w] + .5
    dx, dy = x - c.w / 2, y - c.h / 2
    r = np.maximum(np.hypot(dx, dy), (np.abs(dx) + np.abs(dy)) * .72)
    c.fill(mat, np.maximum(np.maximum(abs(dx), abs(dy)), (abs(dx) + abs(dy) + 1) * .707) <= c.w / 2 + .35)
    if c.w == 7:
        c.art(['..kkk..', '.k...k.', '.k.k..k', '.k..k.k', '..kk..k', '.....k.', '...kk..'], dict(k=line))
    else:
        dark = ((np.hypot(dx, dy) / 2.2 + np.arctan2(dy, dx) / TAU) % 1 < .42) & (r <= c.w / 2 - .6)
        c.px[dark] = (*rgb(line), 255)


def tube(bone, at, r, long, mat=PAPER, picture=None, turn=(0, 0, 0), ends=True, grow=.03, **more):
    """A roll of eight sides along +y (before `turn`). `picture`: a canvas of 8 x `sides(r)` pixels that is laid round it.
    `ends`: closed by the spiral of the rolled sheet, 'dark' where they lie in a joint."""
    at, w = np.array(at, float), sides(r)
    for i in range(4):
        def draw(face, c, i=i):
            if picture:
                x = (i + 4 * (face == 'back')) * w
                c.px[:], c.lit[:] = picture.px[:, x:x + w], picture.lit[:, x:x + w]
        f.box(bone, at, (w, long, round(2 * r)), mat, turn=degrees(matrix(turn) @ matrix((0, 45 * i, 0))), only='front back', draw=draw, grow=grow, **more)
    for s in (1, -1) if ends else ():
        f.box(bone, at + matrix(turn) @ [0, s * (long / 2 + .02), 0], (round(2 * r), 0, round(2 * r)), {}, turn=turn, draw=lambda face, c: spiral(c, *(mat,) if ends is True else (INNER, '#2a1810')))


sides = lambda r: max(2, round(.828 * r))


def roll(bone, at, r, long, mat=PAPER, picture=None, rod=3, knob=3, ends=(1, -1)):
    """A rolled up scroll standing along +y of its bone, on a brass rod with knobs."""
    at = np.array(at, float)
    tube(bone, at, r, long, mat, picture)
    for s in ends:
        f.box(bone, at + [0, s * (long / 2 + rod / 2), 0], (2, rod, 2), BRASS, turn=(0, 45, 0))
        f.box(bone, at + [0, s * (long / 2 + rod), 0], (knob, 2, knob), BRASS.but(lit=.65))
        f.box(bone, at + [0, s * (long / 2 + rod + 1.4), 0], (knob - 1, 1, knob - 1), BRASS.but(lit=.75))


def wound(r, long, pitch=0, mat=PAPER, seed=1, inks=('#a8713a', '#d9a95e', '#fff6d8')):
    """The picture round a tube: borders or, with `pitch`, the edge of the sheet going round in a spiral."""
    w = sides(r) * 8
    c = strip(w, long, mat, seed, border=not pitch)
    for x in range(w if pitch else 0):
        for y in range(-1, long // pitch + 1):
            v = round(y * pitch + pitch * x / w)
            if 0 <= v < long:
                for y1, ink in zip((v, v - 1, v + 1), inks):
                    c.set(x, y1, ink)
    return c


FEET = []
for K, n in ((A, 'r'), (B, 'l')):
    p = K.spot(REST, -1.5)[0] * [1, 0, 1]
    f.bone('foot_' + n, 'root', p)
    f.bone('reel_' + n, 'foot_' + n, p)
    roll('reel_' + n, p + [0, WIDE / 2 + .1, 0], 3.5, WIDE, (PAPER, AGED)[K.k], wound(3.5, WIDE, mat=(PAPER, AGED)[K.k], seed=11), rod=2, ends=(1,))
    FEET.append(p)

# ---------------------------------------------------------------- the core: older windings deep in the shadow between the sheets
DEEP = INNER.but(lit=.34, contrast=.5)
for name, lo, hi, r in (('hips', 0, 18, 8.5), ('waist', 15, 34, 6)):
    mid = (0, (lo + hi) / 2, 0)
    f.bone(name, 'root', mid)
    rings = wound(r, hi - lo, pitch=6, mat=DEEP, inks=('#8a6136', '#4a2d1a', '#5f3f25'))
    tube(name, mid, r, hi - lo, DEEP, rings, ends=False)
f.bone('chest', 'root', (0, 39, 0))
f.box('chest', (0, 39, 0), (13, 14, 10), AGED.but(lit=.5), top=INNER)

# shoulders: one sheet laid over the neck and over a roll on each side; its ends hang down outside the arms
for s, n, name in ((1, 'r', 'minster'), (-1, 'l', 'mill')):
    f.bone('volute_' + n, 'chest', (s * 12.4, 43, 0))
    f.bone('spin_' + n, 'volute_' + n, (s * 12.4, 43, 0), (90, 0, 0))
    roll('spin_' + n, (s * 12.4, 43, 0), 3.5, 10, PAPER, wound(3.5, 10, seed=12), rod=1, ends=(1,))
    CLOTH = strip(31, 11, PAPER, 30 + s)  # runs along the sheet; turned by a quarter for its pieces
    CLOTH = Canvas('front', 11, 31, random.Random(1), np.rot90(CLOTH.px, -1).copy())
    CLOTH.art(ART[name], INK, 1, 16, glow='oO')
    CLOTH.rect(1, 28, 9, 1, '#7a4b26')

    def cut(top):
        def draw(face, c):
            if face in ('front', 'back'):
                part = slice(top, top + c.h)
                c.px[:], c.lit[:] = CLOTH.px[part], CLOTH.lit[part]
        return draw
    way = [np.array(p, float) * [s, 1, 1] for p in ((4, 48.8, .5), (11.6, 47.6, .5), (16.4, 45, .3), (18.9, 39.4, 0), (20.9, 33.8, 0), (20.5, 29.9, 0))]
    f.beam('chest', way[1], way[0], 11, 1, PAPER, side=(0, 0, 1), extra=1, draw=cut(0))
    f.beam('chest', way[2], way[1], 11, 1, PAPER, side=(0, 0, 1), extra=1, draw=cut(8))
    f.bone('cloth_' + n, 'chest', way[2], (0, s * 22, 0))
    f.beam('cloth_' + n, way[3], way[2], 11, 1, PAPER, side=(0, 0, 1), extra=1, draw=cut(14))
    f.bone('hem_' + n, 'cloth_' + n, way[3])
    f.beam('hem_' + n, way[4], way[3], 11, 1, PAPER, side=(0, 0, 1), extra=.6, grow=.04, draw=cut(20))
    f.bone('fringe_' + n, 'hem_' + n, way[4])  # the end of the sheet curls in again, on a thin brass rod
    f.beam('fringe_' + n, way[5], way[4], 11, 1, PAPER, side=(0, 0, 1), extra=.6, draw=cut(26))
    f.beam('fringe_' + n, way[5] + [0, 0, -6.5], way[5] + [0, 0, 6.5], 1, 1, BRASS.but(lit=.7), grow=.12)

# ---------------------------------------------------------------- head: a hood like a pointed arch, a calm light in it
f.bone('neck', 'chest', (0, 45, 0))
f.bone('head', 'neck', (0, 48, 0))
#        points of the arch from the hem to the ridge; the brim, the widest place, the nape
HOOD = [[(.6, 36.6, -9.6), (5.4, 42.6, -9), (8, 48.6, -8.4), (7.8, 54.4, -8.6), (4.9, 59.6, -9.4), (0, 63.2, -10.6)],
        [(6.4, 39.4, -2.6), (8.5, 43.8, -1), (9, 49, 0), (8.4, 55, 0), (5.2, 60.2, -.4), (0, 64.2, -1)],
        [(3.6, 41, 9), (4, 44.8, 9.4), (4, 48.8, 9.8), (3.4, 52.4, 9.6), (2, 55, 9.3), (0, 56.8, 9)]]


def pane(bone, corners, middle, draw):
    """A sheet cut exactly to four corners: a, b along its width, c above a, d above b. `draw(inside, canvas, spots)`: inside is
    towards `middle`; spots: for every pixel its height over the lower edge and its place in the model."""
    a, b, c, d = (np.array(p, float) for p in corners)
    x, y = (b + d - a - c) / 2, (c + d - a - b) / 2
    y /= np.linalg.norm(y)
    x -= (x @ y) * y
    x /= np.linalg.norm(x)
    z, at = np.cross(x, y), (a + b + c + d) / 4
    pts = [((p - at) @ x, (p - at) @ y) for p in (a, b, d, c)]
    w, h = (2 * math.ceil(max(abs(p[k]) for p in pts) + .4) for k in (0, 1))
    within = 'front' if z @ (at - middle) > 0 else 'back'

    def cut(face, c):
        i, j = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
        u, v = (w / 2 - i if face == 'front' else i - w / 2), h / 2 - j
        draw(face == within, c, (v - min(p[1] for p in pts), at + u[..., None] * x + v[..., None] * y))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            c.px[((x1 - x0) * (v - y0) - (y1 - y0) * (u - x0)) / math.hypot(x1 - x0, y1 - y0) < -.55] = 0
    f.box(bone, at, (w, h, 1), PAPER.but(contrast=.3, edge=0), turn=degrees(np.stack([x, y, z], 1)), only='front back', draw=cut)


def city(w, h, towers, seed):
    """Glass towers in blueprint blue on parchment."""
    c = Canvas('front', w, h, random.Random(seed), PAPER.but(contrast=.3).paint('front', w, h, random.Random(seed)))
    for x, wide, high, tone in towers:
        body, line = (('#6793cc', '#cfe5f4'), ('#a9c6e2', '#e6f2f6'), ('#4a78b8', '#b4d4ee'))[tone]
        c.rect(x, h - high, wide, high, body)
        for y in range(h - high + 1, h, 2):
            c.rect(x + 1, y, wide - 2, 1, line)
        c.set(x + wide // 2, h - high - 1, body)
        c.set(x + wide // 2, h - high - 2, body)
    return c


SKYLINE = city(13, 40, [(1, 4, 12, 1), (9, 4, 10, 1), (5, 4, 17, 0), (3, 3, 8, 2), (8, 2, 13, 2)], 2)
for s in (1, -1):
    m = np.array([s, 1, 1])
    for i, (front, rear) in enumerate(zip(HOOD, HOOD[1:])):
        done = 0
        for j in range(5):
            quad = [p * m for p in (np.array(front[j]), rear[j], front[j + 1], rear[j + 1])]

            def draw(inside, c, spots, i=i, low=done):
                if inside:
                    c.fill(LINING.but(lit=(.36, .6)[i]))
                elif i:  # the skyline runs on over all sheets of the rear row
                    y, x = 39 - (low + spots[0]).astype(int).clip(0, 39), (spots[1][..., 2] + 2).astype(int).clip(0, 12)
                    c.px[:] = SKYLINE.px[y, x]
                else:
                    c.px[abs(spots[1][..., 2] + 6) < .55, :3] = rgb('#a8713a')
            pane('head', quad, (0, 50, 0), draw)
            done += np.linalg.norm((quad[2] + quad[3] - quad[0] - quad[1]) / 2)
    for k, (a, b) in enumerate(zip(HOOD[0], HOOD[0][1:])):
        f.beam('head', a * m, b * m, 2, 2, PAPER.but(lit=.8), side=(0, 0, 1), extra=1, grow=.05 * (k % 2), draw=lambda face, c: c.rect(c.w // 2, 0, 1, c.h, '#c9954e') if face in ('front', 'right', 'left') else None)
    for k, (a, b) in enumerate(zip(HOOD[1], HOOD[1][1:])):  # one rib over the joint of the two rows
        f.beam('head', a * m, b * m, 2, 2, PAPER.but(lit=.84, contrast=.3), side=(0, 0, 1), extra=1, grow=.05 * (k % 2))
for a, b in zip([(0, 63.4, -11.4), (0, 64.6, -1), (0, 57.2, 9)], [(0, 64.6, -1), (0, 57.2, 9), (0, 54, 10)]):
    f.beam('head', a, b, 2, 2, PAPER.but(lit=.84, contrast=.3), extra=.6)
for s in (-1, 1):  # the collar: two sheets crossed over the throat, the light of the head falls on their inner edges
    f.beam('neck', (-s * .5, 38.6, -8.5 - .5 * (s > 0)), (-s * 6.7, 47.4, -7.4 - .5 * (s > 0)), 8, 1, PAPER.but(lit=.7), extra=0,
           draw=lambda face, c, s=s: face == 'front' and [c.rect(x, 0, 1, c.h, '#a8713a') for x in (1, c.w - 2)] and c.rect(0 if s > 0 else c.w - 1, 0, 1, c.h - 4, '#ffe6a0', glow=True))


def nape(face, c):
    if face == 'back':
        c.px[:] = SKYLINE.px[40 - c.h:40, 3:3 + c.w]
    else:
        c.fill(LINING.but(lit=.6))
    for y in range(c.h):
        for x in range(c.w):
            if abs(x + .5 - c.w / 2) > float(np.interp(y + .5, [0, 2, 5, 8, 16], [.6, 2.4, 3.8, 4.4, 4])):
                c.set(x, y, None)


f.box('head', (0, 48.9, 9.4), (8, 16, 1), PAPER, only='front back', draw=nape)
GLOW = Mat(['#ffe6a0', '#fff1c4', '#fffae6'], glow=True, edge=0, contrast=.1, soft=0, lit=.75)
HALO = Mat(['#ffb84a', '#ffcf72', '#ffe39c'], glow=True, veil=.3, edge=0, contrast=.3, lit=.6)
f.bone('light', 'head', (0, 52.5, -2.5))
for r, h in ((3.6, 5), (3, 7), (2, 9)):
    tube('light', (0, 52.5, -2.5), r, h, GLOW, ends=False)
    f.box('light', (0, 52.5, -2.5), (round(r * 1.4), h, round(r * 1.4)), GLOW, only='top bottom', grow=.04)
for r, h in ((5, 7), (4, 11)):
    tube('light', (0, 52.5, -2.5), r, h, HALO, ends=False)

# ---------------------------------------------------------------- arms: rolls of paper, a long scroll runs out of each cuff
PLATES = dict(
    hut=['...yy...', '..yYyn..', '.yYyyyn.', '..wkkt..', '..wkkt..'], stones=['.ssssss.', '.wwwwwS.', '..wS.wS.', '..wS.wS.', '..wS.wS.'],
    pyramid=['...w....', '..wYn...', '..wYnn..', '.wYYnnn.', 'wYYYnnnn'], temple=['...rr...', '.rrrrrr.', '.w.ww.w.', '.w.ww.w.', '.wwwwww.'],
    town=['.r....r.', 'rRr..rRr', '.o.ww.o.', '.wwkkwn.', '.wwkkwn.'], church=['...S....', '..sSS...', '.wsoSwn.', '.wwOwwn.', '.wkwkwn.'],
    works=['.R..R...', '.R..R..S', 'rrrrrrrr', 'roroRoRo', 'rrrrrrrR'], ship=['..cCCc..', '.cCCCCcc', '..cccc.c', '...qq...', '........'],
    sky=['..C...C.', '..C..CC.', '.CqC.Cq.', '.cCc.Cc.', '.CqCCCcC'])


def register(i, face, c):
    """One field of the long scroll on an arm; the last ones are blueprints."""
    if face in ('front', 'back'):
        blue = i > 6
        if blue:
            c.fill(BLUE)
        for x in (0, c.w - 1):
            c.rect(x, 0, 1, c.h, '#9fd0f2' if blue else '#7a4b26')
        c.art(list(PLATES.values())[i], INK, 1, 1, glow='oOq')
        c.rect(1, c.h - 1, c.w - 2, 1, '#5a8dd4' if blue else '#c08a45')


for s, n in ((1, 'r'), (-1, 'l')):
    sh, el, wr = np.array([s * 13.4, 41, 0]), np.array([s * 16, 29.6, 2]), np.array([s * 18.8, 23.6, -6])
    f.bone('arm_' + n, 'chest', sh)
    axis = (sh - el) / np.linalg.norm(sh - el)
    tube('arm_' + n, (sh + el) / 2 - axis * .5, 3.5, 14, PAPER, wound(3.5, 14, pitch=11, seed=20 + s), turn=aim(sh - el), ends='dark')
    f.bone('fore_' + n, 'arm_' + n, el)
    axis, M = (el - wr) / np.linalg.norm(el - wr), matrix(aim(el - wr))
    tube('fore_' + n, el - axis * 4, 3, 11, PAPER, wound(3, 11, pitch=9, seed=24 + s), turn=aim(el - wr), ends='dark')
    for i in range(7):  # the open cuff: a flared sheet round the wrist; it grows longer on its way to the long scroll below
        around, long = s * (-135 + 45 * i), (7, 7, 8, 8, 9, 10, 11)[i]
        q = M @ matrix((0, -around, 0)) @ matrix((15, 0, 0))
        f.box('fore_' + n, wr + M @ matrix((0, -around, 0)) @ [0, 7, -3.1] + q @ [0, -long / 2, 0], (5, long, 1), PAPER, turn=degrees(q), back=INNER.but(lit=.6), grow=.02 * (i % 2),
              draw=lambda face, c: face == 'front' and (c.rect(0, c.h - 2, c.w, 1, '#a8713a'), c.rect(0, c.h - 1, c.w, 1, '#fff3d0')))
    f.bone('hand_' + n, 'fore_' + n, wr, (34, 0, 0))
    f.box('hand_' + n, wr + [0, -1.4, 0], (3, 4, 4), PAPER)
    for i, z in enumerate((-2.1, -.7, .7, 2.1)):  # fingers: thin rolls of paper, curled
        k = wr + [s * .6, -3.2, z]
        f.beam('hand_' + n, k, k + [s * .5, -2.6 - (i in (1, 2)) * .5, z * .1], 1, 1, PAPER.but(lit=.75), grow=.1, extra=.4)
        f.beam('hand_' + n, k + [s * .5, -2.6 - (i in (1, 2)) * .5, z * .1], k + [-s * 1.1, -4.8 - (i in (1, 2)) * .5, z * .1], 1, 1, PAPER.but(lit=.62), extra=.3)
    f.beam('hand_' + n, wr + [-s * 1, -1.6, -2], wr + [-s * 2.4, -4, -3], 1, 1, PAPER.but(lit=.75), grow=.1, extra=.4)
    f.item('right' if s == 1 else 'left', 'hand_' + n, wr + [-s * .4, -5, 0], (-30, 0, 0), size=1.2)
    TRAIL = [(-14, s * 20, s * 9), (-18, 0, 7 * s), (-22, 0, 5 * s), (-24, 0, 0), (-20, 0, 0), (-12, 0, 0), (4, 0, 0), (18, 0, 0), (24, 0, 0)]
    LOOSE = wr + M @ [0, -1.5, 5]  # where the hem of the cuff runs on
    ends = f.chain('trail_' + n, 'fore_' + n, LOOSE, [((0, -6, 0), t) for t in TRAIL], lambda i, b, at, step: f.box(f.bone(f'page_{n}{i}', b, at), at + step / 2 + [0, 0, .06 * (i % 2)], (10, 7, 1), PAPER, draw=lambda face, c: register(i, face, c)))
    p = f.bones[ends[-1]]['at'] + [0, -7, 0]
    f.bone('tip_' + n, ends[-1], p, (0, 0, 90))
    tube('tip_' + n, p, 2, 10, PAPER, wound(2, 10, seed=40 + s))
    f.box('tip_' + n, p, (1, 15, 1), BRASS)
    for e in (1, -1):
        f.box('tip_' + n, p + [0, e * 7.4, 0], (2, 2, 2), BRASS.but(lit=.7), grow=.2)

# ---------------------------------------------------------------- the models that stand out of the scrolls


def model(name, parent, at, turn, parts):
    """A small building on a bone of its own whose pivot is the middle of its floor; its front looks along -z."""
    f.bone(name, parent, at, turn)
    for part in parts:
        if part is None:
            straw(name, at)
            continue
        middle, size, skin, *more = part
        f.box(name, np.array(at) + middle, size, skin, **(more[0] if more else {}))
    return name


def stand(name, K, degree, up, out, parts):
    """Set a model upright on a scroll: `up` from the middle line, `out` in front of the sheet."""
    s = K.at(degree)
    b, at = min(leaves[K.k], key=lambda l: abs(l[1] - s))
    m = QUARTER[f.bones[b]['parent']] @ matrix(f.bones[b]['turn'])
    n = -m[:, 2]
    return model(name, b, f.bones[b]['at'] + [at - s, up, -out], degrees(m.T @ matrix((0, -math.degrees(math.atan2(n[0], -n[2])), 0))), parts)


def windows(colour, rows, step=2, first=1, glow=True, faces=('front', 'right', 'left', 'back')):
    return lambda face, c: [c.set(x, y, colour, glow) for y in rows for x in range(first, c.w - 1, step)] if face in faces else None


def door(face, c):
    if face == 'front':
        c.rect(c.w // 2 - (c.w % 2 == 0), c.h - 2, 2 - c.w % 2, 2, '#3a1f10')


def hut():
    """Round: two crossed boxes under a steep cone of six cut sheets of straw."""
    out = [((0, 1.5, 0), (5, 3, 5), WALL.but(lit=.5), dict(turn=(0, a, 0), grow=a / 900, draw=door if not a else None)) for a in (0, 45)]
    return out + [None]


def straw(name, at):
    """The cone of a hut on a bone that has its walls."""
    def side(c):
        c.shape([(3, 0), (4, 0), (7, 8), (0, 8)], THATCH.but(lit=.62))
        for x in range(0, 7, 2):
            for y in range(1 + x % 4, 8):
                if c.px[y, x, 3]:
                    c.set(x, y, '#6b4a22')
        for x in range(7):
            c.set(x, 7, '#4a3016' if x % 2 else '#8a6433')
    for k in range(6):
        q = matrix((0, 60 * k, 0)) @ matrix((33, 0, 0))
        f.sheet(name, np.array(at) + [0, 9.4, 0] + q @ [0, -4, 0], (7, 8), side, turn=degrees(q))


def stones():
    return [((dx, 2.5, 0), (2, 5, 2), STONE) for dx in (-2, 2)] + [((0, 5.6, 0), (7, 2, 2), STONE.but(lit=.7), dict(grow=.1))]


def pyramid():
    return [((0, .8 + 1.9 * i, 0), (8 - 3 * i, 2, 8 - 3 * i), SAND.but(lit=.55 + .05 * i), dict(grow=.04 * (2 - i))) for i in range(3)]


def temple(columns=(-3.5, -1.2, 1.2, 3.5)):
    out = [((0, .5, 0), (9, 1, 6), MARBLE), ((0, 2.5, .8), (6, 3, 4), WALL.but(lit=.4)), ((0, 4.4, 0), (9, 1, 6), MARBLE), ((0, 5.4, 0), (6, 1, 5), BRICK, dict(front=MARBLE.but(lit=.8))), ((0, 6.4, 0), (3, 1, 5), BRICK, dict(front=MARBLE.but(lit=.8)))]
    return out + [((x, 2.5, -2.2), (1, 3, 1), MARBLE.but(lit=.8)) for x in columns]


def church():
    rose = lambda face, c: face == 'front' and (c.art(['oOo', 'OOO', 'oOo'], INK, 0, 0, glow='oO'), c.rect(1, c.h - 2, 1, 2, '#3a1f10'))
    out = [((0, 3, 1), (3, 6, 5), WALL, dict(draw=rose)), ((0, 6.2, 1), (2, 2, 5), SLATE, dict(turn=(0, 0, 45), grow=.2))]
    for x in (-2.4, 2.4):
        out += [((x, 4, -1), (2, 8, 2), WALL.but(lit=.66), dict(grow=.15, draw=lambda face, c: c.rect(1, 2, 1, 2, '#3a1f10') if face not in ('top', 'bottom') else None)), ((x, 9, -1), (2, 2, 2), SLATE), ((x, 11, -1), (1, 2, 1), SLATE.but(lit=.8))]
    return out


def works():
    lit = lambda face, c: [c.rect(x, 1, 1, 2, '#ff8a1e', glow=True) or c.set(x, 1, '#ffd36e', glow=True) for x in range(1, c.w - 1, 2)] if face not in ('top', 'bottom') else None
    out = [((0, 2, 0), (8, 4, 5), BRICK, dict(draw=lit))] + [((x, 4.3, 0), (2, 2, 5), SLATE, dict(turn=(0, 0, 45), grow=.05)) for x in (-2.6, 0)]
    for x, h, z in ((2, 10, 1), (3.4, 8, -1.2)):
        out += [((x, h / 2, z), (2, h, 2), BRICK.but(lit=.64)), ((x, h, z), (2, 1, 2), BRICK.but(lit=.3), dict(grow=.4))]
    return out


def tower(w, h, spire=2, lamps=()):
    """Pale glass with a grid of windows; `lamps`: which of them are lit on every side."""
    def panes(face, c):
        if face not in ('top', 'bottom'):
            spots = [(x, y) for y in range(1, c.h - 1, 2) for x in range(c.w % 2, c.w, 2)]
            for k, (x, y) in enumerate(spots):
                c.set(x, y, '#e8f8ff' if k in lamps else '#3f6aa8', glow=k in lamps)
    out = [((0, h / 2, 0), (w, h, w), GLASS, dict(draw=panes))]
    if spire:
        out.append(((0, h + spire / 2, 0), (1, spire, 1), GLASS.but(lit=.8)))
    return out


def gear(name, at, r, thick, tooth, first):
    """A wheel that lies in the x-y plane: a rim of eight pieces round an opening, eight teeth, four spokes. `r`: middle of the rim, `first`: where
    its teeth begin, so that those of one wheel meet the gaps of the other."""
    f.bone(name + '_axle', 'chest', at)
    f.bone(name, name + '_axle', at)
    for i in (0, 1):
        f.ring(name, at, r, 4, (math.ceil(2 * (r + thick / 2) * .4142), thick, 2), BRASS.but(lit=.6), start=45 * i, grow=.06 * i)
    f.ring(name, at, r + thick / 2 + tooth / 2 - .3, 8, (tooth, tooth, 2), BRASS.but(lit=.52), start=first, grow=-.06)
    for i in (0, 1):
        f.box(name, at, (1, round(2 * r), 1), BRASS.but(lit=.45), turn=(0, 0, 45 + 90 * i), grow=.1 * i)
    f.box(name, at, (thick + 1, thick + 1, 3), BRASS.but(lit=.85), turn=(0, 0, 45))
    f.box(name + '_axle', np.array(at) + [0, 0, -3], (1, 1, 6), BRASS.but(lit=.4))
    return name


BASE, TOP = 3 - WIDE / 2, WIDE / 2 - 1.5  # just above the lower border; just behind the upper edge
tab = [((0, -.4, 0), (8, 1, 5), PAPER.but(lit=.8))]  # the flap a model is glued to
cut = [((0, .9, -.8), (7, 1, 3), INNER.but(lit=.1))]  # the slit it rises from
# on the parts that unwind in the air
low = [stand('hut0', A, 36, BASE, 1.5, hut() + tab), stand('hut1', B, 36, BASE, 1.5, hut() + tab), stand('stones', B, 70, TOP, -.4, stones()),
       stand('pyramid0', B, 112, TOP - 1.5, -2.2, pyramid()), stand('temple0', B, 166, TOP, -1, temple()), stand('works0', A, 226, TOP - 3, -.5, works())]
models = low + [stand('church0', B, 234, TOP - 1.7, -1.6, church() + cut)]
# the city of glass on the shoulders: a crowd on one side, a lone tower on the other
for i, (x, y, z, w, h, up, lamps) in enumerate(((10.2, 47, 4.4, 4, 15, 3, (3, 9)), (13.8, 46, 3.4, 3, 10, 2, (4,)), (10.8, 47, .6, 2, 6, 0, (1,)), (-10.6, 47, 3.6, 3, 18, 3, (2, 7)), (-13.6, 46, 2, 3, 5, 1, (2,)))):
    models.append(model(f'glass{i}', 'chest', (x, y, z), (0, 0, 0), tower(w, h, up, lamps)))
gear('gear1', (2.5, 37.5, 11.5), 4.7, 2, 2, 22.5)
gear('gear2', (-5.3, 29.8, 11.4), 2.4, 1, 1, 0)

# the airship
SKY = (-27, 59, 8)  # it circles behind the left shoulder, out of the way of the right arm
f.bone('orbit', 'root', SKY, (0, 0, 0))
f.bone('course', 'orbit', SKY)
SHIP = np.array(SKY) + [10, 0, 0]
f.bone('airship', 'course', SHIP)
f.box('airship', SHIP, (4, 4, 11), PAPER, draw=lambda face, c: [c.rect(x, 0, 1, c.h, '#b9783a') for x in range(2, c.w, 3)] if c.w == 11 else None)
f.box('airship', SHIP, (3, 3, 13), PAPER, turn=(0, 0, 45), grow=.1, draw=lambda face, c: [c.rect(x, 0, 1, c.h, '#b9783a') for x in range(3, c.w, 3)] if c.w == 13 else None)
f.box('airship', SHIP + [0, 0, 6.6], (7, 1, 3), BRICK)
f.box('airship', SHIP + [0, .2, 6.6], (1, 7, 3), BRICK)
f.box('airship', SHIP + [0, -3, -.6], (2, 1, 5), WALL, draw=lambda face, c: [c.set(x, 0, '#ffd36e', glow=True) for x in range(1, c.w, 2)] if face in ('right', 'left') else None)

# smoke
puffs = []
for w, x, h, z in (('works0', 2, 10, 1), ('works0', 3.4, 8, -1.2)):
    at = f.bones[w]['at'] + [x, h + 3.5, z]
    puffs.append(f.bone(f'puff{len(puffs)}', w, at))
    f.box(puffs[-1], at, (3, 3, 3), SMOKE, turn=(20, 45, 0))

# the models that jump up when the right arm lashes out: small at the hand, highest where it hits
shown = lambda *rows: lambda face, c: face not in ('top', 'bottom') and c.art(rows, INK, (c.w - len(rows[0])) // 2, c.h - len(rows), glow='oO')
POPS = [None, [((0, 1, 0), (4, 2, 4), WALL, dict(draw=door)), ((0, 3, 0), (6, 2, 6), THATCH), ((0, 5, 0), (3, 2, 3), THATCH.but(lit=.7))], pyramid(),
        [((0, .5, 0), (8, 1, 6), MARBLE), ((0, 3, 0), (7, 4, 5), WALL.but(lit=.4), dict(draw=shown('wkkwkkw', 'wkkwkkw', 'wkkwkkw', 'wkkwkkw'))), ((0, 5.5, 0), (8, 1, 6), MARBLE), ((0, 6.4, 0), (5, 1, 5), BRICK)],
        [((-2, 3, 0), (3, 6, 4), WALL, dict(draw=door)), ((-2, 7, 0), (3, 3, 3), BRICK, dict(turn=(0, 0, 45))), ((2, 2, 0), (4, 4, 4), WALL.but(lit=.64)), ((2, 4.6, 0), (3, 2, 4), BRICK)],
        [((0, 3, 1), (3, 6, 5), WALL, dict(draw=shown('oOo', '.o.', '...', '.k.', '.k.'))), ((0, 6.4, 1), (2, 2, 5), SLATE, dict(turn=(0, 0, 45), grow=.2))] + [((x, 3.5, -1), (2, 7, 2), WALL.but(lit=.66), dict(grow=.15)) for x in (-2.4, 2.4)] + [((x, 8.5, -1), (1, 3, 1), SLATE.but(lit=.7), dict(grow=.3)) for x in (-2.4, 2.4)],
        [((0, 2.5, 0), (7, 5, 5), BRICK, dict(draw=shown('oo.oo.o', 'OO.OO.O', '.......', '.......')))] + [((x, h / 2, z), (2, h, 2), BRICK.but(lit=.66)) for x, h, z in ((2, 11, 1), (-1.4, 9, 1))],
        tower(3, 11, 1, (3, 8)), tower(4, 12, 2, (3, 6, 10))]
pops = [model(f'pop{i}', f'trail_r{i}', f.bones[f'trail_r{i}']['at'] + [0, -3, -.4], (0, 0, 0), parts) for i, parts in enumerate(POPS) if parts]


# ---------------------------------------------------------------- motion
def steady(turns, rest, loop):
    """Matrices as degrees added to the turn `rest`, each written the way that lies nearest to its neighbour."""
    rest, last, rows = np.array(rest), np.zeros(3), []
    for m in turns if loop else turns[::-1]:
        x, y, z = degrees(m)
        ways = [last + (np.array(w) - rest - last + 180) % 360 - 180 for w in ((x, y, z), (x + 180, 180 - y, z + 180))]
        last = min(ways, key=lambda w: np.abs(w - last).sum())
        rows.append(last)
    return rows if loop else rows[::-1]


def play(a, pose, keys, stretch=False):
    """`pose(t)`: the shape of the trunk. Every piece of scroll, the core and the two rolls are set on it exactly at every key."""
    poses = [pose(k / keys) for k in range(keys + 1)]
    track = lambda kind, bone, rows: getattr(a, kind)(bone, *[lambda t, j=j: rows[round(t * keys)][j] for j in range(3)], keys=keys)
    for K in SCROLLS:
        for bone, s in leaves[K.k]:
            q = QUARTER[f.bones[bone]['parent']].T
            shots = [(q @ m, q @ p) for m, p in (K.leaf(p, s) for p in poses)]
            track('move', bone, [p - f.bones[bone]['at'] for _, p in shots])
            track('turn', bone, steady([m for m, _ in shots], f.bones[bone]['turn'], a.loop))
            if poses[0].ribbon:  # what is further out than the ribbon is long is wound up on the roll
                begin, long, _ = poses[0].ribbon[K.k]
                wide = lambda p: 1 if s < begin else min(1, .06 + np.linalg.norm(K.spot(p, s + 2)[0] - K.spot(p, s - 2)[0]) / np.linalg.norm(K.spot(REST, s + 2)[0] - K.spot(REST, s - 2)[0]))
                rolled = lambda p: max(.04, soft((s + p.run[K.k] - begin + long) / 5))
                track('size', bone, [(rolled(p) * wide(p), rolled(p), rolled(p)) for p in poses])
            if stretch:
                wide = lambda p: np.linalg.norm(K.spot(p, s + 2)[0] - K.spot(p, s - 2)[0])
                track('size', bone, [(max(.9, wide(p) / wide(REST)), 1, 1) for p in poses])
    for bone in ('hips', 'waist', 'chest'):
        y = f.bones[bone]['at'][1]
        track('move', bone, [p.spine(y) - REST.spine(y) for p in poses])
        track('turn', bone, steady([p.frame(y) for p in poses], (0, 0, 0), a.loop))
    for K, n, home in ((A, 'r', FEET[0]), (B, 'l', FEET[1])):
        if poses[0].ribbon:
            ends = [K.leaf(p, -9.) for p in poses]
            spots, turns = [p - m[:, 1] * WIDE / 2 - home for m, p in ends], [m for m, _ in ends]
        else:
            spots = [np.array(p.feet[K.k]) - home if p.feet[K.k] is not None else K.spot(p, -1.5)[0] - K.spot(REST, -1.5)[0] for p in poses]
            turns = [matrix((0, 0, 0)) if p.feet[K.k] is not None else p.frame(7) for p in poses]
        track('move', 'foot_' + n, spots)
        track('turn', 'foot_' + n, steady(turns, (0, 0, 0), a.loop))
        a.turn('reel_' + n, y=lambda t, K=K: math.degrees(pose(t).run[K.k] / 3.5))


def spin(a, bone, whole, axis, keys=16):
    """Turns for ever: `whole` degrees (full turns) in a loop, the jump back takes one millisecond."""
    ms = a.seconds * 1000
    rows = [((ms - 1) / ms * k / keys, whole * k / keys) for k in range(keys + 1)] + [(1., 0.)]
    a.tracks['turn', bone] = [(t, *(v if j == axis else 0. for j in range(3))) for t, v in rows]


def stream(a, n, swing, base=lambda t: 0., side=lambda i, t: 0., yaw=0.):
    """The long scroll of an arm: `swing(i, t)` degrees that piece i leans forward in the world, whatever the arm does (`base`)."""
    at = lambda i, t: swing(i, t) if i >= 0 else base(t)
    out = lambda i, t: side(i, t) if i >= 0 else 0.
    for i in range(9):
        a.turn(f'trail_{n}{i}', x=lambda t, i=i: at(i, t) - at(i - 1, t), z=lambda t, i=i: out(i, t) - out(i - 1, t), y=yaw if i == 0 else 0)


bulge = lambda v: math.sin(TAU * v)
high = lambda y: max(0., y / 40)


# idle: breathing, the scrolls run a little to and fro on their rolls, models sink into the paper and rise again
a = f.anim('idle', 8, keys=24)
play(a, lambda t: Pose(side=lambda y: .9 * high(y) ** 1.6 * bulge(t), back=lambda y: .5 * high(y) ** 1.6 * bulge(2 * t + .1), lift=lambda y: .55 * high(y) * bulge(2 * t),
                       twist=lambda y: 3.5 * high(y) * bulge(t - .12 * high(y)), swell=lambda y, s: .4 * bulge(s / 40 - 2 * t) * min(1, max(0, s) / 15),
                       run=(2.4 * bulge(t), 2.4 * bulge(t + .3)), feet=FEET), 24)
a.turn('neck', x=wave(1.2, .1, 2)).turn('head', x=wave(1.6, -.1, 2), y=wave(4, .75), z=wave(1.5, .1)).move('light', y=wave(.5, .3, 2)).size('light', *[wave(.05, .1, 2, mid=1)] * 3)
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('spin_' + n, z=wave(14 * s, .05)).turn('arm_' + n, x=wave(2.5, .12 + .05 * s, 2), z=wave(1.8 * s, .02, 2)).turn('fore_' + n, x=wave(3, .02 + .05 * s, 2)).turn('hand_' + n, x=wave(4, -.08, 2))
    a.turn('cloth_' + n, x=wave(2, .05 + .05 * s, 2), z=wave(2.2 * s, -.08, 2, mid=1.5 * s)).turn('hem_' + n, z=wave(3.5 * s, -.2, 2), x=wave(2, -.1, 2))
    stream(a, n, lambda i, t, s=s: (2.6 + .7 * i) * bulge(2 * t - .1 * i + .12 * s), lambda t, s=s: 2.5 * bulge(2 * t + .12 + .05 * s) + 3 * bulge(2 * t + .02 + .05 * s), side=lambda i, t, s=s: (2 + .9 * i) * bulge(t - .07 * i + .2 * s))
for g, whole in (('gear1', -360), ('gear2', 360)):  # eight teeth each
    spin(a, g, whole, 2)
spin(a, 'course', 360, 1, 32)
a.move('airship', y=wave(1.6, .1, 2)).turn('airship', x=wave(3, .35, 2), z=wave(3, .2, 1, mid=-6))
for i, b in enumerate(pops):
    a.size(b, .01, .01, .01, keys=1)
order = random.Random(4).sample(models[len(low):], len(models) - len(low))  # the low ones sink in the air, and both together would turn them over
for i, b in enumerate(order):
    at, least = .04 + .66 * i / len(order), .62 if b == 'church0' else .08
    a.size(b, y=ease([(0, 1), (at, 1), (at + .05, least), (at + .14, least), (at + .2, 1.14), (at + .24, 1), (1, 1)]), keys=48)


def smoke(a, bone, times, phase):
    """A puff climbs and thins out, `times` in a loop."""
    ts = sorted({k / 24 for k in range(25)} | {t + d for k in range(times + 1) for t in [(k - phase) / times] for d in (-.0001, .0001) if 0 < t + d < 1})
    u = [(t * times + phase) % 1 for t in ts]
    a.tracks['move', bone] = [(t, 1.5 * v * v, 7 * v, 2.5 * v) for t, v in zip(ts, u)]
    a.tracks['size', bone] = [(t, *[min(1, v * 5) * (1.35 - .5 * v) * min(1, (1 - v) * 3)] * 3) for t, v in zip(ts, u)]


for i, b in enumerate(puffs):
    smoke(a, b, 3, (.05, .55)[i])

# walk: the two rolls on the ground step like feet, the scrolls between them wind tight and loose
STEP = 8
a = f.anim('walk', 1, keys=16)


def step(t):
    """z and lift of a foot: on the ground it goes straight back, then it is carried forward."""
    t %= 1
    return (-STEP + 4 * STEP * t, 0) if t < .5 else (STEP * math.cos(TAU * (t - .5)), 4.5 * math.sin(TAU * (t - .5)) ** 2)


def pose(t):
    rz, ry = step(t)
    lz, ly = step(t + .5)
    turn = lambda y: float(np.interp(y, [0, 6, 28], [1, 1, 0])) ** 1.4
    lead = math.degrees(A.start) - math.degrees(math.atan2(13, -(rz - lz) / 2))
    return Pose(twist=lambda y: lead * turn(y) + 7 * high(y) ** 2 * math.cos(TAU * t), back=lambda y: -5 * high(y) ** 1.5 + .8 * high(y) * bulge(2 * t), side=lambda y: -.9 * high(y) * bulge(t),
                lift=lambda y: .7 * high(y) * math.cos(2 * TAU * (t - .3)), feet=((13.2, ry, rz), (-13.2, ly, lz)), run=(1.5 * bulge(t), -1.5 * bulge(t)))


play(a, pose, 16, stretch=True)
a.turn('neck', x=wave(1.5, .1, 2, mid=3)).turn('head', x=wave(1.5, 0, 2, mid=3), y=lambda t: -5 * math.cos(TAU * t))
for s, n in ((1, 'r'), (-1, 'l')):
    p = .25 if s == 1 else .75
    a.turn('arm_' + n, x=wave(-18, p, mid=7), z=3 * s).turn('fore_' + n, x=wave(-9, p - .08, mid=13)).turn('hand_' + n, x=wave(12, p - .1, mid=-8)).turn('spin_' + n, z=wave(16 * s, p))
    a.turn('cloth_' + n, x=wave(-9, p - .06, mid=-3), z=wave(2 * s, 0, 2, mid=4 * s)).turn('hem_' + n, x=wave(-8, p - .16, mid=-3), z=wave(3 * s, -.15, 2))
    stream(a, n, lambda i, t, p=p: -5 + (4 + .7 * i) * bulge(t + p + .45 - .1 * i) + 2.4 * bulge(2 * t - .16 * i), lambda t, p=p: -18 * bulge(t + p) - 9 * bulge(t + p - .08) + 20, side=lambda i, t, s=s: (3 + i) * bulge(t - .12 * i + .25 * s))

# air: it lets go of the ground, both scrolls unwind up to the hip and stream behind it, the arms spread like banners
a = f.anim('air', 1.6, keys=16)
UNWOUND = (A.at(305), 40), (B.at(196), 38)


def pose(t):
    down = lambda y: max(0., 1 - y / 32)

    def way(side, phase):
        def g(v):
            pit, yaw = math.radians(34 + 26 * bulge(t - v / 46 + phase)), math.radians(side + 8 * bulge(t - v / 46 + phase))
            return np.array([math.sin(yaw), -math.sin(pit) * math.cos(yaw), math.cos(pit) * math.cos(yaw)])
        return g
    return Pose(back=lambda y: 7 * down(y) ** 1.5 + 1.2 * down(y) * bulge(t + .4 * down(y)) - 3 * high(y), side=lambda y: 1.5 * down(y) * bulge(t - .5 * down(y) + .2), lift=lambda y: 6 + .9 * bulge(t),
                twist=lambda y: 14 * down(y) * bulge(t - .3 * down(y)), swell=lambda y, s: -12 * down(y) ** 1.35 + .5 * bulge(s / 36 - t), run=(2 * bulge(t), 2 * bulge(t + .5)),
                ribbon=[(*UNWOUND[0], way(-16, 0)), (*UNWOUND[1], way(12, .3))])


play(a, pose, 16)
for b in low:
    a.size(b, .04, .04, .04)
a.size('hips', .02, .02, .02).size('waist', .55, .5, .55)
a.turn('neck', x=wave(1.5, .1, mid=2)).turn('head', x=wave(2, 0, mid=4), z=wave(2, .3))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=wave(4, .1, mid=-16), z=wave(7 * s, 0, mid=30 * s)).turn('fore_' + n, x=wave(6, -.1, mid=14), z=wave(5 * s, -.12, mid=8 * s)).turn('hand_' + n, x=wave(6, -.2, mid=10)).turn('spin_' + n, z=wave(20 * s, .2))
    a.turn('cloth_' + n, x=wave(5, 0, mid=-14), z=wave(7 * s, -.05, mid=34 * s)).turn('hem_' + n, z=wave(9 * s, -.2, mid=10 * s), x=wave(5, -.15, mid=-6))
    stream(a, n, lambda i, t, s=s: -14 + (6 + 1.6 * i) * bulge(t - .13 * i + .05 * s), lambda t: -2, side=lambda i, t, s=s: -s * 16 * i / 8 + (3 + i) * bulge(t - .1 * i + .25 * s))

# attack: the long scroll is rolled up into the right fist, high beside the hood; then it runs out of the roll like a whip and history jumps up along it
a = f.anim('attack', .5, loop=False, keys=20)
hit = lambda back, on, hold=.7: ease([(0, 0), (.26, back), (.48, on), (hold, on * .92), (1, 0)])
turn, lean, dip = hit(-26, 30), hit(4.5, -8), hit(.8, -1.5)
play(a, lambda t: Pose(twist=lambda y: turn(t) * high(y) ** 1.5, back=lambda y: lean(t) * high(y) ** 1.6, lift=lambda y: dip(t) * high(y), run=(hit(-2, 3)(t), hit(2, -3)(t)), feet=FEET), 20)
arm, fore = hit(112, 46), hit(14, 0)
a.turn('arm_r', x=arm, z=hit(-26, -10), keys=20).turn('fore_r', x=fore, keys=20).turn('hand_r', x=hit(-16, 24)).turn('spin_r', z=hit(-60, 150)).turn('arm_l', x=hit(20, -34), z=hit(-10, -8)).turn('fore_l', x=hit(12, 10)).turn('spin_l', z=hit(20, -30))
a.turn('cloth_r', x=hit(18, 10), z=hit(34, 20)).turn('hem_r', x=hit(10, 8), z=hit(14, 4)).turn('cloth_l', x=hit(6, -14), z=hit(-6, -14)).turn('hem_l', x=hit(4, -8))
a.turn('neck', x=hit(4, -6)).turn('head', x=hit(4, -6), y=hit(14, -20))
HOME = np.cumsum([-14, -18, -22, -24, -20, -12, 4, 18, 24])  # how each piece hangs at rest: 0 down, -90 backwards, 90 forwards
STRUCK = [90, 86, 82, 78, 77, 80, 86, 93, 98]  # the idle sway comes on top: it must not dig into the ground
aimed = ease([(0, 0), (.18, 0), (.28, 1), (.85, 1), (.89, 0), (1, 0)])  # it changes its direction only while it is rolled up
taken = lambda i: ease([(0, 0), (.02 + .012 * (8 - i), 0), (.06 + .012 * (8 - i), 1), (.29 + .015 * i, 1), (.33 + .015 * i, 0), (.73 + .01 * (8 - i), 0), (.76 + .01 * (8 - i), 1), (.89 + .009 * i, 1), (.925 + .009 * i, 0), (1, 0)])
thick = ease([(0, 0), (.15, 1), (.3, 1), (.46, 0), (.72, 0), (.85, 1), (.89, 1), (1, 0)])
stream(a, 'r', lambda i, t: aimed(t) * (STRUCK[i] - HOME[i] + 26 * (i + 1) * max(0, 1 - max(0, t - .3 - .012 * i) / .15) * (t < .6)) + (1 - aimed(t)) * (arm(t) + fore(t)) * taken(0)(t), lambda t: arm(t) + fore(t),
       side=lambda i, t: -aimed(t) * (9, 16, 21)[min(i, 2)], yaw=lambda t: -20 * aimed(t))
GRIP = f.bones['hand_r']['at'] + matrix((34, 0, 0)) @ [0, -4.5, 0] - f.bones['trail_r0']['at']  # from the cuff into the fist
held = ease([(0, 0), (.14, 1), (.3, 1), (.46, 0), (.74, 0), (.85, 1), (.89, 1), (1, 0)])
a.move('trail_r0', *[lambda t, v=v: v * held(t) for v in GRIP], keys=50)
for i in range(9):  # every piece slips into the roll, the last one first, and runs out of it again
    a.size(f'page_r{i}', *[lambda t, i=i, low=low: 1 - low * taken(i)(t) for low in (.4, .98, .4)], keys=50)
    a.move(f'trail_r{i + 1}' if i < 8 else 'tip_r', y=lambda t, i=i: (6 + (i == 8)) * taken(i)(t), keys=50)
a.size('tip_r', x=lambda t: 1 + thick(t), z=lambda t: 1 + thick(t), keys=50)
stream(a, 'l', lambda i, t: hit(-6, 10 + i)(max(0, t - .01 * i) if t < 1 else 1), lambda t: hit(20, -34)(t) + hit(12, 10)(t))


def standing(a, bone, t):
    """The turn that sets a bone upright in the world at the moment t of an animation, its front to the front."""
    m, b = np.eye(3), f.bones[bone]['parent']
    while b:
        rows = a.tracks.get(('turn', b), [(0, 0, 0, 0)])
        m, b = matrix([r + float(np.interp(t, [k[0] for k in rows], [k[j + 1] for k in rows])) for j, r in enumerate(f.bones[b]['turn'])]) @ m, f.bones[b]['parent']
    return degrees(m.T @ matrix((0, -20, 0)))


for i, b in enumerate(pops):
    up, turns = .36 + .017 * i, standing(a, b, .55)
    a.turn(b, *[ease([(0, 0), (.3, 0), (.36, v), (.76, v), (.86, 0), (1, 0)]) for v in turns], keys=40)
    a.size(b, *[ease([(0, 1), (up, 1), (up + .05, 1.99 if j != 1 else 2.14), (up + .11, 1.99), (.72, 1.99), (.8, 1), (1, 1)]) for j in range(3)], keys=50)

# appear: a flat coil of paper on the ground is pulled up in a spiral, the models jump out, the light goes on last
a = f.anim('appear', 1.2, loop=False, keys=24)
grow = ease([(0, .08), (.1, .1), (.55, 1.07), (.72, .98), (.86, 1), (1, 1)])
play(a, lambda t: Pose(lift=lambda y: -max(0, y - 7) * (1 - grow(t)), twist=lambda y: 230 * high(y) * (1 - min(1, grow(t) if t < .55 else 1))), 24)
for s, n in ((1, 'r'), (-1, 'l')):
    a.size('arm_' + n, *[ease([(0, .02), (.36, .02), (.66, 1.06), (.8, 1), (1, 1)])] * 3).turn('arm_' + n, z=ease([(0, 0), (.4, 0), (.64, 34 * s), (.9, 0), (1, 0)])).turn('spin_' + n, z=ease([(0, 320 * s), (.3, 320 * s), (.85, 0), (1, 0)]))
    curl = ease([(0, 1), (.5, 1), (.94, 0), (1, 0)])
    for i in range(9):
        a.turn(f'trail_{n}{i}', x=lambda t, i=i: -46 * curl(min(1, t + .03 * (8 - i) * (t > .4))) * (i > 0))
a.size('head', *[ease([(0, .02), (.28, .02), (.6, 1.05), (.75, 1), (1, 1)])] * 3).size('light', *[ease([(0, .02), (.6, .02), (.82, 1.25), (.94, 1), (1, 1)])] * 3)
for i, b in enumerate(models):
    at = .42 + .4 * i / len(models)
    a.size(b, *[ease([(0, .02), (at, .02), (at + .1, 1.2 if j == 1 else 1), (at + .16, 1), (1, 1)]) for j in range(3)])
a.size('airship', *[ease([(0, .001), (.6, .001), (.9, 1), (1, 1)])] * 3)
f.export()
