"""Tyrant: the thing in the storm. A huge swept-back octopus on eight thick tentacles, two more raised, lightning all over it.

The skin is painted last (`paint`): every pixel knows where it sits on the creature, so blotches, scars and shade run on
over all boxes instead of starting anew on each one."""
import math

import numpy as np

from kit import Form, Mat, aim, rgb, wave, ease, matrix, degrees

BACK = ['#0a0d1d', '#121a32', '#1b294b', '#263f67', '#365a80', '#4e7896', '#729aab', '#a3c0c5']
BELLY = ['#2b2f49', '#474f6a', '#6b7a8e', '#93a4af', '#b9c9d1', '#dde8ee']
RAW = Mat(BACK)
BOLT = Mat(['#cfe0ff', '#f4f8ff', '#ffffff'], glow=True, edge=0, lit=.6, contrast=0, soft=0)
HALO = Mat(['#9cc4ff'], glow=True, veil=.28, edge=0, contrast=0, soft=0)

f = Form('tyrant', stride=3.3, tag=4.45, look={'body': .1, 'head': .4})
f.bone('base')                                   # stands still: the eight tentacles that carry it hang here
f.bone('body', 'base', (0, 18, 0))
f.bone('head', 'body', (0, 25, 0))


def up(v):
    return np.array(v, float) / np.linalg.norm(v)


def out(az):
    a = math.radians(az)
    return np.array([-math.sin(a), 0, -math.cos(a)])


SKIN = []                                        # (bone, cube, kind, data) for `paint`


def flesh(bone, middle, size, kind='body', turn=None, **data):
    b = f.box(bone, middle, size, RAW, turn=turn)
    SKIN.append((b, f.bones[b]['cubes'][-1], kind, data))


def ridge(bone, a, b, wide, deep, kind='body', side=(1, 0, 0), extra=1, **data):
    b = f.beam(bone, a, b, wide, deep, RAW, side=side, extra=extra)
    SKIN.append((b, f.bones[b]['cubes'][-1], kind, data))


# ---------------------------------------------------------------- tentacles

LONG = dict(leg=[10, 10, 10, 9, 8, 6, 5, 4], arm=[11, 11, 11, 10, 9, 6, 5, 4])
WIDE = [13, 12, 10, 8, 6, 5, 3, 2]
HOLD = 4                                         # the joint that is set down; the four segments after it roll out over the ground


ARM = ['#1d2344', '#2d3762', '#435181', '#5f709d', '#8394bb', '#aebcd8']             # the underside of the raised arms
CUP = ['#5c6396', '#8790bb', '#aeb7da', '#d3daf0']
CUPMAT = Mat(CUP, edge=0)
CUPS = {4: ('.cc.', 'caab', 'caab', '.bb.'), 3: ('dcd', 'cab', 'dbd'), 2: ('cb', 'bd')}


def cups(face, c):
    """Two round suckers side by side on one box: what lies between them is clear."""
    n = c.w // 2 if face not in ('left', 'right') else c.w
    if face == 'bottom':
        c.rect(0, 0, c.w, c.h, None)
        for x in (0, c.w - n):
            c.art(CUPS[n], dict(a=CUP[0], b=CUP[2], c=CUP[3], d=ARM[2]), x, 0)
    elif face != 'top':
        c.rect(0, 0, c.w, c.h, CUP[1])
        for x in (0, n - 1, c.w - n, c.w - 1) if n > 3 else ():
            c.rect(x, 0, 1, c.h, None)
        c.rect(n, 0, c.w - 2 * n, c.h, None)


def limb(seed, part):
    long = LONG[part]

    def make(i, bone, at, step):
        w, n = WIDE[i], long[i]
        data = dict(at=at, i=i, seed=seed, part=part, start=sum(long[:i]))
        if i in (1, 2, 3, 4):                    # the joint: in between in width, turned by half the bend
            m = (WIDE[i - 1] + w) / 2
            flesh(bone, at, (round(m), round(m * .68), round(m * .66)), 'limb', turn=[-v / 2 for v in f.bones[bone]['turn']], **data)
        if w > 6:
            flesh(bone, at + step / 2 + [0, 0, .5], (w, round(w * .64), n + 1), 'limb', **data)
            flesh(bone, at + step / 2, (round(w * .7), w, n + 2), 'limb', **data)
        else:
            flesh(bone, at + step / 2, (w, max(2, round(w * .8)), n + 2), 'limb', **data)
        for q, c in zip((.27, .77), ((4, 4), (4, 3), (3, 3), (2, 2), (2, 2), (), (), ())[i] if part == 'arm' else ()):
            f.box(bone, at + step * q + [0, -max(2, w if w > 6 else round(w * .8)) / 2 + .3, 0], (2 * c + 1, 2, c), CUPMAT, draw=cups)
    return make


def joints(frames):
    out, last = [], np.eye(3)
    for m in frames:
        out.append(degrees(last.T @ m))
        last = m
    return out


def spin(axis, angle):
    x, y, z = up(axis)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    a = math.radians(angle)
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def arch(root, foot, lean):
    """Frames of the first four segments, which carry `root` in an even bow over to `foot`; the bow leans over sideways."""
    d = foot - root
    flat, n, bend = math.hypot(d[0], d[2]), np.array(LONG['leg'][:HOLD]), np.arange(HOLD)

    def end(k):
        p = -np.radians(k) * bend
        return (np.cos(p) * n).sum(), (np.sin(p) * n).sum()
    lo, hi = 0, 70
    for _ in range(30):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if math.hypot(*end(k)) > math.hypot(flat, d[1]) else (lo, k)
    x, y = end(k)
    first = math.degrees(math.atan2(d[1], flat) - math.atan2(y, x))
    yaw = matrix((0, math.degrees(math.atan2(-d[0], -d[2])), 0))
    return [spin(d, lean) @ yaw @ matrix((first - k * b, 0, 0)) for b in bend]


class Leg:
    def __init__(self, k, az, far, lean, end, curl):
        self.k, self.az, self.lean, self.end, self.curl = k, az, lean, end, curl
        self.root = out(az) * 6 + [0, 11.5, 1]
        self.foot = out(az) * far + [0, 6.6, 1]
        self.bones = f.chain(f't{k}_', 'base', self.root, [((0, 0, -n), r) for n, r in zip(LONG['leg'], joints(self.pose()))], limb(k, 'leg'))

    def pose(self, move=(0, 0, 0), lean=0, end=None, curl=None, turn=0):
        curl = self.curl if curl is None else curl
        return arch(self.root, self.foot + move, self.lean + lean) + [
            matrix((0, self.az + turn + curl * q, 0)) @ matrix((p, 0, 0)) for p, q in zip(end or self.end, (.35, .75, 1.15, 1.5))]


