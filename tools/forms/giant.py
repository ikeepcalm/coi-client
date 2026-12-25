"""Giant: the Twilight Giant. A towering, long-limbed cyclops of blue-black flesh, knotted out of cords that cross each other
like roots. One upright eye burns in a face like the setting sun, the right hand is twilight itself, and of the old
silver-grey armour only blood-stained remains hang on it."""
import math

import numpy as np
from kit import BAYER, Form, Mat, ease, matrix, rgb, wave

SIDES = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- materials

class Cord(Mat):
    """A muscle like a rope: fibres that turn a little round it, light on its crest, dark where it sinks between its neighbours."""

    def but(self, **change):
        m = super().but(**change)
        m.__class__ = Cord   # the kit hands back a plain Mat, and the cord would be a flat slab
        return m

    def tone(self, face, w, h, rnd):
        if face in ('top', 'bottom'):
            return np.full((h, w), .14)
        y, x = np.mgrid[0:h, 0:w].astype(float)
        shape = {1: [0], 2: [.06, -.16], 3: [-.12, .16, -.26], 4: [-.18, .13, .04, -.33], 5: [-.2, .05, .16, 0, -.33], 6: [-.2, .02, .17, .1, -.06, -.32]}
        shade = 0 if self.opt.get('even') else {'front': 0, 'back': -.2}.get(face, -.16)
        t = np.tile(shape.get(w, [0] * w), (h, 1)) * self.opt.get('round', 1) + self.lit + shade
        strand = (x * 1.5 + y + rnd.randrange(7)) % 7   # one strand ends, the next begins
        return t + self.contrast * (np.where(strand < 1, -.16, np.where(strand < 2.6, .09, 0)) + .1 * self._noise(w, h, rnd, 2))


def _weave(self, face, w, h, x, y, rnd):
    """Cords crossing over and under each other, painted."""
    s, n = self.size, 1.6 * self._noise(w, h, rnd, 6)
    a, b = (x + y * .8 + rnd.randrange(8)) / s + n * .5, (x - y * .8 + 40 + rnd.randrange(8)) / s + n * .4
    over = (np.floor(a) + np.floor(b)) % 2 == 0
    return .34 * np.sin(np.pi * np.where(over, a % 1, b % 1)) - .24 + .05 * over + .06 * self._noise(w, h, rnd, 2)


