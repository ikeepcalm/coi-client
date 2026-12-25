"""Door: the Door of all Doors. A tall faceless giant of light: clusters of see-through spheres with a bent Worm of Star in each,
stepping out of nested star-doors like a key out of a lock."""
import math

import numpy as np

from kit import Form, aim, degrees, ease, matrix, wave

# a sphere from its sole to its lit top: colour and how much of it is seen
SHELL = [('#241ea0', 150), ('#1f3ccc', 126), ('#2c64ec', 104), ('#4a8cfa', 98), ('#8cc2ff', 112)]
CORE = [('#dcf0ff', 205), ('#aad6ff', 160), ('#86beff', 112), ('#70acff', 66), ('#5f9aff', 28)]  # the light in it, from its middle outwards
STAR = ['#ffffff', '#f0fcff', '#d2f0ff', '#aed8ff', '#9db4ff', '#a68cf5']  # a worm from its head to its tail
f = Form('door', look={'neck': .4, 'head': .6})


# ---------------------------------------------------------------- spheres and worms

#        normal, picture right, picture down, for every face as seen from outside
SIDES = {'front': ((0, 0, -1), (-1, 0, 0), (0, -1, 0)), 'back': ((0, 0, 1), (1, 0, 0), (0, -1, 0)), 'right': ((1, 0, 0), (0, 0, -1), (0, -1, 0)),
         'left': ((-1, 0, 0), (0, 0, 1), (0, -1, 0)), 'top': ((0, 1, 0), (-1, 0, 0), (0, 0, -1)), 'bottom': ((0, -1, 0), (-1, 0, 0), (0, 0, -1))}
balls = []
TRUNK = ('hips', 'waist', 'chest', 'neck', 'head')


def ball(bone, middle, s, lit=0., core=.56):
    """`lit`: how much lighter than the others. `core`: how much of it the light inside fills."""
    balls.append((bone, np.array(middle, float), s, lit))
    if core:  # two crossed soft discs: the shell stays dark only where nothing shines behind it, a rim from every side
        n = round(s * core / 2) * 2
        for turn in (45, -45):
            f.sheet(bone, middle, (n, n), lambda c: shine(c, n / 2), turn=(0, turn, 0))


def shine(c, r):
    for y in range(c.h):
        for x in range(c.w):
            far = math.hypot(x + .5 - r, y + .5 - r) / r
            if far < 1.02:
                colour, alpha = CORE[min(4, int(far * 5))]
                c.set(x, y, colour, glow=True, alpha=alpha)


AXES = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
FLAT = [s * v for v in AXES for s in (1, -1)]
SLANT = [(s * v + q * w) / 2 ** .5 for i, v in enumerate(AXES) for w in AXES[i + 1:] for s in (1, -1) for q in (1, -1)]
CORNER = [np.array((a, b, c)) / 3 ** .5 for a in (1, -1) for b in (1, -1) for c in (1, -1)]


def shape(s):
    """(box size, turn, grow) of the boxes a sphere is made of and the (normal, distance) of all its facets. It has 18 facets: a cube and
    the same cube turned by 45 degrees round each axis; the big ones 26, with a plate on each corner."""
    d = 14  # the one size whose facets meet on whole pixels; the small spheres are drawn finer for it, coarser ones show gaps and steps
    boxes = [((d,) * 3, (0, 0, 0), (s - d) / 2)] + [((d,) * 3, tuple(45 * (j == i) for j in range(3)), (s - d) / 2) for i in range(3)]
    facets = [(n, s / 2) for n in FLAT + SLANT]
    if s > 9.2:
        wide, long = round(s * .45) + 2, round(s * 1.04)
        boxes += [((wide, long, wide), aim((a, 1, b)), (s * 1.04 - long) / 2) for a in (1, -1) for b in (1, -1)]
        facets += [(n, s * .52) for n in CORNER]
    return boxes, facets