# where it points, how far off it is set down, which way the bow leans, how the four last segments lie, how far they curl
LEGS = [Leg(k, *v) for k, v in enumerate((
    (-29, 34, 16, (-34, -12, -2, 6), 76), (-72, 34, -18, (-32, -12, -4, 4), -46), (-112, 39, 12, (-30, -11, -4, 2), 26), (-155, 34, -16, (-32, -12, -3, 5), -48),
    (157, 33, 18, (-34, -12, -2, 8), 78), (114, 35, -14, (-32, -12, -4, 4), -44), (70, 35, 18, (-32, -12, -4, 4), 50), (27, 38, -14, (-30, -11, -4, 3), -30)))]


def frame(d, belly):
    z = -up(d)
    y = np.array(belly, float)
    y = -up(y - (y @ z) * z)
    return np.stack([np.cross(y, z), y, z], 1)


ARMS = {}
PATHS = dict(r=[((.97, .1, .12), (0, -1, 0)), ((.86, .5, .22), (.4, -1, -.3)), ((.36, .93, .12), (.6, -.2, -1)), ((-.03, 1, 0), (0, 0, -1)),
                ((-.17, .94, -.3), (0, 0, -1)), ((-.28, .6, -.75), (0, -.7, -.7)), ((-.3, .02, -.95), (0, -1, 0)), ((-.2, -.6, -.75), (0, -1, .5))],
             l=[((-.98, -.02, .08), (0, -1, 0)), ((-.93, .33, .2), (-.4, -1, -.3)), ((-.5, .86, .1), (-.6, -.2, -1)), ((-.12, 1, -.08), (0, 0, -1)),
                ((.12, .88, -.45), (0, -.2, -1)), ((.28, .42, -.86), (0, -.8, -.5)), ((.33, -.18, -.92), (0, -1, .2)), ((.2, -.72, -.62), (0, -.7, .8))])
for k, (n, path) in enumerate(PATHS.items()):
    s = 1 if n == 'r' else -1
    ARMS[n] = f.chain(f'a{n}_', 'body', (s * 9, 21, 4), [((0, 0, -k), r) for k, r in zip(LONG['arm'], joints([frame(*p) for p in path]))], limb(20 + k, 'arm'))
    f.item('right' if s == 1 else 'left', ARMS[n][5], f.bones[ARMS[n][6]]['at'], size=1.5)

# ---------------------------------------------------------------- mantle

# height, z, half width, half depth, tilt of the cross sections
LEVELS = np.array([(24.5, .5, 13, 12, 0), (34, 0, 16, 14, 6), (42.3, 3.4, 17, 15, 16), (49.5, 8.5, 15.5, 14, 28), (54.8, 14.5, 12, 11, 39), (58, 20.5, 7.5, 7, 50), (59.6, 25.5, 3, 3, 58)])
RIBS = 180, 135, -135, 90, -90                   # the raised ones; `FOLDS` are painted


def level(u):
    """The cross section at any height u, 0 neck .. 6 tip: a smooth curve through `LEVELS`."""
    k = min(int(u), 5)
    a, b, c, d = (LEVELS[min(max(i, 0), 6)] for i in range(k - 1, k + 3))
    t = u - k
    return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))


def core(u):
    return np.array([0, *level(u)[:2]])


def shell(u, az, more=0.):
    _, _, a, b, tilt = level(u)
    q = math.radians(az)
    return core(u) + matrix((tilt, 0, 0)) @ np.array([-math.sin(q) * (a + more), 0, -math.cos(q) * (b + more)])


def slab(bone, a, b, c, d, deep, sink, **data):
    """A plate over the four corners a b (below) and c d (above), its outer side `sink` below them."""
    lo, hi = (a + b) / 2, (c + d) / 2
    y = up(hi - lo)
    x = a - b
    x = up(x - (x @ y) * y)
    m = np.stack([x, y, np.cross(x, y)], 1)
    wide = round((np.linalg.norm(a - b) + np.linalg.norm(c - d)) / 2 + .5)
    long = round(float(np.linalg.norm(hi - lo)) + 3)
    flesh(bone, (lo + hi) / 2 + m[:, 2] * (deep / 2 + sink), (wide, long, deep), turn=degrees(m), **data)


MANTLE = []
for k in range(6):
    MANTLE.append(f.bone(f'm{k}', MANTLE[-1] if MANTLE else 'head', core(k)))
STACK = 0, .8, 1.6, 2.3, 2.95, 3.5, 4, 4.5, 5, 5.5, 6
for u, v in zip(STACK, STACK[1:]):               # one sack: solid eight-sided pieces that sit deep in each other
    m = (u + v) / 2
    _, _, a, b, tilt = level(m)
    turn = matrix((tilt, 0, 0))
    high, r = round(np.linalg.norm(core(v) - core(u)) + .5), math.hypot(a, b) / 2 ** .5
    more = 4 if a > 8 else 3                     # they overlap towards the thicker neighbour, where it does not show
    parts = (2 * a, .83 * b, 0), (.83 * a, 2 * b, 0), (2 * r, .83 * r, 45), (.83 * r, 2 * r, 45)
    if a < 7.5:
        parts = ((2 * a, 1.2 * b, 0), (1.2 * a, 2 * b, 0)) if a > 3.5 else ((2 * a, 2 * b, 0),)
    for j, (w, d, y) in enumerate(parts):
        flesh(MANTLE[int(m)], core(m) + turn[:, 1] * ((more / 2 - .15 * j) * (1 if m < 1.5 else -1)), (round(w), high + more, round(d)), turn=degrees(turn @ matrix((0, y, 0))))
for k, (u, v) in enumerate(((0, .9), (.9, 1.9), (1.9, 2.9), (2.9, 3.9), (3.9, 4.7))):                 # flat folds of skin that sink away under the cap
    for az in RIBS if k < 4 else RIBS[:3]:
        a, b = shell(u, az, .8) - [0, 0 if k else 5, 0], shell(v, az, .8 if k < 4 else -1.5)
        ridge(MANTLE[k], a, b, (5, 4, 3, 3, 2)[k], 3, 'rib', side=np.cross(b - a, out(az)), extra=5)

# ---------------------------------------------------------------- head

