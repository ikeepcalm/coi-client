"""Mother: a swelling mound of flesh under a mantle of black soil. A bowed, faceless, hooded shape; ripe wheat stands on it as
crown and mane, mushrooms break out of its sides, and green vines wind round it and hang down as its two arms."""
import math

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, rgb, wave


# ---------------------------------------------------------------- materials of its own

def around(face, w, h, size):
    """Where the pixels of a box's face lie, measured from its middle. What is painted by place runs on over edges and boxes."""
    W, H, D = size
    j, i = np.mgrid[0:h, 0:w] + .5
    one = np.ones((h, w))
    return {'front': (W / 2 - i, H / 2 - j, -D / 2 * one), 'back': (i - W / 2, H / 2 - j, D / 2 * one), 'right': (W / 2 * one, H / 2 - j, D / 2 - i),
            'left': (-W / 2 * one, H / 2 - j, i - D / 2), 'top': (W / 2 - i, H / 2 * one, D / 2 - j), 'bottom': (W / 2 - i, -H / 2 * one, D / 2 - j)}[face]


def loam(self, face, w, h, x, y, rnd):
    """Wet earth: soft lumps in few tones, some crumbs with a shadow; what lies on top shines here and there."""
    n = self._noise(w, h, rnd, 4) + .6 * self._noise(w, h, rnd, 2)
    q = np.floor(n * 6) / 6
    up = np.vstack([q[:1], q[:-1]])
    t = .42 * q + .1 * (q > up) - .08 * (q < up)
    for _ in range(w * h // 44):
        i, j = rnd.randrange(h), rnd.randrange(w)
        t[i, j] += .34
        t[min(h - 1, i + 1), j] -= .2
    return t


class Soil(Mat):
    def paint(self, face, w, h, rnd):
        px = super().paint(face, w, h, rnd)
        if face == 'top':  # cool light on the wet
            for _ in range(w * h // 34):
                i, j = rnd.randrange(h), rnd.randrange(w)
                px[i, j:j + rnd.randrange(1, 3), :3] = rgb('#75808a')
        return px


def rope(self, face, w, h, x, y, rnd):
    """Vine bark: long fibres with a lit ridge and small leaf scars."""
    ridge = np.cos((x + .8 * self._noise(w, h, rnd, 4) * 2) * 6.28 / self.size + rnd.random() * 6)
    t = .14 * ridge + .12 * self._noise(w, h, rnd, 3)
    if face not in ('top', 'bottom') and h > 5:
        t[rnd.randrange(1, h - 2), :] -= .2
    return t


Mat._loam, Mat._rope = loam, rope

FLESH = Mat(['#2c071b', '#500d22', '#79172a', '#a22a35', '#c24a43', '#da715c', '#eda184'], soft=.2, lit=.5, edge=.3)
DEEP = FLESH.but(lit=.3)
ROSE = Mat(['#37091f', '#610f28', '#8b2031', '#b23b3f', '#cb5a50', '#de7a68', '#eda184'], soft=.2, lit=.53, edge=.3)
SOIL = Soil(['#140d0c', '#1f1513', '#2b1d19', '#38261f', '#4b3429', '#634638', '#86624a'], 'loam', soft=.05, lit=.46, edge=.9)
VINE = Mat(['#16290f', '#274317', '#3d6423', '#5b892f', '#85ab45', '#b9cf6c'], 'rope', size=3, soft=.15, lit=.52, edge=.4)
WHEAT = Mat(['#6b3d12', '#9a6119', '#c98c27', '#e8b53d', '#f8d566', '#fff0a8'], 'plain', soft=.1, lit=.75, edge=0, contrast=.4)
STRAW = Mat(['#8a5a1c', '#b57a26', '#d99a35', '#f2bd55'], 'plain', soft=.1, edge=0)
RED = Mat(['#6b0d18', '#9c1a1a', '#cb2d1d', '#e6502a', '#f57d48'], soft=.2, lit=.56)
BROWN = Mat(['#5a3520', '#80512e', '#a87543', '#cb9b62', '#e5c188', '#f4deb0'], soft=.2, lit=.52)
STEM = Mat(['#8b6a50', '#b39473', '#d6bd97', '#eedfba', '#fbf4dc'], 'rope', size=3, soft=.15, lit=.62, contrast=.6)
SPORE = Mat(['#d9921c', '#ffc53a', '#ffe88a'], 'plain', glow=True, edge=0, lit=.6)
SPOT, SPOT_SIDE, SPOT_LOW = '#fdf3d8', '#fff1d0', '#f0dcae'
WINE, EMBER, FAINT = '#5c1230', '#e0523e', '#a8303a'

f = Form('mother', scale=.95, stride=2.2, look={'neck': .3, 'head': .7})
SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- helpers

def at(a, r, y):
    """A point on the mound: `a` degrees from the front towards its right, `r` from the bent line it is built round."""
    z = float(np.interp(y, (0, 14, 28, 40), (1, 3, 3.5, 0)))
    a = math.radians(a)
    return np.array([r * 1.08 * math.sin(a), y, z - r * math.cos(a)])


def along(a):
    """The direction round the mound at that angle."""
    a = math.radians(a)
    return np.array([math.cos(a), 0, math.sin(a)])


def unit(v):
    return np.array(v, float) / np.linalg.norm(v)


# veins as (angle, height) lines on the mound, so that they run on from muscle to muscle; the first ones carry the ember of the heart
VEINS = [(EMBER, (16, 32.5), [(6, 33), (13, 30), (8, 26), (14, 22), (9, 17), (15, 12), (19, 8), (24, 3)]),
         (FAINT, (12, 23), [(-58, 31), (-66, 26), (-59, 20), (-66, 14), (-62, 9), (-66, 3)]),
         (FAINT, (11, 21), [(120, 27), (111, 21), (118, 15), (111, 9), (112, 3)]),
         (None, None, [(8, 26), (-6, 23), (-14, 25)]), (None, None, [(14, 22), (31, 17), (33, 13)]),
         (None, None, [(-66, 26), (-50, 22), (-44, 16)]), (None, None, [(111, 21), (98, 24)])]


def bleed(face, c, size, turn, mid):
    """Paint the veins on one face of a box that lies at `mid`."""
    x, y, z = np.tensordot(matrix(turn), np.stack(around(face, c.w, c.h, size)), 1) + np.array(mid)[:, None, None]
    a = np.degrees(np.arctan2(x / 1.08, np.interp(y, (0, 14, 28, 40), (1, 3, 3.5, 0)) - z))
    for colour, span, path in VEINS[::-1]:
        for (a0, y0), (a1, y1) in zip(path, path[1:]):
            u, v, du, dv = ((a - a0 + 180) % 360 - 180) * .23, y - y0, (a1 - a0) * .23, y1 - y0
            k = np.clip((u * du + v * dv) / (du * du + dv * dv), 0, 1)
            far = np.hypot(u - k * du, v - k * dv)
            wide = far < np.where(y < 15, .42, 1. if colour == EMBER else .52)
            c.px[wide, :3] = rgb(WINE)
            c.lit[wide] = False
        if colour:
            for (a0, y0), (a1, y1) in zip(path, path[1:]):
                u, v, du, dv = ((a - a0 + 180) % 360 - 180) * .23, y - y0, (a1 - a0) * .23, y1 - y0
                k = np.clip((u * du + v * dv) / (du * du + dv * dv), 0, 1)
                hot = (np.hypot(u - k * du, v - k * dv) < .52) & (y > span[0]) & (y < span[1])
                c.px[hot, :3] = rgb(colour)
                c.lit[hot] = True


def muscle(bone, p, q, wide, deep, skin, a):
    """A swollen muscle from p to q: four boxes in one another, shaded together as one egg."""
    p, q = np.array(p, float), np.array(q, float)
    long = max(6, round(float(np.linalg.norm(q - p))))
    k = f.count
    turn = aim(q - p, along(a))
    for size in ((wide, long, deep), (wide - 4, long - 4, deep + 2), (wide - 3, long + 4, deep - 4), (wide + 2, long - 6, deep - 3))[:4 if wide > 10 else 3]:
        def draw(face, c, size=size):
            x, y, z = around(face, c.w, c.h, size)
            e = np.stack([x / (wide / 2 + 1), y / (long / 2 + 1), z / (deep / 2 + 1)])
            nx, ny, nz = e / np.linalg.norm(e, axis=0)
            slow = np.sin(x * .55 + y * .23 + k) + np.sin(y * .47 - z * .4 + k * 2.3) + np.sin(x * .31 - y * .4 + z * .5 + k * 1.7)
            t = skin.lit + .25 * ny - .1 * nz + .08 * slow - .2 * np.clip(np.abs(nx) - .62, 0, 1) - .2 * np.clip(-ny - .6, 0, 1)
            fibre = np.cos((np.arctan2(x, 1 + np.abs(z)) * wide * .62 + .9 * np.sin(y * .28 + k)) * 6.28 / 5)
            c.px[:] = skin.ink(t + .07 * fibre - .1 * (fibre < -.93), c.w, c.h)
            bleed(face, c, size, turn, (p + q) / 2)
        f.box(bone, (p + q) / 2, size, skin, turn=turn, draw=draw)


LEAVES = {
    'broad': ('...o...', '..olo..', '.olhmo.', 'ollhmmo', 'olmhmdo', 'ollhmmo', 'olmhmdo', '.olhmo.', '..oho..', '...h...'),
    'long': ('...o...', '..olo..', '..olo..', '.olhmo.', '.olhmo.', 'ollhmmo', 'olmhmdo', 'ollhmmo', 'olmhmdo', '.olhmo.', '.olhdo.', '..oho..', '...h...'),
    'small': ('..o..', '.olo.', 'olhmo', 'olhdo', '.oho.', '..h..')}
GREENS = dict(o='#2f6f2b', d='#397c2c', m='#559e37', l='#86c34e', h='#cfe98a')


def leaf(bone, root, direction, kind='broad', facing=(0, .4, -1)):
    """A flat leaf that grows from `root` along `direction` and turns its face to `facing`."""
    rows, d = LEAVES[kind], unit(direction)
    f.sheet(bone, np.array(root, float) + d * (len(rows) / 2 - .5), (len(rows[0]), len(rows)), lambda c: c.art(rows, GREENS), turn=aim(d, np.cross(d, facing)))


def grains(face, c):
    """An ear: a light spine and plump kernels in pairs beside it."""
    m = c.w // 2
    if face in ('top', 'bottom'):
        c.fill(WHEAT.but(ramp=['#b06a1c', '#b06a1c', '#b06a1c'], lit=.5))
        c.set(m, m, '#ffd873')
        for x, y in ((m - 1, m), (m + 1, m), (m, m - 1), (m, m + 1)):
            c.set(x, y, '#f0a238')
        return
    for y in range(c.h):
        for x in range(c.w):
            k = y % 3
            c.set(x, y, (('#ffdb70', '#ffc94a', '#f09a30') if x == m else ('#cc721c', '#ffbf48', '#ffa632'))[k])
        if y > c.h * .6:
            c.px[y, :, :3] = c.px[y, :, :3] * (.95, .88, .78)


def ear(bone, root, direction, stalk=8, long=9, wide=3, droop=(0, 0, 0), side=(1, 0, 0), beard=True):
    """One stalk of wheat; the ear itself leans further by `droop`. `beard`: long awns, else only its kernels stand out."""
    root, d = np.array(root, float), unit(direction)
    top = root + d * stalk
    f.beam(bone, root, top, 1, 1, STRAW, side=side, extra=1)
    e = unit(d + np.array(droop, float))
    f.beam(bone, top - e * .5, top + e * (long - 3 * beard), wide, wide, WHEAT, side=side, draw=grains)
    if beard:
        f.beam(bone, top + e * (long - 3), top + e * long, 2, 2, WHEAT, side=side, draw=tip)
    w, h = (wide + 6, long + 3) if beard else (wide + 2, long + 3)

    def draw(c):
        m = (w - 1) // 2
        if not beard:  # plump kernels, left and right in turn
            for y in range(3, h - 1):
                for s in (1, -1):
                    if (y + (s > 0)) % 3:
                        c.set(m + s * 2, y, ('#ffc452', '#e08c28')[(y + (s > 0)) % 3 - 1])
            c.art(('..k..', '.klk.', '.dkd.', '.klk.'), dict(k='#ffbf48', l='#ffe28a', d='#d97f22'), m - 2, 0)
            return
        for y in range(h - 3, 4, -3):
            for s in (1, -1):
                c.line(m + s, y, m + s * 3, y - 4, '#e8962e')
                c.set(m + s * 3, y - 4, '#ffd669')
                c.set(m + s * 2, y, '#ffbe48')
        for s in (-1, 0, 1):
            c.line(m + s, 4, m + s * 2, abs(s), '#ffd669')
    f.sheet(bone, top + e * (h / 2 - 1), (w, h), draw, turn=aim(e, side))


def tip(face, c):
    """The slim end of an ear."""
    for y in range(c.h):
        for x in range(c.w):
            c.set(x, y, ('#fff0a8', '#ffcb5c')[(x + y) % 2] if face in ('top', 'bottom') else ('#ffe390', '#ffbc4c', '#e8952f')[min(y, 2)])


def shroom(name, bone, a, y, wide, stem=6, mat=RED, out=.6, side=0., deep=3., turn=0, root=None):
    """A mushroom on its own bone, growing out of the mound at angle `a` and height `y`; `out`, `side`: how it leans. Spores
    shine in its gills. The cap is a dome of layers, painted by direction, so that light and spots run on from box to box."""
    r = math.radians(a)
    away = np.array([math.sin(r), 0, -math.cos(r)])
    d = unit(away * out + along(a) * side + [0, 1, 0])
    root = surface(a, y) - away * deep if root is None else np.array(root, float)
    f.bone(name, bone, root, aim(d))
    x, y, z = root
    thick = max(2, round(wide / 3))
    f.box(name, (x, y + (stem - deep - 2) / 2, z), (thick, stem + int(deep) + 2, thick), STEM, turn=(0, turn, 0))
    y += stem
    big = wide >= 8
    cut = 4 if big else 2
    if mat is BROWN:  # a flat umbrella with a knob
        layers = [(wide, 2, 1), (wide - 5, 2, 2.6), (3, 1, 4)] if big else [(wide, 1, .5), (wide - 2, 1, 1.5), (wide - 4, 1, 2.4)]
    else:
        layers = [(wide, 3, 1.5), (wide - 2, 2, 3.5), (wide - 6, 1, 5)] if big else [(wide, 2, 1), (wide - 2, 2, 2.4)]
    high = layers[-1][2] + 1
    spots = [(unit(v), s) for v, s in (((.25, 1, -.35), 2.1), ((.8, .6, -.75), 1.9), ((-.75, .65, -.6), 1.7), ((-.95, .45, .5), 2), ((.75, .6, .75), 1.8),
                                       ((-.1, .3, -1), 1.5), ((.1, .5, 1), 2), ((1, .22, .05), 1.4), ((-1, .2, -.15), 1.3))]
    if big:
        f.box(name, (x, y - 2, z), (thick + 2, 1, thick + 2), STEM.but(lit=.75), turn=(0, turn + 45, 0))
    for k, (w, h, up) in enumerate(layers):
        for m, size in enumerate(((w, h, w - cut), (w - cut, h, w)) if w > cut + 2 and (big or k == 0) else ((w, h, w),)):
            def draw(face, c, size=size, up=up, k=k):
                if face == 'bottom':
                    for i in range(c.w):
                        for j in range(c.h):
                            spoke = round(math.atan2(j + .5 - c.h / 2, i + .5 - c.w / 2) * 20 / 6.28)
                            c.set(i, j, ('#f0dfb6', '#c0a076')[spoke % 2])
                            if big and spoke % 2 and .22 < math.hypot(i + .5 - c.w / 2, j + .5 - c.h / 2) / wide < .42:
                                c.set(i, j, '#e59a24' if spoke % 4 == 1 else '#ffc53a', glow=True)
                    return
                px, py, pz = around(face, c.w, c.h, size)
                e = np.stack([px / wide * 2, (py + up) / high, pz / wide * 2])
                n = e / np.linalg.norm(e, axis=0)
                t = mat.lit + .42 * (n[1] - .55) - .07 * n[2] + .05 * np.sin(px * .7 + pz * .5 + up)
                if k == 0 and face != 'top':
                    t[-1] -= .16
                if k and face != 'top':
                    t += .16
                c.px[:] = mat.ink(t, c.w, c.h)
                if mat is RED:
                    for v, s in spots[::1 if wide > 8 else 2]:
                        s = s * (.9 if wide > 8 else .62) / wide * 2
                        far = np.linalg.norm(n - v[:, None, None], axis=0)
                        c.px[far < s, :3] = rgb(SPOT if face == 'top' else SPOT_SIDE)
                        c.px[(far < s) & (n[1] < v[1] - s * .45), :3] = rgb(SPOT_LOW)
                else:  # rings: dark round the knob, a pale brim, gills under its edge
                    far = np.hypot(px, pz) / wide * 2
                    t += .2 * (far > .84) - .16 * ((far > .4) & (far < .68)) - .1 * (far < .25)
                    c.px[:] = mat.ink(t, c.w, c.h)
                    if k == 0 and face != 'top':
                        for i in range(c.w):
                            c.set(i, c.h - 1, ('#f0dfb6', '#a87f58')[i % 2])
            f.box(name, (x, y + up, z), size, mat, turn=(0, turn, 0), draw=draw, grow=.04 * m + .03 * k)


def lump(bone, middle, size, turn=(0, 0, 0), lit=.46):
    f.box(bone, middle, size, SOIL.but(lit=lit), turn=turn)


def mantle(bone, a, r0, y0, r1, y1, wide, deep, lit=.44, hang=0):
    """A slab of soil that lies on the slope of the mound; `hang`: how far its lower edge crumbles away over the flesh."""
    p, q = at(a, r0, y0), at(a, r1, y1)
    f.beam(bone, p, q, wide, deep, SOIL.but(lit=lit), side=along(a))
    if hang:
        def draw(c):
            c.fill(SOIL.but(lit=lit - .06, edge=0))
            c.ragged(hang - 1)
        d = unit(q - p)
        f.sheet(bone, p - d * (hang / 2 - 1.5) + np.cross(d, along(a)) * (deep / 2 + .3), (wide, hang + 3), draw, turn=aim(d, along(a)))


def surface(a, y, bones=('base', 'trunk', 'trunk_f', 'chest', 'chest_f')):
    """The outermost point of the mound at that angle and height."""
    rest = f.world()
    line = np.array([at(a, r, y) for r in np.arange(30, 4, -.25)])
    best = len(line) - 1
    for name, m in rest.items():
        if name.split('~')[0] in bones:
            for c in f.bones[name]['cubes']:
                q = (line - m[:3, 3]) @ m[:3, :3] + f.bones[name]['at'] - c['at']
                hit = np.flatnonzero(((q >= 0) & (q <= c['size'])).all(1))
                if min(c['size']) and len(hit):
                    best = min(best, hit[0])
    return line[best]


# ---------------------------------------------------------------- the mound

f.bone('ground', None, (0, 0, 0))
f.bone('body', 'ground', (0, 0, 1))
f.bone('base', 'body', (0, 2, 1))
f.bone('trunk', 'body', (0, 12, 3))
f.bone('trunk_f', 'trunk', (0, 14, 3))
f.bone('chest', 'trunk', (0, 27, 3.5))
f.bone('chest_f', 'chest', (0, 29, 3.5))

f.box('base', (0, 8.5, 1.5), (24, 11, 22), DEEP)
f.box('trunk_f', (0, 20, 3), (24, 20, 22), DEEP)
f.box('chest_f', (0, 32, 2), (16, 15, 13), DEEP)

DARK, PALE = FLESH.but(lit=.42), FLESH.but(lit=.56)
# sagging folds of the skirt, all leaning the same way; never a pale one in the middle of the front or the back
for a, w, high, skin, lean in ((12, 16, 14, DARK, 14), (49, 10, 15, ROSE, 9), (70, 10, 13.5, FLESH, 15), (102, 15, 16, FLESH, 10), (144, 15, 14, PALE, 14), (187, 16, 16, DARK, 20),
                               (222, 10, 14.5, ROSE, 11), (243, 10, 13, FLESH, 17), (275, 15, 16, FLESH, 10), (322, 16, 15, PALE, 13)):
    muscle('base', at(a - lean / 2, 17.4, 5), at(a + lean / 2, 12.5, high), w, 10, skin, a)
for a, w, skin in ((28, 16, PALE), (118, 16, FLESH), (208, 16, DARK), (-62, 16, FLESH)):
    muscle('trunk_f', at(a - 9, 12.6, 9), at(a + 9, 7.6, 30), w, 10, skin, a)
for a, w, skin, y in ((-10, 14, DARK, 31), (58, 12, DARK, 33), (-72, 12, DARK, 33)):
    muscle('chest_f', at(a + 8, 7.5, 22), at(a - 6, 4.6, y), w, 8, skin, a)

# root-like folds it rolls on
def sinew(face, c):
    """The vein that comes down the mound runs out along the root."""
    if face in ('front', 'top'):
        for y in range(c.h):
            c.set(c.w // 2 + (y % 5 > 2), y, WINE)


FOLDS = [(24, 1, .0), (66, 1, .3), (112, 1, .6), (156, 1, .85), (-24, -1, .5), (-66, -1, .8), (-112, -1, .1), (-156, -1, .35)]
for i, (a, s, _) in enumerate(FOLDS):
    skin = FLESH.but(lit=(.5, .56, .46)[i % 3])
    f.bone(f'fold{i}', 'ground', at(a, 9, 6))
    f.beam(f'fold{i}', at(a, 7, 7), at(a, 16.5, 4.6), 9, 7, skin, side=along(a), extra=1)
    f.beam(f'fold{i}', at(a, 8, 8), at(a, 18, 5), 6, 7, skin.but(lit=.56), side=along(a), extra=1, draw=sinew if a in (24, -66, 112) else None)
    f.bone(f'toe{i}', f'fold{i}', at(a, 16, 4.5))
    draw = sinew if a in (24, -66, 112) else None
    k = 1 if i % 2 else -1  # the way its tip bends
    f.beam(f'toe{i}', at(a, 15.5, 4), at(a + 4 * k, 21, 3), 7, 5, skin.but(lit=.46), side=along(a), extra=1, grow=.2)
    f.beam(f'toe{i}', at(a + 1 * k, 17, 4.7), at(a + 6 * k, 23, 3), 4, 5, skin.but(lit=.56), side=along(a + 4 * k), extra=1, draw=draw)
    f.beam(f'toe{i}', at(a + 5 * k, 22, 2.5), at(a + 9 * k, 26.5, 1.8), 3, 3, skin.but(lit=.5), side=along(a + 8 * k), extra=1, draw=draw)
    f.beam(f'toe{i}', at(a + 9 * k, 25.6, 1.6), at(a + 16 * k, 28.6, 1.3), 2, 2, skin.but(lit=.6), side=along(a + 14 * k), extra=1)

# ---------------------------------------------------------------- the mantle of soil

for a, y, w, hang in ((74, 28, 11, 0), (108, 27, 13, 0), (146, 25, 14, 6), (184, 24, 15, 6), (222, 26, 14, 6), (258, 27, 13, 0), (289, 28, 10, 0)):
    mantle('chest', a, 14.2, y + 1.5, 9, 38, w, 6, lit=(.48, .44)[w % 2], hang=hang)
for a, w in ((92, 13), (138, 14), (182, 15), (228, 14), (268, 13)):
    mantle('chest', a, 11.6, 32, 5, 42, w, 7, lit=.48)
for x, y, z, w, h, d, turn in ((12, 37.5, -2, 7, 5, 8, (-8, 20, -34)), (-12, 37, -2, 7, 5, 8, (-8, -24, 30)), (8, 40, 7, 9, 5, 8, (-24, 30, -20)), (-7, 40.5, 8, 9, 5, 8, (-26, -24, 18)),
                               (1.5, 32, 17, 8, 7, 5, (-30, 8, 9)), (-9, 28, 15.6, 7, 6, 5, (-24, -30, -12)), (11, 29, 13.6, 6, 7, 5, (-20, 42, 8)),
                               *((*at(a, 13.6, y), w, h, 4, (12, -a, z)) for a, y, w, h, z in ((66, 26.5, 5, 4, 9), (92, 25.6, 4, 4, -12), (116, 24.6, 5, 4, 8), (250, 25, 5, 4, -9), (271, 25.6, 4, 4, 12), (296, 26.6, 5, 4, -7)))):  # clods on the seams and hanging from the hem
    lump('chest', (x, y, z), (w, h, d), turn, .52)

# ---------------------------------------------------------------- neck and hood

f.bone('neck', 'chest', (0, 37, 0), (-8, 0, 0))
f.box('neck', (0, 39.5, -1.5), (11, 9, 10), DEEP)
f.bone('head', 'neck', (0, 40, -3), (-14, 0, 0))
f.box('head', (0, 44, 1), (11, 13, 10), DEEP)


def cowl(face, c):
    """The hood is earth; only a thin rim of flesh shows round its opening."""
    if face in ('front', 'bottom'):
        rows = ('#38261f', '#2b1d19', '#8a2433', '#520f22') if face == 'front' else ('#1f1513', '#140d0c')
        for x in range(c.w):
            for y in range(c.h):
                c.set(x, y, rows[min(y, 3)] if face == 'front' else rows[y < c.h - 2])
            if face == 'front' and c.rnd.random() < .35:
                c.set(x, 1, '#4b3429')


def cheek(s):
    """The hood beside the face: the same rim, two pixels of flesh along its inner edge."""
    def draw(face, c):
        if face == 'front':
            for y in range(c.h):
                c.set(0 if s < 0 else c.w - 1, y, '#520f22')
                c.set(1 if s < 0 else c.w - 2, y, '#8a2433')
        elif face == ('left' if s > 0 else 'right'):
            c.px[:] = HOOD.but(lit=.16).paint(face, c.w, c.h, c.rnd)
    return draw


HOOD = FLESH.but(lit=.42, ramp=['#22060f', '#380a19', '#520f22', '#6d1729', '#8a2433', '#a63a40'])
for k, a in enumerate((-74, -37, 0, 37, 74)):  # five folds in an arch, the middle one hangs over the brow
    r, near = math.radians(a), 2 - abs(k - 2)
    f.box('head', (8.6 * math.sin(r), 45.4 + 11.4 * math.cos(r) - (0, .2, .5)[near], (-2.4, -4.6, -5.8)[near]), (8, 4, 15), SOIL.but(lit=(.45, .49, .52)[near]), turn=((-5, -7, -11)[near], 0, -a * (1, 1.12)[near == 1]),
          grow=.03 * k, draw=cowl)
for s, n in SIDES:
    f.beam('head', (s * 11.8, 32, -3), (s * 8.9, 46, -4), 5, 9, SOIL.but(lit=.44), side=(1, 0, s * .35), draw=cheek(s))
    f.beam('head', (s * 13.4, 31, 1), (s * 8.4, 46, 1), 7, 11, SOIL.but(lit=.47))
    f.beam('head', (s * 7.2, 48, -13), (s * 6.6, 53, -12.6), 1, 1, SOIL.but(lit=.4))  # a root hangs from each corner of the rim
f.beam('head', (5.2, 50.5, -13.4), (5.4, 54, -12.8), 1, 1, SOIL.but(lit=.5))
for x, y, z, w, h, d, turn in ((3.6, 46, 7, 9, 12, 7, (-20, 16, -9)), (-3.8, 47, 7, 9, 11, 7, (-24, -14, 10)), (0, 53.4, 3, 12, 5, 9, (-20, 5, 3)),
                               (-3.6, 56, -3, 8, 4, 8, (-14, 14, 18)), (3.8, 55.8, -2, 8, 4, 8, (-10, -16, -20)), (7.2, 51.6, -1, 6, 5, 9, (-6, -8, -38)), (-7.6, 51.6, -.6, 6, 5, 9, (-6, 10, 42))):
    lump('head', (x, y, z), (w, h, d), turn, .5)
for x, y, z, w, h, d, turn in ((12.4, 35, -6, 6, 6, 6, (-10, 12, -20)), (-12.4, 34.6, -6, 6, 5, 6, (-10, -14, 24))):
    lump('chest', (x, y, z), (w, h, d), turn, .52)


SKIN = Mat(['#1c0a12', '#301420', '#4a2433', '#663846', '#824c55', '#9a5f66', '#b0757a', '#c08682'], soft=.35)


def visage(mid, size):
    """No eyes, no mouth: a bowed brow that catches the light, and under its edge everything sinks into shadow."""
    def draw(face, c):
        x, y, z = around(face, c.w, c.h, size)
        x, y, z = x + mid[0], y + mid[1], z + mid[2]
        t = np.interp(y, (33, 36, 39, 42, 44, 47, 51, 54), (.14, .24, .42, .58, .74, .95, .93, .45)) - .3 * np.clip(np.abs(x) / 7, 0, 1) ** 2.2 - .02 * np.maximum(0, z + 11)
        t -= .24 * np.exp(-((np.abs(x) - 3) / 1.7) ** 2 - ((y - 42.6) / 1.7) ** 2)  # no eyes, only the shallow hollows where they would be
        c.px[:] = SKIN.ink(t - (.3 if face == 'top' else 0), c.w, c.h)
    return draw


for mid, size, back in (((0, 48.4, -8.9), (12, 11, 7), 12), ((0, 48.4, -9.7), (8, 9, 7), 12), ((0, 46.8, -8.5), (14, 7, 6), 12), ((0, 41, -8.4), (12, 9, 6), 0), ((0, 39.5, -9.1), (8, 13, 6), 0)):  # the brow leans back over the shadow
    f.box('head', mid, size, SKIN, turn=(back, 0, 0), draw=visage(mid, size), grow=.01 * size[1])
for x, y, z, w, h, d, turn in ((-8.6, 33.6, -4.6, 6, 6, 6, (-10, 24, 24)), (-4.2, 32, -6.8, 6, 5, 5, (-14, 10, 12)), (.8, 31.2, -7.6, 6, 5, 5, (-10, -6, -5)), (5.2, 32.2, -6.6, 5, 5, 5, (-16, -20, -16)), (9, 34, -4.4, 6, 6, 6, (-8, -28, -26)),
                               (0, 33, -5.4, 12, 5, 6, (-10, 0, 2))):  # a collar of earth closes the hood below
    lump('chest', (x, y, z), (w, h, d), turn, .5)

# ---------------------------------------------------------------- wheat: crown and mane

for name, angles in (('crown_l', (-64, -45)), ('crown_c', (-27, -9, 10, 29)), ('crown_r', (46, 63))):
    f.bone(name, 'head', {'l': (-6, 48, -1), 'c': (0, 50, -1), 'r': (6, 48, -1)}[name[-1]])
    for k, a in enumerate(angles):
        r = math.radians(a)
        root = (6 * math.sin(r), 44.5 + 6 * math.cos(r), -4 + (k % 2) * 3.5)
        ear(name, root, (math.sin(r), math.cos(r), .62 - (k % 2) * .14), stalk=6 + 2 * (k % 2), long=10, droop=(math.sin(r) * .4, -.15, -.1), beard=k % 2 == 1)
# behind them four that show their broad side to the side
for k, (x, z, a, back) in enumerate(((-5, 1.5, -38, .34), (-1.5, 3, -10, .62), (2.5, 1.5, 14, .55), (5.5, 4, 36, .8))):
    r = math.radians(a)
    ear('crown_c', (x, 52.5 - abs(x) * .4 - z * .3, z), (math.sin(r) * .8, 1, back), stalk=(8, 7, 9, 6)[k], long=10, droop=(math.sin(r) * .2, 0, .2), side=(.3 * (-1) ** k, 0, 1), beard=k % 2 == 0)
for k, (y, b, xs) in enumerate(((48, 'head', (-6, -1, 4.5)), (41, 'chest', (-8, -2.5, 3, 8)), (34, 'chest', (-10, -4, 1.5, 7)), (27, 'chest', (-6.5, -.5, 5.5, 10.5)))):
    z = 8 if b == 'head' else surface(180, y)[2] - 1
    b = f.bone(f'mane{k}', b, (0, y - 1, z - 2))
    for j, x in enumerate(xs):
        ear(b, (x, y - 1 + (j * 5 + k * 3) % 3, z - 2 - abs(x) * .3), (x * .05, 1, .5 + .1 * (j % 2) + .25 * (k == 0)), stalk=5 + (j * 3 + k * 2) % 4, long=8, droop=(x * .03, -.2, .3), side=(1, 0, 0) if j % 2 else (.8, 0, .6 if x > 0 else -.6), beard=(j + k) % 2 == 0)

# ---------------------------------------------------------------- mushrooms

# one cluster at the right shoulder, one low on the left flank, a pair behind the left shoulder: big, middle and small, cap at cap
shroom('cap0', 'chest', 98, 31, 12, 7, out=.5)
shroom('cap1', 'chest', 72, 27, 8, 6, out=.8, turn=20)
shroom('cap4', 'chest', 116, 23, 7, 6, BROWN, out=.7, side=.2, turn=35)
shroom('cap2', 'chest', 236, 34, 11, 6, out=.6, turn=10)
shroom('cap7', 'chest', 262, 30, 7, 6, out=.8, turn=15)
shroom('cap3', 'trunk', 296, 13, 11, 8, BROWN, out=.55)
shroom('cap5', 'base', 319, 9, 8, 6, out=.7, side=.15, turn=30)
shroom('cap6', 'base', 276, 8.5, 6, 6, BROWN, out=.9, side=-.1, turn=20)
shroom('cap8', 'head', 0, 0, 6, 4, root=(9.6, 48, -2), side=.45, out=.25, turn=15)
CAPS = ['cap0', 'cap1', 'cap4', 'cap2', 'cap7', 'cap3', 'cap5', 'cap6', 'cap8']

# ---------------------------------------------------------------- vines that wind round it, and the arms

WOUND = ([(192, 23), (218, 20), (242, 17), (264, 14), (286, 11), (308, 10), (328, 6.5), (346, 8), (362, 5)], [(108, 16), (88, 18), (66, 16), (44, 18), (22, 17), (0, 20), (-22, 21), (-46, 27), (-66, 30)])
for k, turns in enumerate(WOUND):
    pts = [surface(a, y) + unit(surface(a, y) - [0, y, 3]) * .7 for a, y in turns]
    pts[-1 if k else 0] -= unit(pts[-1 if k else 0] - [0, pts[-1 if k else 0][1], 3]) * 4
    if k:
        pts[0] -= unit(pts[0] - [0, pts[0][1], 3]) * 4
    else:  # its free end lifts off and curls
        x, y, z = pts[-1]
        pts += [(x + 2.6, y + 1.4, z - .6), (x + 2.4, y + 4, z - .4), (x + .4, y + 4.2, z - .8)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        w = 1 if not k and i > 8 else 2
        b = 'base' if max(p[1], q[1]) < 13 else 'trunk'
        f.beam(b, p, q, w, w, VINE.but(lit=.58), side=(0, 1, 0), extra=1, grow=.16 * (i % 3))
        if i % 2 and w > 1 or i == 10:
            out = unit(np.array(q, float) - [0, q[1], 3])
            leaf(b, q + out * 1.4, out * .4 + [0, -1 if i % 4 == 1 else 1, 0] + .4 * np.cross(out, (0, 1, 0)), 'small', facing=out)

FINGERS = dict(r=[], l=[])
for s, n in SIDES:
    path = np.array([(9, 34, -1), (18.5, 34, -3), (25, 28, -4.5), (27.5, 21, -6), (26, 14, -8.5)]) * (s, 1, 1)
    names = []
    for i, (p, q) in enumerate(zip(path, path[1:])):
        b = f.bone(f'arm{i}_{n}', names[-1] if names else 'chest', p)
        names.append(b)
        w = (4, 4, 3, 3)[i]
        for k in (1, -1):
            o = np.array([1.4 * k, 0, 1.2 * k])
            f.beam(b, p + o, q - o, w, w, VINE.but(lit=.5 + .07 * k), extra=2, grow=.06 + .06 * k)
        leaf(b, q + [s * 1.5, 0, -1], (s * .8, (-.7, .6, -.5, .5)[i], -.3), 'broad' if i in (0, 2) else 'small', facing=(s * .3, .5, -1))
    end = path[-1]
    b = f.bone(f'hand_{n}', names[-1], end)
    f.box(b, end, (4, 4, 4), VINE.but(lit=.6), turn=(20, 30, 0))
    for i, (d, kind, facing) in enumerate((((s * .95, -.8, -.2), 'long', (0, .3, -1)), ((s * .3, -1, -.35), 'long', (-.2, .3, -1)), ((s * -.45, -1, -.2), 'long', (.3, .3, -1)), ((s * -.9, -.35, -.3), 'broad', (0, .4, -1)),
                                           ((s * .5, -1, .5), 'long', (s, .2, .6)))):
        leaf(f.bone(f'finger{i}_{n}', b, end), end, d, kind, facing=facing)
        FINGERS[n].append(d)
    f.item('right' if s == 1 else 'left', b, end + [0, -2, -1.5], size=1.3)

# spores: hidden in the caps, `mote` drifts off now and then, `burst` flies when it strikes
PUFF = (0, 2, 3)
for i in range(4):
    c = PUFF[i % 3]
    f.bone(f'mote{i}', f'cap{c}', f.bones[f'cap{c}']['at'] + [(-1, 2, 1, -2)[i], 9, (2, 1, -2, 0)[i]])
    f.box(f'mote{i}', f.bones[f'mote{i}']['at'], (1, 1, 1), SPORE)
for i in range(24):  # beside the cap's bone, not on it: its squash would shear them
    b = f.bones[f'cap{PUFF[i % 3]}']
    k, big = i // 3, i % 4 == 0
    f.bone(f'burst{i}', b['parent'], b['at'] + matrix(b['turn']) @ ([(k % 2) * 1.4 - .7, 5, k // 2 % 2 * 1.4 - .7] if big else [(k % 2) * 2 - 1, 5.8, k % 4 * .8 - 1.2]))
    f.box(f'burst{i}', f.bones[f'burst{i}']['at'], (2, 2, 2) if big else (1, 1, 1), SPORE)

# ---------------------------------------------------------------- motion

WHEATS = ['crown_l', 'crown_c', 'crown_r', 'mane0', 'mane1', 'mane2', 'mane3']


def beat(size, times, late=0.):
    """A heart: a strong push and a weaker one after it, then rest."""
    def pulse(t):
        p = (t * times - late) % 1
        return 1 + size * (math.exp(-((p - .2) / .08) ** 2) + .55 * math.exp(-((p - .46) / .09) ** 2))
    return pulse


def curl(a, amount):
    """x and z of a turn that lifts the tip of a fold at angle `a`."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return dict(x=lambda t: amount(t) * c, z=lambda t: amount(t) * s)


a = f.anim('idle', 4)
for b, late, size in (('base', 0, .06), ('trunk_f', .06, .075), ('chest_f', .12, .07)):
    a.size(b, x=beat(size, 2, late), y=beat(size * .4, 2, late), z=beat(size, 2, late), keys=40)
a.turn('trunk', z=wave(1.2), x=wave(.8, .2)).turn('chest', z=wave(-1.4, -.1), x=wave(1.4, .1)).turn('neck', x=wave(1.4, 0), y=wave(2, .3))
a.turn('head', x=wave(2, -.12), z=wave(1.6, .15))
for i, b in enumerate(WHEATS):
    a.turn(b, x=wave(3, -.09 * i, times=1), z=wave(3.4, -.12 * i + .2, times=2 if i < 3 else 1))
for i, b in enumerate(CAPS):
    a.turn(b, x=wave(1.6, .13 * i), z=wave(1.8, .21 * i)).size(b, y=wave(.03, .17 * i, mid=1))
for s, n in SIDES:
    p = .0 if s == 1 else .17
    for i in range(4):
        a.turn(f'arm{i}_{n}', x=wave((1.5, 2, 3, 4)[i], p - .1 * i), z=wave((1.6, 2, 2.6, 3)[i] * s, p + .2 - .1 * i))
    a.turn(f'hand_{n}', x=wave(6, p - .42), z=wave(5 * s, p - .2))
    for i in range(5):
        a.turn(f'finger{i}_{n}', x=wave(3, p - .5 - .13 * i), z=wave(3, p - .3 + .17 * i))
for i, (d, s, _) in enumerate(FOLDS):
    a.turn(f'toe{i}', **curl(d, wave(1.6, .13 * i, mid=1.6)))
for i in range(4):
    def drift(t, i=i):
        return (t + .25 * i) % 1
    a.move(f'mote{i}', y=lambda t: 17 * min(drift(t), .8) / .8 if drift(t) < .85 else 0, x=lambda t: 3 * math.sin(drift(t) * 9) if drift(t) < .85 else 0,
           z=lambda t: 2.4 * math.sin(drift(t) * 7) if drift(t) < .85 else 0, keys=40)
    a.size(f'mote{i}', *[lambda t: float(np.interp(drift(t), (0, .1, .55, .8, .93, 1), (1, 1.1, 1, 0, 0, 1)))] * 3, keys=40)

STANCE, SWING = .5, 9.3  # a fold carries for half the cycle and travels 18.6 units: half of `stride` in the model's scale


def carry(p):
    """Where a fold is along z: even speed on the ground, a quick reach forward."""
    def z(t):
        q = (t + p) % 1
        if q < STANCE:
            return SWING * (2 * q / STANCE - 1)
        k = (q - STANCE) / (1 - STANCE)
        return SWING * (1 - 2 * k * k * (3 - 2 * k))
    return z


def lift(p, high):
    def y(t):
        q = (t + p) % 1
        return 0. if q < STANCE else high * math.sin(math.pi * (q - STANCE) / (1 - STANCE))
    return y


a = f.anim('walk', 1.3)
a.move('body', y=wave(.8, .1, times=2, mid=1.4)).turn('body', x=wave(1.5, .3, times=2, mid=-3), z=wave(2.6))
a.size('base', x=wave(.03, .05, times=2, mid=1), y=wave(.05, .3, times=2, mid=1), z=wave(.04, .8, times=2, mid=1))
a.turn('trunk', x=wave(1.6, .16, times=2, mid=-2), y=wave(4, .1), z=wave(-1.6, .05)).turn('chest', x=wave(2, .02, times=2, mid=-2), y=wave(-5, .05), z=wave(-2.4, -.05))
a.turn('head', x=wave(2.4, -.12, times=2, mid=4), y=wave(3, 0), z=wave(-1.6, -.1))
for i, b in enumerate(WHEATS):
    a.turn(b, x=wave(4.5, -.14 - .05 * i, times=2, mid=9), z=wave(3, -.1 * i))
for i, b in enumerate(CAPS):
    a.turn(b, x=wave(3, -.12 - .04 * i, times=2, mid=2), z=wave(3, .1 * i))
for s, n in SIDES:
    p = 0 if s == 1 else .5
    a.turn(f'arm0_{n}', y=wave(-13 * s, p), z=wave(2 * s, .1, times=2))
    for i, k in ((1, 6), (2, 9), (3, 10)):
        a.turn(f'arm{i}_{n}', x=wave(-k, p - .09 * i, mid=-3), z=wave(2 * s, .1 - .1 * i, times=2))
    a.turn(f'hand_{n}', x=wave(-12, p - .36, mid=-4))
for i, (d, s, p) in enumerate(FOLDS):
    a.move(f'fold{i}', z=carry(p), y=lift(p, 2.6), keys=20).turn(f'toe{i}', **curl(d, lift(p, 24)), keys=20)

a = f.anim('air', 1.6)
a.move('ground', y=wave(1.2, 0, mid=4)).turn('body', x=wave(2, .1, mid=-5), z=wave(2, .3)).turn('trunk', x=wave(2, 0, mid=-3)).turn('chest', x=wave(2.4, -.1, mid=-2)).turn('head', x=wave(3, -.2, mid=6))
a.size('base', x=wave(.05, .1, mid=.98), y=wave(.06, .6, mid=1.02), z=wave(.05, .1, mid=.98))
for i, (d, s, _) in enumerate(FOLDS):  # they close and open under it like a bell
    a.turn(f'fold{i}', **curl(d, wave(13, .02 * i, mid=-34))).turn(f'toe{i}', **curl(d, wave(17, -.16 + .02 * i, mid=-22)))
for i, b in enumerate(WHEATS):
    a.turn(b, x=wave(5, -.12 - .05 * i, mid=6 if i < 3 else 14), z=wave(3, -.1 * i))
for s, n in SIDES:
    for i in range(4):
        a.turn(f'arm{i}_{n}', x=wave((3, 7, 9, 11)[i], -.13 * i, mid=(0, -6, -10, -8)[i]), z=wave((9, 9, 10, 11)[i] * s, .1 - .13 * i, mid=(14, 10, 8, 6)[i] * s))
    a.turn(f'hand_{n}', x=wave(12, -.5, mid=-8), z=wave(9 * s, -.4))
for i, b in enumerate(CAPS):
    a.turn(b, x=wave(3, .1 * i), z=wave(3, .1 + .1 * i))

a = f.anim('attack', .5, loop=False)
a.move('body', z=ease([(0, 0), (.25, 2.5), (.5, -4), (.7, -3), (1, 0)])).turn('trunk', x=ease([(0, 0), (.25, 7), (.5, -9), (.7, -7), (1, 0)]), y=ease([(0, 0), (.25, -5), (.5, 5), (1, 0)]))
a.turn('chest', x=ease([(0, 0), (.25, 9), (.5, -6), (.7, -5), (1, 0)]), y=ease([(0, 0), (.25, -7), (.5, 6), (1, 0)])).turn('head', x=ease([(0, 0), (.25, 7), (.5, 6), (.75, 8), (1, 0)]))
a.size('chest_f', *[ease([(0, 1), (.25, 1.09), (.5, .95), (1, 1)])] * 3).size('trunk_f', *[ease([(0, 1), (.2, 1.07), (.45, .96), (1, 1)])] * 3)


def swing(u, v):
    """The shortest turn that brings direction u to direction v."""
    u, v = unit(u), unit(v)
    x, y, z = np.cross(u, v)
    m = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + m + m @ m / (1 + u @ v)


def reach(a, n, s, late, poses):
    """Poses of a whole arm. `poses`: (time, where each of its four parts and the hand point; None: at rest), +x outward."""
    joints = [f.bones[b]['at'] for b in [f'arm{i}_{n}' for i in range(4)] + [f'hand_{n}']]
    rest = [unit(q - p) for p, q in zip(joints, joints[1:])] + [unit([s * .1, -1, -.2])]

    def local(i, t):
        def world(k):
            if k < 0:
                return np.eye(3)
            ways = [rest[k] if way is None else unit(np.array(way[k], float) * (s, 1, 1)) for _, way in poses]
            shift = late * k  # the wave runs out to the hand
            times = [when + (shift if 0 < when < 1 else 0) for when, _ in poses]
            d = unit([ease(list(zip(times, axis)))(t) for axis in zip(*ways)])
            return swing(rest[k], d)
        return degrees(world(i - 1).T @ world(i))
    for i in range(5):
        a.turn(f'arm{i}_{n}' if i < 4 else f'hand_{n}', *[lambda t, i=i, axis=axis: local(i, t)[axis] for axis in range(3)], keys=24)


BACK = [(1, .5, .3), (1, .7, .5), (.7, .9, .6), (.3, 1, .5), (-.2, 1, .1)]
LASH = {'r': [(1, .1, -.8), (.6, .05, -1), (.15, -.05, -1), (-.2, .0, -1), (-.3, .1, -1)],  # chest high
        'l': [(1, -.35, -1), (.5, -.5, -1), (.1, -.4, -1), (-.15, -.15, -1), (-.25, .15, -1)]}  # lower, and later
for s, n in SIDES:
    d = 0 if s == 1 else .06
    reach(a, n, s, .02, [(0, None), (.24 + d, BACK), (.42 + d, LASH[n]), (.62 + d, LASH[n]), (1, None)])
    for i, k in ((1, 1.2), (2, 1.16)):  # it stretches with the lash
        a.size(f'arm{i}_{n}', *[ease([(0, 1), (.27 + d, .96), (.43 + d, k), (.6 + d, k), (.85, 1), (1, 1)])] * 3, keys=24)
    for i, way in enumerate(FINGERS[n]):  # the leaves close to a tip and spring open when it lands
        hand = unit([s * .1, -1, -.2])
        shut = degrees(swing(way, hand + .3 * (unit(way) - hand * (unit(way) @ hand))))
        a.turn(f'finger{i}_{n}', *[ease([(0, 0), (.24 + d, v * .7), (.36 + d, v), (.54 + d, v), (.64 + d, -.35 * v), (.8, .1 * v), (1, 0)]) for v in shut], keys=24)
    a.turn('item_right' if s == 1 else 'item_left', x=ease([(0, 0), (.24 + d, 20), (.46 + d, -55), (.66 + d, -45), (1, 0)]))  # the blade follows the lash
for i, b in enumerate(WHEATS):
    a.turn(b, x=ease([(0, 0), (.27, -9), (.55, 24), (.78, -7), (1, 0)]))
for i, b in enumerate(CAPS):
    a.size(b, x=ease([(0, 1), (.28, 1.16), (.45, .92), (.62, 1.06), (1, 1)]), y=ease([(0, 1), (.28, .7), (.45, 1.2), (.62, .96), (1, 1)]), z=ease([(0, 1), (.28, 1.16), (.45, .92), (.62, 1.06), (1, 1)]))
for i in range(24):  # a cone out of every cap, up and forward
    away = f.bones[f'burst{i}']['at'] - [0, 0, 3]
    spin = i * 2.4
    x, y, z = unit([away[0], 0, away[2]]) * 8 + [12 * math.cos(spin), 19 + (i * 5 % 13), 12 * math.sin(spin) - 10]
    fly = lambda v, fall=0: [(0, 0), (.292, 0), (.417 + i % 3 * .042, v * .6), (.8125, v - fall), (.875, v - fall), (.9375, 0), (1, 0)]
    a.move(f'burst{i}', x=ease(fly(x)), y=ease(fly(y, 2)), z=ease(fly(z)), keys=24)
    a.size(f'burst{i}', *[ease([(0, 1), (.292, .8), (.5, 1.3), (.6875, 1), (.875, 0), (.9375, 0), (1, 1)])] * 3, keys=24)

a = f.anim('appear', 1.3, loop=False)
grow = lambda *p: [ease(p)] * 3
a.size('body', x=ease([(0, .5), (.35, 1.12), (.55, .97), (.75, 1.02), (1, 1)]), y=ease([(0, .08), (.3, .5), (.55, 1.07), (.75, .98), (1, 1)]), z=ease([(0, .5), (.35, 1.12), (.55, .97), (.75, 1.02), (1, 1)]))
a.turn('chest', x=ease([(0, -30), (.35, -30), (.65, 5), (1, 0)])).turn('head', x=ease([(0, -40), (.45, -40), (.75, 7), (1, 0)]))
for i in range(len(FOLDS)):
    a.size(f'fold{i}', *grow((0, .01), (.12 + .02 * i, .01), (.38 + .02 * i, 1.1), (.62, 1), (1, 1)))
for i, b in enumerate(CAPS):
    a.size(b, *grow((0, .02), (.35 + .04 * i, .02), (.55 + .04 * i, 1.25), (.72 + .03 * i, .96), (1, 1)))
for i in range(24):
    a.size(f'burst{i}', *grow((0, .01), (.8, .01), (1, 1)))
for i, b in enumerate(WHEATS):
    a.size(b, *grow((0, .05), (.4 + .03 * i, .05), (.68 + .03 * i, 1.12), (.85, 1), (1, 1)))
for s, n in SIDES:
    a.size(f'arm0_{n}', *grow((0, .05), (.35, .05), (.7, 1.05), (.85, 1), (1, 1)))
    a.turn(f'arm0_{n}', z=ease([(0, -30 * s), (.4, -30 * s), (.72, 14 * s), (1, 0)])).turn(f'arm2_{n}', x=ease([(0, 60), (.45, 60), (.8, -8), (1, 0)]))
f.export()