def blow():
    """Build the spheres. Those on one bone melt into one skin: what lies inside another one is cut away; the bones of the trunk lose
    only what lies deep inside. The tone follows the height on the sphere alone, never the facet: light has no edges."""
    for j, (bone, m, s, lit) in enumerate(balls):
        own = matrix((0, 0, 0) if 'foot' in bone else (0, (11, -11, 22)[j % 3], 0))
        inside = [(o, q / 2 - (.2 if i < j else .4) - (0 if b == bone else .8)) for i, (b, o, q, _) in enumerate(balls)
                  if i != j and (b == bone or b in TRUNK and bone in TRUNK)]
        boxes, facets = shape(s)
        for size, turn, grow in boxes:
            spin = matrix(turn)

            def skin(face, c):
                n, r, d = (np.array(v, float) for v in SIDES[face])
                big = 1 + 2 * grow / np.array(size)
                for y in range(c.h):
                    for x in range(c.w):
                        p = spin @ ((n * np.array(size) / 2 + r * (x + .5 - c.w / 2) + d * (y + .5 - c.h / 2)) * big)
                        mine = spin @ n
                        # a pixel is drawn where no other facet lies further out; of two boxes with the same facet the first has it
                        if any(p @ q > far + (.02 * s if mine @ q < .99 else 9) for q, far in facets) or abs(p @ mine - s / 2) > s * .03:
                            continue
                        if turn[0] + turn[1] + turn[2] == 45 and max(turn) == 45 and abs(max(mine, key=abs)) > .99:
                            continue
                        p = own @ p
                        if any(np.linalg.norm(m + p - o) < q for o, q in inside):
                            continue
                        up = p[1] / np.linalg.norm(p)
                        if bone[:3] in ('arm', 'for', 'han'):
                            up = .5 * up + .35  # an arm is lifted: what hangs below at rest points at the enemy in a blow
                        colour, alpha = SHELL[int(np.clip(2.35 + lit + 2.4 * up, 0, 4))]
                        c.set(x, y, colour, glow=True, alpha=alpha * (.8 if s > 9.5 else 1) + 30 * (m[1] < 10))  # the feet stand on bright grass
            f.box(bone, m, size, {}, draw=skin, turn=degrees(own @ spin), grow=grow)


def worm(name, parent, middle, r, n=5, turn=(0, 0, 0), arc=190, first=0, last=5, thick=.35):
    """A half ring of starlight on a bone of its own, open to its -y side before the turn. `first`, `last`: its colours."""
    f.bone(name, parent, middle, turn)
    at = lambda k: np.array(middle, float) + matrix((0, 0, arc * (.5 - k / n))) @ np.array([0, r, 0])
    for k in range(n):
        colour = STAR[round(first + k * (last - first) / (n - 1))]
        f.beam(name, at(k), at(k + 1), 1, 1, {}, grow=thick - .06 * k, draw=lambda face, c: c.rect(0, 0, c.w, c.h, colour, glow=True))
    return name


worms = []


def orb(bone, middle, s, turn, lit=0., first=0, last=3, thick=.2):
    """A sphere with its worm wholly inside."""
    ball(bone, middle, s, lit)
    worms.append(worm(f'worm{len(worms)}', bone, middle, s * .35, 5, turn, first=first, last=last, thick=thick))


# ---------------------------------------------------------------- the giant
THIGH, SHIN, ANKLE = 14, 12, 5
HIP = THIGH + SHIN + ANKLE
f.bone('body')
f.bone('hips', 'body', (0, HIP, 0))
orb('hips', (0, 32, 0), 8, (0, 40, 0))
f.bone('waist', 'hips', (0, 35, 0))
orb('waist', (0, 37.8, 0), 8.6, (0, -40, 180))
f.bone('chest', 'waist', (0, 40, 0))
orb('chest', (0, 46, 0), 15.5, (0, 12, 0), first=0, last=5, thick=.45)
for s in (1, -1):
    orb('chest', (s * 7.6, 48.6, -1.6), 9, (0, s * -40, s * 90))
    orb('chest', (s * 4.7, 40, -1.6), 7, (0, s * 40, s * -90))
f.bone('neck', 'chest', (0, 52, 0))
ball('neck', (0, 54, 0), 5.6)
f.bone('head', 'neck', (0, 55, 0))
orb('head', (0, 60.6, -.5), 11.6, (0, 25, 0), lit=.5, first=0, last=1, thick=.45)


def finger(n, a, b, tip):
    """Two small spheres and a spark half sunk into the last one."""
    for m, s, turns in ((a, 2.8, ((0, 45, 0), (45, 0, 45))), (b, 2.3, ((0, 45, 0),))):
        for turn in turns:
            f.box('hand_' + n, m, (2, 2, 2), {}, turn=turn, grow=(s * .9 - 2) / 2, draw=lambda face, c: c.rect(0, 0, 2, 2, '#86beff', glow=True, alpha=165 if len(turns) == 1 else 110))
    f.box('hand_' + n, tip, (1, 1, 1), {}, turn=(20, 45, 0), grow=.15, draw=lambda face, c: c.rect(0, 0, 1, 1, '#ffffff', glow=True))


