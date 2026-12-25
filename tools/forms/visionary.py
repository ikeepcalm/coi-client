"""Visionary: the Mind Dragon. A heavy four-legged lizard under huge slabs of grey-white stone, carved with symbols whose lines
go on into the air as a pale mesh; grey wings on metal bones that branch like the veins of a leaf; pale gold slit eyes.

Only the wings have a rest turn: everything else is laid with beams between world points, so the turns below
are about the world's own axes. The feet are placed by `plant`, which bends the legs under whatever the body does.
"""
import math

import numpy as np

from kit import Canvas, Form, Mat, degrees, ease, matrix, wave

# ---------------------------------------------------------------- materials

LIGHTS = [np.array(v) / np.linalg.norm(v) for v in ((.2, 1, -.7), (-.2, 1, .7))]  # the game's own two lamps
NORMAL = dict(front=(0, 0, -1), back=(0, 0, 1), right=(1, 0, 0), left=(-1, 0, 0), top=(0, 1, 0), bottom=(0, -1, 0))


class Hide(Mat):
    """The kit's material with this dragon's own grains."""

    def but(self, **change):
        m = super().but(**change)
        m.__class__ = Hide
        return m

    def _slab(self, face, w, h, x, y, rnd):
        """A slab of stone: in the shadow of the one above it, worn pale along its free lower edge."""
        t = .14 * self._noise(w, h, rnd, 5) + .05 * self._noise(w, h, rnd, 2)
        if face != 'front':
            return t + (.1 if face == 'bottom' else -.16)
        t += .26 * (y / max(h - 1, 1) - .5) - .2 * np.clip(1 - y / 3, 0, 1)
        t[-1, :] += .2
        t[:, 0] += .1
        t[:, -1] -= .1
        return t

    def _hide(self, face, w, h, x, y, rnd):
        """What shows between the slabs: thick skin with creases."""
        n = self._noise(w, h, rnd, 4)
        return .3 * n + .06 * self._noise(w, h, rnd) - .16 * (np.abs(self._noise(w, h, rnd, 6)) < .03)

    def _scute(self, face, w, h, x, y, rnd):
        """Broad belly plates, 4 high."""
        v = y % 4
        return np.where(v == 0, .12, np.where(v == 3, -.24, .02)) + .12 * self._noise(w, h, rnd, 4)

    def _rib(self, face, w, h, x, y, rnd):
        """A metal bone: a bright ridge along it, dark sides, slow waves of shine."""
        return .62 * (1 - 2 * np.abs((x + .5) / w - .45)) - .26 + .12 * np.sin(y * .7 + rnd.random() * 6) + .08 * self._noise(w, h, rnd, 2)


STONE = Hide(['#2b2f40', '#474d61', '#697085', '#8c93a3', '#abb1bc', '#c8ccd2', '#e0e2e3', '#f6f5f0'], 'slab', lit=.66, soft=.15, edge=0)
PALE = STONE.but(lit=.76)
CALM = STONE.but(lit=.72, contrast=.45)  # even stone, so that a carving reads
SKIN = Hide(['#3a3e50', '#565b6e', '#777c8e', '#979cab', '#b4b8c2', '#ced2d8'], 'hide', lit=.52, soft=.2, edge=.6)
LIMB = SKIN.but(lit=.68)
BELLY = Hide(['#3e4254', '#5d6275', '#7e8494', '#9fa5b1', '#bdc2ca', '#d9dce0'], 'scute', lit=.6, soft=.15, edge=.4)
PLATE = BELLY.but(grain='slab', lit=.72)
METAL = Hide(['#1f2430', '#3a4250', '#5d6877', '#8996a3', '#bcc7cf', '#eef3f4'], 'rib', lit=.56, soft=.2, edge=0)
CLAW = Hide(['#20222d', '#343845', '#525766', '#7b808d', '#adb0b6'], 'plain', lit=.5, soft=.2)
SIGN = '#b6b9c1'  # in the skin of the wings
WING = Hide(['#41414d', '#565762', '#6b6c77', '#84868f', '#9b9da6', '#c4c7ce'], 'plain', edge=0, soft=0)
MOUTH = Hide(['#1d1822', '#332a36', '#514350', '#75626c'], 'flesh', lit=.45)
R = STONE.ramp
FAINT = '#b4c3e6'  # the lines of the mesh
THREAD = Hide([FAINT, FAINT, FAINT], 'plain', glow=True, veil=.55, edge=0)
TOOTH = '#efece0'


class Dragon(Form):
    def cube(self, bone, at, size, skin, turn=None, pivot=None, grow=0., draw=None, only=None, **faces):
        """The game leaves the flanks half dark; this hide has to stay pale there, so their tones are lifted a little."""
        skins = {**(skin if isinstance(skin, dict) else {'all': skin}), **faces}
        m = matrix(turn or (0, 0, 0))
        for face, n in NORMAL.items():
            mat, n = skins.get(face, skins.get('all')), m @ n
            if mat and n[1] > -.6:
                skins[face] = mat.but(lit=max(mat.lit, min(.8, mat.lit + .42 * (1 - min(1, .4 + .6 * sum(max(0, n @ l) for l in LIGHTS))))))
        return super().cube(bone, at, size, skins, turn=turn, pivot=pivot, grow=grow, draw=draw, only=only)


f = Dragon('visionary', scale=.96, tag=4.4, stride=2.05, look={'neck0': .1, 'neck1': .14, 'neck2': .18, 'neck3': .22, 'head': .36})
SIDES = ((1, 'r'), (-1, 'l'))


def V(*p):
    return np.array(p, float)


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def off(way, v):
    """The part of `v` that stands square on `way`, as a normal."""
    way, v = unit(way), np.asarray(v, float)
    return unit(v - (v @ way) * way)


def within(x, y, pts):
    inside = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            inside = not inside
    return inside


# ---------------------------------------------------------------- symbols: solid bodies, sunk into the stone