def _forged(self, face, w, h, x, y, rnd):
    """Hammered plate: one slanting sheen, a few flat dents, clean steps in between."""
    d = x + y * .45 - w * (.3 + .12 * rnd.random())
    t = .17 * np.exp(-(d / 1.6) ** 2) - .07 * np.exp(-((d - w * .45) / 2.5) ** 2) + .07 * self._noise(w, h, rnd, 3)
    for _ in range(w * h // 70):
        a, b = rnd.randrange(h), rnd.randrange(w)
        t[a, b:b + 2] -= .13
        t[min(a + 1, h - 1), b:b + 2] += .09
    return t


Mat._weave, Mat._forged = _weave, _forged

FLESH = ['#090b1a', '#121833', '#1d294c', '#2d4167', '#446083', '#6482a0', '#8ba7bc', '#b5cbd3']
CORD = Cord(FLESH, lit=.6, edge=0, soft=.25)
DARK = CORD.but(lit=.38, contrast=.4)
PALE = CORD.but(lit=.69)
ROPE = CORD.but(lit=.6, round=1.2, contrast=.5)   # on the limbs: light only on the crest
SHADE = CORD.but(lit=.44, contrast=.5)
DEEP = CORD.but(lit=.21, round=.3, contrast=.3, even=True)   # the dark between the cords
HAND = CORD.but(lit=.62, even=True, contrast=.7)
CORE = Mat(['#080914', '#0f1228', '#182040', '#26355a', '#385074', '#50708e'], 'weave', lit=.4, soft=.3, size=5, edge=.6, contrast=.65)
SKIN = Mat(FLESH, 'flesh', lit=.54, soft=.3, contrast=.5)
SILVER = Mat(['#1a1c28', '#2e3340', '#4a5160', '#6a7380', '#8a929c', '#a9b0b5', '#d3d7d3'], 'forged', lit=.55, soft=.2)
LEATHER = Mat(['#1a1015', '#2d1b1e', '#472b28', '#654036', '#85593f'], 'plain', lit=.5)
# from the last violet of the night sky to the middle of the sun
DUSK = [rgb(v) for v in ('#1b1536', '#32204f', '#54295f', '#852f5a', '#b93a45', '#e5562b', '#fb7f28', '#ffab42', '#ffd273', '#fff0b2')]
BLOOD = dict(d='#33101a', b='#4a1518', r='#6b1c1c', w='#8f2c26')

f = Form('giant', scale=.74, tag=4.5, look={'neck': .35, 'head': .65})


def dusk(face, c, low, high, crest=.16):
    """Paints a box as twilight: `low` and `high` are the heat (0..1) at its lower and upper end; under .3 it is only colour."""
    for y in range(c.h):
        for x in range(c.w):
            k = y / max(c.h - 1, 1)
            heat = high + (low - high) * k if face not in ('top', 'bottom') else high if face == 'top' else low
            heat += crest * (math.sin(math.pi * (x + .5) / c.w) - .75) + .05 * (c.rnd.random() - .5)
            i = int(max(0, min(9, heat * 10 + BAYER[y % 4, x % 4] * .35)))
            c.set(x, y, DUSK[i], glow=i > 2)


def finger(low, high):
    """Light too, with a darker seam to the next finger."""
    def draw(face, c):
        dusk(face, c, low, high, .1)
        if face not in ('top', 'bottom'):
            for y in range(c.h):
                c.set(c.w - 1, y, DUSK[max(5, int((high + (low - high) * y / c.h) * 10) - 3)], glow=True)
    return draw


def palm(face, c):
    """Calm and bright; only the knuckles are a row of deeper orange."""
    dusk(face, c, .9, .94, .08)
    if c.w == 8 and face != 'top':
        for x in range(8):
            c.set(x, c.h - 2 + (x in (0, 7)), DUSK[7 - x % 2], glow=True)


def light(low, high, crest=.16):
    return lambda face, c: dusk(face, c, low, high, crest)


# ---------------------------------------------------------------- limbs and the cords around them

class Tube:
    """The skin of a limb: an axis from a (t = 0) to b (t = 1), `radii` = [(t, half width, half depth), ...]."""

    def __init__(self, a, b, radii):
        self.a, self.b, self.radii = np.array(a, float), np.array(b, float), radii
        d = (self.b - self.a) / np.linalg.norm(self.b - self.a)
        x = np.array([1., 0, 0]) - d[0] * d
        self.x = x / np.linalg.norm(x)
        self.z = np.cross(self.x, d)

    def at(self, t, deg, out=0.):
        """The point at `deg` around it (0 front, 90 its right, 180 back) and the way out of the skin there."""
        ts = [r[0] for r in self.radii]
        rx, rz = (np.interp(t, ts, [r[k] for r in self.radii]) for k in (1, 2))
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        n = s / rx * self.x - c / rz * self.z
        n /= np.linalg.norm(n)
        return self.a + (self.b - self.a) * t + rx * s * self.x - rz * c * self.z + n * out, n


def cord(bone, tube, path, n, wide, deep, skin, out=0., sink=1.6, draw=None):
    """A cord laid along the skin through `path` = [(t, degrees), ...], in n pieces, thick in the middle, thin at its ends, where
    it sinks into the flesh. `bone` may be a function of t."""
    where = [i / n * (len(path) - 1) for i in range(n + 1)]
    pts = [tuple(np.interp(w, range(len(path)), [p[k] for p in path]) for k in (0, 1)) for w in where]
    dip = [out - sink * (1 - math.sin(math.pi * i / n)) ** 2 for i in range(n + 1)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        (a, u), (b, v) = tube.at(*p, dip[i]), tube.at(*q, dip[i + 1])
        w = round(wide[0] + (wide[1] - wide[0]) * math.sin(math.pi * (i + .5) / n))
        on = bone((p[0] + q[0]) / 2) if callable(bone) else bone
        f.beam(on, a, b, w, deep, skin, side=np.cross(u + v, b - a), extra=1.2, draw=draw(i / n, (i + 1) / n) if draw else None)


def ribbon(bone, pts, wide, deep, skin, out, draw=None):
    """A cord through explicit points. All its pieces share the way `out`, so they bend like a strap and never twist into corners."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = np.array(a, float), np.array(b, float)
        f.beam(bone, a, b, wide[i], deep, skin, side=np.cross(out, b - a), extra=1.4, draw=draw(i / len(wide), (i + 1) / len(wide)) if draw else None)


def band(bone, tube, start, end, wide, deep, skin, out=0., sink=1., draw=None):
    """A ribbon laid round one side of a limb, from (t, degrees) to (t, degrees), at most about 160 degrees of it."""
    n = len(wide)
    pts = [tube.at(*(np.array(start) + (np.array(end) - start) * i / n), out - sink * abs(2 * i / n - 1) ** 2)[0] for i in range(n + 1)]
    ribbon(bone, pts, wide, deep, skin, tube.at((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)[1], draw)


def swing(bone, tube, mid, amp, n, out=0., low=0., high=1., sink=(0, 0), cross=.5):
    """Stations of a cord that swings once, in one long S, from one side of a limb to the other: `mid` 0 on its front, 180 on its
    back; it starts `amp` degrees beside that and passes the middle at the share `cross` of its way up."""
    line = []
    for i in range(n + 1):
        u = i / n
        t = low + (high - low) * u
        p, n_ = tube.at(t, mid + amp * math.cos(math.pi * u ** (math.log(.5) / math.log(cross))), out - sink[0] * (1 - u) ** 4 - sink[1] * u ** 4)
        line.append((bone, p, n_ - .9 * tube.z * math.cos(math.radians(mid)), t))
    return line


def rope(line, wide, deep, skin, draw=None):
    """One cord through the stations, from its lower end up; neighbours lie two units over each other."""
    for (on, a, u, s), (_, b, v, t) in zip(line, line[1:]):
        f.beam(on, a, b, wide, deep, skin, side=np.cross(u + v, b - a), extra=2, draw=draw(s, t) if draw else None)


def core(bone, a, b, parts, skin=DEEP, draw=None):
    """The dark inside of a limb: [(t from, t to, width), ...]"""
    for t0, t1, w in parts:
        f.beam(bone, a + (b - a) * t0, a + (b - a) * t1, w, w, skin, draw=draw(t0, t1) if draw else None)


def climb(reach, crest=.1, heat=.5, vein=False):
    """Twilight that climbs from the elbow (t = 0) up to `reach`, in tongues; above them the skin stays, but a `vein` glows on
    along the crest and holds the arm together at night."""
    def piece(t0, t1):
        def draw(face, c):
            for x in range(c.w):
                top = reach + .07 * math.sin(x * 2.4 + reach * 40)
                for y in range(c.h):
                    t = t1 + (t0 - t1) * (y + .5) / c.h if face not in ('top', 'bottom') else t1 if face == 'top' else t0
                    if t < top:
                        v = .14 + heat * (1 - t / top) + crest * (math.sin(math.pi * (x + .5) / c.w) * 2 - 1)
                        i = int(max(1, min(6, v * 10 + BAYER[y % 4, x % 4] * .5)))
                        c.set(x, y, DUSK[i], glow=i > 2)
                    if vein and face == 'front' and x == c.w // 2:
                        c.set(x, y, DUSK[5 if t < .3 else 4 if t < .75 else 3], glow=True)
        return draw
    return piece


def knot(bone, tube, s=1, low=0., high=1., wide=(4, 5, 4), over=PALE, draw=None):
    """A limb of tangled flesh: on its front and on its back one dark and one light band cross once, in a clear X."""
    for mid, skin, k in ((0, over, s), (180, CORD, s)):
        band(bone, tube, (low, mid + 74 * k), (high, mid - 74 * k), wide, 2, DARK.but(lit=.46, contrast=.7), out=0, draw=draw and draw(.07))
        band(bone, tube, (low, mid - 74 * k), (high, mid + 74 * k), wide, 3, skin, out=.1, draw=draw and draw(0))


# ---------------------------------------------------------------- the remains of the armour

def torn(face, c, side, zig):
    """Breaks an uneven edge out of a plate; the bare metal along the break is bright."""
    w, h = c.w, c.h
    gone = np.zeros((h, w), bool)
    if side == 'low':
        for x in range(w):
            n = zig[(x if face == 'front' else w - 1 - x) % len(zig)] if face in ('front', 'back') else zig[0 if face == 'right' else -1]
            gone[max(0, h - n):, x] = face not in ('top', 'bottom')
        if face == 'bottom':
            gone[:] = True
    else:
        near = face in ('front', 'top', 'bottom')
        flip = near != (side == 'right')
        for y in range(h):
            n = zig[y % len(zig)] if face in ('front', 'back') else zig[0 if face == 'top' else (h - 1) % len(zig)]
            if face in ('front', 'back'):
                gone[y, w - n if flip else 0:w if flip else n] = True
        if face == side:
            gone[:] = True
    for y, x in zip(*np.nonzero(gone)):
        c.set(x, y, None)
    if face in ('front', 'back'):
        pad = np.pad(gone, 1)
        edge = ~gone & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        for y, x in zip(*np.nonzero(edge)):
            c.set(x, y, '#c0c7c8' if (x + y) % 3 else '#717985')


POOL = ['bbbdbbbb', 'brbbbbdb', 'dbbdb.bb', '.bb.b.db', '.db...b.', '.b....b.', '......d.', '.b......', '......b.']   # runs down from an edge
SPRAY = ['......bb', '....bbbd', '..bbrbd.', '.brbbd..', 'bbbdb..b', '.bd.....', 'b...d...', '........', '..b.....']
RUNS = ['bdbbb.b', 'dbrbd.d', 'b.rb..b', 'b.b....', '..b..b.', '..d....', '.......', '..b....']
SMEAR = ['..bbb', '.brb.', 'brdb.', 'bdb..', 'b....']


def plate(rim='low', tear=None, blood=(), groove=True):
    """Details of one plate: a turned rim, a break along one side, and blood: [(face, picture, x, y), ...]."""
    def draw(face, c):
        if face not in ('top', 'bottom') and c.w > 2 and c.h > 3:
            if 'low' in rim:
                c.rect(0, c.h - 1, c.w, 1, '#979fa7')
                c.rect(0, c.h - 2, c.w, 1, '#323643')
                for x in range(1, c.w, 4):
                    c.set(x, c.h - 1, '#e6ebe4')
            if 'high' in rim:
                c.rect(0, 0, c.w, 1, '#c0c7c8')
                c.rect(0, 1, c.w, 1, '#4f5562')
        for on, rows, x, y in blood:
            if on == face:
                c.art(rows, BLOOD, x, y)
        if tear:
            torn(face, c, *tear)
    return draw


def mail(c):
    ramp = [rgb(v) for v in ('#1c1e2a', '#323643', '#4f5562', '#7d8590')]
    for y in range(c.h):
        for x in range(c.w):
            link = 3 if (x + y // 2) % 2 == 0 and y % 2 == 0 else 1 if (x + y // 2) % 2 else 0
            c.set(x, y, ramp[max(0, link - (y > c.h * .6))])


# ---------------------------------------------------------------- pelvis, waist, chest

f.bone('hips', None, (0, 37, 1.5))
f.box('hips', (0, 36, 1.5), (13, 8, 9), CORE)
f.bone('waist', 'hips', (0, 40, 1.5), (-5, 0, 0))
f.box('waist', (0, 43.5, 1.5), (11, 10, 7), CORE)
f.bone('chest', 'waist', (0, 48, 1.5), (-9, 0, 0))
f.box('chest', (0, 50.5, 1.5), (16, 8, 9), CORE)
f.box('chest', (0, 56, 1.5), (21, 8, 10), CORE)
f.box('chest', (0, 60.6, 1.8), (14, 4, 8), CORE)

Y0, Y1 = 37, 62
body = Tube((0, Y0, 1.5), (0, Y1, 1.5), [((y - Y0) / (Y1 - Y0), rx, rz) for y, rx, rz in (
    (37, 6.4, 3.8), (43, 6, 4), (48, 8, 5.2), (53, 10.6, 6), (57, 11.4, 6), (60, 9, 5), (62, 5, 4))])
h = lambda y: (y - Y0) / (Y1 - Y0)
torso = lambda t: 'chest' if t > h(47.5) else 'waist' if t > h(40) else 'hips'

# belly: cords from hip to rib that cross in the middle
cord(torso, body, [(h(39), 70), (h(51), -58)], 5, (3, 4), 2, DARK, out=0)
cord(torso, body, [(h(42), 96), (h(56), -24)], 5, (3, 5), 2, CORD, out=.2)
cord(torso, body, [(h(39.5), -64), (h(50), 66)], 5, (3, 5), 2, CORD, out=.7)
cord(torso, body, [(h(43), -80), (h(54), 40), (h(57), 80)], 6, (3, 5), 3, PALE, out=.4)
# the bare half of the breast: a fan of cords from the breastbone to the shoulder
for y0, y1 in ((51.4, 57), (55.4, 58.2), (59.4, 59.4)):
    cord('chest', body, [(h(y0), -14), (h(y0 * .5 + y1 * .5 + .4), 40), (h(y1), 90)], 4, (3, 4), 3, CORD, out=1.2)
for y, z in ((57.8, -2.6), (60, 0)):   # two of them run on over the joint and end deep inside the shoulder
    ribbon('chest', [(8, y + .6, z - 1), (11.4, y + .8, z - .4), (15, y - .6, z + 1)], (4, 4), 3, CORD, (.1, .6, -.8))
# back: broad cords rise from the loins to the opposite shoulder; the spine is a braid of two more
for s in (1, -1):
    cord(torso, body, [(h(39), 180 - s * 12), (h(48), 180 + s * 40), (h(56), 180 + s * 74)], 5, (4, 6), 2, CORD if s == 1 else DARK, out=.4 + .5 * (s == 1))
    cord('chest', body, [(h(49), 180 - s * 26), (h(59), 180 + s * 40)], 4, (4, 5), 2, PALE if s == -1 else CORD, out=1 + .5 * (s == 1))
    cord('chest', body, [(h(62), 180 - s * 20), (h(60), 180 + s * 70)], 3, (4, 5), 3, CORD, out=.6)
for s in (1, -1):   # the braid: two cords that change sides, thin at the neck and at the loins
    pts = [(s * 1.9 * math.cos(math.pi * i / 2), y, body.at(h(y), 180)[0][2] + 1.1 + (.9 * s * math.sin(math.pi * i / 2) if i % 2 else -.5)) for i, y in enumerate(np.linspace(42, 62.5, 7))]
    for i, wide in enumerate((2, 3, 4, 4, 3, 2)):
        ribbon(torso(h(pts[i][1])), pts[i:i + 2], (wide,), 3, PALE if s == 1 else CORD, (0, 0, 1))

# half a breastplate, broken along the breastbone
f.box('chest', (-4.4, 55.4, -6.6), (10, 10, 3), SILVER, turn=(0, 12, 0), draw=plate('high', ('right', (3, 2, 1, 1, 0, 1, 2, 4, 3, 5)), [('front', SPRAY, 2, 1)]))
f.box('chest', (-10.6, 54.8, -3.2), (7, 10, 3), SILVER.but(lit=.5), turn=(0, 48, 0), draw=plate('high', None, [('front', RUNS, 1, 2)]))
f.box('chest', (-5.8, 48.6, -5.2), (8, 6, 3), SILVER.but(lit=.46), turn=(-12, 18, -6), draw=plate('low', ('right', (2, 1, 2, 4, 3, 4)), [('front', SMEAR, 3, 0)]))
f.box('chest', (-5.2, 61, -4.2), (8, 3, 3), SILVER.but(lit=.46), turn=(-14, 16, 6), draw=plate('high', None))
f.box('chest', (-6, 55.5, 8.6), (9, 10, 2), SILVER.but(lit=.5), turn=(0, -10, 0), draw=plate('high', ('low', (4, 2, 3, 1, 0, 1, 1, 3, 2)), [('back', POOL, 1, 0)]))
cord('chest', body, [(h(49.5), -16), (h(49), 100), (h(51.5), 196)], 7, (2, 2), 1, LEATHER, out=2.1, sink=0)

# belt and the torn skirt
f.box('hips', (0, 39, 1.5), (16, 3, 12), LEATHER, draw=lambda face, c: c.h == 3 and [c.set(x, 1, '#979fa7') for x in range(1, c.w, 3)])
f.box('hips', (1, 38.8, -5.2), (5, 5, 1), SILVER, draw=lambda face, c: face == 'front' and c.art(
    ['HHHhm', 'HkkkM', 'hkhmM', 'hkkkM', 'mMMMM'], dict(H='#e6ebe4', h='#c0c7c8', m='#717985', M='#4f5562', k='#1a1015')))


def flap(name, at, size, turn, middle, lit=.5, **details):
    f.bone(name, 'hips', at, turn)
    f.box(name, np.array(at) + middle, size, SILVER.but(lit=lit), draw=plate(**details))


flap('flap_fl', (-4.6, 38, -6.3), (7, 8, 2), (10, 12, 4), (0, -4, 0), blood=[('front', POOL, 0, 0)])
f.box('flap_fl', (-4.6, 29.6, -5.9), (6, 4, 2), SILVER.but(lit=.42), draw=plate('', ('low', (2, 1, 0, 0, 1, 2)), [('front', SMEAR[2:], 1, 0)]))
flap('flap_fr', (5.4, 38, -6.3), (6, 7, 2), (12, -14, -5), (0, -3.4, 0), rim='', tear=('low', (1, 0, 1, 3, 4, 2)), blood=[('front', SMEAR, 0, 0)])
flap('flap_sl', (-9.2, 38, 1.5), (2, 9, 8), (0, 0, -15), (0, -4.6, 0), blood=[('left', RUNS, 1, 0)])
f.box('flap_sl', (-8.8, 26.8, 1.5), (2, 7, 7), SILVER.but(lit=.42), draw=plate('low'))
flap('flap_sr', (9.2, 38, 2), (2, 7, 7), (0, 0, 16), (0, -3.6, 0), rim='low')
flap('flap_bl', (-4.4, 38, 8), (7, 9, 2), (-9, -8, 4), (0, -4.6, 0), blood=[('back', RUNS, 0, 0)])
flap('flap_br', (4.6, 38, 8), (7, 7, 2), (-9, 8, -4), (0, -3.4, 0), rim='', tear=('low', (4, 3, 1, 0, 1, 2, 4)))
for name, z, high, k in (('mail_f', -4.6, 10, 1), ('mail_b', 7.4, 14, -1)):
    f.bone(name, 'hips', (0, 37.6, z), (4 * k, 0, 0))
    f.sheet(name, (0, 37.6 - high / 2, z), (8, high), lambda c: [mail(c), c.art(SMEAR, BLOOD, 2, 2), c.ragged(5)])

# the pauldron: lames bent over the left shoulder
f.bone('pauldron', 'chest', (-14, 59, 1.5), (0, 0, -4))
P = np.array([-15.4, 56.2, 1.5])
for i, (a, r, wide, long, lit, more) in enumerate((
        (-6, 7.6, 7, 13, .46, dict(rim='', blood=[('top', SPRAY, 0, 2)])), (34, 7.4, 7, 15, .46, dict(rim='')),
        (72, 7, 7, 15, .5, dict(rim='', blood=[('top', RUNS, 0, 6)])), (102, 7.4, 6, 11, .42, dict(rim='', tear=('top', (0, 0, 1, 3, 4, 6, 6, 5, 3, 2, 1)))))):
    out = matrix((0, 0, a)) @ np.array([0, 1, 0])
    f.box('pauldron', P + out * r, (wide, 2, long), SILVER.but(lit=lit), turn=(0, 0, a), draw=plate(**more))
for z, k in ((-6, 1), (9, -1)):
    f.box('pauldron', P + [-2.4, 2.4, z - 1.5], (10, 7, 2), SILVER.but(lit=.52), turn=(-14 * k, 0, 24), draw=plate('low'))

# ---------------------------------------------------------------- head

f.bone('neck', 'chest', (0, 60, .5), (-14, 0, 0))
f.box('neck', (0, 63, .5), (8, 8, 7), CORE)
throat = Tube((0, 59, .5), (0, 67, .5), [(0, 5.4, 4.6), (1, 4.2, 3.8)])
for s in (1, -1):
    cord('neck', throat, [(0, s * 20), (1, s * 110)], 2, (3, 3), 2, CORD, out=.4, sink=0)
    cord('neck', throat, [(0, s * 120), (1, s * 160)], 2, (4, 4), 2, DARK, out=.4, sink=0)
f.bone('head', 'neck', (0, 65, 0), (26, 0, 0))


# 0 violet to 8 gold, '.' is skin, k the mouth: light comes through the flesh, brightest beside the eye. The second list is how it
# runs on round the cheekbones, from the front backwards
BROW = (['.........', '..12.21..', '.2343432.', '345555543'], ['', '1', '21', '421'])
CHEEK = (['.3456765431', '34567776543', '45677777654', '56777777765', '56778877765', '55677777655', '45667776654'], ['421', '5321', '54321', '654321', '654321', '54321', '5421'])
MOUTH = (['345666543', '234555432', '.kkkkkkk.', '123444321'], ['4321', '321', '21', '1'])
CHIN = (['1123211', '...1...'], ['1', ''])


def glowing(part):
    rows, sides = part

    def draw(face, c):
        for y, row in enumerate(rows if face == 'front' else sides if face in ('right', 'left') else ()):
            for x, v in enumerate(row):
                if v != '.':
                    c.set(c.w - 1 - x if face == 'right' else x, y, '#1c0812' if v == 'k' else DUSK[int(v)], glow=v in '345678')
    return draw


f.box('head', (0, 75, -2.2), (9, 4, 9), SKIN, draw=glowing(BROW))
f.box('head', (0, 69.6, -2), (11, 7, 9), SKIN.but(lit=.5), draw=glowing(CHEEK))
f.box('head', (0, 63.9, -2.7), (9, 4, 8), SKIN.but(lit=.46), draw=glowing(MOUTH))
f.box('head', (0, 61.6, -3.4), (7, 2, 7), SKIN.but(lit=.42), draw=glowing(CHIN))
f.box('head', (0, 76.6, -1.6), (7, 2, 6), SKIN.but(lit=.6))
f.box('head', (0, 70.6, 2.4), (9, 9, 3), CORE)
EYE = ['..g..', '.gwg.', '.wow.', 'worow', 'orkro', 'orkro', 'orkro', 'worow', '.wow.', '.gwg.', '..g..']
# the slit it lies in, painted as skin: ridges of flesh above, heavier and lower on its left, burning edges below
SLIT = ['...mLLLm...', '..mLdvdLm..', '.mLdvkvdLm.', '.mLnvkvndLm', '.mdvvkvvdLm', '..rvvkvvdLm', '..rvvkvvndL', '..rvvkvvrdm', '..evvkvve.d', '...evkve...', '...evkve...', '....eke....', '.....e.....']
f.box('head', (0, 71.4, -6.45), (11, 13, 1), {}, only='front', draw=lambda face, c: c.art(
    SLIT, dict(L=FLESH[5], m=FLESH[4], d=FLESH[2], n='#32204f', r='#b93a45', e='#c8371f', v='#54295f', k='#1c0812'), glow='re'))
f.bone('eye', 'head', (0, 71.4, -6.6))
f.box('eye', (0, 71.4, -6.6), (5, 11, 1), {}, only='front', draw=lambda face, c: c.art(
    EYE, dict(g='#ffc95c', w='#fff6d2', o='#ff8a2a', r='#d63c1c', k='#1c0812'), glow='gwor'))
for s in (1, -1):
    ribbon('head', [(s * 5, 68, 1.4), (s * 4.7, 64.8, .4), (s * 3.4, 61.8, -2)], (3, 3), 2, CORD.but(lit=.5), (s, 0, -.2))   # from the ear to the jaw
    f.box('head', (s * 5.9, 68.6, .2), (1, 4, 3), SKIN.but(lit=.58), turn=(-10, s * 18, 0), draw=lambda face, c: c.w == 3 and c.h == 4 and c.rect(1, 1, 1, 2, '#121833'))   # ears
    f.beam('head', (s * -3, 65.5, 3.4), (s * 3.6, 75, 3.6), 3, 2, CORD, side=(-1, 0, 0), grow=.1 * s)
    # one cord runs from the nape over the temple to the brow
    ribbon('head', [(s * 4.2, 67.4, 3.4), (s * 5.3, 70.6, 1.8), (s * 5.2, 73.8, -1.2), (s * 4, 75.9, -5.2)], (3, 3, 3), 2, PALE if s == 1 else ROPE, (s, .35, 0))
    ribbon('head', [(s * 2.6, 76.4, -5), (s * 2.2, 77, -1.6), (s * -1.8, 77, .8), (s * -3.6, 75, 2.8)], (3, 4, 3), 2, CORD if s == 1 else CORD.but(lit=.5), (0, 1, -.3))

# ---------------------------------------------------------------- arms

def tongues_up(share):
    """The lower end of a shoulder cord (it is laid from above, so its top is below): violet licks up it, uneven, about `share` of its length."""
    def draw(face, c):
        for x in range(c.w):
            high = c.h * share * (1 + .3 * math.sin(x * 2.6 + share * 9))
            for y in range(int(high) if face not in ('top', 'bottom') else c.h * (face == 'top')):
                i = 1 + int(2.6 * (1 - y / high) + (.5 if 0 < x < c.w - 1 else 0)) if face != 'top' else 3
                c.set(x, y, DUSK[i], glow=i > 2)
    return draw


def knuckle(face, c):
    if face not in ('top', 'bottom'):
        c.rect(0, 0, c.w, 3, FLESH[4])
        c.rect(0, 1, 2, 1, FLESH[6])
        c.rect(0, 3, c.w, 1, FLESH[2])


SHOULDER, ELBOW, WRIST = np.array([14.6, 57, 1.5]), np.array([17, 39.5, 2.5]), np.array([17.6, 22, .5])
for s, n in SIDES:
    m = np.array([s, 1, 1])
    f.bone('arm_' + n, 'chest', SHOULDER * m, (20 if s == 1 else 12, 0, s * (11 if s == 1 else 7)))
    f.bone('fore_' + n, 'arm_' + n, ELBOW * m, (18 if s == 1 else 9, 0, s * -4))
    f.bone('hand_' + n, 'fore_' + n, WRIST * m, (0, s * 42, 0))   # the back of the hand looks forward
    upper = Tube(ELBOW * m, SHOULDER * m, [(0, 3.4, 3.4), (.45, 4.2, 4.2), (.8, 5.2, 5.4), (1.1, 4.4, 4.6)])
    lower = Tube(WRIST * m, ELBOW * m, [(0, 2.7, 3), (.25, 3.2, 3.4), (.7, 4.4, 4.6), (1, 3.5, 3.5)])
    f.box('arm_' + n, SHOULDER * m + [s * .4, -.8, 0], (7, 7, 7), CORE, turn=(0, 0, s * -20))
    warm = s == 1
    if warm:   # the round of the shoulder: three cords that run together on the outside of the arm, evening at their lower ends
        for z, skin, deep in ((-1, ROPE, .1), (1, CORD, .5)):
            ribbon('arm_r', SHOULDER + [(-4.2, .8, z * 3.4), (-.6, 1.6, z * 4), (2.8, -2, z * 3.4), (4, -8.6, z * 1.4)], (4, 4, 3), 3, skin, (.45, .25, z),
                   lambda a, b, deep=deep: tongues_up(deep) if b == 1 else None)
        ribbon('arm_r', SHOULDER + [(-4.4, 3.4, 0), (.6, 4, 0), (3.9, .6, 0), (5.1, -5, 0), (4.9, -11, 0)], (4, 5, 5, 4), 3, PALE, (.8, .6, 0),
               lambda a, b: tongues_up(.7) if b == 1 else None)
    # a braid down the whole arm: two pale cords that change sides in front, two dark ones behind
    paint = climb if warm else lambda *_, **__: None
    core('arm_' + n, ELBOW * m, SHOULDER * m, ((-.06, .56, 5), (.44, 1.05, 6)), draw=climb(.62) if warm else None)
    ahead = swing('arm_' + n, upper, 0, -52 * s, 4, .7, high=.92, sink=(0, 1.5), cross=.45)
    cross = swing('arm_' + n, upper, 0, 52 * s, 4, -.1, high=.92, sink=(1, 1.5), cross=.45)
    for k, reach in ((1, .7), (-1, .5)):
        rope(swing('arm_' + n, upper, 180, 48 * s * k, 3, .3 * k, high=.9, sink=(1, 1)), 3, 3, CORD if k == 1 else SHADE, paint(reach, vein=k == 1))
    w = WRIST * m
    if warm:
        rope(ahead, 3, 3, ROPE, paint(.7, vein=True))
        rope(cross, 3, 3, ROPE, paint(.58))
        f.beam('fore_r', w, ELBOW, 5, 5, CORE, extra=2, draw=light(.95, .7))
        knot('fore_r', lower, -1, draw=lambda less: lambda a, b: light(.86 - less - .36 * a, .86 - less - .36 * b))
    else:
        core('fore_l', w, ELBOW * m, ((-.04, .5, 4), (.4, 1.05, 5)))
        rope(swing('fore_l', lower, 0, 52 * s, 4, .7, cross=.55)[:-1] + ahead, 3, 3, ROPE)   # this one runs on over the elbow
        rope(swing('fore_l', lower, 0, -52 * s, 4, -.1, sink=(.5, 1), cross=.55), 3, 3, ROPE)
        rope(cross, 3, 3, ROPE)
        rope(swing('fore_l', lower, -92, 16, 3, .2, sink=(1, .3)), 3, 3, CORD)
        rope(swing('arm_l', upper, -92, -16, 3, .2, high=.9, sink=(.3, 1)), 3, 3, CORD)
        for k in (1, -1):
            rope(swing('fore_l', lower, 180, 48 * k, 3, .3 * k, sink=(.5, 1)), 3, 3, CORD if k == 1 else SHADE)
    lit = (lambda low, high: dict(draw=finger(low, high))) if warm else lambda low, high: {}
    flesh = CORD if warm else HAND
    f.box('hand_' + n, w + [0, -4, 0], (4, 8, 8 if warm else 7), flesh, draw=palm if warm else None)
    if not warm:   # and over the wrist to the knuckles
        f.beam('hand_l', w + [-1.9, -7.4, -.6], w + [-1.5, 1.4, 0], 3, 2, HAND.but(lit=.66), side=(0, 0, 1))
    f.bone('fist_' + n, 'hand_' + n, w + [0, -7.5, 0], (0, 0, s * -14))
    f.bone('tips_' + n, 'fist_' + n, w + [0, -12.5, 0], (0, 0, s * -32))
    for k, long, curl in ((-1.5, 6, -.7), (-.5, 7, -.1), (.5, 6, .5), (1.5, 5, 1.2)):   # spread, the index finger straightest
        a, b, c = (w + [s * x, y, k * z] for x, y, z in ((0, -7, 2.2 if warm else 1.9), (0, -12.6, 3.1 if warm else 2.4), (-curl, -12 - long, 4.1 if warm else 3)))
        f.beam('fist_' + n, b, a, 3, 3, flesh, side=(0, 0, 1), **(lit(.86, .93) if warm else dict(draw=knuckle)))
        f.beam('tips_' + n, c, b + [0, .6, 0], 2, 2, flesh, side=(0, 0, 1), **lit(.6, .84))
    f.bone('thumb_' + n, 'hand_' + n, w + [0, -2.5, -4 if warm else -3.4])
    a, b, c = [np.array(v) * [s, 1, 1] + w for v in (((0, -1.6, -3.6), (-1.6, -7, -6.6), (-2.6, -11, -7)) if warm else ((0, -1.4, -2.8), (-.6, -5.6, -7.2), (-1.4, -9.2, -9.2)))]
    f.beam('thumb_' + n, b, a, 3, 3, flesh, **lit(.84, .95))
    f.beam('thumb_' + n, c, b + [0, .4, 0], 2, 2, flesh, **lit(.6, .84))
    f.item('right' if s == 1 else 'left', 'hand_' + n, w + [s * -1.5, -8.5, -1], (0, s * -42, 0), size=1.8)

# ---------------------------------------------------------------- what the twilight loses: chips, tongues of evening light, embers

arm_axis = lambda t: SHOULDER + (ELBOW - SHOULDER) * t if t < 1 else ELBOW + (WRIST - ELBOW) * (t - 1)
chips = []
for i, (t, deg, r, size, heat) in enumerate(((.6, 60, 6.6, 1, .26), (.76, 200, 6.4, 2, .36), (.84, 100, 7.4, 1, .46), (.95, 20, 6.2, 1, .5),
                                             (1.1, 70, 7, 2, .62), (1.2, 230, 6.6, 1, .72), (1.3, 120, 7.2, 1, .8), (.5, 130, 7, 1, .2))):
    at = arm_axis(t) + [r * math.sin(math.radians(deg)), 0, -r * math.cos(math.radians(deg))]
    chips.append(f.bone(f'chip{i}', 'arm_r' if t < 1 else 'fore_r', at, (20 * i, 35 * i, 15 * i)))
    f.box(chips[-1], at, (size, size, size), SKIN, draw=light(heat - .06, heat + .08, .06))


def tongue(w, h, bend):
    """A lick of light, gold at the root, violet at the tip."""
    def draw(c):
        for y in range(h):
            k = 1 - (y + .5) / h
            mid, half = w * (.5 + bend * math.sin(k * 3)), max(.5, w * .5 * math.sin(math.pi * min(1, .3 + .7 * (1 - k))) * (1.15 - k))
            for x in range(w):
                d = abs(x + .5 - mid) / half
                if d < 1:
                    i = int(max(3, min(8, (.92 - .6 * k - .16 * d) * 10 + BAYER[y % 4, x % 4] * .6)))
                    c.set(x, y, DUSK[i], glow=True)
    return draw


tongues = []
for i, (t, deg, w, high, lean, bend) in enumerate(((1.7, 125, 6, 15, 10, .2), (1.38, 60, 5, 13, 10, -.2))):
    at = arm_axis(t) + [3 * math.sin(math.radians(deg)), 0, -3 * math.cos(math.radians(deg))]
    tongues.append(f.bone(f'tongue{i}', 'fore_r', at, (0, 90 - deg, 0)))
    tip = f.bone(f'lick{i}', tongues[-1], at, (0, 0, -lean))
    f.sheet(tip, at + [0, high / 2 - 1, 0], (w, high), tongue(w, high, bend))
embers = []
for i, (x, y, z, size, heat) in enumerate(((19, 24, -3, 1, .9), (21, 34, 3, 1, .75), (16, 30, 6, 2, .7), (22, 40, -1, 1, .6), (18, 16, 4, 1, .9), (20, 28, -6, 1, .8))):
    embers.append(f.bone(f'ember{i}', 'arm_r', (x, y, z), (0, 45, 0)))
    f.box(embers[-1], (x, y, z), (size, size, size), SKIN, draw=light(heat, heat, .02))

# ---------------------------------------------------------------- legs

for b in f.bones.values():   # long legs: all that has been built so far stands higher
    b['at'] += [0, 14, 0]
    for c in b['cubes']:
        c['at'] += [0, 14, 0]

HIP, KNEE, ANKLE = np.array([5, 50, 1.5]), np.array([6.6, 28.6, -.8]), np.array([7.8, 5, 2])
for s, n in SIDES:
    hip, knee, ankle = (p * [s, 1, 1] for p in (HIP, KNEE, ANKLE))
    f.bone('leg_' + n, 'hips', hip)
    f.bone('shin_' + n, 'leg_' + n, knee)
    f.bone('foot_' + n, 'shin_' + n, ankle, (0, s * -10, 0))
    thigh = Tube(knee, hip, [(0, 3, 3.1), (.5, 3.9, 4.1), (.8, 4.3, 4.4), (1, 3.6, 3.8)])
    calf = Tube(ankle, knee, [(0, 1.7, 2), (.35, 2.3, 2.7), (.7, 3.3, 4), (1, 3, 3.1)])
    core('leg_' + n, knee, hip, ((-.04, .5, 5), (.4, 1.04, 6)))
    core('shin_' + n, ankle, knee, ((-.04, .5, 4), (.4, 1.04, 5)))
    # the same braid as on the arms; the outer cord runs on over the knee
    rope(swing('shin_' + n, calf, 0, -50 * s, 4, .7, cross=.45)[:-1] + swing('leg_' + n, thigh, 0, 50 * s, 4, .7, sink=(0, 3.4), cross=.45), 3, 3, ROPE)
    rope(swing('shin_' + n, calf, 0, 50 * s, 4, -.1, sink=(.4, .8), cross=.45), 3, 3, ROPE)
    rope(swing('leg_' + n, thigh, 0, -50 * s, 4, -.1, sink=(.8, 2.6), cross=.45), 3, 3, ROPE)
    rope(swing('shin_' + n, calf, 92 * s, 16, 3, .2, sink=(.6, .3)), 3, 3, CORD)   # and one down the outside
    rope(swing('leg_' + n, thigh, 92 * s, -16, 3, .2, sink=(.3, 1)), 3, 3, CORD)
    for k in (1, -1):
        rope(swing('shin_' + n, calf, 180, 48 * s * k, 3, .3 * k, sink=(.4, 1)), 3, 3, CORD if k == 1 else SHADE)
        rope(swing('leg_' + n, thigh, 180, 48 * s * k, 3, .3 * k, sink=(1, 1)), 3, 3, CORD if k == 1 else SHADE)
    f.box('shin_' + n, knee + [0, -.4, -2.6], (4, 5, 3), SKIN.but(lit=.45), turn=(6, 0, 0))   # the knee lies in the eye of the braid
    x = s * 7.8
    f.box('foot_' + n, (x, 3.4, 2.6), (6, 5, 8), SKIN.but(lit=.4))
    f.box('foot_' + n, (x, 2.6, -2), (8, 4, 7), SKIN.but(lit=.5), turn=(-10, 0, 0))
    for i, (dx, wide, long) in enumerate(((-2.8, 3, 6), (0, 2, 6), (2, 2, 5), (3.9, 2, 4))):
        f.box('foot_' + n, (x + s * dx, 1.5, -5.4 - long / 2 + 2), (wide, 3 - (i > 0), long), SKIN.but(lit=.6), turn=(0, s * -4 * i, 0),
              draw=lambda face, c: face in ('front', 'top') and c.rect(0, 0 if face == 'front' else c.h - 2, c.w, 1 if face == 'front' else 2, '#566b80'))

layer = 0
for b in f.bones.values():
    b['at'] += [0, 0, 2]   # it stoops: a step back brings its weight over the middle
    for c in b['cubes']:
        c['at'] += [0, 0, 2]
        if c['all']:   # overlapping boxes never end in the very same plane, or they flicker
            c['grow'] += .045 * (layer % 6)
            layer += 1

# ---------------------------------------------------------------- joints that reach for a point

def spot(bone, turns, moves):
    """World matrix of a bone in a pose."""
    m = np.eye(4)
    while bone:
        b = f.bones[bone]
        k = np.eye(4)
        k[:3, :3] = matrix(np.array(b['turn']) + turns.get(bone, 0))
        k[:3, 3] = b['at'] - (f.bones[b['parent']]['at'] if b['parent'] else 0) + moves.get(bone, 0)
        m, bone = k @ m, b['parent']
    return m


def reach(turns, moves, joints, start, error):
    """Turns the joints [(bone, axis)] until `error()` is nearly nothing; damped least squares."""
    x = np.array(start, float)

    def off(x):
        for (bone, axis), v in zip(joints, x):
            turns.setdefault(bone, np.zeros(3))[axis] = v
        return error(x)
    for _ in range(40):
        e = off(x)
        j = np.stack([(off(x + d) - e) / .5 for d in np.eye(len(x)) * .5], 1)
        step = np.linalg.solve(j.T @ j + np.eye(len(x)) * .002, -j.T @ e)
        x += np.clip(step, -12, 12)
        if np.abs(step).max() < .01:
            break
    off(x)
    return x


def leg(n, foot):
    """The sole stays where `foot(t)` puts it: (ankle, turn of the foot)."""
    joints = [('leg_' + n, 0), ('leg_' + n, 2), ('shin_' + n, 0), ('foot_' + n, 0), ('foot_' + n, 1), ('foot_' + n, 2)]
    last = [np.zeros(6)]

    def goal(t, turns, moves):
        at, r = foot(t)

        def error(x):
            m = spot('foot_' + n, turns, moves)
            return np.concatenate([m[:3, 3] - at, ((m[:3, :3] - r) * 6).ravel(), [.6 * max(0, x[2] - 12)]])
        last[0] = reach(turns, moves, joints, last[0], error)
    return goal


REST = {n: (f.bones['foot_' + n]['at'].copy(), matrix(f.bones['foot_' + n]['turn'])) for _, n in SIDES}
HEEL, TOE = np.array([0, -5, 4.4]), np.array([0, -5, -10.4])


def tread(n, z, pitch, up=0., roll=None):
    """A foot at `z` from its rest place, tipped up on its heel (+) or its toes (-)."""
    at, r = REST[n]
    r = matrix((pitch, 0, 0)) @ r
    share = float(pitch > 0) if roll is None else roll
    lift = sum(w * (p - matrix((pitch, 0, 0)) @ p) for p, w in ((HEEL, share), (TOE, 1 - share)))
    return at + lift + [0, up, z], r


def act(a, n, turns, moves, goals=()):
    """Samples the free curves on n keys, lets every goal bend its limb to fit them, and writes the lot down."""
    look = lambda v, t: v(t) if callable(v) else ease(v)(t) if isinstance(v, list) else v
    keys = []
    for k in range(n + 1):
        t = k / n
        turn = {b: np.array([look(v, t) for v in xyz], float) for b, xyz in turns.items()}
        move = {b: np.array([look(v, t) for v in xyz], float) for b, xyz in moves.items()}
        for goal in goals:
            goal(t, turn, move)
        keys.append((turn, move))
    if a.loop:
        keys[n] = keys[0]
    else:
        keys[n] = tuple({b: np.zeros(3) for b in part} for part in keys[n])
    for kind, put in ((0, a.turn), (1, a.move)):
        for b in keys[1][kind]:
            put(b, *(lambda t, i=i: keys[round(t * n)][kind].get(b, np.zeros(3))[i] for i in range(3)), keys=n)


def sway(turns, bones, x=0., y=0., z=0., lag=.1, times=1, mid=0., grow=.25, shift=0.):
    """A wave that runs down a chain, wider towards the tip."""
    for i, b in enumerate(bones):
        k = 1 + grow * i
        turns[b] = (wave(x * k, shift - lag * i, times, mid), wave(y * k, shift + .2 - lag * i, 1), wave(z * k, shift - lag * i, 1))


# ---------------------------------------------------------------- attack: the hand of twilight goes up like the sun and comes down like the evening

RAISED, FALL, HIT, STAY = .24, .34, .5, .66


def beat(up, down, stay=.95, late=0., over=1.08):
    return [(0, 0), (RAISED + late, up), (FALL + late, up * over), (HIT + late, down), (STAY + late, down * stay), (1, 0)]


HITS = {'hips': (beat(8, -16), beat(-14, 4), 0), 'waist': (beat(8, -22, late=.01), beat(-8, 4), 0), 'chest': (beat(10, -26, late=.01), beat(-18, 8), 0), 'neck': (beat(-6, 14), beat(14, -10), 0),
        'head': (beat(-6, 32), beat(20, -14), 0), 'pauldron': (0, 0, beat(6, -10, late=.03)),
        'arm_r': (beat(146, 74, 1), beat(44, -10), beat(-34, -8)), 'fore_r': (beat(26, -12, 1), 0, 0), 'hand_r': (beat(4, 16, 1), 0, 0),
        'fist_r': (0, 0, beat(-46, -6, late=.01)), 'tips_r': (0, 0, beat(-52, 4, late=.01)), 'thumb_r': (beat(20, 0), 0, 0),
        'arm_l': (beat(40, -34, late=.02), beat(62, 0, late=.02), beat(-22, -26)), 'fore_l': (beat(10, 30, late=.04), 0, 0), 'hand_l': (beat(6, 14, late=.05), beat(-70, -20, late=.05), 0), 'thumb_l': (beat(30, 0, late=.05), 0, 0), 'fist_l': (0, 0, beat(26, 26)), 'tips_l': (0, 0, beat(30, 34)),
        'flap_fr': (beat(-4, 30, late=.03), 0, 0), 'flap_fl': (beat(-4, 34, late=.04), 0, 0), 'flap_br': (beat(-8, 12, late=.05), 0, 0), 'flap_bl': (beat(-8, 14, late=.04), 0, 0),
        'mail_f': (beat(-8, 34, late=.05), 0, 0), 'mail_b': (beat(-10, 16, late=.06), 0, 0)}
DROP = {'hips': (beat(-1, 1), beat(.8, -11.5), beat(2.5, -5)), 'pauldron': (0, beat(1, -1), 0)}


def fingertips(t):
    """Where the tip of the middle finger is during the blow."""
    turns, moves = ({b: [ease(v)(t) if isinstance(v, list) else v for v in xyz] for b, xyz in part.items()} for part in (HITS, DROP))
    return (spot('tips_r', turns, moves) @ [0, -6.5, -2, 1])[:3]


PATH = [fingertips(.415 + (HIT - .415) * i / 40) for i in range(41)]
TIP, HUB = PATH[-1], np.array([0, 50, 0])


def sickle(broad, side):
    """Evening sky torn open along the way of the fingertips: gold at the knuckles, violet and thin where the blow began."""
    low, high = np.maximum(np.min(PATH, 0) - 1, [-99, .2, -99]), np.max(PATH, 0) + 1
    w, h_ = int(high[2] - low[2]) + 1, int(high[1] - low[1]) + 1

    def draw(c):
        for y in range(c.h):
            for x in range(c.w):
                p = np.array([high[1] - y - .5, low[2] + c.w - x - .5])   # up, back
                far = [math.hypot(*(p - q[1:])) for q in PATH]
                i = int(np.argmin(far))
                u, inside = i / 40, math.hypot(*(p - HUB[1:])) < math.hypot(*(PATH[i][1:] - HUB[1:])) + .5
                if inside and u > .04 and far[i] < broad * u ** .8:
                    heat = .3 + .62 * u - .3 * far[i] / broad
                    k = int(max(2, min(9, heat * 10 + BAYER[y % 4, x % 4] * .7)))
                    c.set(x, y, DUSK[k], glow=True, alpha=int(60 + 170 * u))
    middle = [TIP[0], high[1] - h_ / 2, low[2] + w / 2]
    f.bone(f'edge{side}', 'blade', TIP, (0, side, 0))
    f.sheet(f'edge{side}', middle, (w, h_), draw, axis='x')


f.bone('blade', None, TIP)
sickle(15, -12)
sickle(12, 32)   # a second one opens to the side: it has width from the front too
sparks = []   # what the ground throws up under the hand
for i in range(6):
    at = TIP + [2.5 * math.sin(i * 2.4), 1.2 - TIP[1], 2.5 * math.cos(i * 2.4)]
    sparks.append(f.bone(f'spark{i}', None, at, (20 * i, 45, 0)))
    f.box(sparks[-1], at, (1 + (i % 2 == 0),) * 3, SKIN, draw=light(.72 + .05 * (i % 4), .8 + .05 * (i % 4), .02))

still = [leg(n, lambda t, n=n: REST[n]) for _, n in SIDES]
a = f.anim('attack', .5, loop=False)
act(a, 24, HITS, DROP, still)
a.size('blade', *[[(0, 1), (HIT - .042, 1), (HIT, 2), (HIT + .1, 2), (STAY + .05, 1), (1, 1)]] * 3, keys=24)   # 1 is nothing: idle takes it away
for i, b in enumerate(sparks):
    fly = lambda t: 1 - (1 - max(0, min(1, (t - HIT) / .4))) ** 2 if t < .95 else 0
    r, high = 9 + 3 * (i % 3), 9 + 4 * (i * 2 % 3)
    a.move(b, x=lambda t, i=i, r=r: r * fly(t) * math.sin(i * 1.05 + .3), y=lambda t, high=high: 4 * high * fly(t) * (1 - fly(t)), z=lambda t, i=i, r=r: -r * fly(t) * math.cos(i * 1.05 + .3), keys=24)
    a.size(b, *[[(0, 1), (HIT - .03, 1), (HIT + .02, 2.8), (.74, 2.3), (.9, 1), (1, 1)]] * 3, keys=24)
for i in range(len(tongues)):
    a.turn(f'lick{i}', x=beat(-20, 40, late=.02 * i))

# ---------------------------------------------------------------- idle: a slow heavy breath; the light burns, crumbles and drifts up

F, B = [f'flap_{k}' for k in ('fl', 'fr')], [f'flap_{k}' for k in ('bl', 'br')]


def burn(a, times, wind=0.):
    """What never rests on the arm of twilight: tongues lick, chips turn, embers rise and go out."""
    for i, b in enumerate(tongues):
        lick = f'lick{i}'
        a.turn(lick, x=wave(7, .27 * i, times, wind), z=wave(8, .27 * i + .2, times), keys=16 * times)
        a.size(lick, x=1, y=wave(.22, .27 * i + .1, times, .95), z=1, keys=16 * times)
    for i, b in enumerate(chips):
        a.move(b, y=wave(.7, .3 * i)).turn(b, y=wave(25, .3 * i))
    n = 12 * times
    for i, b in enumerate(embers):
        phase = lambda t, i=i: (t * times + i * 2 / n) % 1   # shifted by whole keys, so that the jump back is made while it is nothing
        a.move(b, x=lambda t, p=phase: 1.5 * math.sin(6 * p(t) + i), y=lambda t, p=phase: -3 + 17 * p(t), z=lambda t, p=phase: wind * .5 * p(t), keys=n)
        a.size(b, *[lambda t, p=phase: 1.25 * math.sin(math.pi * p(t)) ** .7 if .01 < p(t) < .95 else 0] * 3, keys=n)


T = {'hips': (0, wave(1.2), wave(1, .1)), 'waist': (wave(1, .02), 0, wave(-1, .08)), 'chest': (wave(2.2), wave(1.4, .3), 0), 'neck': (wave(-1, -.06), wave(2, .1), 0),
     'head': (wave(-1.6, -.1), wave(3, .06), wave(1.2, .2)), 'pauldron': (0, 0, wave(-2.5, -.06))}
for s, n in SIDES:
    T['arm_' + n] = (wave(2.2, -.1), 0, wave(2.4 * s, -.06))
    T['fore_' + n] = (wave(3, -.18, 1, 0), 0, 0)
    T['hand_' + n] = (wave(4, -.26), 0, wave(2 * s, -.2))
    T['fist_' + n] = (0, 0, wave((9 if s == 1 else 4) * s, -.32))
    T['tips_' + n] = (0, 0, wave((14 if s == 1 else 5) * s, -.38))
    T['thumb_' + n] = (wave(5, -.34), 0, 0)
for i, b in enumerate(F + B):
    T[b] = (wave(1.4, -.1 + .07 * i), 0, 0)
sway(T, ['mail_f'], x=2, lag=0, shift=-.2)
sway(T, ['mail_b'], x=2, lag=0, shift=.2)
a = f.anim('idle', 5)
act(a, 16, T, {'hips': (wave(.9), wave(.4, .25, mid=-.5), 0)}, still)
a.size('eye', x=[(0, 1), (.66, 1), (.68, .1), (.7, .1), (.72, 1), (1, 1)], keys=50)   # it blinks sideways
for b in ['blade'] + sparks:   # only a blow shows them
    a.size(b, 0, 0, 0, keys=1)
burn(a, 2)

# ---------------------------------------------------------------- walk: long, slow, and the ground shakes at every step

STEP, DUTY = 68, .56   # units per cycle; share of the cycle a foot carries


def stride(n):
    def foot(t):
        p = (t + (n == 'l') * .5) % 1
        d = STEP * DUTY / 2
        if p < DUTY:
            u = p / DUTY
            return tread(n, -d + 2 * d * u, ease([(0, 20), (.12, 0), (.56, 0), (1, -42)])(u))
        u = (p - DUTY) / (1 - DUTY)
        k = u * u * (3 - 2 * u) * .5 + u * .5
        return tread(n, d - 2 * d * k, ease([(0, -42), (.45, -14), (.85, 20), (1, 20)])(u), up=5.5 * math.sin(math.pi * u) ** 1.2, roll=ease([(0, 0), (.7, 1)])(u))
    return foot


drop = lambda late=0.: lambda t: ease([(0, .35), (.17, 1), (.6, 0), (1, .35)])((2 * (t - late)) % 1)   # how far the last step has shaken it down
T = {'hips': (-3, wave(10, .25), wave(2.6, -.03)), 'waist': (lambda t: -1 - 3 * drop(.02)(t), wave(-8, .22), wave(-2.4, -.05)),
     'chest': (lambda t: 1 - 4 * drop(.05)(t), wave(-13, .2), wave(-2.4, -.06)), 'neck': (lambda t: 1 - 2 * drop(.08)(t), wave(4, .19), 0),
     'head': (lambda t: 1 + 7 * drop(.04)(t), wave(6, .17), wave(1.5, -.1)), 'pauldron': (0, 0, lambda t: 3 - 7 * drop(.1)(t))}
M = {'hips': (wave(2, -.04), lambda t: -1.6 - 3 * drop()(t), 0), 'pauldron': (0, lambda t: 1 - 1.4 * drop(.09)(t), 0)}
for s, n in SIDES:
    p = 0 if s == 1 else .5
    T['arm_' + n] = (wave(-21, .2 + p, 1, -4 if s == 1 else 2), 0, lambda t, s=s: s * (4 - 2.5 * drop(.1)(t)))
    T['fore_' + n] = (wave(-12, .12 + p, 1, 5 if s == 1 else 10), 0, 0)
    T['hand_' + n] = (wave(-10, .05 + p), 0, 0)
    T['fist_' + n] = (0, 0, wave(5 * s, .02 + p))
    T['flap_f' + 'rl'[s == -1]] = (lambda t, p=p: 23 + 21 * math.cos(2 * math.pi * (t + p + .04)), 0, 0)
    T['flap_s' + 'rl'[s == -1]] = (wave(9, .22 + p), 0, wave(3 * s, -.1, 2, 4 * s))
    T['flap_b' + 'rl'[s == -1]] = (lambda t, p=p: -11 + 11 * math.cos(2 * math.pi * (t + p + .04)), 0, 0)
sway(T, ['mail_f'], x=6, z=3, times=2, mid=14)
sway(T, ['mail_b'], x=6, z=3, times=2, mid=-12, shift=.3)
f.stride = round(STEP * f.scale / 16, 2)
act(f.anim('walk', 1.6), 24, T, M, [leg(n, stride(n)) for _, n in SIDES])

# ---------------------------------------------------------------- air: a mountain that has left the ground, the arm of light held high

T = {'hips': (-8, 0, 0), 'waist': (wave(1, .1, 1, -3), 0, 0), 'chest': (wave(2, 0, 1, -4), 8, 0), 'neck': (4, 0, 0), 'head': (wave(1.5, .1, 1, 8), -5, 0), 'pauldron': (0, 0, wave(-3, 0, 1, -9)),
     'leg_r': (wave(4, 0, 1, 50), 0, 4), 'shin_r': (wave(5, -.1, 1, -66), 0, 0), 'foot_r': (-14, 0, 0),
     'leg_l': (wave(4, .5, 1, -2), 0, -5), 'shin_l': (wave(5, .4, 1, -34), 0, 0), 'foot_l': (-30, 0, 0),
     'arm_r': (wave(5, .05, 1, 148), 0, wave(4, 0, 1, -26)), 'fore_r': (wave(6, -.1, 1, 16), 0, 0), 'hand_r': (wave(5, -.2, 1, -8), 0, 0),
     'fist_r': (0, 0, wave(5, -.2, 1, 12)), 'tips_r': (0, 0, wave(6, -.25, 1, 16)),
     'arm_l': (wave(5, .05, 1, -16), 0, wave(-5, 0, 1, -30)), 'fore_l': (wave(5, -.1, 1, 30), 0, 0), 'hand_l': (wave(5, -.2, 1, 8), 0, 0),
     'flap_fr': (wave(5, -.1, 1, 56), 0, 0), 'flap_fl': (wave(5, -.2, 1, 26), 0, 0), 'flap_br': (wave(5, .4, 1, -18), 0, 0), 'flap_bl': (wave(5, .3, 1, -30), 0, 0),
     'flap_sr': (0, 0, wave(5, -.15, 1, 24)), 'flap_sl': (0, 0, wave(-5, -.15, 1, -22)), 'mail_f': (wave(8, -.2, 1, 40), 0, wave(4)), 'mail_b': (wave(8, .2, 1, -40), 0, wave(4))}
act(f.anim('air', 1.4), 16, T, {})

# ---------------------------------------------------------------- appear: it rises from its knee, and evening falls into its arm

up = lambda v, late=0., over=0.: [(0, v), (.1 + late, v), (.64 + late, -v * over), (.98, 0), (1, 0)]
T = {'hips': (up(-14, 0, .2), 0, 0), 'waist': (up(-16, .02, .2), 0, 0), 'chest': (up(-20, .06, .4), 0, 0), 'neck': (up(-14, .1), 0, 0), 'head': (up(-22, .14, .3), 0, 0),
     'arm_r': (up(6, .06, 2), 0, up(4, .08, -3)), 'fore_r': (up(58, .1, .1), 0, 0), 'arm_l': (up(4, .06, 1), 0, up(-4, .08, -3)), 'fore_l': (up(66, .1, .1), 0, 0),
     'flap_fr': (up(56), 0, 0), 'flap_fl': (up(8), 0, 0), 'flap_br': (up(-4), 0, 0), 'flap_bl': (up(-22), 0, 0), 'mail_f': (up(40), 0, 0), 'mail_b': (up(-6), 0, 0)}
a = f.anim('appear', 1.3, loop=False)
act(a, 20, T, {'hips': (0, up(-16.5, 0, .03), up(2))},
    [leg('r', lambda t: tread('r', ease([(0, -10), (.4, -10), (.7, 0)])(t), 0, up=2.5 * math.sin(math.pi * min(1, max(0, (t - .4) / .3))))),
     leg('l', lambda t: tread('l', ease([(0, 20), (.25, 20), (.64, 0)])(t), ease([(0, -70), (.12, -70), (.6, 0)])(t)))])
a.size('eye', x=[(0, .1), (.5, .1), (.62, 1.15), (.74, 1), (1, 1)], keys=30)
for i in range(len(tongues)):
    a.size(f'lick{i}', *[[(0, .1), (.3, .1), (.6 + .05 * i, 1.7), (.9, 1), (1, 1)]] * 3)

f.export()