flesh('body', (0, 15, 1), (20, 12, 20))
for i, leg in enumerate(LEGS):                   # skin between the roots of the legs
    a, b = leg.az, LEGS[i - 1].az
    mid = math.degrees(math.atan2(*(-(out(a) + out(b))[[0, 2]])))
    p, q = out(mid) * 17 + [0, 10, 1], out(mid) * 8 + [0, 23, 1]
    side = np.cross((0, 1, 0), out(mid)) * -8.5
    slab('body', p + side, p - side, q + side, q - side, 3, -1, kind='web')
flesh('head', (0, 23.5, 2), (25, 12, 21))
flesh('head', (0, 24, -10.5), (9, 15, 9), 'snout', turn=(6, 0, 0))
ridge('head', (0, 31.2, -13.2), (0, 42, -7.4), 14, 9, 'fore')
for s in (1, -1):
    ridge('head', (s * 9.6, 32.5, -10.6), (s * 9.6, 43, -5), 11, 8, 'fore', side=(1, 0, s * .45))
IRIS = dict(k='#05070f', d='#24457c', b='#5f97d6', w='#b9dcff', W='#f4fbff')
EYE = ['kddbbbbddk', 'dbbwwwwbbd', 'bwWWWWWWwb', 'bWkkkkkkWb', 'bWWkkkkWWb', 'dbwWWWWwbd', 'kddbbbbddk']
for s, n in ((1, 'r'), (-1, 'l')):
    flesh('head', (s * 9.5, 24, -7), (13, 13, 12), turn=(0, s * -32, 0))
    ridge('head', (s * .5, 31, -17.6), (s * 7, 33.6, -17.6), 6, 7, 'brow', side=(0, 0, 1))
    ridge('head', (s * 6, 33.6, -17.2), (s * 14, 37.2, -13), 6, 5, 'brow', side=(0, 0, 1))
    ridge('head', (s * 12.6, 37, -14), (s * 15.4, 41, -5), 5, 4, 'brow', side=(0, 1, 0))     # its end sinks into the mantle
    ridge('head', (s * 4, 24.8, -17), (s * 11, 24.6, -15.4), 4, 3, 'lid', side=(0, 0, 1))
    ridge('head', (s * 10.4, 24.4, -15.6), (s * 17, 28, -9), 4, 3, 'lid', side=(0, 0, 1))
    at = np.array([s * 10, 29.2, -10.6])
    eye = f.bone('eye_' + n, 'head', at, (0, s * -34, 0))
    f.box(eye, at + [0, 0, -1], (10, 7, 6), Mat(['#090c1a', '#182542'], edge=0), draw=lambda face, c, s=s: face == 'front' and c.art(EYE, IRIS, glow='bwW') or
          face in ('left', 'right') and c.art(['d.....', 'bd....', 'wbd...', 'Wwb...', 'wbd...', 'bd....', 'd.....'], IRIS, glow='bwW', flip=face == 'right'))

# ---------------------------------------------------------------- skin

def boxes(names):
    """Every box on these bones at rest: turn, middle, half size."""
    world, out = f.world(), []
    for name in names:
        m, b = world[name], f.bones[name]
        for c in b['cubes']:
            half = np.array(c['size']) / 2 + c['grow']
            out.append((m[:3, :3], (m @ [*(c['at'] - b['at'] + np.array(c['size']) / 2), 1])[:3], half))
    return out


def hits(where, way, far, hulls):
    """How far each ray (n x 3, n x 3) runs until it enters one of the boxes; `far` where it meets none."""
    best = np.full(len(where), float(far))
    for m, mid, half in hulls:
        near = np.linalg.norm(where - mid, axis=1) < far + np.linalg.norm(half)
        if not near.any():
            continue
        p, d = (where[near] - mid) @ m, way[near] @ m
        d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        a, b = (-half - p) / d, (half - p) / d
        t0, t1 = np.minimum(a, b).max(1), np.maximum(a, b).min(1)
        t = np.where((t0 <= t1) & (t1 > 0), np.maximum(t0, 0), far)
        best[near] = np.minimum(best[near], t)
    return best


def noise(p, cell, seed):
    """Smooth value noise in space, -.5 to .5."""
    q = np.asarray(p, float) / cell + 100
    i = np.floor(q).astype(np.int64)
    u = q - i
    u = u * u * (3 - 2 * u)
    total = 0
    for k in range(8):
        o = np.array([(k >> j) & 1 for j in range(3)])
        n = (i + o) @ np.array([73856093, 19349663, 83492791]) + seed * 7919
        n = (n ^ (n >> 13)) * 1274126177 % 2147483647
        total = total + np.where(o, u, 1 - u).prod(-1) * ((n ^ (n >> 16)) % 65536 / 65536)
    return total - .5


def pixels(cube, face):
    """The place of every pixel of a face, in the cube's own bone, and which way the face looks."""
    lo, hi = cube['at'], cube['at'] + np.array(cube['size'])
    c = cube['pictures'][face]
    j, i = np.mgrid[0:c.h, 0:c.w] + .5
    k = np.zeros_like(i)
    xyz = {'front': (hi[0] - i, hi[1] - j, k + lo[2]), 'back': (lo[0] + i, hi[1] - j, k + hi[2]), 'right': (k + hi[0], hi[1] - j, hi[2] - i),
           'left': (k + lo[0], hi[1] - j, lo[2] + i), 'top': (hi[0] - i, k + hi[1], lo[2] + c.h - j), 'bottom': (hi[0] - i, k + lo[1], lo[2] + c.h - j)}[face]
    return np.stack(xyz, -1).reshape(-1, 3), np.array(dict(front=(0, 0, -1), back=(0, 0, 1), right=(1, 0, 0), left=(-1, 0, 0), top=(0, 1, 0), bottom=(0, -1, 0))[face], float)


DOME = [np.array([math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)]) for b, n in ((.35, 4), (.85, 8), (1.25, 8)) for a in np.arange(n) * math.tau / n + b]


def shade(where, normal, hulls, reach=7.):
    """0 in the open, 1 deep in a fold."""
    side = up(np.cross(normal, (.3, .5, .81)))
    m = np.stack([side, np.cross(normal, side), normal], 1)
    p, total = where + normal * .3, 0
    for d in DOME:
        total = total + (1 - hits(p, np.tile(m @ d, (len(p), 1)), reach, hulls) / reach)
    return total / len(DOME)


HULL = boxes([b for b in f.bones if b.split('~')[0] in ('head', *MANTLE)])


def on(az, u):
    """The point on the skin of the mantle at this side and height (0 neck .. 6 tip), a little above it."""
    p = shell(u, az)
    d = up(p - core(u))
    return p + d * (12.7 - hits((p + d * 12)[None], -d[None], 24, HULL)[0])


