"""Fool: a vortex of Worms of Spirit under a cloak of grey fog and dark liquid. No body: a hood, one blank mask in it, and
worms twisted into tentacles, which the cloak itself runs over into."""
import math
import random

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, rgb, wave

VOID = Mat(['#030206', '#060409', '#0a0710', '#100c18'], 'plain', lit=.35, edge=0, soft=.3)
CLOAK = ['#0a0812', '#131020', '#1e1a30', '#2c2843', '#3e3b56', '#55546c', '#706f83', '#8f919d', '#b2b5bb']      # dark liquid .. grey fog
WORM = ['#312d4c', '#494668', '#666587', '#8687a4', '#a8abc1', '#cbcfdb', '#eef0f3']
RING = ['#1b172c', '#26213b', '#342e4e', '#464065', '#5c567d', '#746f95', '#918dae']

f = Form('fool', stride=1.94, look={'neck': .35, 'head': .65})
f.bone('base')                                   # stands still: tentacles and vortex hang on it
f.bone('hips', 'base', (0, 30, 1.5))             # floats above them: everything of the cloak
f.bone('chest', 'hips', (0, 36, 2))
f.bone('neck', 'chest', (0, 45, 1))
f.bone('head', 'neck', (0, 48, -3), (-6, 0, 0))


def frame(bone):
    """Rest matrix of one bone."""
    m = np.eye(4)
    while bone:
        b = f.bones[bone]
        joint = f.bones[b['parent']]['at'] if b['parent'] else np.zeros(3)
        k = np.eye(4)
        k[:3, :3], k[:3, 3] = matrix(b['turn']), b['at'] - joint
        m, bone = k @ m, b['parent']
    return m


def solid(bone, middle, size, paint, turn=(0, 0, 0), grow=0.):
    """A box painted from the place in the world where each of its pixels lies at rest, so that a pattern runs on over every
    piece it crosses: `paint(face, canvas, points, normal)`."""
    middle, s = np.array(middle, float), np.array(size, float)
    m = frame(bone)
    own = m[:3, :3] @ matrix(turn)
    centre = m[:3, :3] @ (middle - f.bones[bone]['at']) + m[:3, 3]

    def draw(face, c):
        y, x = np.mgrid[0:c.h, 0:c.w] + .5
        X, Y, Z = s / 2
        flat = np.zeros_like(x)
        p = {'front': (X - x, Y - y, flat - Z), 'back': (x - X, Y - y, flat + Z), 'right': (flat + X, Y - y, Z - x), 'left': (flat - X, Y - y, x - Z),
             'top': (X - x, flat + Y, Z - y), 'bottom': (X - x, flat - Y, Z - y)}[face]
        n = dict(front=(0, 0, -1), back=(0, 0, 1), right=(1, 0, 0), left=(-1, 0, 0), top=(0, 1, 0), bottom=(0, -1, 0))[face]
        paint(face, c, np.stack(p, -1) @ own.T + centre, own @ np.array(n, float))
    return f.box(bone, middle, size, VOID, turn=turn, draw=draw, grow=grow)


# ---------------------------------------------------------------- the stuff of the cloak

GRID = np.random.default_rng(7).random((64, 64))


def clouds(u, v):
    """Smooth noise 0..1, u repeats every 64."""
    a, b = np.floor(u).astype(int), np.floor(v).astype(int)
    x, y = u - a, v - b
    x, y = x * x * (3 - 2 * x), y * y * (3 - 2 * y)
    g = lambda i, j: GRID[(b + j) % 64, (a + i) % 64]
    return (g(0, 0) * (1 - x) + g(1, 0) * x) * (1 - y) + (g(0, 1) * (1 - x) + g(1, 1) * x) * y


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def clear(high):
    """How see-through the cloak is at a height: solid on the shoulders, a breath of fog where it becomes tentacles."""
    return np.interp(high, [13, 24, 34, 42], [56, 122, 190, 255])


TONGUES = np.random.default_rng(3).random(64)