GLYPHS = dict(  # name: (width, height, far edges, near edges, faces with their step of the ramp)
    gate=(9, 9, [[(0, 0), (3, 2)], [(8, 0), (5, 2)], [(8, 8), (5, 5)], [(0, 8), (3, 5)]], [[(0, 0), (8, 0), (8, 8), (0, 8), (0, 0)], [(3, 2), (5, 2), (5, 5), (3, 5), (3, 2)]],
          [([(0, 0), (8, 0), (5, 2), (3, 2)], 3), ([(8, 0), (8, 8), (5, 5), (5, 2)], 4), ([(0, 0), (3, 2), (3, 5), (0, 8)], 5), ([(0, 8), (3, 5), (5, 5), (8, 8)], 6), ([(3, 2), (5, 2), (5, 5), (3, 5)], 1)]),
    octa=(9, 9, [[(0, 4), (8, 4)], [(4, 0), (4, 8)]], [[(4, 0), (8, 4), (4, 8), (0, 4), (4, 0)]],
          [([(4, 0), (0, 4), (4, 4)], 7), ([(4, 0), (4, 4), (8, 4)], 5), ([(0, 4), (4, 4), (4, 8)], 5), ([(4, 4), (4, 8), (8, 4)], 4)]),
    )


CLEAR = dict(  # bare strokes with plain stone around them: name: (width, height, strokes, the one lit edge, corners that the mesh grows from)
    well=(9, 9, [[(2, 0), (6, 0), (8, 2), (8, 6), (6, 8), (2, 8), (0, 6), (0, 2), (2, 0)], [(3, 3), (5, 3), (5, 5), (3, 5), (3, 3)], [(1, 1), (3, 3)], [(7, 1), (5, 3)], [(1, 7), (3, 5)], [(7, 7), (5, 5)]],
          [(3, 7), (5, 7)], [(2, 0), (8, 2), (6, 8), (0, 6)]),
    octa=(9, 9, [[(4, 0), (8, 4), (4, 8), (0, 4), (4, 0)], [(0, 4), (8, 4)], [(4, 0), (4, 8)]], [(5, 6), (6, 5)], [(4, 0), (8, 4), (4, 8), (0, 4)]),
    pit=(7, 7, [[(0, 0), (6, 0), (6, 6), (0, 6), (0, 0)], [(2, 2), (4, 2), (4, 4), (2, 4), (2, 2)], [(0, 0), (2, 2)], [(6, 0), (4, 2)], [(0, 6), (2, 4)], [(6, 6), (4, 4)]],
         [(2, 5), (4, 5)], [(0, 0), (6, 0), (6, 6), (0, 6)]),
    )


def stroke(points, put):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, round(abs(bx - ax)), round(abs(by - ay)))
        for k in range(n + 1):
            put(round(ax + (bx - ax) * k / n), round(ay + (by - ay) * k / n))


def carve(c, name, x, y):
    """Cut a symbol into the stone: its faces shaded like a body, far edges grey, near edges dark with their lower lips lit."""
    w, h, far, near, faces = GLYPHS[name]
    for pts, step in faces:
        for j in range(h):
            for i in range(w):
                if within(i + .01, j + .01, pts):
                    c.set(x + i, y + j, R[step])
    for line in far:
        stroke(line, lambda i, j: c.set(x + i, y + j, R[3]))
    cut = set()
    for line in near:
        stroke(line, lambda i, j: cut.add((i, j)))
    for i in {p for p, q in cut}:
        c.set(x + i, y + max(q for p, q in cut if p == i) + 1, R[7])
    for i, j in cut:
        c.set(x + i, y + j, R[2])