def front(*way):
    """The same on whatever one sees at x, y from the front."""
    pts = [np.array([x, y, hits(np.array([[x, y, -40.]]), np.array([[0, 0, 1.]]), 40, HULL)[0] - 40.5]) for x, y in way]
    return [(a, b) for a, b in zip(pts, pts[1:])]


def flat(az, u):
    """The mantle rolled out: a side and a height as a place on a plane, in units."""
    return np.stack([np.radians(az) * 15, np.asarray(u) * 8.6], -1)


def unroll(p):
    """The same for places on the skin."""
    us = np.linspace(0, 6, 121)
    mid, turns = np.array([core(u) for u in us]), np.array([matrix((level(u)[4], 0, 0)) for u in us])
    d = p[:, None] - mid
    k = np.abs(np.einsum('pui,ui->pu', d, turns[:, :, 1])).argmin(1)
    d = np.einsum('pi,pij->pj', d[np.arange(len(p)), k], turns[k])
    return flat(np.degrees(np.arctan2(-d[:, 0], -d[:, 2])), us[k])


def path(*way):
    pts = [flat(*p) for p in way]
    return list(zip(pts, pts[1:]))


# an old rake over the left of the mantle, one long cut on the right, one on the back; one through the brow, seen from the front
SCARS = [path(*way) for way in (((25, 1.4), (32, 2.2), (34, 3.)), ((40, 1.3), (47, 2.1), (49, 2.7)), ((-12, 2.8), (-38, 2.3), (-66, 2.1)), ((157, 1.4), (150, 2.4), (154, 3.2)))]
BROW = [(np.array(a, float), np.array(b, float)) for a, b in (((-13.5, 41), (-11.5, 36)), ((-11.5, 36), (-10.5, 32)))],
FOLDS = [path((az, .1), (az, 5.6)) for az in (62, -62, 113, -113, 157, -157)]
FURROWS = front((1.5, 33), (3.4, 37), (2.6, 41)) + front((-1.5, 33), (-4, 36), (-4.4, 39))