for s, n in ((1, 'r'), (-1, 'l')):
    x = s * 15.4
    f.bone('arm_' + n, 'chest', (s * 13.5, 48.5, 0), (-3, 0, s * 6))
    orb('arm_' + n, (x, 48.6, 0), 9.4, (0, s * 40, s * -90))
    orb('arm_' + n, (x, 41, 0), 6.8, (0, s * -45, s * 90))
    f.bone('fore_' + n, 'arm_' + n, (x, 38, 0), (24, 0, s * -4))
    orb('fore_' + n, (x, 35, 0), 6.4, (0, s * 45, s * -90))
    f.bone('hand_' + n, 'fore_' + n, (x, 32, 0), (-6, 0, 0))
    orb('hand_' + n, (x, 29.4, 0), 6, (0, s * -45, s * 90))
    for i, z in enumerate((-4, 0, 4)):
        low = .5 * (i == 1)
        finger(n, (x + s * .3, 25.8 - low, z), (x, 23.2 - low, z * 1.12), (x - s * .3, 21.9 - low, z * 1.15))
    finger(n, (x - s * 3, 28, -3), (x - s * 4.1, 25.9, -4), (x - s * 4.6, 24.8, -4.5))
    f.item('right' if s == 1 else 'left', 'hand_' + n, (x, 25.6, -.5), size=1.3)

for s, n in ((1, 'r'), (-1, 'l')):
    x = s * 5
    f.bone('leg_' + n, 'hips', (x, HIP, 0))
    orb('leg_' + n, (x, 26.9, 0), 7.8, (0, s * 40, s * -90))
    orb('leg_' + n, (x, 20, 0), 7, (0, s * -45, s * 90))
    f.bone('shin_' + n, 'leg_' + n, (x, ANKLE + SHIN, 0))
    orb('shin_' + n, (x, 13.4, .2), 7, (0, s * 45, s * -90))
    ball('shin_' + n, (x, 8, .2), 5)
    f.bone('foot_' + n, 'shin_' + n, (x, ANKLE, 0))
    ball('foot_' + n, (x, 2.8, .8), 5.6)
    orb('foot_' + n, (x, 2.9, -4), 5.8, (0, s * 40, 0))


class Shrunk(Form):
    def extent(self):
        """The kit measures boxes without their `grow`, which halves the small spheres."""
        pts = [(m @ [*(c['at'] - self.bones[name]['at'] + np.array(c['size']) * k - c['grow'] * (1 - 2 * np.array(k))), 1])[:3]
               for name, m in self.world().items() for c in self.bones[name]['cubes'] for k in np.ndindex(2, 2, 2)]
        return np.min(pts, 0), np.max(pts, 0)


f.__class__ = Shrunk
blow()

# ---------------------------------------------------------------- the doors: wide, high, lift, depth
DOORS = [(54, 67, 0, 4), (45, 59, 2.5, 10.5), (36, 51, 5, 17), (27, 43, 7.5, 23.5)]
f.bone('gate')
LIGHTS = [('#a2c8fc', '#1d2a80'), ('#5a86da', '#1d2476'), ('#4f66c4', '#1f1d68'), ('#6254ba', '#21185a')]


def bar(bone, middle, size, inward, light):
    """A bar of a door frame: one line of starlight that shines to all sides, and a dark blue edge outside it."""
    line, edge = light

    def draw(face, c):
        n, r, d = (np.array(v, float) for v in SIDES[face])
        for y in range(c.h):
            for x in range(c.w):
                out = face in ('front', 'back') and (r * (x + .5 - c.w / 2) + d * (y + .5 - c.h / 2)) @ inward < 0
                c.set(x, y, edge if out else line, glow=True, alpha=150 if out else 255)
    f.box(bone, middle, size, {}, draw=draw)


for i, (w, h, up, z) in enumerate(DOORS):
    d = f.bone(f'door{i}', 'gate', (0, up + h / 2, z))
    for s in (1, -1):
        bar(d, (s * (w / 2 - 1), up + h / 2, z), (2, h, 1), (-s, 0, 0), LIGHTS[i])
        if i or s > 0:  # no sill in the first one: the feet walk through it
            bar(d, (0, up + h / 2 + s * (h / 2 - 1), z), (w - 4, 2, 1), (0, -s, 0), LIGHTS[i])