def stuff(lift=0., cut=None, thin=clear, core=(0, None, 1.5), folds=5, inner=-1., along=None):
    """Dark liquid runs down in wide tongues, wound round the body as the whirl below winds, and grey fog stands between them.
    `cut(face, canvas)`: bool mask of the pixels to take away. `core`: the middle; what looks at it is the lining, `inner` lighter.
    `along`: (point, turn) of a sleeve, whose tongues go round it instead."""
    def paint(face, c, p, n):
        high = p[..., 1]
        if along:
            p, n = (p - along[0]) @ matrix(along[1]) + [0, 28, 1.5], n @ matrix(along[1])
        x, y, z = p[..., 0] - core[0], p[..., 1], p[..., 2] - core[2]
        turn = np.arctan2(-x, -z) - (40 - y) * .036
        u = turn * 64 / math.tau
        s = folds * turn / math.tau + .5 * clouds(u / 8 + 3, y / 14)
        which, s = np.floor(s).astype(int) % folds, s % 1
        end = 12 + 13 * TONGUES[which]                                          # where this tongue runs out
        wide = np.interp(y - end, [0, 3, 12, 24, 30], [0, .42, .5, .8, 1.3])
        off = np.abs(s - .5) * 2 / np.maximum(wide, .01)
        soft = clouds(u / 5 + 9, y / 9 + 5)
        fog = np.interp(y, [16, 30, 44], [6.9, 5.6, 3.6]) + 2.4 * (soft - .5)
        fold = np.interp(s, [0, .1, .16, .5, 1], [1.6, 3.6, 2.4, 1.4, 1.2])         # a wet crest that sinks into a long dark hollow
        wet = np.where((off > .72) & (s < .5), 3.4, np.interp(off, [0, 1], [.7, 1.5]))
        liquid = off < 1
        t = np.where(liquid, np.where(wide > 1, fold, wet), fog) + lift + 1. * n[1] + .7 * (soft - .5)
        away = n[0] * x + n[2] * z + (n[1] * (y - core[1]) if core[1] else 0)
        t = np.where(away < -1, t * .55 + inner, t)
        d = np.tile(BAYER, (c.h // 4 + 1, c.w // 4 + 1))[:c.h, :c.w] * .35
        c.px[..., :3] = np.array([rgb(v) for v in CLOAK])[np.clip(np.floor(t + .5 + d), 0, 8).astype(int)]
        c.px[..., 3] = np.minimum(255, thin(high) * np.where(liquid, 1.12, .88)) if thin else 255
        if cut is not None:
            c.px[cut(face, c)] = 0
    return paint


def drips(w, deep, seed):
    """How much is missing at the bottom of every column: the edge sags into a few heavy drops, as if it were melting."""
    r = random.Random(seed)
    out, x = [deep] * w, r.uniform(0, 3)
    while x < w + 2:
        low = r.uniform(0, .45) * deep
        for k in range(w):
            away = abs(k + .5 - x)
            out[k] = min(out[k], round(low + max(0, away - 1) ** 1.3 * deep / 5))
        x += r.uniform(5, 7)
    return out


def hanging(w, deep=0, seed=0, taper=0):
    """The mask of a piece that runs out in drops; `taper`: px missing on each side at its top."""
    low = drips(w, deep, seed) if deep else [0] * w

    def cut(face, c):
        gone = np.zeros((c.h, c.w), bool)
        if face in ('top', 'bottom'):
            gone[:] = face == 'bottom' and deep
            if taper and face == 'top':
                gone[:, :taper] = gone[:, c.w - taper:] = True
            return gone
        for y in range(c.h):
            side = round(taper * (1 - y / (c.h * .7)))
            for x in range(c.w):
                k = {'front': x, 'back': w - 1 - x, 'right': 0, 'left': w - 1}[face]
                gone[y, x] = y >= c.h - low[k] or k < side or k >= w - side
        return gone
    return cut


def panel(name, parent, az, top, low, wide, lift=0., thin=clear, about=(0, 0), twist=0, **more):
    """A piece of the cloak that hangs from `top` = (radius x, radius z, height, middle z) to `low`. Local -z is outward, +x turn
    flares it. `about`: the middle x of both, for a sleeve. `twist`: how far round the whirl its lower end lies."""
    a, b = (np.array([x - math.sin(math.radians(q)) * r[0], r[2], r[3] - math.cos(math.radians(q)) * r[1]])
            for r, x, q in ((top, about[0], az), (low, about[1], az + twist)))
    az += twist / 2
    d = b - a
    look = matrix((0, az, 0))
    flat = look.T @ d
    turn = look @ matrix((math.degrees(math.atan2(-flat[2], -flat[1])), 0, math.degrees(math.atan2(flat[0], -flat[1]))))
    long = round(float(np.linalg.norm(d)))
    f.bone(name, parent, a, degrees(frame(parent)[:3, :3].T @ turn))
    along = (np.array([(about[0] + about[1]) / 2, (a[1] + b[1]) / 2, top[3]]), (0, 0, 0)) if about[0] else None
    solid(name, a + [0, -long / 2, .5], (wide, long, 1), stuff(lift, hanging(wide, **more), thin, along=along, folds=4 if along else 5))
    return name, a + [0, -long, 0]


def second(name, up, wide, long, flare, lean=0, lift=0., **more):
    """The next piece below a panel."""
    parent, at = up
    f.bone(name, parent, at + [0, 1.5, .4], (flare, 0, lean))
    solid(name, at + [0, 1.5 - long / 2, .9], (wide, long, 1), stuff(lift, hanging(wide, **more)))
    return name


# ---------------------------------------------------------------- worms

def blend(a, b, k):
    return tuple(round(p + (q - p) * k) for p, q in zip(rgb(a), rgb(b)))


class Glass:
    """What a strand is made of. `dark(d)`: 0 pale .. 1 like the cloak, `d` px from the root; `body(d)`: alpha; `light`: colour of
    every third ring, which shines a little; `fade`: px after which it does not any more. `calm`: px from the root without light and
    wet line; `deep`: how many steps darker than its own colour the cloak colour is, into which it sinks there."""

    def __init__(self, dark, body, light='#626899', fade=46, calm=0, deep=-1):
        self.dark, self.body, self.light, self.fade, self.calm, self.deep = dark, body, light, fade, calm, deep


def strand(bone, a, b, wide, glass, far=0, ring=0, tone=0., axis=None, side=(1, 0, 0), extra=1, tip=False, bare=False):
    """One maggot of clear glass from a to b: a ring at its lower end (and one more half way if it is long), a pattern hanging in
    every ring, a wet line along its upper edge. `axis`: the middle of the rope; where strands touch there is a dark groove.
    `tip`: it ends here, in a last ring and a round blind head. `bare`: only every other ring and no pattern."""
    a, b = np.array(a, float), np.array(b, float)
    long = max(2, round(float(np.linalg.norm(b - a)) + extra))
    m = frame(bone)
    mid = m[:3, :3] @ ((a + b) / 2 - f.bones[bone]['at']) + m[:3, 3]
    inward = m[:3, :3] @ (np.array(axis, float) - (a + b) / 2) if axis is not None else np.zeros(3)
    inward /= max(np.linalg.norm(inward), 1e-6)
    step = long // 2 if long > 7 or tip and long > 5 else long
    way = m[:3, :3] @ matrix(aim(b - a, side))
    high = max(abs(way[1, 0]), abs(way[1, 2])) - .01                         # how far up its uppermost face looks

    def paint(face, c, p, n):
        if tip and face == 'top':
            c.rect(0, 0, c.w, c.h, WORM[4], alpha=210)
            return
        if face in ('top', 'bottom') or n @ inward > .8:
            c.px[:] = 0                          # open inside: no walls across the glass
            return
        level = p[c.h // 2, :, 1]
        crest = -1 if n[1] < high else int(np.argmax(level)) if level.max() - level.min() > .8 else c.w // 3
        for y in range(c.h):
            row = c.h - 1 - y
            d, k, nr = far + row, row % step, ring + row // step
            dim, body = max(0., min(1., glass.dark(d))), glass.body(d)
            for x in range(c.w):
                i = int(np.clip(round(3 + tone + 1.4 * max(n[1], -.6) + (.5 if k == 1 else 0)), 0, 6))
                colour, alpha, lit = WORM[i], body, False
                if k == 0 and not (bare and nr % 2) or tip and row == c.h - 1:
                    colour, alpha = RING[int(np.clip(3.4 + tone + .8 * n[1], 1, 6))], 218
                    if nr % 3 == 0 and glass.calm < d < glass.fade and k == 0:
                        colour, lit = blend(glass.light, RING[2], d / glass.fade * .7), True
                elif (p[y, x] - mid) @ inward / (wide / 2) > .55:
                    colour, alpha = RING[1], 225                               # the groove between two worms
                elif x == crest and row < long - 1 and d > glass.calm:
                    colour, alpha = WORM[min(6, i + 2)], 225                   # wet
                elif crest < 0 and k > 1 and x == c.w // 2 and c.w > 2 and not bare:
                    colour, alpha = WORM[max(0, i - 1)], 200                   # a dark thread through the middle of every ring
                alpha *= min(1, body / 120)                                # a root or an end that thins out
                c.set(x, y, colour if lit else blend(colour, CLOAK[max(0, min(8, i - glass.deep))], dim), lit, int(alpha))
    solid(bone, (a + b) / 2, (wide, long, wide), paint, turn=aim(b - a, side))
    if tip:
        def blunt(face, c, p, n):
            c.rect(0, 0, c.w, c.h, WORM[5 if n[1] > .4 else 4 if n[1] > -.5 else 3], alpha=210)
            if n[1] >= high:
                c.set(c.w // 2, c.h // 2, WORM[6], alpha=235)
        on = (b - a) / np.linalg.norm(b - a)
        end = (a + b) / 2 + on * long / 2
        slim = wide < 3                          # one px is too thin for a head and two are the neck itself: puffed up to 1.5
        solid(bone, end + on * .9, (max(1, wide - 1), 2, max(1, wide - 1)), blunt, turn=aim(b - a, side), grow=.25 if slim else 0)
        solid(bone, end + on * (2.5 if slim else 2.4), (max(1, wide - 2), 1, max(1, wide - 2)), blunt, turn=aim(b - a, side), grow=-.1 if slim else 0)


# (worms, how thick, how far from the middle, boxes to the next joint) at every joint of a big tentacle, root to tip
ROPE = [(2, 4, 1.9, 2), (2, 4, 2.1, 2), (2, 4, 2.1, 2), (2, 4, 2, 2), (2, 3, 1.7, 1), (2, 3, 1.3, 1), (1, 3, .2, 1), (1, 3, 0, 1)]
LONG = [9, 10, 9, 8, 7, 6, 6]
HOLD = 4                                         # the joint that stands on the ground
TWIST = 84


def turns(pose, last=np.eye(3)):
    """[(pitch, yaw) of every segment in the world] to the turn of every joint. `last`: the turn of what they hang on."""
    out = []
    for pitch, yaw in pose:
        m = matrix((0, yaw, 0)) @ matrix((pitch, 0, 0))
        out.append(degrees(last.T @ m))
        last = m
    return out


def rope(name, parent, root, pose, long, plan, glass, phase=0., loose=None):
    """A tentacle of two worms wound round each other: every joint a bone, along local -z. `loose`: the direction in which the
    second worm lets go at its end."""
    start = [sum(long[:i]) for i in range(len(long))]
    last = max(i for i, p in enumerate(plan) if p[0] == 2)

    def make(i, bone, at, step):
        n, wide, _, cuts = plan[i]
        cuts = min(cuts, 2)

        def spot(j, k):
            r, a = np.interp(j, range(len(plan)), [q[2] for q in plan]), math.radians(phase + TWIST * j + 180 * k)
            return np.array([r * math.sin(a), r * math.cos(a), 0]) + at + step * (j - i)
        for k in range(n):
            for q in range(cuts):
                j = i + q / cuts
                a, b = spot(j, k), spot(j + 1 / cuts, k)
                free = i == last and k == 1
                if free and loose:
                    b = a + np.array(loose, float)
                strand(bone, a, b, 3 if free and loose else wide, glass, far=start[i] + long[i] * q // cuts, ring=i * 2 + q + k, tone=.8 - 1.5 * k if n > 1 else .4,
                       axis=at + step * (j - i + .5 / cuts) if n > 1 and not (free and loose) else None, extra=1.8, tip=i == len(long) - 1 or free, bare=k == 1 and i > 2)
    return f.chain(name, parent, root, [((0, 0, -n), r) for n, r in zip(long, turns(pose, frame(parent)[:3, :3]))], make)


def reach(root, goal, start=(-40, 0, 30), bow=(28, 2, -14, -16.)):
    """Lays the first four segments from `root` so that they end in `goal`, with the spare length bent to the side, the same way
    for all eight: seen from above they are one whirl. `bow`: how the pitch differs from segment to segment."""
    down, side = np.array(bow, float) * -1, np.array([-1, -.33, .33, 1])
    d = goal - root
    v = np.array([start[0], math.degrees(math.atan2(-d[0], -d[2])), start[2]], float)

    def end(v):
        p, y = np.radians(v[0] + down), np.radians(v[1] + v[2] * side)
        n = np.array(LONG[:HOLD])
        return np.array([(-np.sin(y) * np.cos(p) * n).sum(), (np.sin(p) * n).sum(), (-np.cos(y) * np.cos(p) * n).sum()])
    for _ in range(60):
        miss = d - end(v)
        if np.abs(miss).max() < .01:
            break
        j = np.stack([(end(v + e) - end(v)) / .01 for e in np.eye(3) * .01], 1)
        v += np.clip(np.linalg.lstsq(j, miss, rcond=.02)[0], -12, 12)
    assert np.abs(miss).max() < .6, f'cannot reach {goal} from {root}: {miss}'
    return [(v[0] + a, v[1] + v[2] * b) for a, b in zip(down, side)]


class Arm:
    """One tentacle on the ground: where it starts, where it stands and how its end lies at rest. All eight leave the cloak
    aslant and wind on to the same side, so that they are one pinwheel."""
    AHEAD = 40                                   # degrees round the whirl from the root to the foot

    def __init__(self, k, yaw, far, end, curl, loose=None):
        self.k, self.yaw, self.curl, self.end = k, yaw, curl, end
        out = lambda q: np.array([-math.sin(math.radians(q)), 0, -math.cos(math.radians(q))])
        self.root = out(yaw) * 6 + [0, 21, 1.5]
        self.foot = out(yaw + self.AHEAD) * far + [0, 3.9, 1.5]
        self.rest = self.pose()
        self.bones = rope(f't{k}_', 'base', self.root, self.rest, LONG, ROPE,
                          Glass(lambda d: (.75 if abs(yaw) > 30 else .3) * (1 - (d - 4) / 14), lambda d: np.interp(d, [0, 7, 20, 40, 52], [16, 185, 160, 150, 125])), phase=k * 45, loose=loose)

    def pose(self, move=(0, 0, 0), end=None, curl=None, turn=0, bow=(28, 2, -14, -16.)):
        """Stands at its place + move; `end`: pitch of the last three segments, `curl`: how far they bend to the side."""
        lead = reach(self.root, self.foot + move, bow=bow)
        curl = self.curl if curl is None else curl
        return lead + [(p, self.yaw + 76 + turn + curl * q) for p, q in zip(end or self.end, (.3, .7, 1.2))]

    def play(self, a, pose, keys):
        """pose(t) as key frames against the rest pose."""
        track(a, self.bones, self.rest, pose, keys)


def track(a, bones, rest, pose, keys, last=np.eye(3)):
    rest = np.array(turns(rest, last))
    rows, before = [], rest
    for k in range(keys, -1, -1):                # back from the end, which is at rest; of the two ways to write a turn, the one next to the key after
        now = np.array(turns(pose(k / keys), last))
        ways = [before + (w - before + 180) % 360 - 180 for w in (now, now * [1, -1, 1] + 180)]
        before = np.where((np.abs(ways[0] - before).sum(1) <= np.abs(ways[1] - before).sum(1))[:, None], *ways)
        rows.append(before - rest)
    rows = np.array(rows[::-1])
    for i, b in enumerate(bones):
        if np.abs(rows[:, i]).max() > .05:
            a.turn(b, *(lambda t, i=i, q=q: rows[round(t * keys), i, q] for q in range(3)), keys=keys)


ARMS = [Arm(0, -24, 26, (16, -6, -22), 34), Arm(1, -68, 26, (4, 14, 34), 48), Arm(2, -112, 27, (20, -6, -25), 30),
        Arm(3, -156, 26, (8, 0, -14), 52, (-3.4, 2.4, -4)), Arm(4, 156, 26, (20, -6, -26), 34, (-3, 3, -4)), Arm(5, 112, 26, (4, 16, 42), 54),
        Arm(6, 68, 26, (18, -4, -26), 30, (-3.4, 2.4, -4)), Arm(7, 24, 26, (6, 12, 32), 42)]

# the whirl under the cloak: four worms that wind down from the mask, round to the side to which the tentacles go on
f.bone('vortex', 'base', (0, 24, 1))
FUNNEL = [(39.5, 2, 2), (37, 3, 3), (34.5, 4, 4), (30, 5, 5), (26, 5.5, 3), (22, 5.4, 2), (18, 4.8, 2)]      # height, radius, how thick
WHIRL = Glass(lambda d: .85 * (1 - max(0, d - 5) / 7), lambda d: np.interp(d, [21, 34], [228, 30]), light='#6a70a6', fade=999, calm=9, deep=3)      # comes out of the dark under the mask
for k in range(4):
    spot = lambda i: np.array([FUNNEL[i][1] * math.sin(math.radians(90 * k + 46 * i)), FUNNEL[i][0], 1 + FUNNEL[i][1] * math.cos(math.radians(90 * k + 46 * i))])
    far = 0
    for i in range(6):
        out = (spot(i) + spot(i + 1)) / 2 - [0, 0, 1]
        out[1] = 0
        strand('vortex', spot(i), spot(i + 1), FUNNEL[i][2], WHIRL, far=far, ring=i * 2 + k, tone=1.4 - k % 2 * 2, side=np.cross(out, spot(i + 1) - spot(i)), extra=2.2)
        far += round(float(np.linalg.norm(spot(i + 1) - spot(i))))

# ---------------------------------------------------------------- cloak

SKIRT = []
for k in range(6):                               # it stands open in front, and the opening winds down with the rest
    az = 41 + 50 * k
    up = panel(f's{k}', 'hips', az, (9, 7.5, 41, 1.5), (12.5, 12, 26, 1.5), 14, twist=22, taper=2)
    SKIRT.append((f's{k}', second(f'h{k}', up, 15, 14, 7, lean=-9, deep=7, seed=k + 20), (az + 200) % 360 - 180))

# where the cloak has run out over a tentacle: sheets that ride on its first joints and narrow into it
def web(bone, wide, long, high, seed, run=0):
    """`run`: how far its end is drawn out into runnels."""
    low = drips(wide, run, seed) if run else [0] * wide

    def cut(face, c):
        gone = np.full((c.h, c.w), face != 'top')
        for x in range(c.w if face == 'top' else 0):
            side = abs(x + .5 - c.w / 2) / (c.w / 2)
            gone[c.h - round(min(c.h, low[x] * .7 + run * side)):, x] = True
        return gone
    solid(bone, f.bones[bone]['at'] + [0, high, -long / 2 + 1], (wide, 1, long), stuff(.3, cut))


for arm in ARMS:
    if arm.k not in (0, 7):                      # in front the whirl itself pours into the tentacles
        web(arm.bones[0], 13, 10, 5, arm.k)
        web(arm.bones[1], 11, 14, 5.2, arm.k, 9)

f.box('chest', (0, 43, 2), (15, 9, 11), VOID)


def dusk(face, c):
    """The darkness out of which the worms come thins out downwards."""
    c.px[..., 3] = 0 if face in ('top', 'bottom') else np.interp(np.arange(c.h), [0, 3, c.h - 1], [240, 215, 40])[:, None]


f.box('chest', (0, 34, 2.5), (15, 10, 8), VOID, draw=dusk)
MANTLE = []
for k, (az, wide) in enumerate(((-62, 18), (-106, 20.5), (-154, 14.5), (154, 14.5), (106, 20.5), (62, 18))):      # broad sheets, each runs out in three heavy drops
    front = k in (0, 5)
    panel(f'm{k}', 'chest', az, (6.5, 6, 51 - front * 2, 3), (wide, 12.5, 32, 2.5), 17 if front else 20, thin=lambda high: clear(high - 1), deep=9, seed=k + 60, taper=6)
    MANTLE.append((f'm{k}', az))

# grey fog that is drawn round and down with the whirl
f.bone('mist', 'base', (0, 20, 1.5))


def wisp(seed):
    def draw(c):
        r = random.Random(seed)
        p = r.random() * 6
        for x in range(c.w):
            k = (x + .5) / c.w
            fat = c.h * .42 * math.sin(math.pi * k ** .7) ** .8
            mid = c.h / 2 + 1.6 * math.sin(k * 5 + p)
            for y in range(c.h):
                off = abs(y + .5 - mid) / max(fat, .1)
                if off < 1:
                    c.set(x, y, CLOAK[8 if off < .4 and y < mid else 7 if off < .75 else 6], alpha=round(38 + 72 * (1 - off) * min(1, 1.6 * (1 - k))))
    return draw


for k in range(6):
    low = k < 3                                  # the lower ring lies long and flat round the roots of the tentacles
    q, high, far, size = 120 * k + (0 if low else 60), 13.5 if low else 22, 15.5 if low else 12, (28, 6) if low else (18, 6)
    out = np.array([-math.sin(math.radians(q)), 0, -math.cos(math.radians(q))])
    f.sheet('mist', out * far + [0, high, 1.5], size, wisp(k), turn=(0, q, 7 if low else 16))

# hood: four arches one behind the other, half of each from the chin up to the ridge, and plates between them, edge to edge
RIM = [(3.8, 40.5, -11), (7.4, 45, -10.9), (8.5, 51.5, -11), (7.4, 57.7, -12.4), (4.4, 62.6, -14.5), (0, 65.8, -16.5)]
ARCHES = [RIM, [(6, 40.5, -2), (8.8, 45, -2), (9.4, 51.5, -2.5), (8, 57.5, -3), (4.8, 62, -4), (0, 64.6, -5)],
          [(6.5, 40, 5), (8.2, 44, 6), (8, 49, 6.5), (6.4, 54, 6.5), (3.6, 58, 6.5), (0, 60, 6.5)],
          [(5, 40, 9), (5.6, 42, 10), (5.2, 45, 10.5), (3.8, 48.5, 10.5), (2, 51, 10.5), (0, 52.5, 10.5)]]


def plate(bone, a, b, c, d, thick, paint, spare):
    """A box whose outer face lies in the square a-b (along the arch) .. c-d (the same further back). Boxes are square and these
    pieces are not, so the pixels that would stand out over the edge are cut away. `spare`: px left over the edges ab, cd, ac, bd.
    `paint(canvas, points, normal, px below its middle line, back 0..1, outside)`."""
    p = [np.array(v, float) for v in (a, b, c, d)]
    a, b, c, d = p
    mid = sum(p) / 4
    z = (c - a + d - b) / np.linalg.norm(c - a + d - b)      # from the middle of the front edge to the middle of the back edge
    y = b - a + d - c
    y -= (y @ z) * z
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    out = x if x @ (mid - [0, 49, mid[2]]) > 0 else -x
    lo, hi = np.min([[(v - mid) @ y, (v - mid) @ z] for v in p], 0), np.max([[(v - mid) @ y, (v - mid) @ z] for v in p], 0)
    size = np.ceil(hi - lo + .6)
    m = frame(bone)
    world = [m[:3, :3] @ (v - f.bones[bone]['at']) + m[:3, 3] for v in p]
    centre, face_out = sum(world) / 4, m[:3, :3] @ out
    edges = []
    for u, v in ((0, 1), (2, 3), (0, 2), (1, 3)):
        side = np.cross(face_out, world[v] - world[u])
        side /= np.linalg.norm(side)
        edges.append((world[u], side if side @ (centre - world[u]) > 0 else -side))

    def draw(face, canvas, points, n):
        front, back, low, top = (((points - at) @ side) for at, side in edges)
        paint(canvas, points, face_out if n @ face_out > -.5 else n, (points - centre) @ (m[:3, :3] @ -y), front / np.maximum(front + back, .1), n @ face_out > -.5)
        canvas.px[(front < -spare[0]) | (back < -spare[1]) | (low < -spare[2]) | (top < -spare[3])] = 0
    solid(bone, mid + y * (lo + hi)[0] / 2 + z * (lo + hi)[1] / 2 - out * thick / 2, (thick, size[0], size[1]), draw, turn=degrees(np.stack([x, y, z], 1)))


def hood(row, k):
    """Calm dark planes and, on two of the five rows of plates, a long fold from the rim back and down; low at the sides and the back the hood is the same thinning fog as the mantle it runs into."""
    def paint(c, p, n, below, v, outside):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        soft = clouds(z / 6 + 5, y / 7 + 2 * (x > 0))
        t = 1.9 + 1.5 * n[1] + .5 * (soft - .5) + np.interp(y, [40, 62], [-.2, .5])
        if k in (1, 3):
            t += np.where((below >= -1) & (below < 0), 1.9, np.where((below >= 0) & (below < 1), .8, 0))
        thin = np.clip((48 - y + 5 * (soft - .5)) / 7, 0, 1) * np.clip((row + v - .35) * 2, 0, 1)
        t = t + (4.9 + 1.6 * (soft - .5) - t) * thin
        if not outside:
            t[:] = .3
        c.px[..., :3] = np.array([rgb(v) for v in CLOAK])[np.clip(np.floor(t + .5), 0, 8).astype(int)]
        c.px[..., 3] = np.where(thin > .2, np.interp(thin, [.2, 1], [214, 190]) if outside else 0 if row else 255, 255)
    return paint


def lip(face, c, p, n):
    """One wet edge round the opening; what looks at the mask catches its light, most of all beside the cheeks."""
    for y in range(c.h):
        for x in range(c.w):
            px, py, _ = p[y, x]
            inner = face in ('front', 'right', 'left') and n @ [-px, 51 - py, 0] > 3 or face == 'front' and x == (c.w - 1 if px > 0 else 0)
            near = max(0, 1 - abs(py - 50) / 9)
            c.set(x, y, blend(CLOAK[2], '#4c4d67', near) if inner else CLOAK[4 if n[1] > .3 and face != 'top' else 3], glow=bool(inner and near > .15))


SMOOTH = [np.array([np.interp(q, range(6), [v[i] for v in RIM]) for i in range(3)]) for q in np.linspace(0, 5, 11)]
SMOOTH = [SMOOTH[0]] + [(a + 2 * b + c) / 4 for a, b, c in zip(SMOOTH, SMOOTH[1:], SMOOTH[2:])] + [SMOOTH[-1]]
SMOOTH = [SMOOTH[i] for i in (0, 1, 3, 5, 7, 9, 10)]
OUTER = [[np.array(v) + .8 * np.array([v[0], v[1] - 49, 0]) / math.hypot(v[0], v[1] - 49) for v in arch] for arch in ARCHES]      # nearly as far out as the rim
for s in (1, -1):
    for i, (front, back) in enumerate(zip(OUTER, OUTER[1:])):
        for k in range(5):
            at = [v * [s, 1, 1] for v in (front[k], front[k + 1], back[k], back[k + 1])]
            plate('head', *at, 2, hood(i, k), (.8, .8, .8, .3 if k == 4 else .8))
    for k, (a, b) in enumerate(zip(SMOOTH, SMOOTH[1:])):
        a, b = a * [s, 1, 1] + [0, 0, -.6], b * [s, 1, 1] + [0, 0, -.6]
        last = k == len(SMOOTH) - 2
        solid('head', (a + b) / 2, (3, round(float(np.linalg.norm(b - a))) + (-1 if last else 1), 2), lip, turn=aim(b - a, (1, 0, 0)), grow=.08 + .02 * (k % 2) + .01 * s)


def ridge(face, c, p, n):
    c.rect(0, 0, c.w, c.h, CLOAK[4 if n[1] > .5 else 3])


for i, (a, b) in enumerate(zip(OUTER, OUTER[1:])):      # closes the seam on top, from the point of the rim to the back
    a, b = a[-1] + [0, -1 + .8 * (i == 0), -1.6 * (i == 0)], b[-1] + [0, -1, 0]
    solid('head', (a + b) / 2, (2, round(float(np.linalg.norm(b - a))) + 1, 2), ridge, turn=aim(b - a, (1, 0, 0)), grow=.05 * (3 - i))


def nape(face, c, p, n):
    hood(2, 0)(c, p, n, np.zeros(p.shape[:2]), np.zeros(p.shape[:2]), n[2] > -.5)
    c.px[np.abs(p[..., 0]) > np.interp(p[..., 1], [41, 47, 50.5, 53.5], [6.2, 5.4, 3.4, .6])] = 0


solid('head', (0, 47, 9.4), (12, 13, 2), nape)
f.box('head', (0, 50.4, -1), (8, 18, 7), VOID)
f.box('head', (0, 47.5, -1.5), (15, 14, 8), VOID)
# the mask: nested plates make it round; one picture lies over all of them
f.bone('mask', 'head', (0, 51.5, -7.6))            # deep in the dark, 1 px before the filling
FACE = ['#7f84a6', '#9aa0bc', '#b3b9ce', '#c7cddc', '#d8dde7', '#e8ecf1', '#f7f9fa']
LOOK = ['...4554...', '..455554..', '.45666654.', '3456666543', '3455665543', '3344554433', '2333553332', '2334554332', '2345665432', '2345555432', '.23444432.', '.23444432.',
        '..233332..', '...2222...']


def features(face, c, p, n):
    for y in range(c.h):
        for x in range(c.w):
            px, py, _ = p[y, x]
            i = int(LOOK[int(np.clip(58.5 - py + .01, 0, 13))][int(np.clip(5 - px, 0, 9))].replace('.', '2'))
            c.set(x, y, FACE[max(0, min(6, i + (0 if face == 'front' else 0 if face == 'top' else -1 if face != 'bottom' else -2)))], glow=True)


MID = f.bones['mask']['at']
turn = degrees(frame('mask')[:3, :3].T)
f.bones['mask']['turn'] = turn                   # upright, whatever the hood does
for wide, high, y, z in ((10, 7, 1, 0), (8, 11, .5, -.7), (6, 13, .5, -1.2), (4, 14, 0, -1.6), (2, 5, 0, -2.3)):
    here = frame('mask')[:3, 3]
    solid('mask', MID + [0, y, z], (wide, high, 2), lambda face, c, p, n: features(face, c, p - here + [0, 51.5, 0], n))

# sleeves with nobody in them: a tentacle hangs out of each, and two single worms
HANDS, CUFFS = {}, {}
CUFF = [(2, 3, 1.5, 1), (2, 3, 1.5, 1), (2, 3, 1.4, 1), (2, 2, 1.1, 1), (1, 2, .3, 1), (1, 2, 0, 1)]
REACH = [6, 6, 6, 5, 5]
for s, n in ((1, 'r'), (-1, 'l')):
    shoulder, elbow, cuff = np.array([s * 9, 43, 1.5]), np.array([s * 15.5, 34, 1]), np.array([s * 18.5, 21, -2])
    f.bone('arm_' + n, 'chest', shoulder)
    solid('arm_' + n, (shoulder + elbow) / 2, (7, 12, 7), stuff(thin=None), turn=aim(shoulder - elbow))
    f.bone('fore_' + n, 'arm_' + n, elbow)
    CUFFS[n] = [panel(f'c{n}{k}', 'fore_' + n, az, (3.5, 4, 37, 1), (6, 6.5, 21, -1), 10, about=(s * 15.5, s * 18.5), deep=6, seed=k + 5, taper=2)[0]
                for k, az in enumerate((0, 90, 180, 270))]
    pose = [(-66, s * -14), (-30, s * -18), (8, s * -30), (46, s * -50), (84, s * -80)]
    HANDS[n] = rope(f'f{n}_', 'fore_' + n, elbow * .35 + cuff * .65, pose, REACH, CUFF, Glass(lambda d: .1, lambda d: np.interp(d, [6, 28], [175, 130]), fade=24), phase=30, loose=(s * 3, 1.5, -4)), pose
    f.item('right' if s == 1 else 'left', HANDS[n][0][3], f.bones[HANDS[n][0][3]]['at'], degrees(frame(HANDS[n][0][3])[:3, :3].T), size=1.3)

# ---------------------------------------------------------------- motion

def whirl(a, bone, keys=16):
    """One whole turn over the loop. It ends where it began, so the last key stands at 0 again: the game counts in whole
    milliseconds and never sees the way back, which lies between the last two."""
    late = [1 - k / 1000 / a.seconds for k in (10, 2, 1, 0)]
    a.tracks['turn', bone] = [(t, 0., 0. if t == 1 else -360. * t, 0.) for t in [k / keys for k in range(keys)] + late]


def ripple(a, size, times, flare=lambda az: 0.):
    """A slow wave that runs round the cloak and is late at the hem."""
    for up, low, az in SKIRT:
        a.turn(up, x=wave(size * .5, az / 360, times, mid=flare(az)))
        a.turn(low, x=wave(size, az / 360 - .14, times, mid=flare(az) * .7))
    for b, az in MANTLE:
        a.turn(b, x=wave(size * .4, az / 360 - .05, times, mid=flare(az) * .5))
    for cuffs in CUFFS.values():
        for k, b in enumerate(cuffs):
            a.turn(b, x=wave(size * .7, k / 4 - .1, times))


def hands(a, pose, keys):
    """`pose(t, bones' rest, side)` for the tentacles in the sleeves."""
    for s, n in ((1, 'r'), (-1, 'l')):
        bones, rest = HANDS[n]
        track(a, bones, rest, lambda t: pose(t, rest, s), keys, frame('fore_' + n)[:3, :3])


a = f.anim('idle', 8, keys=32)
whirl(a, 'vortex')
whirl(a, 'mist')
a.move('hips', y=wave(.7, .25, 2)).turn('hips', z=wave(1, .1))
a.turn('chest', x=wave(1.4, .05, 2), y=wave(2.5, .1)).turn('neck', x=wave(1.4, -.1, 2)).turn('head', x=wave(1.6, -.15, 2), y=wave(4, .05), z=wave(2.5, .2))
a.move('mask', x=wave(.35, .3), y=wave(.55, .05, 2)).turn('mask', x=wave(2, .1, 2), y=wave(-5, -.05), z=ease([(0, 0), (.3, 0), (.42, -11), (.62, -11), (.74, 0), (1, 0)]))
ripple(a, 3, 2)
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=wave(3, .25 + .25 * s), z=wave(1.5 * s, .1)).turn('fore_' + n, x=wave(5, .2 + .25 * s), z=wave(2.5 * s, 0))
hands(a, lambda t, rest, s: [(p + (5 + 4 * i) * math.sin(math.tau * (2 * t - .13 * i + .25 * s)), y + (3 + 3 * i) * math.sin(math.tau * (t - .13 * i))) for i, (p, y) in enumerate(rest)], 32)
for arm in ARMS:                                 # a slow swell runs round the ring, the way the whirl turns, and lifts one end after the other
    def pose(t, arm=arm):
        u = ((t - arm.k / 8) % 1) / .5
        up = math.sin(math.pi * u) ** 2 if u < 1 else 0
        slow = [math.sin(math.tau * (t - arm.k / 8 - .07 * i)) for i in range(7)]
        return arm.pose((0, 1.6 * up, 0), end=[p + q * up + v * r for p, q, r, v in zip(arm.end, (14, 32, 50), (3, 5, 8), slow[4:])], curl=arm.curl + 14 * slow[5],
                        bow=(28 + 5 * slow[0], 2 + 4 * slow[1], -14 - 3 * slow[2], -16 + 3 * slow[3]))
    arm.play(a, pose, 32)

STEP, HELD = 6.2, .4                              # a foot travels 2 x STEP on the ground in HELD of the cycle: stride = 2 x 6.2 / .4 / 16
a = f.anim('walk', 1.1)
a.move('hips', y=wave(.6, 0, 2)).turn('hips', x=-4, y=wave(2.5), z=wave(1.5)).turn('chest', x=wave(1.5, .1, 2, mid=-4), y=wave(-5))
a.turn('head', x=wave(1.5, 0, 2, mid=6), y=wave(3), z=wave(-2)).move('mask', y=wave(.4, -.1, 2)).turn('mask', z=wave(2.5, -.1))
ripple(a, 5, 1, lambda az: -5 * math.cos(math.radians(az)))
for n, p in (('r', 0), ('l', .5)):
    a.turn('arm_' + n, x=wave(7, p, mid=-5)).turn('fore_' + n, x=wave(6, p - .1, mid=-6))
hands(a, lambda t, rest, s: [(p - 6 + 9 * math.sin(math.tau * (t - .12 * i + .25 * s)), y) for i, (p, y) in enumerate(rest)], 16)
for arm in ARMS:
    phase = [0, .25, .5, .75, .25, 0, .75, .5][arm.k]

    def pose(t, arm=arm, phase=phase):
        u = (t + phase) % 1
        if u < HELD:
            return arm.pose((0, 0, STEP * (2 * u / HELD - 1)))
        u = (u - HELD) / (1 - HELD)
        up = math.sin(math.pi * u)
        return arm.pose((0, 6 * up, STEP * math.cos(math.pi * u)), end=[p + q * up for p, q in zip(arm.end, (-26, -14, 4))], turn=8 * math.sin(math.tau * u))
    arm.play(a, pose, 24)

a = f.anim('air', 1.6)                           # swims like a jellyfish
a.move('base', y=8).move('hips', y=wave(1.5, 0, mid=1)).turn('hips', x=wave(2, .1, mid=-7)).turn('chest', x=wave(3, -.05, mid=-2)).turn('head', x=wave(3, -.15, mid=8)).move('mask', y=wave(.6, -.2))
for up, low, az in SKIRT:
    a.turn(up, x=wave(6, 0, mid=9)).turn(low, x=wave(10, -.12, mid=8))
for b, az in MANTLE:
    a.turn(b, x=wave(5, -.06, mid=9))
for cuffs in CUFFS.values():
    for b in cuffs:
        a.turn(b, x=wave(5, -.15, mid=5))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=wave(4, .1), z=wave(6 * s, -.05, mid=20 * s)).turn('fore_' + n, x=wave(5, -.1, mid=-8), z=wave(5 * s, -.1, mid=6 * s))
hands(a, lambda t, rest, s: [(-58 + 9 * i + 14 * math.sin(math.tau * (t - .1 * i)), y * .4) for i, (p, y) in enumerate(rest)], 16)
for arm in ARMS:
    def pose(t, arm=arm):
        return [(p + 13 * math.sin(math.tau * (t - .09 * i)), arm.yaw + 12 + 13 * i + 7 * math.sin(math.tau * (t - .1 * i + arm.k * .29)))
                for i, p in enumerate((-26, -31, -35, -32, -24, -8, 10))]
    arm.play(a, pose, 16)

a = f.anim('attack', .5, loop=False, keys=20)
a.move('hips', y=ease([(0, 0), (.28, 2.5), (.5, -2.5), (.7, -1), (1, 0)])).turn('hips', x=ease([(0, 0), (.28, 7), (.5, -9), (.7, -5), (1, 0)]))
a.turn('chest', x=ease([(0, 0), (.3, 11), (.52, -14), (.72, -7), (1, 0)])).turn('head', x=ease([(0, 0), (.32, 6), (.55, 4), (1, 0)]))
a.move('mask', z=ease([(0, 0), (.3, .5), (.52, -5.5), (.7, -3), (1, 0)]), y=ease([(0, 0), (.3, .6), (.52, -.6), (1, 0)]))
for up, low, az in SKIRT:
    a.turn(up, x=ease([(0, 0), (.26, 16 if abs(az) < 70 else 6), (.5, 24), (.72, 12), (1, 0)])).turn(low, x=ease([(0, 0), (.3, -6), (.56, 26), (.78, 14), (1, 0)]))
for b, az in MANTLE:
    a.turn(b, x=ease([(0, 0), (.24, -3), (.48, 26), (.7, 12), (1, 0)]))
for cuffs in CUFFS.values():
    for b in cuffs:
        a.turn(b, x=ease([(0, 0), (.3, -4), (.55, 18), (1, 0)]))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=ease([(0, 0), (.28, -14), (.52, 26), (.72, 12), (1, 0)]), z=ease([(0, 0), (.28, 14 * s), (.52, 34 * s), (.72, 18 * s), (1, 0)]))
    a.turn('fore_' + n, x=ease([(0, 0), (.3, -10), (.56, 24), (1, 0)]))
for arm in ARMS:
    side = 1 if arm.yaw > 0 else -1
    if arm.k in (0, 7):                          # the two in front rear up, a V round the mask, and come down side by side
        rear = [(p, q * side) for p, q in zip((24, 60, 68, 70, 72, 78, 74), (62, 72, 80, 84, 84, 78, 70))]
        slam = [(p, q * side) for p, q in zip((-14, -39, -42, -26, -4, 0, 0), (34, 14, 0, 0, 0, 0, 0))]
        bounce = [(p, y) for (_, y), p in zip(slam, (-14, -39, -41, -26, 4, 24, 48))]
        tracks = [[ease([(0, r[q]), (.25 + .008 * i, u[q]), (.37 + .008 * i, u[q]), (.5, d[q]), (.55, d[q]), (.68, b[q]), (1, r[q])]) for q in (0, 1)]
                  for i, (r, u, d, b) in enumerate(zip(arm.rest, rear, slam, bounce))]
        arm.play(a, lambda t, tracks=tracks: [(p(t), y(t)) for p, y in tracks], 20)
    else:                                        # the others brace and jerk
        lift = ease([(0, 0), (.3, -.2), (.55, 1), (1, 0)])
        arm.play(a, lambda t, arm=arm: arm.pose(end=[p + q * lift(t) for p, q in zip(arm.end, (10, 30, 46))]), 20)

a = f.anim('appear', 1.2, loop=False, keys=24)   # a pool of dark liquid on a knot of worms; it rises, and last of all the mask looks out
a.move('hips', y=ease([(0, -18), (.12, -18), (.5, 2.5), (.75, -.8), (1, 0)]))
wide, tall = ease([(0, 1.35), (.12, 1.3), (.5, .92), (.75, 1.02), (1, 1)]), ease([(0, .25), (.12, .3), (.5, 1.1), (.75, .98), (1, 1)])
a.size('hips', wide, tall, wide).size('vortex', wide, ease([(0, .12), (.15, .12), (.5, 1.05), (1, 1)]), wide)
a.turn('chest', x=ease([(0, -34), (.2, -34), (.6, 8), (.8, -2), (1, 0)])).turn('head', x=ease([(0, -26), (.35, -26), (.7, 8), (1, 0)]))
a.size('mask', *[ease([(0, .05), (.45, .05), (.8, 1.06), (1, 1)])] * 3).move('mask', z=ease([(0, 5), (.45, 5), (.8, -.8), (1, 0)]))
a.size('mist', *[ease([(0, .4), (.4, 1.7), (.7, 1.3), (1, 1)])] * 3)
for group in (SKIRT, MANTLE):
    for up, *low, az in group:
        for i, b in enumerate((up, *low)):
            a.turn(b, x=ease([(0, 6), (.3 + .05 * i, 6), (.5 + .06 * i, 22), (.75 + .05 * i, -3), (1, 0)]))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=ease([(0, 0), (.3, -14), (.68, 12), (1, 0)]), z=ease([(0, 0), (.35, 26 * s), (.7, 10 * s), (1, 0)]))
for arm in ARMS:
    knot = [(p, arm.yaw + q) for p, q in zip((-50, -30, -4, 8, 24, 50, 80), (0, 30, 70, 110, 150, 190, 230))]
    late = .03 * (arm.k * 3 % 8)
    tracks = [[ease([(0, u[q]), (.08 + late, u[q]), (.55 + late + .02 * i, r[q]), (1, r[q])]) for q in (0, 1)] for i, (r, u) in enumerate(zip(arm.rest, knot))]
    arm.play(a, lambda t, tracks=tracks: [(p(t), y(t)) for p, y in tracks], 24)

f.export()