def near(p, a, b):
    d = b - a
    t = np.clip((p - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1)


def groove(p, lines):
    """How far off the lines, and how far off the shadow beside them."""
    return (np.min([near(p, a + o, b + o) for way in lines for a, b in way], 0) for o in (np.zeros(2), np.array([1.1, 0])))


def beat(far):
    """Counts the pairs of suckers along a tentacle; they get closer to each other towards the tip."""
    return -np.log(1 - .0085 * far) / .0085 / 5.4


def level_way(here):
    """Which way the mantle runs on at the height of a box."""
    k = int(np.argmin([np.linalg.norm(core(q / 4) - here.mean(0)) for q in range(24)]))
    return core((k + 1) / 4) - core(k / 4)


def paint():
    world = f.world()
    trunk = boxes([b for b in f.bones if b.split('~')[0] in ('body', 'head', *MANTLE)])
    own = {}
    for b in f.bones:
        own.setdefault(b.split('_')[0], []).append(b)
    for bone, cube, kind, data in SKIN:
        m = world[bone]
        name = bone.split('~')[0].split('_')[0]
        hulls = trunk
        if kind == 'limb':
            hulls = boxes(own[name]) + (trunk if data['i'] < 3 else [])
        for face, c in cube['pictures'].items():
            local, look = pixels(cube, face)
            here = (local - f.bones[bone]['at']) @ m[:3, :3].T + m[:3, 3]
            normal = m[:3, :3] @ look
            dark = shade(here, normal, hulls)
            j, i = (v.ravel() for v in np.mgrid[0:c.h, 0:c.w])
            edge = np.where(j == 0, .7, 0) - np.where(j == c.h - 1, .5, 0) if face not in ('top', 'bottom') else .5 * ((i == 0) | (i == c.w - 1))
            if kind == 'limb':
                edge = 0
                n, w = data['i'], WIDE[data['i']]
                far = data['start'] + data['at'][2] - local[:, 2]
                x, y = local[:, 0] - data['at'][0], local[:, 1] - data['at'][1]
                turn = np.cos(np.arctan2(x, y))
                q = np.stack([x, y, far], 1)
                blot, fine = noise(q, 5.5, data['seed']), noise(q, 2.2, data['seed'] + 50)
                # three broad dark saddles across the back, one or two pale warts near the root
                step = far / 19 + .22 * blot + .06 * noise(q, 2.6, 7) + .13 * data['seed']
                saddle = (step % 1 < .42) & (turn > -.35 + .5 * fine)
                t = 3.3 + 1.6 * np.round(turn * 2) / 2 + .35 * fine - 1.1 * saddle - 3.6 * np.clip(dark - .16, 0, .3) + edge
                for k in ((), (6,), (20,))[n] if n < 3 and (n < 2 or data['seed'] % 2) else ():
                    dice = noise(np.array([[k * 3.7, data['seed'] * 5.3, .5]]), 1, 2)[0]
                    spot = (np.abs(far - data['start'] - .25 * k - dice) < (1 if dice > 0 else .5)) & (np.abs(x - 1.1 * w * dice) < (.5 if dice > .15 else 1)) & (y > 0)
                    t = t + 1. * spot
                pale = (turn + .35 * fine < -.6) & (face not in ('front', 'back'))
                under = 3.2 - 3.5 * np.maximum(dark - .15, 0) + .5 * fine
                if data['part'] == 'arm':       # darker, so that the suckers stand out
                    under = 2.7 - 2 * np.maximum(dark - .15, 0) + .8 * fine
                    if n > 4 and face == 'bottom':           # the last suckers are single dots
                        under = np.where((np.abs(x) < .8) & (j % 3 == 1), 5, under)
                elif face == 'bottom':
                    pitch = 5.4 * (1 - .0085 * far)
                    d = np.hypot(np.abs(x) - w * .17 * (w > 5), (beat(far) % 1 - .5) * pitch)
                    r = min(2.3, w * .17)
                    under = np.where(d < r * .55, .6, np.where(d < r, 5, np.where(d < r + .9, 1.6, under)))
            else:
                blot, fine = noise(here, 6.5, 3), noise(here, 2.3, 4)
                t = 3.9 + 1.2 * max(normal[1], -.1) + .02 * (here[:, 1] - 38) - .9 * (blot < -.12) + .3 * fine - (3 if kind in ('rib', 'body') else 5) * np.maximum(dark - .14, 0) + edge * (kind != 'body')
                t = t - .22 * np.maximum(19 - here[:, 1], 0)
                if kind == 'body' and face == 'top':     # the steps of the sack: they catch enough light as it is
                    t = t - 1.
                elif kind in ('body', 'rib'):    # the overhanging back would be a black hole
                    t = t + .4 + .7 * max(normal[2], 0)
                if kind == 'rib':
                    t = np.where(normal @ up(level_way(here)) > .7, 2, t + .6 + .5 * fine)
                if kind in ('brow', 'lid'):  # knotty: a light bump, then a dark notch
                    knot = (j + noise(here, 4, 8) * 3) % 6
                    t = t + .7 + .6 * (knot < 1.2) - 1. * (knot > 5)
                if kind == 'brow':              # heavy and creased: light on its back, dark under its edge
                    high = here[:, 1] - np.interp(np.abs(here[:, 0]), (0, 7, 14, 18, 20), (31, 34, 37, 41, 44))
                    t = t + .45 * high - 1.3 * (np.abs(high + .8 - noise(here, 5, 6) * 2) < .5)
                    t = np.minimum(t, 5.1 + 1.6 * fine)
                if kind == 'fore':              # the frown runs on up the forehead
                    furrow = np.min([near(here, a, b) for a, b in FURROWS], 0)
                    t = t - .5 - 1.3 * (furrow < .8)
                if kind == 'snout' and face == 'front':
                    fold = (j + (np.abs(i - c.w / 2 + .5) > 2)) % 5
                    t = 2.6 + .9 * (fold == 1) - 1.2 * (fold == 0) + .3 * fine - 3 * np.maximum(dark - .2, 0)
                pale = np.full(len(t), kind == 'web' and face in ('back', 'bottom') or name == 'body' and face == 'bottom')
                under = 2.6 - 4 * np.maximum(dark - .15, 0) + .6 * fine
                if name in ('head', *MANTLE):
                    spot = unroll(here)
                    cut, shadow = groove(*((here[:, :2], BROW) if name == 'head' else (spot, SCARS)))
                    if name == 'head':
                        cut, shadow = (np.where(here[:, 2] < -9, v, 9) for v in (cut, shadow))
                    if kind != 'rib' and face != 'top':
                        if kind == 'body':
                            line, beside = groove(spot, FOLDS)
                            t = t + .8 * (line < .55) - 1. * ((beside < .55) & (line >= .55))
                        t = np.where(shadow < .6, np.minimum(t - 1, 2.4), t)
                        pale |= cut < .6
                        under = np.where(cut < .6, 3.4, under)
            pale_t = np.clip(np.floor(under), 0, len(BELLY) - 1).astype(int)
            back_t = np.clip(np.floor(t), 0, len(BACK) - 1).astype(int)
            colour = np.where(pale[:, None], np.array([rgb(v) for v in (ARM if data.get('part') == 'arm' else BELLY)])[pale_t], np.array([rgb(v) for v in BACK])[back_t])
            c.px[j, i, :3] = colour
            c.px[j, i, 3] = 255


paint()

# ---------------------------------------------------------------- lightning

def end(bone, long):
    m = f.world()[bone]
    return m[:3, 3] - m[:3, 2] * long


def strike(name, parent, pivot, way, thick=0., halo=True, fork=(-.22,)):
    """A bolt along the points of `way`; a list inside it is a fork that leaves from the point before. It shrinks into `pivot`,
    which lies inside the flesh. `fork`: thickness of its pieces, the last one goes on."""
    bone = f.bone(name, parent, pivot)

    def run(points, thick, halo):
        last, n = None, 0
        for p in points:
            if isinstance(p, list):
                run([last, *p], fork, False)
                continue
            if last is not None:
                grow = thick[min(n, len(thick) - 1)]
                n += 1
                f.beam(bone, last, p, 1, 1, BOLT, grow=grow, extra=.6)
                if halo:
                    f.beam(bone, last, p, 2, 2, HALO, grow=grow + .2)
            last = np.array(p, float)
    run(way, (thick,), halo)
    return bone


def over(az, u):
    """A little above the highest rib around this spot, so that the ribs do not cut a bolt into slivers."""
    p = on(az, u)
    d = up(p - core(u))
    return p + d * (1.6 + max(0, *((on(az + x, u + y) - p) @ d for x, y in ((8, 0), (-8, 0), (0, .25), (0, -.25)))))


CRAWL = [strike(f'z{k}', 'm2', (0, 44, 5), [[over(*q) for q in p] if isinstance(p, list) else over(*p) for p in way]) for k, way in enumerate((
    [(-18, 1.6), (-34, 2.1), [(-20, 2.6), (-7, 2.8)], (-52, 2.5), (-44, 3.3), [(-66, 3.6)], (-28, 3.7)],
    [(26, 1.6), (48, 1.9), (40, 2.6), [(20, 2.9), (10, 3.4)], (68, 2.9), (86, 2.4), [(104, 1.8)], (102, 3.4)],
    [(-88, 1.4), (-106, 2.2), (-92, 2.8), [(-72, 3.1)], (-122, 3.3), (-108, 4.1)],
    [(148, 1), (163, 2), (152, 2.8), [(134, 3.1)], (178, 3.6), (168, 4.6)],
))]
a, b = end(ARMS['r'][7], 3), end(ARMS['l'][7], 3)
L = float(np.linalg.norm(b - a))
JAG = [(0, 0), (4, -5), (-3, -6), (2.5, -10), (5, -14), (-2, -11), (3, -4), (0, 0)]            # it bows out in front of the mantle
way = [a + [x, L * i / 7 + (i % 2 - .5) * (0 < i < 7) * 2, z] for i, (x, z) in enumerate(JAG)]
way.insert(6, [way[5] + [6, 3, -2], way[5] + [10, 2, -5]])
way.insert(3, [way[2] + [-6, 4, 2], way[2] + [-5, 9, 4]])
f.bone('arc', 'body', a, aim(b - a, (0, 1, 0)))
strike('arc_', 'arc', a, way)


def knee(k):
    return end(LEGS[k].bones[1], 10) + [0, 4, 0]


KNEES = []
for i, j in ((1, 2), (6, 5)):                    # from knee to knee over the legs at the sides
    a, b = knee(i), knee(j)
    o = up((a + b) * [1, 0, 1])
    KNEES.append(strike(f'k{i}', 'base', a - [0, 7, 0], [a, a * .66 + b * .34 + [0, 7, 0] + o * 2, a * .4 + b * .6 + [0, -1, 0] + o * 4, b]))
GROUND = []


def held(bone, p):
    """A place in the world as the turned `bone` counts it."""
    m = f.world()[bone]
    return (p - m[:3, 3]) @ m[:3, :3] + f.bones[bone]['at']


for k, s in ((7, -1), (3, 1)):                   # from the knee of a leg down to the ground on its outer side, one in front, one behind
    leg = LEGS[k].bones[1]
    a = end(leg, 11) + [s * 4, 30, 0]
    a[1] -= hits(a[None], np.array([[0, -1., 0]]), 40, boxes([b for b in f.bones if b.startswith(f't{k}_')]))[0] - 1.2
    b = a * [1, 0, 1] + [s * 14, .8, 2 * s]
    way = [a, a * .72 + b * .28 + [s * 4, 4, 0], a * .4 + b * .6 + [-s * 2, 1, 0], b, [b + [s * 5, 0, 5]], [b + [s * 1, 0, -4]]]
    f.bone(f'gate{k}', leg, held(leg, end(leg, 9)))          # shuts the bolt off while the leg does not stand
    GROUND.append(strike(f'g{k}', f'gate{k}', held(leg, end(leg, 9)), [[held(leg, q) for q in p] if isinstance(p, list) else held(leg, p) for p in way]))

# what the raised arms do in the attack: up, then down over the front legs
HIGH = [((.88, .45, .2), (.4, -1, -.6)), ((.55, .85, .2), (.3, -.2, -1)), ((.15, 1, .1), (0, 0, -1)), ((-.05, 1, .05), (0, 0, -1)), ((-.1, .95, -.28), (0, -.2, -1)),
        ((-.1, .7, -.7), (0, -.7, -.7)), ((-.1, .15, -.98), (0, -1, -.1)), ((0, -.45, -.9), (0, -.9, .4))]
MID = [((.88, .45, -.15), (0, -1, -.4)), ((.5, .8, -.35), (0, -.6, -1)), ((.05, .85, -.55), (0, -.6, -.8)), ((-.12, .62, -.78), (0, -.8, -.6)), ((-.15, .3, -.95), (0, -1, -.3)),
       ((-.12, 0, -1), (0, -1, 0)), ((-.1, -.3, -.95), (0, -1, .3)), ((-.1, -.55, -.85), (0, -.8, .5))]
LOW = [((.85, .4, -.35), (0, -1, -.4)), ((.4, .35, -.86), (0, -1, -.3)), ((-.12, .05, -1), (0, -1, .1)), ((-.33, -.35, -.86), (0, -.9, .4)), ((-.3, -.72, -.63), (0, -.6, .7)),
       ((-.2, -.85, -.5), (0, -.5, .8)), ((-.12, -.6, -.8), (0, -.8, .6)), ((-.05, -.15, -1), (0, -1, .1))]


def mirrored(path, s):
    return [(np.array(d) * [s, 1, 1], np.array(b) * [s, 1, 1]) for d, b in path]


SMASH = []
for s, n in ((1, 'r'), (-1, 'l')):               # down the arm that has just struck, then off over the ground
    path = [f.bones[ARMS[n][0]]['at'] - (0, 18, 0)]
    for (d, _), k in zip(mirrored(LOW, s), LONG['arm']):
        path.append(path[-1] + up(d) * k)
    path = [matrix((-6, 0, 0)) @ p + (0, 14, -4) for p in path]          # the body in the middle of the blow
    top, p = [path[i] + [s * x, WIDE[i] / 2 + 1.6, 0] for i, x in ((2, 2), (3, -2), (4, 3), (5, -1))], path[-1] * [1, 0, 1] + [0, .8, -2]
    SMASH.append(strike('smash_' + n, 'base', (s * 4, 14, 0), [*top, p, [p + [s * 10, 0, -6], p + [s * 21, 0, -1]], [p + [-s * 5, 0, -9], p + [-s * 1, 0, -21]],
                                                                  [p + [s * 7, 0, 8], p + [s * 17, 0, 14]]], thick=.5, fork=(.25, -.1)))
STORM = f.bone('storm', 'm2', (0, 44, 5))        # the blow lights the whole mantle at once
for k, way in enumerate((((-10, 1.3), (-24, 2.2), (-8, 2.9), (-20, 4)), ((12, 1.2), (30, 2), (16, 3), (34, 3.9)), ((-62, 1.), (-78, 2), (-60, 3)), ((66, 1.), (80, 2.1), (62, 3.1)))):
    strike(f'storm{k}', STORM, (0, 44, 5), [over(*p) for p in way], thick=.4)

FLARE = []
for s, n in ((1, 'r'), (-1, 'l')):
    tip = f.bones[ARMS[n][0]]['at'] + sum(up(d) * k for (d, _), k in zip(mirrored(HIGH[:7], s), LONG['arm']))
    root = on(-s * 38, 3)
    d = tip - root
    FLARE.append(strike('flare_' + n, 'body', root, [root, root + d * .25 + [0, 5, -4], root + d * .45 + [0, -2, 1], root + d * .7 + [0, 4, -4], tip], halo=False))

# ---------------------------------------------------------------- motion

def track(a, bones, rest, pose, keys):
    """The joints of a chain, from the turns in the body's frame that `pose(t)` gives for every segment."""
    rest = np.array(joints(rest))
    rows, last = [], rest
    for k in range(keys + 1):                    # of the two ways to write a turn, the one next to the key before
        now = np.array(joints(pose(k / keys)))
        ways = [last + (w - last + 180) % 360 - 180 for w in (now, now * [1, -1, 1] + 180)]
        last = np.where((np.abs(ways[0] - last).sum(1) <= np.abs(ways[1] - last).sum(1))[:, None], *ways)
        rows.append(last - rest)
    rows = np.array(rows)
    for i, b in enumerate(bones):
        if np.abs(rows[:, i]).max() > .05:
            a.turn(b, *(lambda t, i=i, q=q: rows[round(t * keys), i, q] for q in range(3)), keys=keys)


def bow(pitch, yaw):
    return [matrix((0, y, 0)) @ matrix((p, 0, 0)) for p, y in zip(pitch, yaw)]


def flicker(a, bone, spans, keys, size=1., off=.01):
    """There, gone, there: never fades."""
    on = [any(lo <= k / keys < hi for lo, hi in spans) for k in range(keys + 1)]
    if a.loop:
        on[-1] = on[0]
    v = lambda t: size if on[round(t * keys)] else off
    return a.size(bone, v, v, v, keys=keys)


def blend(points):
    """[(time, [(direction, belly) of every segment]), ...] to frames at any time."""
    shares = [ease([(t, float(k == i)) for i, (t, _) in enumerate(points)]) for k in range(len(points))]

    def pose(t, late=.007):
        out = []
        for i in range(8):
            w = [share(max(0, t - late * i) if t < 1 else 1) for share in shares]
            out.append(frame(*(sum(k * np.array(p[i][q], float) for k, (_, p) in zip(w, points)) for q in (0, 1))))
        return out
    return pose


a = f.anim('idle', 6, keys=32)
a.move('body', y=wave(.8, .25, 2)).turn('body', z=wave(1, .1))
a.turn('head', x=wave(1.6, -.05, 2), y=wave(3.5), z=wave(1.5, .2))
for i, b in enumerate(MANTLE[1:], 1):            # it breathes: the swelling runs up the mantle
    a.turn(b, x=wave(1. + .4 * i, -.09 * i, 2), y=wave(.8 * i, -.08 * i), z=wave(.7 * i, .15 - .08 * i))
for i, (b, d) in enumerate((('m0', .015), ('m1', .03), ('m3', .02))):
    a.size(b, x=wave(d, -.08 * i, 2, mid=1), y=wave(-d * .5, -.08 * i, 2, mid=1), z=wave(d, -.08 * i, 2, mid=1))
for s, n in ((1, 'r'), (-1, 'l')):
    p = 0 if s == 1 else .37
    for i, b in enumerate(ARMS[n]):
        a.turn(b, x=wave(.8 + i * .55, p - .1 * i, 1 + (s < 0)), z=wave((.6 + i * .5) * s, p + .3 - .1 * i))
    shut = lambda t: .08 if round(t * 96) in (31, 32, 70, 74) else 1.
    a.size('eye_' + n, y=shut, keys=96)
for leg in LEGS:                                 # they stand; only the ends coil and grope, one after the other
    def pose(t, leg=leg):
        u = (t * 2 - leg.k * .375) % 2 / .9
        lift = math.sin(math.pi * u) ** 2 if u < 1 else 0
        slow = math.sin(math.tau * (t + leg.k * .37))
        return leg.pose((0, .6 * lift, 0), end=[p + q * lift + r * slow for p, q, r in zip(leg.end, (4, 14, 28, 42), (0, 1, 3, 6))], curl=leg.curl * (1 - .35 * lift) + 6 * slow)
    track(a, leg.bones, leg.pose(), pose, 32)
# something always crackles: each one starts before the one before it is gone, in front as well as behind
LIT = [[(0, .13), (.23, .38), (.5, .64), (.74, .88)], [(.11, .25), (.36, .52), (.62, .76), (.86, 1)],                  # mantle, front
       [(.04, .17), (.28, .42), (.53, .67), (.78, .92)], [(0, .06), (.15, .3), (.4, .55), (.65, .8), (.9, 1)],         # mantle, back
       [(.08, .2), (.46, .54), (.64, .75)], [(.29, .44), (.84, 1)],                                                    # knees
       [(0, .1), (.33, .39), (.42, .53), (.76, .82)], [(.18, .31), (.51, .66), (.73, .86)]]                            # leg to ground
for k in range(96):
    on_ = [any(a <= k / 96 < b for a, b in v) for v in LIT]
    assert sum(on_) >= 3 and any(on_[:2]) and any(on_[2:4]), f'too dark at {k / 96:.2f}: {on_}'
for b, spans in zip(CRAWL + KNEES + GROUND, LIT):
    flicker(a, b, spans, 96)
flicker(a, 'arc_', [(0, .1), (.11, .18), (.22, .33), (.35, .4), (.44, .56), (.58, .65), (.69, .8), (.81, .87), (.91, 1)], 96)
a.turn('arc_', y=lambda t: (0, 42, -38, 24, 0)[sum(t > k for k in (.2, .42, .67, .89))], keys=96)      # another side of the same bolt each time
for b in SMASH + FLARE + [STORM]:                          # only in the attack
    flicker(a, b, [], 1)

STEP, HELD = 8.5, .42                            # a foot goes 2 x STEP over the ground in HELD of the cycle
f.stride = round(2 * STEP / HELD / 16, 2)
a = f.anim('walk', 1.6, keys=24)
a.move('body', y=wave(1.1, 0, 2, mid=2), z=wave(.8, .1, 2)).turn('body', x=wave(1.2, .1, 2, mid=-3), y=wave(3), z=wave(2.5, .2))
a.turn('head', x=wave(1.8, -.05, 2, mid=2), y=wave(-4, -.05), z=wave(-1.5, .15))
for i, b in enumerate(MANTLE[1:], 1):
    a.turn(b, x=wave(1.5 + .5 * i, -.1 * i, 2, mid=1), y=wave(1.3 * i, -.08 * i), z=wave(1.2 * i, .2 - .08 * i))
for s, n in ((1, 'r'), (-1, 'l')):
    for i, b in enumerate(ARMS[n]):
        a.turn(b, x=wave(1.5 + i, (.25 if s == 1 else .75) - .08 * i), z=wave(1.5 * s, .1 - .08 * i, 2))
for leg in LEGS:
    phase = (0, .5, .25, .75, .25, .75, 0, .5)[leg.k]

    ahead, high = {0: 2, 7: 6}.get(leg.k, 0), 7 if leg.k in (0, 7) else 10    # the two in front reach far enough as it is and stay below the eyes

    def pose(t, leg=leg, phase=phase, ahead=ahead, high=high):
        u = (t + phase) % 1
        if u < HELD:
            return leg.pose((0, 0, STEP * (2 * u / HELD - 1) + ahead))
        u = (u - HELD) / (1 - HELD)
        lift = math.sin(math.pi * u)
        k = (1 - math.cos(math.pi * u)) / 2
        return leg.pose((0, high * lift ** .8, STEP * (1 - 2 * k) + ahead), end=[p + q * lift * (1.3 - k) + r * lift * k for p, q, r in zip(leg.end, (-18, -21, -25, -30), (24, 30, 33, 30))],
                        turn=10 * math.sin(math.tau * u), curl=leg.curl * (1 - .5 * lift))
    track(a, leg.bones, leg.pose(), pose, 24)
    if leg.k in (3, 7):
        flicker(a, f'gate{leg.k}', [((k - phase) % 1, (k - phase) % 1 + .3) for k in (.05,)], 24)

a = f.anim('air', 1.6, keys=16)                  # swims through the air: the arms open like an umbrella and snap together
a.move('base', y=wave(2, -.1, mid=11), z=3).turn('base', x=-8)
a.move('body', y=wave(1.2, .3)).turn('head', x=wave(3, .2, mid=-4))
for i, b in enumerate(MANTLE[1:], 1):
    a.turn(b, x=wave(2 + .6 * i, .2 - .08 * i, mid=-2), z=wave(.8 * i, -.08 * i))
for b, d in (('m1', .07), ('m3', .05)):
    a.size(b, x=wave(d, .35, mid=1), y=wave(-d * .7, .35, mid=1), z=wave(d, .35, mid=1))
for s, n in ((1, 'r'), (-1, 'l')):
    for i, b in enumerate(ARMS[n]):
        a.turn(b, x=wave(3 + i, -.09 * i), z=wave((4 if i < 2 else 1) * s, .1 - .09 * i, mid=-4 * s if i < 2 else 0))
for leg in LEGS:
    def pose(t, leg=leg):
        back = 1 if leg.az > 0 else -1
        out = []
        for i, (wide, shut) in enumerate(zip((20, 8, -8, -20, -22, -14, -2, 12), (-6, -24, -36, -40, -36, -28, -16, -4))):
            k = .5 + .5 * math.sin(math.tau * (t - .055 * i + .02 * (leg.k % 3)))
            out.append((shut + (wide - shut) * k, leg.az + back * (16 if abs(leg.az) < 90 else 4) * (1 - k) * min(1, i / 3) + leg.curl * .25 * (i / 7) ** 2 * (1 + math.sin(math.tau * (t - .1 * i)))))
        return bow(*zip(*out))
    track(a, leg.bones, leg.pose(), pose, 16)

a = f.anim('attack', .6, loop=False, keys=20)
a.move('body', y=ease([(0, 0), (.3, 4), (.52, -4), (.7, -2.5), (1, 0)]), z=ease([(0, 0), (.3, 3), (.52, -4), (.75, -2), (1, 0)]))
a.turn('body', x=ease([(0, 0), (.3, 7), (.52, -6), (.72, -3), (1, 0)]))
a.turn('head', x=ease([(0, 0), (.3, 7), (.54, -3), (.75, 0), (1, 0)]))
for i, b in enumerate(MANTLE[1:], 1):            # the heavy sack comes late
    a.turn(b, x=ease([(0, 0), (.24 + .03 * i, 3), (.5 + .03 * i, -7), (.68 + .03 * i, 3), (1, 0)]))
for b, d in (('m1', .06), ('m3', .05)):
    v = ease([(0, 1), (.3, 1 + d), (.55, 1 - d * .8), (1, 1)])
    a.size(b, x=v, y=ease([(0, 1), (.3, 1 - d * .4), (.55, 1 + d * .4), (1, 1)]), z=v)
swing = {}
for s, n in ((1, 'r'), (-1, 'l')):
    rest = PATHS[n]
    swing[n] = blend([(0, rest), (.28, mirrored(HIGH, s)), (.4, mirrored(MID, s)), (.48, mirrored(LOW, s)), (.72, mirrored(LOW, s)), (1, rest)])
    track(a, ARMS[n], [frame(*p) for p in rest], swing[n], 20)


def span(t):
    """The arc between the two tips while they go up: where it starts, its turn, its length."""
    p, q = (f.bones[ARMS[n][0]]['at'] - sum(m[:, 2] * k for m, k in zip(swing[n](t), LONG['arm'])) for n in 'rl')
    return p, np.array(aim(q - p, (0, 1, 0))), np.linalg.norm(q - p)


arc = [[v - w for v, w in zip(span(min(k / 40, .325)), span(0))] if k < 37 else [np.zeros(3), np.zeros(3), 0.] for k in range(41)]
a.move('arc', *(lambda t, q=q: arc[round(t * 40)][0][q] for q in range(3)), keys=40)
a.turn('arc', *(lambda t, q=q: (arc[round(t * 40)][1][q] + 180) % 360 - 180 for q in range(3)), keys=40)
there = lambda t: t < .34 or t > .92
a.size('arc', x=lambda t: 1 if there(t) else .01, z=lambda t: 1 if there(t) else .01, y=lambda t: 1 + arc[round(t * 40)][2] / span(0)[2] if there(t) else .01, keys=40)
for leg in LEGS:                                 # they dig in
    def pose(t, leg=leg):
        push = ease([(0, 0), (.3, 1), (.52, -1), (.72, -.6), (1, 0)])(t)
        room = ease([(0, 0), (.3, 0), (.48, 1), (.75, 1), (1, 0)])(t) * {0: 1, 7: -1}.get(leg.k, 0)     # the two in front make room
        return leg.pose((room * 14, 0, room * leg.az * .12), end=[p + q * abs(push) for p, q in zip(leg.end, (0, 3, 9, 16))], curl=leg.curl * (1 + .25 * push), lean=5 * push + 26 * room)
    track(a, leg.bones, leg.pose(), pose, 20)
for k in (3, 7):
    flicker(a, f'gate{k}', [(0, .3), (.95, 1.1)], 20)
for b in SMASH + [STORM]:
    flicker(a, b, [(.47, .54), (.57, .64), (.69, .74)][:3 if b in SMASH else 2], 40, size=2 - .01, off=1)
for b in FLARE:
    flicker(a, b, [(.2, .25), (.27, .33)], 40, size=2 - .01, off=1)

a = f.anim('appear', 1.2, loop=False, keys=24)   # a wet knot on the ground swells up and unrolls
a.move('body', y=ease([(0, -9), (.2, -9), (.58, -1), (.72, 2), (.88, -.6), (1, 0)])).turn('head', x=ease([(0, -26), (.25, -26), (.6, 9), (.8, -3), (1, 0)]))
for b, small, low in ('m1', 1, .78), ('m3', .72, .72):
    v, w = (ease([(0, k), (.25, k), (.6, 1.02), (.8, .99), (1, 1)]) for k in (small, low))
    a.size(b, v, w, v)
for i, b in enumerate(MANTLE[1:], 1):
    a.turn(b, x=ease([(0, -5), (.3 + .03 * i, -5), (.62 + .04 * i, 4 if i > 1 else -1), (1, 0)]))
for n in 'rl':
    a.size('eye_' + n, y=ease([(0, .08), (.5, .08), (.62, 1.15), (.75, 1), (1, 1)]))
for k, chain in enumerate([leg.bones for leg in LEGS] + list(ARMS.values())):
    late = .035 * (k * 3 % 8)
    for i, b in enumerate(chain):
        roll = (30, -45, -50, -55, -62, -62, -62, -60)[i]
        a.turn(b, x=ease([(0, roll), (.1 + late + .02 * i, roll), (.55 + late * .7 + .03 * i, -roll * .1), (1, 0)] if i or k > 7 else [(0, 30), (.5, 46), (.8, 1), (1, 0)]))
for b in FLARE:
    flicker(a, b, [(.42, .5), (.54, .62)], 24, size=2 - .01, off=1)
for b in 'arc', 'gate3', 'gate7':
    flicker(a, b, [(.8, 1.1)], 24)

f.export()