# the innermost door stands ajar: a leaf of night sky, and a light that comes through the gap
w, h, up, z = DOORS[3]
w, h, high = w - 4, h - 4, up + h / 2
f.bone('leaf', 'door3', (w / 2, high, z), (0, 15, 0))


def sky(c):
    for y in range(c.h):
        c.rect(0, y, c.w, 1, ('#2a3ca4', '#243394', '#1e2a84', '#1a2374')[min(3, y * 4 // c.h)], glow=True, alpha=135)  # in one layer with the body: the game sorts only within a layer
    for x, y in ((8, 4), (15, 9), (9, 16), (17, 23), (5, 27), (12, 32)):
        c.set(x, y, '#ffffff' if y % 3 else '#b9a4ff', glow=True)
    for x, y in ((4, 10), (5, 9), (5, 10), (5, 11), (6, 10)):
        c.set(x, y, '#cfe6ff', glow=True)
    c.rect(c.w - 1, 0, 1, c.h, '#8fb4ff', glow=True)  # its free edge


f.sheet('leaf', (0, high, z), (w, h), sky)
f.bone('light', 'door3', (-w / 2, high, z + .4))


def dawn(c):
    """White along the free edge of the leaf, then fading out towards the hinge."""
    for x in range(c.w):
        k = (c.w - 1 - x) / (c.w - 1)
        c.rect(x, 0, 1, c.h, ('#ffffff', '#d4ebff', '#a8d0ff', '#7eb0fa', '#5a92f2')[min(4, int(k * 5))], glow=True, alpha=round(150 * (1 - k) ** 1.2) + 1)
    for x, y in ((6, 8), (14, 14), (10, 25), (17, 31), (4, 34)):
        c.set(x, y, '#ffffff', glow=True)


f.sheet('light', (0, high, z + .4), (w, h), dawn)


def glow(c):
    """The glow of a Worm of Star resembles an illusory door."""
    c.rect(0, 0, c.w, c.h, '#8fbcff', glow=True, alpha=140)
    c.rect(1, 1, c.w - 2, c.h - 2, '#437ff6', glow=True, alpha=45)


# free worms, each in a glow like a little door: place, radius, turn, how far it swims through the frames
FREE = [((15.6, 55.5, 10), 3.5, 200, 5), ((-10.6, 38, 9), 2.8, 20, 6), ((11.4, 17, 11), 3.2, 110, 7), ((-17, 13, 3), 3.4, 250, 6), ((-13, 55, 11), 2.6, 70, 6),
        ((6, 26, 31), 3.4, 300, 6)]
for i, (p, r, a, _) in enumerate(FREE):
    f.bone(f'free{i}', 'gate', p, (0, 0, 0))
    if i % 2 == 0:
        f.sheet(f'free{i}', np.array(p) + [0, 0, .5], (8, 13), glow)
    worm(f'spin{i}', f'free{i}', p, r, 5, (0, 40, a))

# ---------------------------------------------------------------- motion
HEAD = worms[5]
SIDE = ((1, 'r'), (-1, 'l'))


def legs(a, foot, keys=None):
    """Bend the legs so that the ankles go where `foot(side, t)` says: (ahead, up, toes up in degrees) from under the hip."""
    for s, n in SIDE:
        def bend(t, s=s):
            ahead, up, toes = foot(s, t)
            long = min(math.hypot(ahead, up - THIGH - SHIN), THIGH + SHIN - 1e-9)
            thigh = math.atan2(ahead, THIGH + SHIN - up) + math.acos((THIGH ** 2 + long ** 2 - SHIN ** 2) / (2 * THIGH * long))
            shin = math.acos((THIGH ** 2 + SHIN ** 2 - long ** 2) / (2 * THIGH * SHIN)) - math.pi
            return math.degrees(thigh), math.degrees(shin), toes - math.degrees(thigh + shin)
        for i, bone in enumerate(('leg_', 'shin_', 'foot_')):
            a.turn(bone + n, x=lambda t, i=i, bend=bend: bend(t)[i], keys=keys)


def drift(a):
    """The free worms swim through the frames, the others rock in their spheres."""
    for i, (*_, far) in enumerate(FREE):
        a.move(f'free{i}', x=wave(1.5, i * .29), y=wave(2.2, i * .37 + .2), z=wave(far, i * .17))
        a.turn(f'spin{i}', z=wave(50, i * .21), y=wave(35, i * .4))
    for i, w in enumerate(worms):
        a.turn(w, z=wave(6 if w == HEAD else 16, i * .381), y=wave(18, i * .381 + .25))


a = f.anim('idle', 6)
a.move('chest', y=wave(.35, .05)).turn('chest', x=wave(1.3)).turn('waist', y=wave(1.6, .2)).turn('neck', x=wave(1.2, .35)).turn('head', z=wave(1.5, .1), y=wave(2, .6))
for s, n in SIDE:
    a.turn('arm_' + n, x=wave(2.2, .12), z=wave(2 * s, .08)).turn('fore_' + n, x=wave(3.5, 0)).turn('hand_' + n, x=wave(5, -.12), z=wave(3 * s, -.1))
for i in range(4):  # the frames slide against each other, never below the ground
    a.move(f'door{i}', x=wave((0, .9, 1.3, 1.7)[i], .3 * i), y=wave(.5 + .35 * i, .27 * i, mid=.5 + .35 * i), z=wave(.8 + .3 * i, .2 + .23 * i))
a.turn('leaf', y=wave(4, .1)).size('light', x=wave(.03, .1, mid=.12))
drift(a)

STEP, HOLD = 10, .58  # half a step in units; the share of a cycle a foot stands
f.stride = round(2 * STEP / HOLD / 16, 2)


def walk(s, t):
    p = (t + (s < 0) * .5) % 1
    drop = 1.9 + .7 * math.cos(4 * math.pi * t)
    if p < HOLD:
        heel = max(0, (p - .42) / (HOLD - .42))
        return STEP - 2 * STEP * p / HOLD, drop + 2.4 * heel ** 1.5, -26 * heel ** 1.5
    q = (p - HOLD) / (1 - HOLD)
    toes = ease([(0, -26), (.3, -30), (.75, 14), (1, 0)])(q)
    return -STEP * math.cos(math.pi * q), drop + 2.4 * (1 - q) ** 2 + 5 * math.sin(math.pi * q) ** 1.3, toes


a = f.anim('walk', 1.4, keys=24)
a.move('hips', y=lambda t: -1.9 - .7 * math.cos(4 * math.pi * t), x=wave(.7, 0))
legs(a, walk)
a.turn('waist', y=wave(5, .25), z=wave(1.5, .5)).turn('chest', x=wave(1.2, .1, 2, -3), y=wave(4, .22)).turn('neck', x=2, y=wave(-6, .23))
for s, n in SIDE:
    p = .25 if s > 0 else .75
    a.turn('arm_' + n, x=wave(-19, p - .03)).turn('fore_' + n, x=wave(-9, p - .1, mid=5)).turn('hand_' + n, x=wave(-8, p - .18))
for i in range(4):
    a.move(f'door{i}', x=wave(.8 + .4 * i, -.08 - .07 * i), y=wave(.5, -.06 * i, 2, .5), z=wave(.8, -.1 * i, 2, (0, 6, 5, 4)[i]))  # out of reach of the hind foot

a = f.anim('air', 2.4, keys=20)
a.move('hips', y=wave(1.2, .1)).turn('hips', x=-9).turn('chest', x=wave(2, .1, mid=7)).turn('neck', x=wave(2, .3, mid=6))
a.turn('waist', y=wave(3, .2))
for s, n in SIDE:
    a.turn('arm_' + n, x=wave(4, .1, mid=20), z=wave(6 * s, .05, mid=36 * s)).turn('fore_' + n, x=wave(6, -.02, mid=4), z=wave(5 * s, -.05, mid=10 * s))
    a.turn('hand_' + n, x=wave(6, -.15, mid=-10), z=wave(9 * s, -.18, mid=16 * s))
    a.turn('leg_' + n, x=wave(5, .1 + .25 * s, mid=24 if s > 0 else -2), z=3 * s).turn('shin_' + n, x=wave(6, .25 * s, mid=-46 if s > 0 else -20))
    a.turn('foot_' + n, x=wave(5, .25 * s - .1, mid=-24))
for i in range(4):  # they trail behind like the rings of a wake
    a.move(f'door{i}', x=wave(.6 + .9 * i, -.12 * i), y=wave(1 + i, .1 - .14 * i, mid=1 + 1.6 * i), z=wave(1.5, -.2 * i, mid=6 + 2.5 * i))
    a.turn(f'door{i}', x=wave(2.5, -.12 * i, mid=-3 - 2 * i), z=wave(3 + 2 * i, -.14 * i))
for i in range(len(FREE)):
    a.move(f'free{i}', y=wave(3, i * .3, mid=-1), z=wave(5, i * .2, mid=4))

a = f.anim('attack', .5, loop=False, keys=20)
beat = lambda wind, hit, end=.0: [(0, 0), (.24, wind), (.5, hit), (.66, hit * .92), (1, end)]
lunge = lambda t: (ease(beat(-1.5, 5))(t), ease(beat(.6, 2.2))(t))


def tread(s, t):
    """The left foot steps out under the blow, the right one stays behind."""
    ahead, down = lunge(t)
    if s > 0:
        return -ahead, down, 0
    lift = ease([(0, 0), (.2, 0), (.34, 3.5), (.5, 0), (.68, 0), (.84, 2.5), (1, 0)])(t)
    return ease([(0, 0), (.22, 0), (.48, 8), (.7, 8), (1, 0)])(t) - ahead, down + lift, 3 * lift


a.move('hips', z=lambda t: -lunge(t)[0], y=lambda t: -lunge(t)[1])
legs(a, tread)
a.turn('waist', y=beat(-14, 12), x=beat(4, -5)).turn('chest', y=beat(-12, 12), x=beat(6, -7)).turn('neck', y=beat(18, -18), x=beat(-6, 8))
a.turn('arm_r', x=beat(148, 85), y=beat(0, -10), z=beat(-14, -6)).turn('fore_r', x=beat(38, -4)).turn('hand_r', x=beat(18, 14))
a.turn('arm_l', x=beat(30, -28), z=beat(-8, -42)).turn('fore_l', x=beat(16, 10))
a.turn('leaf', y=[(0, 0), (.24, -12), (.5, 88), (.7, 84), (1, 0)])
a.size('light', x=[(0, 1), (.25, .95), (.46, 1.88), (.72, 1.88), (1, 1)])  # first a slit
for i in range(4):  # the lock turns: the doors draw back, then shoot forward round the giant
    late = .02 * i
    a.move(f'door{i}', z=[(0, 0), (.24 + late, 2 + i), (.5 + late, -2 - 2.2 * i), (.68, -1.8 - 2 * i), (1, 0)], y=[(0, 0), (.5, .4 * i), (1, 0)])
    k = 1.1 - .02 * i
    a.size(f'door{i}', x=[(0, 1), (.24, .97), (.5 + late, k), (.7, k), (1, 1)], y=[(0, 1), (.5 + late, 1 + (k - 1) * .3), (1, 1)])
for i, (at, *_) in enumerate(FREE):
    a.move(f'free{i}', z=[(0, 0), (.24, 3), (.55, -10 - 2 * i), (1, 0)], x=[(0, 0), (.55, at[0] * .3), (1, 0)])

a = f.anim('appear', 1.2, loop=False, keys=24)
for i in range(4):  # a slit of light, a door, and another one in it
    t0 = .1 * i
    a.size(f'door{i}', x=[(0, .02), (t0, .02), (t0 + .3, 1.06), (t0 + .42, 1), (1, 1)], y=[(0, .1), (t0, .1), (t0 + .2, 1), (1, 1)])
    a.move(f'door{i}', z=[(0, -DOORS[i][3]), (t0 + .08, -DOORS[i][3]), (t0 + .34, 0), (1, 0)])
a.turn('leaf', y=[(0, -15), (.3, -15), (.46, 88), (.75, 88), (.97, 0), (1, 0)]).size('light', x=[(0, .9), (.3, .9), (.46, 1.88), (.75, 1.88), (.97, 1), (1, 1)])
late = lambda at: [(0, .45), (at, .45), (at + .26, 1), (1, 1)]  # the trunk is there first, then the arms, then the legs
for s, n in SIDE:
    a.turn('arm_' + n, z=[(0, -14 * s), (.6, -14 * s), (.82, 14 * s), (1, 0)], x=[(0, 20), (.6, 20), (1, 0)])
    a.size('arm_' + n, *(late(.46),) * 3).size('leg_' + n, *(late(.5),) * 3)
# it comes through the open leaf and grows on the way
a.move('body', z=[(0, 30), (.42, 30), (.95, 0), (1, 0)], y=[(0, 11), (.42, 11), (.92, 0), (1, 0)])
a.size('body', *([(0, .02), (.36, .02), (.48, .55), (.9, 1.04), (1, 1)],) * 3)
a.turn('neck', x=[(0, -24), (.6, -24), (.92, 3), (1, 0)])
for i in range(len(FREE)):
    a.size(f'free{i}', *([(0, .02), (.45 + .06 * i, .02), (.68 + .06 * i, 1), (1, 1)],) * 3)
f.export()