def slab_face(glyph=None):
    def draw(face, c):
        if face != 'front':
            return
        if c.w > 4 and not glyph:  # worn corners and a crack
            for x, d in ((0, 1), (c.w - 1, -1)):
                if c.rnd.random() < .6:
                    c.set(x, c.h - 1, R[3])
                    c.set(x + d, c.h - 1, R[5])
                    c.set(x, c.h - 2, R[5])
            if c.w > 6 and c.rnd.random() < .5:
                x, line = c.rnd.randrange(2, c.w - 2), []
                for k in range(c.rnd.randrange(3, 6)):
                    line.append((x, c.h - 1 - k))
                    x += c.rnd.choice((-1, 0, 0, 1))
                stroke(line, lambda i, j: c.set(i, j, R[4]))
        if glyph in CLEAR:
            w, h, lines, lit, _ = CLEAR[glyph]
            x, y = (c.w - w) // 2, (c.h - h + 1) // 2
            for line, ink in [(line, R[2]) for line in lines] + [(lit, R[7])]:
                stroke(line, lambda i, j: c.set(x + i, y + j, ink))
        elif glyph:
            name, y = glyph if isinstance(glyph, tuple) else (glyph, (c.h - GLYPHS[glyph][1] + 1) // 2)  # a pair says at which row it starts
            carve(c, name, (c.w - GLYPHS[name][0]) // 2, y)
    return draw


def frame(normal, down):
    """The turn of a box whose front looks along `normal` and whose lower edge points `down`."""
    z = -unit(normal)
    y = -np.asarray(down, float)
    y = unit(y - (y @ z) * z)
    return np.stack([np.cross(y, z), y, z], 1)


def slab(bone, at, normal, down, size, glyph=None, skin=STONE, thick=2, tilt=9, **more):
    """One stone scale on the surface point `at`; its free lower edge stands off by `tilt`."""
    m = frame(normal, down) @ matrix((tilt, 0, 0))
    grow = .017 * (f.count % 7)
    return f.box(bone, V(*at) - m[:, 2] * (thick / 2 - .5), (*size, thick), skin, turn=degrees(m), grow=grow, draw=slab_face(glyph), **more)


def spike(bone, root, tip, wide, deep, skin=STONE):
    """A standing slab that runs out into a point; `wide` along x."""
    root, tip = V(*root), V(*tip)
    mid = root + (tip - root) * .62
    grow = .04 * (f.count % 3)
    f.beam(bone, root, mid, wide, deep, skin.but(grain='plain', contrast=1.6), grow=grow)
    f.beam(bone, mid, tip, max(1, wide - 1), max(1, deep // 2), skin.but(grain='plain', lit=skin.lit + .1), extra=.6, grow=grow)


# ---------------------------------------------------------------- trunk: long and nearly level

f.bone('root', None, (0, 21, 21))
f.bone('hips', 'root', (0, 22, 20))
f.bone('fore', 'root', (0, 23, 5))
f.bone('chest', 'fore', (0, 23, -1))


def barrel(z):
    """Middle height, half width and half height of the trunk."""
    return [np.interp(z, (-17, -10, 4, 20, 30), row) for row in ((26, 24, 22.2, 22.2, 21.6), (7.5, 10, 10.7, 10, 6.5), (7, 10, 10.8, 10.2, 6.2))]


def ribs(z):
    return 'chest' if z < -4 else 'fore' if z < 11 else 'hips'


for b, z, long, puff in (('chest', -10, 12, 0), ('fore', 3, 16, .3), ('hips', 18, 16, .15)):
    y, w, h = barrel(z)
    f.box(b, (0, y, z), (round(2 * w - 1), round(1.3 * h), long), SKIN, bottom=BELLY, grow=puff)
    f.box(b, (0, y, z), (round(1.3 * w), round(2 * h - 1), long + 1), SKIN, bottom=BELLY, grow=puff)
MARK = {-4.5: ('back', 'octa'), 11.5: ('loin', 'pit')}  # carved slabs of the upper row, by their z
ROOT = {}


def carved(name, bone, at, out, down, size, glyph, thick, tilt):
    """A slab whose symbol goes on into the air; `mesh` picks up its frame."""
    slab(bone, at, out, down, size, glyph, skin=CALM, thick=thick, tilt=tilt)
    m = frame(out, down) @ matrix((tilt, 0, 0))
    ROOT[name] = V(*at) - m[:, 2] * (thick - .5), m, size, glyph


for s, n in SIDES:
    for i, (angle, wide) in enumerate(((27, 9), (66, 9))):  # angle from the top
        a = math.radians(angle)
        for z in np.arange(-12.5 + 11 * i, 28, 8):
            y, w, h = barrel(z)
            at, out, down = (s * w * math.sin(a), y + h * math.cos(a), z), (s * math.sin(a), math.cos(a) + .12, 0), (0, -.25 * i, 1)
            if not i and z in MARK:
                carved(f'{MARK[z][0]}_{n}', ribs(z), at, out, down, (11, 11), MARK[z][1], 2, 9)
            else:
                slab(ribs(z), at, out, down, (wide, 11), skin=(PALE, STONE)[i])
    for z, up in ((-1, .4), (6.2, 0), (13.4, .3)):  # the flank, tucked under the row above, down to a hand above the belly
        y, w, h = barrel(z)
        slab(ribs(z), (s * (w + .7), y - 2.6 + up, z), (s, .3, 0), (0, -.12, 1), (9, 9), skin=STONE.but(lit=.74), tilt=10)
    carved('shoulder_' + n, 'fore', (s * 12.2, 28.6, -11.5), (s * .8, .62, -.24), (s * .3, -1, .15), (13, 13), 'well', 3, 5)
for k, z in enumerate((-11, -4.5, 2, 8.5, 15, 21, 26.5)):
    y, w, h = barrel(z)
    spike(ribs(z), (0, y + h - 1, z - 1), (0, y + h + 6.5 - .5 * k, z + 5), 3, 5, PALE)
for k in range(3):  # breast
    slab('chest', (0, 28.6 - 5 * k, -16.6 + (0, .4, 2.6)[k]), (0, -.1 - .22 * k, -1), (0, -1, .2), (14 - 2 * k, 7), skin=PLATE, thick=3, tilt=12)

# ---------------------------------------------------------------- neck: raised high in an S

NECK = [(27, -11), (34, -16), (41.5, -17.6), (48.5, -15.6), (54.5, -12)]
THICK = (14, 13, 12, 11, 10, 9, 9, 8)
neck = []


def swan(t):
    i = min(len(NECK) - 2, int(t))
    p = [V(*NECK[min(len(NECK) - 1, max(0, i + k))]) for k in (-1, 0, 1, 2)]
    k = t - i
    return V(0, *(.5 * (2 * p[1] + (p[2] - p[0]) * k + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * k * k + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * k ** 3)))


for i in range(4):
    neck.append(f.bone(f'neck{i}', neck[-1] if neck else 'chest', swan(i)))
    for k in (0, .5):
        a, b, w = swan(i + k), swan(i + k + .5), THICK[int(2 * (i + k))]
        way = unit(b - a)
        back = np.cross((1, 0, 0), way)
        m = (a + b) / 2
        f.beam(neck[-1], a, b, w - 2, w - 1, SKIN, extra=2, front=BELLY, grow=(0, .08)[int(2 * k)])
        slab(neck[-1], m - back * (w / 2 - .4), -back, -way, (w - 3, 6), skin=PLATE, thick=2, tilt=12)
        for s, n in SIDES:
            slab(neck[-1], m + V(s * (w / 2 - .8), 0, 0) + back * .8, (s, .12, .2), -way, (w - 2 - 2 * (i + k > 3), 7), thick=2, tilt=19)
        slab(neck[-1], m + back * (w / 2 - .2), back, -way, (w - 3, 7), skin=PALE, thick=2, tilt=14)
        spike(neck[-1], m + back * (w / 2) + way, m + back * (w / 2 + 6) - way * 2.5, 2, 4, PALE)

# ---------------------------------------------------------------- head

f.bone('head', neck[-1], (0, 55.5, -12))
BARE = STONE.but(grain='plain', lit=.66, contrast=1.4)
LOW = BARE.but(lit=.52)


def outer(s, rows, pal, x=0, y=0, glow=''):
    """Pixel art on the side that looks away from the body; drawn as seen on the right side, where its right edge is the front."""
    return lambda face, c: face == ('right' if s == 1 else 'left') and c.art(rows, pal, x, y, glow, flip=s == -1)


def teeth(rows):
    return lambda c: c.art(rows, dict(t=TOOTH, d='#b9b4a6'))


f.box('head', (0, 59, -13.5), (10, 9, 10), SKIN)
f.box('head', (0, 58, -21), (8, 6, 7), BARE, bottom=MOUTH, turn=(-4, 0, 0))
f.box('head', (0, 57.3, -26.4), (6, 5, 6), BARE, bottom=MOUTH, turn=(-7, 0, 0), grow=.03)
f.box('head', (0, 56.8, -31), (4, 4, 5), BARE, bottom=MOUTH, turn=(-12, 0, 0),
      draw=lambda face, c: face in ('left', 'right') and c.art(['...k.', '..kk.'], dict(k=R[1]), flip=face == 'left'))  # nostrils
slab('head', (0, 63.6, -15.4), (0, 1, -.3), (0, .3, 1), (9, 11), ('octa', 1), skin=PALE, thick=3, tilt=0)  # forehead
slab('head', (0, 61.4, -22.4), (0, 1, -.24), (0, .24, 1), (5, 8), skin=PALE, thick=2, tilt=2)
slab('head', (0, 59, -30.4), (0, 1, -.31), (0, .31, 1), (5, 9), skin=PALE, thick=2, tilt=0)
f.bone('jaw', 'head', (0, 55, -12.5))
f.box('jaw', (0, 53.2, -16), (8, 4, 9), LOW, top=MOUTH, bottom=BELLY)
f.box('jaw', (0, 53.6, -23.6), (6, 3, 8), LOW, top=MOUTH, bottom=BELLY)
f.box('jaw', (0, 53.8, -29), (4, 2, 5), LOW.but(lit=.62), top=MOUTH, bottom=BELLY)
f.sheet('jaw', (0, 55.4, -31), (3, 2), teeth(['t.t', 't.t']))
f.sheet('head', (0, 54.4, -33), (5, 2), teeth(['td.dt', 't...t']))
for s, n in SIDES:
    f.beam('head', (s * 3, 59.6, -23.4), (s * 6.8, 64.6, -10.6), 4, 4, PALE.but(grain='plain', contrast=1.8), extra=1)  # the brow, down over the eye
    f.box('head', (s * 4, 58, -17.8), (3, 7, 8), BARE.but(lit=.5), turn=(0, s * 30, 0))
    f.bone('eye_' + n, 'head', (s * 5.6, 59, -18.8))
    f.box('eye_' + n, (s * 5.5, 59, -18.8), (1, 4, 7), LOW, turn=(-16, s * 30, 0), draw=outer(
        s, ['kkkkkkk', '.gggpgg', '.gggpgg', '.dddpdd'], dict(k=R[3], p='#14131c', g='#f4e6b8', d='#ead9a0'), glow='gd'))
    slab('head', (s * 5.5, 57.4, -11.6), (s, .34, -.1), (0, -.25, 1), (9, 9), thick=2, tilt=12)  # cheek
    slab('head', (s * 3.1, 57.1, -26.8), (s, .08, 0), (0, .12, 1), (4, 6), thick=1, tilt=0)  # lip
    slab('jaw', (s * 3.9, 53, -16.5), (s, .3, -.1), (0, -.1, 1), (5, 9), thick=2, tilt=8)
    f.sheet('head', (s * 3.02, 54.4, -25), (13, 2), teeth(['td.tdt.td.tdt', '...t....t..t.'] if s == 1 else ['tdt.dt.tdt.dt', '.t..t....t...']), axis='x')
    f.sheet('jaw', (s * 2.4, 55.8, -23), (10, 2), teeth(['..t...t..t', '.dt..dt.dt']), axis='x')
    for root, tip, w in (((3.6, 64, -11), (7, 68.4, 2), 5), ((5.4, 60.4, -10), (10.4, 62.4, 1), 5), ((5, 56, -10), (9, 54.6, -2), 4)):  # crest
        spike('head', (s * root[0], *root[1:]), (s * tip[0], *tip[1:]), w, 2, PALE)
spike('head', (0, 64, -10), (0, 67, 0), 3, 3, PALE)

# ---------------------------------------------------------------- legs

LEG = {}
for s, n in SIDES:
    for kind, parent, points in (('fore', 'fore', ((9.5, 25, -11.5), (17, 14, -7.5), (16.2, 4.6, -13), (16, 1.6, -17))),
                                 ('hind', 'hips', ((9, 24, 23), (15.5, 14, 16), (15, 4.8, 24.5), (15, 1.6, 20)))):
        H, K, A, B = [V(s * x, y, z) for x, y, z in points]
        LEG[kind + n] = parent, (H, K, A, B)
        up, low, foot, toes = [f'{part}_{kind}_{n}' for part in ('up', 'low', 'foot', 'toes')]
        f.bone(up, parent, H)
        f.bone(low, up, K)
        f.bone(foot, low, A)
        f.bone(toes, foot, B)
        big = kind == 'hind'
        f.beam(up, K + (H - K) * .25, H + (0, 1, 0), 10 if big else 9, 12 if big else 10, LIMB, extra=2)
        f.beam(up, K, K + (H - K) * .5, 8, 9 if big else 8, LIMB, extra=3)
        f.beam(low, A, K, 8, 8, LIMB, extra=2)
        f.box(foot, (A + B) / 2 + (0, .2, 0), (8, 5, 8), BARE.but(lit=.54))
        f.box(toes, B + (0, 0, -1), (9, 3, 5), BARE.but(lit=.54))
        for k in (-1, 0, 1):
            f.box(toes, B + (k * 3, -.1, -4.5), (3, 3, 5), STONE.but(grain='plain'), turn=(0, -k * 12, 0), grow=.04 * abs(k))
            f.beam(toes, B + (k * 3.5, -.2, -6.4), B + (k * 4, -.5, -9.4), 2, 2, CLAW)
            f.beam(toes, B + (k * 4, -.3, -9), B + (k * 4.3, -1.1, -11.4), 1, 1, CLAW.but(lit=.7))
        thigh, shin = K - H, A - K
        out, front = off(thigh, (s, 0, 0)), off(shin, (s * .6, .5, .5) if big else (s * .35, 0, -1))
        half = 5 if big else 4.5
        slab(up, H + thigh * .27 + out * half, out, thigh, (11, 11) if big else (9, 8), 'octa' if big else None, skin=CALM if big else STONE, thick=2, tilt=5)
        slab(up, H + thigh * .69 + out * (half - .5), out, thigh, (9, 8), thick=2, tilt=4)
        slab(low, K + shin * .5 + front * 4, front, shin, (8, 9 if big else 8), thick=2, tilt=3)
        if big:
            slab(up, K + off(shin, (0, .3, -1)) * 4 + (0, .8, 0), (s * .15, .35, -1), shin, (7, 5), skin=PALE, thick=2, tilt=6)  # the knee
        slab(foot, A + (0, .6, 2.4 if big else 3.4), (0, .3, 1), (0, -1, .3), (7, 6), thick=2, tilt=4)
        slab(foot, (A + B) / 2 + (0, 2.6, -.6), (0, 1, -.6), (0, -.5, -1), (7, 6), thick=2, tilt=8)

# ---------------------------------------------------------------- tail

TAIL = [(0, 22, 25.5), (0, 17, 32), (.6, 11.8, 38), (3, 7.8, 43.8), (7.4, 5.2, 48.4), (13, 4, 51.4), (18.8, 4, 52.4), (24, 5.2, 51.4), (28.6, 7.6, 48.8)]
WIDE = (13, 11, 10, 8, 7, 5, 4, 3)
tail = []
for i, (a, b) in enumerate(zip(TAIL, TAIL[1:])):
    tail.append(f.bone(f'tail{i}', tail[-1] if tail else 'hips', a))
    a, b, w = V(*a), V(*b), WIDE[i]
    way = unit(b - a)
    side = unit(np.cross(way, (0, 1, 0)))
    up = np.cross(side, way)
    m = (a + b) / 2
    f.beam(tail[-1], b, a, w, max(2, w - 1), SKIN, side=side, extra=2, grow=.04 * (i % 2))
    slab(tail[-1], m + up * (w / 2 - .6), up, way, (w - 1, 10), skin=PALE, thick=2, tilt=8)
    if i < 7:
        for s in (1, -1):
            slab(tail[-1], m + side * s * (w / 2 - .4), side * s + up * .35, way, (max(3, w - 2 - (i == 0)), 9), {1: 'pit'}.get(i), thick=2, tilt=8)
        r = m + up * (w / 2)
        spike(tail[-1], r - way * 2, r + up * (6 - .5 * i) + way * 4, 3 if i < 3 else 2, 4, PALE)

end, way = V(*TAIL[-1]), unit(V(*TAIL[-1]) - V(*TAIL[-2]))
side = unit(np.cross(way, (0, 1, 0)))
up = np.cross(side, way)
for v, long in ((up * .8, 9), (side * .75 + up * .1, 8), (side * -.75 + up * .1, 8), (up * -.3, 7)):  # it ends in a sheaf of slabs
    spike(tail[-1], end - way * 3 + v, end + way * long * .8 + v * long * .55, 3, 2, PALE)

# ---------------------------------------------------------------- wings: drawn spread in one plane, folded by rest turns

S, E, W = (5, 31), (17, 45), (31, 53)
TIPS = [(56, 49), (53, 30), (41, 15), (24, 10), (5, 18)]
FOLD = dict(wing=(0, -40, 6), wfore=(0, 4, -4), f1=(0, 6, -10), f2=(0, 4, -6), f3=(0, 2, -3))


def dent(a, b, deep=5):
    """The scallop between two fingers: points pulled towards the wrist."""
    out = []
    for k in (.2, .4, .6, .8):
        p = [a[i] + (b[i] - a[i]) * k for i in (0, 1)]
        g = deep * math.sin(math.pi * k) / math.dist(p, W)
        out.append(tuple(p[i] + (W[i] - p[i]) * g for i in (0, 1)))
    return out


SPAN = [tuple(o[i] + (p[i] - o[i]) * .92 for i in (0, 1)) for o, p in zip((W, W, W, E, TIPS[4]), TIPS)]  # the fingers stick out of the skin
EDGE = [SPAN[0]]
for a, b in zip(SPAN, SPAN[1:]):
    EDGE += dent(a, b) + [b]


def far_from(x, y, line):
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        k = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - k * dx, y - ay - k * dy))
    return best


def nearest(p):
    return min(range(4), key=lambda k: far_from(*p, RAYS[k]))


def veins(k, starts, bend=43):
    """The side veins of finger k: pairs that leave it towards its tip, shorter and shorter, up to the middle of the skin or to a symbol."""
    (px, py), (qx, qy) = RAYS[k]
    way, out = math.atan2(qy - py, qx - px), []
    for at in starts:
        a = px + (qx - px) * at, py + (qy - py) * at
        for s in (1, -1):
            d = [math.cos(way + s * math.radians(bend)), math.sin(way + s * math.radians(bend))]
            long = 0
            while long < 18 * (1 - at):
                p = [a[i] + d[i] * (long + 1.5) for i in (0, 1)]
                if nearest(p) != k or not within(*p, HULL) or any(max(abs(p[0] - x), abs(p[1] - y)) < 5.5 for _, x, y in SIGNS):
                    break
                long += 1
            if long > 2:
                out.append((a, (a[0] + d[0] * long, a[1] + d[1] * long)))
    return out


SIGNS = [('octa', 27.5, 27), ('gate', 13, 25.5)]  # in the middle of the open panels
HULL = [S, E, W] + EDGE
RAYS = [(W, TIPS[0]), (W, TIPS[1]), (W, TIPS[2]), (E, TIPS[3])]
VEINS = [veins(k, (.16, .32, .48, .64, .8)) for k in range(4)]


def membrane(s, bone, pts, z):
    """One panel of the wing; all panels share one picture."""
    x0, x1 = math.floor(min(p[0] for p in pts)), math.ceil(max(p[0] for p in pts))
    y0, y1 = math.floor(min(p[1] for p in pts)), math.ceil(max(p[1] for p in pts))

    def draw(c):
        j, i = np.mgrid[0:c.h, 0:c.w] + .5
        x, y = (x1 - i if s == 1 else x0 + i), y1 - j
        inside = c.shape([((x1 - p) if s == 1 else (p - x0), y1 - q) for p, q in pts], WING)
        near = np.min([far_from(x, y, r) for r in RAYS], 0)
        hem = far_from(x, y, EDGE)
        skin = WING.ink(np.clip(.48 + near / 40 - .2 * (hem < 1.2), 0, .95), c.w, c.h)
        c.px[inside] = skin[inside]
        pen = Canvas(c.face, c.w, c.h, c.rnd)
        col = lambda p: (x1 - p if s == 1 else p - x0) - .5
        row = lambda q: y1 - q - .5
        for name, px, py in SIGNS:
            w, h, far, near, _ = GLYPHS[name]
            x0_, y0_ = round(col(px) - w / 2), round(row(py) - h / 2)
            for lines, ink in ((far, WING.ramp[4]), (near, SIGN)):
                for line in lines:
                    stroke(line, lambda i, j: pen.set(x0_ + i, y0_ + j, ink))
        on = inside & (pen.px[..., 3] > 0)
        c.px[on] = pen.px[on]
    f.sheet(bone, (s * (x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0), draw)


for s, n in SIDES:
    out = lambda p, z=2: (s * p[0], p[1], z)
    fold = lambda k: (FOLD[k][0], s * FOLD[k][1], s * FOLD[k][2])
    f.bone('wing_' + n, 'chest', out(S), fold('wing'))
    f.beam('wing_' + n, out(S), out((12, 39)), 6, 6, METAL, extra=3)
    f.beam('wing_' + n, out((10, 37)), out(E), 5, 5, METAL, extra=2)
    f.bone('wfore_' + n, 'wing_' + n, out(E), fold('wfore'))
    f.beam('wfore_' + n, out(E), out(W), 4, 4, METAL, extra=2)
    f.beam('wfore_' + n, out(W), out((32, 57.4), 0), 2, 2, METAL, extra=1)
    f.beam('wfore_' + n, out((32, 57), 0), out((33.4, 60), -3), 1, 1, METAL.but(lit=.7), extra=1)
    rays = [('wing_' + n, E, TIPS[3])]
    for k in (1, 2, 3):
        rays.append((f.bone(f'f{k}_{n}', 'wfore_' + n, out(W), fold(f'f{k}')), W, TIPS[k - 1]))
    for i, (b, p, q) in enumerate(rays):
        m = tuple(p[i] + (q[i] - p[i]) * .5 for i in (0, 1))
        f.beam(b, out(p), out(m), 3, 3, METAL, extra=1, grow=.04 * i)
        f.beam(b, out(m), out(q), 2, 2, METAL, extra=1, grow=.04 * i)
    parts = [EDGE[5 * k:5 * k + 6] for k in range(4)]
    for i, (b, corners) in enumerate(((f'f1_{n}', [W, *parts[0]]), (f'f2_{n}', [W, *parts[1]]), (f'wfore_{n}', [W, *parts[2], E]), (f'wing_{n}', [S, E, *parts[3]]))):
        membrane(s, b, corners, 2 + .15 * i)
        for j, (a, e) in enumerate(v for pairs in VEINS for v in pairs if within(*v[1], corners)):  # they lie in the skin and fold with it
            f.beam(b, out(a), out(e), 1, 1, METAL.but(lit=.72, grain='plain'), extra=.6, grow=.03 * (j % 4) - .12)

# ---------------------------------------------------------------- the mesh: carved symbols that go on out of the stone into the air

NET = []
THIN = .5  # the mesh is drawn larger and kept at this size by the animations, so that its lines are thinner than a pixel


def wire(b, p, q):
    """A straight line from p to q; `b` hangs in the place it is scaled about."""
    at = f.bones[b]['at']
    f.beam(b, at + (p - at) / THIN, at + (q - at) / THIN, 1, 1, THREAD)


def mesh(name, bone):
    """The figure carved in the slab, twice more in the air above it and smaller each time, held by lines from its corners.
    Returns the place of a corner of the upper one."""
    at, m, (wide, high), glyph = ROOT[name]
    w, h, lines, _, corners = CLEAR[glyph]
    b = f.bone('net_' + name, bone, at)
    NET.append(b)
    mid = V((wide - w) / 2 - (wide - w) // 2, (high - h) / 2 - (high - h + 1) // 2, 0)
    size = lambda out: 1 - .03 * out

    def corner(k, out):
        i, j = corners[k]
        return at + m @ (mid + V(((w - 1) / 2 - i) * size(out), ((h - 1) / 2 - j) * size(out), -out))
    for out, alpha in ((3, 110), (6.5, 150)):
        k = size(out) / THIN
        f.sheet(b, at + m @ (mid + V(0, 0, -out)) / THIN, (round((w - 1) * k) + 1, round((h - 1) * k) + 1), lambda c: [
            stroke([(i * k, j * k) for i, j in line], lambda i, j: c.set(i, j, FAINT, True, alpha)) for line in lines[:2 if out < 5 else 9]], turn=degrees(m))
    for k in range(4):
        wire(b, corner(k, 0), corner(k, 6.5))
    return lambda k: corner(k, 6.5)


for s, n in SIDES:
    shoulder, back, loin = mesh('shoulder_' + n, 'fore'), mesh('back_' + n, 'chest'), mesh('loin_' + n, 'hips')
    b = f.bone('net_' + n, 'fore', back(0))  # what ties them to one another and to the neck
    NET.append(b)
    near = lambda p, make: min((make(k) for k in range(4)), key=lambda q: np.linalg.norm(q - p))
    wire(b, near(back(0), shoulder), near(shoulder(1), back))
    wire(b, near(loin(0), back), near(back(2), loin))
    neckroot = swan(.7) + V(s * 7, 0, 1)
    wire(b, near(neckroot, back), neckroot)

for s, n in SIDES:
    b = f.bone('float_' + n, 'chest', (s * 15, 46, -24))
    f.item('right' if s == 1 else 'left', b, (s * 15, 46, -24), size=1.2)

# ---------------------------------------------------------------- motion

TAU = 2 * math.pi


def now(a, bone, k):
    """Where a bone is at key k of an animation, with the tracks set so far."""
    b = f.bones[bone]
    row = lambda kind, rest: np.array(a.tracks[kind, bone][k][1:]) if (kind, bone) in a.tracks else np.array(rest, float)
    m = np.eye(4)
    m[:3, :3] = matrix(np.array(b['turn']) + row('turn', (0, 0, 0))) @ np.diag(row('size', (1, 1, 1)))
    m[:3, 3] = b['at'] - (f.bones[b['parent']]['at'] if b['parent'] else 0) + row('move', (0, 0, 0))
    return now(a, b['parent'], k) @ m if b['parent'] else m


def plant(a, leg, path):
    """Bends a leg so that the ball of its foot follows `path(t)`: (offset from its rest, pitch of the foot, pitch of the toes).
    Set the tracks of the body first."""
    parent, (H, K, A, B) = LEG[leg]
    up, low = K - H, A - K
    c, d = up[1] * low[1] + up[2] * low[2], up[1] * low[2] * -1 + up[2] * low[1]
    tilt = math.atan2(d, c)
    turns = []
    for k in range(a.keys + 1):
        off, pitch, toe = path(k / a.keys)
        m = now(a, parent, k)
        spin = m[:3, :3]
        goal = np.linalg.solve(spin, B + off + matrix((pitch, 0, 0)) @ (A - B) - m[:3, 3]) + f.bones[parent]['at'] - H
        far, most = np.linalg.norm(goal), (np.linalg.norm(up) + np.linalg.norm(low)) * .995
        if far > most:
            if a.loop:
                print(f'  !! {leg} too short at {k / a.keys:.2f}: {far:.1f} of {most:.1f}')
            goal *= most / far
        want = (goal @ goal - up @ up - low @ low) / 2 - up[0] * low[0]
        bend = tilt - math.copysign(math.acos(np.clip(want / math.hypot(c, d), -1, 1)), tilt)
        v = up + matrix((math.degrees(bend), 0, 0)) @ low
        y = -math.sqrt(max(0, goal[0] ** 2 + goal[1] ** 2 - v[0] ** 2))
        wrap = lambda r: (math.degrees(r) + 180) % 360 - 180
        one = wrap(math.atan2(goal[2], y) - math.atan2(v[2], v[1])), 0, wrap(math.atan2(goal[1], goal[0]) - math.atan2(y, v[0]))
        turns.append((one, (math.degrees(bend), 0, 0), degrees((spin @ matrix(one) @ matrix((math.degrees(bend), 0, 0))).T @ matrix((pitch, 0, 0))), (toe - pitch, 0, 0)))
    kind, n = leg[:4], leg[4:]
    for j, part in enumerate(('up', 'low', 'foot', 'toes')):
        a.tracks['turn', f'{part}_{kind}_{n}'] = [(k / a.keys, *row[j]) for k, row in enumerate(turns)]


def loop(points):
    """`ease` over a cycle that starts and ends alike."""
    curve = ease(points)
    return lambda p: curve(p % 1)


def net(a):
    """The meshes breathe out of the stone, each at its own time."""
    for i, b in enumerate(NET):
        a.size(b, *[wave(.015, .27 * i, mid=THIN)] * 3)


REST = lambda t: ((0, 0, 0), 0, 0)
a = f.anim('idle', 6, keys=24)
a.move('root', x=wave(.7), y=wave(.25, .2, 2, mid=-.3)).turn('root', z=wave(.8, .02))
a.turn('chest', x=wave(.9, .1, 2)).size('chest', x=wave(.012, .05, 2, mid=1), y=wave(.01, .05, 2, mid=1))
for i, b in enumerate(neck):
    a.turn(b, x=wave((-1.7, -1.1, 1.1, 1.5)[i], .05 - .05 * i, 2), y=wave(3, -.08 * i))
a.turn('head', x=wave(1, -.2, 2, mid=1), y=wave(4, -.36), z=wave(1.6, -.4))
a.turn('jaw', x=wave(-1, .1, 2, mid=-1))
for s, n in SIDES:
    a.tracks['size', 'eye_' + n] = [(t, 1, y, 1) for t, y in ((0, 1), (.27, 1), (.28, 1), (.292, .1), (.305, 1), (.8, 1), (.81, 1), (.822, .1), (.835, 1), (.845, 1), (1, 1))]
    a.turn('wing_' + n, y=wave(5 * s, .05), z=wave(3 * s, .08, 2)).turn('wfore_' + n, z=wave(3 * s, -.02, 2))
    for k in (1, 2, 3):
        a.turn(f'f{k}_{n}', z=wave((4 - k) * 1.5 * s, -.08 - .03 * k, 2), y=wave(2 * s, -.1))
    a.move('float_' + n, y=wave(1, .25 * s, 1), z=wave(.4, .1, 2)).turn('float_' + n, z=wave(3 * s, .3))
    plant(a, 'fore' + n, REST)
    plant(a, 'hind' + n, REST)
for i, b in enumerate(tail):
    a.turn(b, y=wave(3.5 + .9 * i, -.09 * i), x=wave(.5 + .1 * i, .3 - .1 * i, 2, mid=-.2))
net(a)

CARRY = .56  # share of a cycle that a foot stays on the ground
REACH = f.stride * 16 / f.scale * CARRY  # so far it is carried back meanwhile
heel = loop([(0, 0), (.3, 0), (CARRY, -30), (.7, -52), (.88, -16), (1, 0)])
toe = loop([(0, 0), (.44, 0), (CARRY, -14), (.72, -34), (.9, 6), (1, 0)])
lift = loop([(0, 0), (CARRY, 0), (.76, 4.6), (.9, 2.4), (1, 0)])


def stride(shift, lean):
    """A foot's way: back with the ground, then up and forward in an arc."""
    def path(t):
        p = (t + shift) % 1
        q = (p - CARRY) / (1 - CARRY)
        z = REACH * (p / CARRY - .5) if p < CARRY else REACH * (.5 - q * q * (3 - 2 * q))
        droop = max(0, -math.sin(math.radians(toe(p)))) * 12
        return (0, lift(p) + droop, z + lean), heel(p), toe(p)
    return path


a = f.anim('walk', 1.15, keys=24)
a.move('root', x=wave(.8, .02), y=wave(.5, .12, 2, mid=-1.1)).turn('root', z=wave(-1.5, .3))
a.turn('hips', y=wave(-6, .25), z=wave(2, .3)).turn('fore', y=wave(6, .25), z=wave(-2, .3)).turn('chest', x=wave(1, .1, 2, mid=-1))
for i, b in enumerate(neck):
    a.turn(b, x=wave((1.4, .8, -.8, -1)[i], .05, 2, mid=(-4, -2, 2, 2)[i]), y=wave((-1, -1.5, -2, -1.5)[i], .22 - .03 * i))
a.turn('head', x=wave(.8, -.1, 2, mid=2), z=wave(1, .3)).turn('jaw', x=wave(-1.2, .1, 2, mid=-1.2))
for s, n in SIDES:
    p = 0 if s == 1 else .5
    plant(a, 'fore' + n, stride(p, 1.5))
    plant(a, 'hind' + n, stride(p + .47, 1))
    a.turn('wing_' + n, y=wave(3 * s, .1, 2), z=wave(2.5 * s, -.12, 2)).turn('wfore_' + n, z=wave(2.5 * s, -.24, 2))
    for k in (1, 2, 3):
        a.turn(f'f{k}_{n}', z=wave((4 - k) * 1.2 * s, -.32, 2))
    a.move('float_' + n, y=wave(.6, .3, 2))
for i, b in enumerate(tail):
    a.turn(b, y=wave(5 + .6 * i, .2 - .1 * i), x=wave(.8, -.1 * i, 2, mid=(-4, 0, 0, 1, 1, 1, 0, 0)[i]))

a = f.anim('air', 1.2, keys=24)
a.move('root', y=wave(2.6, -.25, mid=2)).turn('root', x=wave(2, -.1, mid=1))
a.turn('chest', x=wave(2, .1, mid=-2)).turn('hips', x=-3)
for i, b in enumerate(neck):  # stretched out before it, a little above level
    a.turn(b, x=wave((1.6, 1.4, -1, -1.4)[i], -.1 - .05 * i, mid=(-22, -20, -19, -3)[i]))
a.turn('head', x=wave(-1.4, -.3, mid=60)).turn('jaw', x=wave(-2, 0, mid=-3))
for s, n in SIDES:
    a.turn('wing_' + n, x=wave(8, .02, mid=-44), y=wave(5 * s, .5, mid=32 * s), z=wave(33 * s, .25, mid=6 * s))
    a.turn('wfore_' + n, z=wave(16 * s, .1, mid=3 * s), x=wave(4, .1), y=wave(4 * s, .4, mid=-4 * s))
    for k in (1, 2, 3):  # spread on the way down, half closed on the way up
        a.turn(f'f{k}_{n}', z=lambda t, w=s * FOLD[f'f{k}'][2]: w * (.6 * max(0, -math.sin(TAU * t)) - 1), x=wave(8, .02), y=-.8 * s * FOLD[f'f{k}'][1])
    a.turn('up_fore_' + n, x=wave(3, .05, mid=-50), z=-5 * s).turn('low_fore_' + n, x=wave(4, 0, mid=-47)).turn('foot_fore_' + n, x=wave(5, -.1, mid=-36)).turn('toes_fore_' + n, x=wave(5, -.2, mid=-40))
    a.turn('up_hind_' + n, x=wave(3, .3, mid=-72), z=-6 * s).turn('low_hind_' + n, x=wave(4, .2, mid=48)).turn('foot_hind_' + n, x=wave(5, .1, mid=-112)).turn('toes_hind_' + n, x=wave(5, 0, mid=-36))
    a.move('float_' + n, x=6 * s, y=wave(1.5, .1, mid=-10), z=-14)
for i, b in enumerate(tail):
    a.turn(b, x=wave(3, -.2 - .1 * i, mid=(-14, 6, 5, 2, 0, -1, -2, -3)[i]), y=wave(1.5, -.1 * i, mid=(0, -1, -4, -6, -6, -4, -3, -2)[i]))

a = f.anim('attack', .5, loop=False, keys=20)
beat = lambda coil, hit, settle=0.: ease([(0, 0), (.27, coil), (.48, hit), (.62, hit * .92), (.82, settle), (1, 0)])
a.turn('root', x=beat(38, -6), y=beat(-5, 7)).move('root', y=beat(1, .5), z=beat(3, -5))
a.turn('chest', x=beat(5, -5), y=beat(-6, 6)).turn('hips', x=beat(-6, 2))
for i, b in enumerate(neck):
    a.turn(b, x=beat((-6, -4, 0, -8)[i], (-20, -22, -8, 12)[i], (-2, -1, 1, 1)[i]))
a.turn('head', x=beat(-22, 24, 2)).turn('jaw', x=ease([(0, 0), (.24, -8), (.42, -30), (.54, -27), (.64, 0), (1, 0)]))
blow = [ease(q) for q in ([(0, 0), (.27, 3), (.48, -3), (.62, -3), (1, 0)], [(0, 0), (.27, 33), (.48, 12), (.62, 8), (.85, 0), (1, 0)],
                          [(0, 0), (.27, -7), (.48, -26), (.62, -24), (.85, 0), (1, 0)], [(0, 0), (.27, 58), (.48, -14), (.62, -18), (.85, 0), (1, 0)])]
plant(a, 'forer', lambda t: ((blow[0](t), blow[1](t), blow[2](t)), blow[3](t), blow[3](t) - ease([(0, 0), (.27, 24), (.5, -22), (.85, 0), (1, 0)])(t)))
hop = [ease(q) for q in ([(0, 0), (.27, 24), (.46, 0), (1, 0)], [(0, 0), (.27, 3), (.46, 0), (1, 0)], [(0, 0), (.27, -40), (.46, 0), (1, 0)])]
plant(a, 'forel', lambda t: ((0, hop[0](t), hop[1](t)), hop[2](t), hop[2](t)))
for s, n in SIDES:
    plant(a, 'hind' + n, REST)
    a.turn('wing_' + n, y=beat(16 * s, -14 * s, -3 * s), z=beat(24 * s, -8 * s, 2 * s)).turn('wfore_' + n, z=beat(10 * s, -8 * s), y=beat(4 * s, -8 * s))
    for k in (1, 2, 3):
        a.turn(f'f{k}_{n}', z=beat(-.8 * s * FOLD[f'f{k}'][2], .5 * s * FOLD[f'f{k}'][2]))
    a.move('float_' + n, y=beat(4, -6), z=beat(6, -14)).turn('float_' + n, x=beat(-30, 50))
for i, b in enumerate(tail):
    a.turn(b, x=beat((-29, -6, -2, 0, 0, 1, 2, 2)[i], (0, 1, 0, 0, 0, 0, -2, -3)[i]), y=beat(4, -5, 1))

a = f.anim('appear', 1.3, loop=False, keys=26)
out_ = lambda v, at=.2, end=.75, over=-.12: ease([(0, v), (at, v), (end, v * over), (1, 0)])
a.move('root', y=out_(-4.8, .15, .6))
a.turn('chest', x=out_(-6, .1, .6))
for i, b in enumerate(neck):
    a.turn(b, x=out_((-34, -26, -8, 14)[i], .15 + .03 * i, .66 + .03 * i))
a.turn('head', x=out_(20, .3, .8))
for s, n in SIDES:
    plant(a, 'fore' + n, REST)
    plant(a, 'hind' + n, REST)
    a.turn('wing_' + n, y=out_(-26 * s, .25, .72, -.5), z=out_(-21 * s, .2, .7, -.4)).turn('wfore_' + n, z=out_(-24 * s, .28, .76))
    for k in (1, 2, 3):
        a.turn(f'f{k}_{n}', z=out_((-26, -15, -6)[k - 1] * s, .34, .82))
for i, b in enumerate(tail):
    a.turn(b, y=out_(14, .1 + .03 * i, .6 + .04 * i, -.2), x=out_((-23, 7, 5, 4, 3, 1, 0, 0)[i], .15, .6, 0))
for i, b in enumerate(NET):
    a.size(b, *[ease([(0, 1.05 - THIN), (.4 + .04 * i, 1.05 - THIN), (.7 + .04 * i, 1.08), (1, 1)])] * 3)
f.export()
