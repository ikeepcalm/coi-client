"""Door: the Door of all Doors. A tall faceless giant that is itself layers of star-doors one inside the other, with balls of light
for its head, heart and joints; the doors of its chest stand ajar. It has no legs: it hovers, and Worms of Star swim round it."""
import math

import numpy as np

from kit import Form, Mat, aim, matrix, wave

NIGHT = Mat(['#0a0b26', '#0f1236', '#161a4a', '#1f2662', '#2b367e'], 'stars', lit=.42, contrast=1.1)
DEEP = NIGHT.but(ramp=['#07081c', '#0b0d2a', '#11143a', '#191d50'], lit=.4)
LINE, PALE, VIOLET, WHITE = '#5b86dc', '#cfe9ff', '#8a76f0', '#ffffff'
STAR = ['#ffffff', '#eef9ff', '#c6e6ff', '#9fcbff', '#9a9cff', '#a680f2']  # a worm from its head to its tail
f = Form('door', scale=.92, look={'neck': .4, 'head': .6})
SIDE = ((1, 'r'), (-1, 'l'))


# ---------------------------------------------------------------- parts
def peak(w, x):
    """How far below its tip a pointed arch of width `w` ends at column x: two arcs, each round the foot of the other."""
    return round(w * (.866 - math.sqrt(max(0, 1 - (.5 + abs(x + .5 - w / 2) / w) ** 2))))


def door(c, trim=LINE, mat=NIGHT, arched=True, rows=2, stars=6, sign=False):
    """One star-door: a starry leaf in a line of light, with sunken panels."""
    w, h = c.w, c.h
    y, x = np.mgrid[0:h, 0:w]
    top = np.array([peak(w, i) if arched else 0 for i in range(w)])
    inside = y >= top[x]
    c.fill(mat, inside)
    for _ in range(stars):
        a, b = c.rnd.randrange(2, max(3, w - 2)), c.rnd.randrange(2, h - 2)
        if inside[b, a]:
            c.set(a, b, c.rnd.choice((WHITE, PALE, VIOLET)), glow=True)
    far = inside.copy()
    for n in range(4):
        pad = np.pad(far, 1)
        core = far & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        if n in (0, 3) and (n == 0 or w > 13):
            for b, a in zip(*np.nonzero(far & ~core)):
                c.set(a, b, trim if n == 0 else '#33439c', glow=n == 0)
        far = core
    if sign:  # the ring of light a door of stars turns round
        r, mx, my = w * .2, w / 2, h * .42
        for b in range(h):
            for a in range(w):
                d = math.hypot(a + .5 - mx, b + .5 - my)
                if abs(d - r) < .55 or abs(d - r * .45) < .5 or (d < r * 1.5 and d > r and min(abs(a + .5 - mx), abs(b + .5 - my)) < .6):
                    c.set(a, b, PALE if d < r * .6 else trim, glow=True)
    elif rows and w > 5:
        first = int(top[1]) + 2
        high = (h - first - 2) // rows
        for k in range(rows):
            for a in range(2, w - 2):
                for b in (first + k * high, first + (k + 1) * high - 2):
                    c.set(a, b, '#3a4bb0', glow=True)
            for b in range(first + k * high, first + (k + 1) * high - 1):
                for a in (2, w - 3):
                    c.set(a, b, '#3a4bb0', glow=True)


def ball(bone, middle, r, core=WHITE):
    """A ball of light: a small hard star in a soft shell of round discs that cross each other."""
    middle = np.array(middle, float)
    s = max(1, round(r * .8))
    for turn in ((0, 45, 0), (45, 0, 0), (0, 0, 45)):
        f.box(bone, middle, (s, s, s), {}, turn=turn, grow=.1, draw=lambda face, c: c.rect(0, 0, c.w, c.h, core, glow=True))
    n = round(r * 2)

    def shine(c):
        for y in range(n):
            for x in range(n):
                d = math.hypot(x + .5 - n / 2, y + .5 - n / 2) / (n / 2)
                if d <= 1:
                    c.set(x, y, ('#eaf7ff', '#a9d6ff', '#6fa8ff', '#5a7cf0')[min(3, int(d * 4))], glow=True, alpha=(190, 130, 84, 48)[min(3, int(d * 4))])
    for turn in ((0, 0, 0), (0, 60, 0), (0, 120, 0), (90, 0, 0)):
        f.sheet(bone, middle, (n, n), shine, turn=turn)


def worm(name, parent, middle, r, turn=(0, 0, 0), n=6, arc=200, thick=.3):
    """A Worm of Star: a bent half ring of starlight, thin towards its tail."""
    f.bone(name, parent, middle, turn)
    at = lambda k: np.array(middle, float) + matrix((0, 0, arc * (.5 - k / n))) @ np.array([0, r, 0])
    for k in range(n):
        f.beam(name, at(k), at(k + 1), 1, 1, {}, grow=thick - .5 * k / n,
               draw=lambda face, c, k=k: c.rect(0, 0, c.w, c.h, STAR[k * 5 // (n - 1)], glow=True))


# ---------------------------------------------------------------- the giant
WAIST = 27
f.bone('body')
f.bone('hips', 'body', (0, WAIST, 0))
f.bone('chest', 'hips', (0, WAIST + 3, 0))
f.bone('gate', 'body', (0, WAIST + 3, 0))

# the layers of its back, seen through and fading out below: doors of doors, each a step further away
LAYERS = [(17, 40, 27, 4.2, '#a9d4ff'), (25, 50, 21, 7.4, '#6d9bf2'), (33, 60, 14, 10.6, VIOLET)]


def layer(c, i, trim):
    door(c, trim, DEEP, rows=0, stars=12 + 9 * i, sign=i == 2)
    w, h = c.w, c.h
    for y in range(h):
        fade = min(1, (h - y) / (h * .45))
        for x in range(w):
            if c.px[y, x, 3]:
                c.px[y, x, 3] = round((250 if c.lit[y, x] else (215, 165, 120)[i]) * fade)


for i, (w, h, y, z, trim) in enumerate(LAYERS):
    f.bone(f'layer{i}', 'gate', (0, y + h / 2, z))
    f.sheet(f'layer{i}', (0, y + h / 2, z), (w, h), lambda c: layer(c, i, trim))

# the trunk: a narrow waist, then a chest with two leaves ajar and the light behind them
f.box('hips', (0, WAIST + 1, 0), (9, 6, 6), NIGHT, draw=lambda face, c: c.rim(LINE, 'top', glow=True))
f.box('chest', (0, 34, .5), (11, 6, 6), NIGHT)
f.box('chest', (0, 42, 1.6), (17, 12, 5), DEEP)


def heart(c):
    for y in range(c.h):
        for x in range(c.w):
            d = math.hypot((x + .5 - c.w / 2) / (c.w / 2), (y + .5 - c.h / 2) / (c.h / 2))
            if y >= peak(c.w, x):
                c.set(x, y, WHITE if d < .45 else '#d9f0ff' if d < .7 else '#94c8ff' if d < .95 else '#5a8cf5', glow=True)


f.bone('light', 'chest', (0, 41, -1.1))
f.sheet('light', (0, 41, -1.1), (12, 15), heart)
ball('light', (0, 41, -1.6), 4)
for s, n in SIDE:
    f.bone('leaf_' + n, 'chest', (s * 7.4, 41, -1.6), (0, s * -58, 0))

    def leaf(c, s=s):
        w = c.w * 2
        c2 = type(c)(c.face, w, c.h, c.rnd)
        door(c2, PALE, NIGHT, rows=0, stars=5)
        half = slice(0, c.w) if s > 0 else slice(c.w, w)  # the left of the picture is its right hand side
        c.px[:], c.lit[:] = c2.px[:, half], c2.lit[:, half]
        c.rect(c.w - 1 if s > 0 else 0, 1, 1, c.h - 1, PALE, glow=True)
        c.rect(c.w - 3 if s > 0 else 1, c.h // 2, 2, 3, WHITE, glow=True)
    f.sheet('leaf_' + n, (s * 3.9, 41, -1.6), (7, 16), leaf)
    f.box('chest', (s * 8, 39.5, -.9), (1, 13, 2), DEEP, draw=lambda face, c: c.rect(0, 0, c.w, c.h, LINE, glow=True))

f.bone('neck', 'chest', (0, 49, 1))
f.box('neck', (0, 49.5, 1), (4, 4, 3), NIGHT)
f.bone('head', 'neck', (0, 51, 1))
# a head of light alone, before the first door
ball('head', (0, 56.5, 0), 4.6)
worm('crown', 'head', (0, 56, 0), 7.4, (76, 0, 24), n=12, arc=320, thick=0)
f.sheet('head', (0, 59, 3), (12, 22), lambda c: door(c, PALE, NIGHT, rows=0, stars=4))

# arms: balls of light at the joints, narrow doors along the bones, a hand of light
for s, n in SIDE:
    x = s * 12.4
    f.bone('arm_' + n, 'chest', (s * 11, 45.5, 1), (-4, 0, s * 9))
    ball('arm_' + n, (s * 11.4, 45.5, 1), 3)
    for k, (w, h, out) in enumerate(((9, 15, 3), (7, 11, 4.6))):  # shoulder doors, one over the other
        f.sheet('arm_' + n, (s * (11 + out), 45.6 - k, 1), (w, h), lambda c, k=k: door(c, ('#a9d4ff', LINE)[k], NIGHT, rows=0, stars=3), axis='x', turn=(0, 0, s * 20))
    f.box('arm_' + n, (x, 38, 1), (4, 11, 4), NIGHT, draw=lambda face, c: c.w > 3 and c.h > 4 and None)
    f.bone('fore_' + n, 'arm_' + n, (x, 32, 1), (26, 0, s * -6))
    ball('fore_' + n, (x, 32, 1), 2.4)
    f.box('fore_' + n, (x, 25.5, 1), (3, 11, 3), NIGHT)
    for k in (1, -1):
        f.sheet('fore_' + n, (x + k * 2.2, 25.4, 1), (6, 12), lambda c: door(c, LINE, NIGHT, rows=0, stars=2), axis='x', turn=(0, 0, k * 6))
    f.bone('hand_' + n, 'fore_' + n, (x, 19.5, 1), (-8, 0, 0))
    ball('hand_' + n, (x, 18.4, 1), 2.4)
    glow = lambda face, c: [c.rect(0, i, c.w, 1, ('#b9e0ff', '#dcf1ff', WHITE)[min(2, i * 3 // c.h)], glow=True) for i in range(c.h)]
    f.box('hand_' + n, (x, 17.2, 1), (2, 4, 4), {}, draw=glow)
    for i, z in enumerate((-1.2, .4, 2, 3.4)):
        long = (5, 6, 5, 4)[i]
        a = np.array([x, 15.5, z + .1])
        f.beam('hand_' + n, a, a + [-s * .8, -long, (z - 1) * .32], 1, 1, {}, draw=glow, grow=-.05)
    f.beam('hand_' + n, (x - s * .8, 18, -1), (x - s * 2.2, 14.6, -2.8), 1, 1, {}, draw=glow, grow=-.05)
    f.item('right' if s == 1 else 'left', 'hand_' + n, (x, 15, -.4), size=1.3)

# below the waist: a skirt of long narrow doors, and under it the light it stands on thin air with
SKIRT = [(0, -3.2, 9, 23, 0), (4.6, -2.4, 9, 21, 45), (-4.6, -2.4, 9, 21, -45), (5.4, 1, 9, 23, 95), (-5.4, 1, 9, 23, -95), (3.4, 4, 9, 25, 150), (-3.4, 4, 9, 25, -150)]


def hanging(c, i):
    """A long door hung upside down: its pointed end is the hem."""
    up = type(c)(c.face, c.w, c.h, c.rnd)
    door(up, ('#a9d4ff', LINE)[i % 2 if i else 0], (NIGHT, DEEP)[i % 2], rows=0, stars=6)
    c.px[:], c.lit[:] = up.px[::-1], up.lit[::-1]
    c.rect(c.w // 2, 2, 1, c.h - 9, '#33439c', glow=True)


for i, (x, z, w, h, a) in enumerate(SKIRT):
    f.bone(f'skirt{i}', 'hips', (x, WAIST + 1, z), (13 if i else 9, -a, 0))
    f.sheet(f'skirt{i}', (x, WAIST + 1 - h / 2, z), (w, h), lambda c: hanging(c, i))
f.bone('stem', 'hips', (0, WAIST - 1, .6))
for y, r in ((20, 3.6), (14, 2.8), (9.4, 2.1), (6, 1.5)):
    ball('stem', (0, y, .6), r)
worm('coil0', 'stem', (0, 16.5, .6), 4.4, (78, 0, 20), n=8, arc=290)
worm('coil1', 'stem', (0, 10, .6), 3.3, (100, 0, 170), n=7, arc=280)

# free worms, each before the glow of an illusory door: place, radius, turn, how far it swims
FREE = [((18, 58, 6), 3.4, 200, 5), ((-19, 47, 2), 3, 20, 6), ((17, 18, 6), 3, 110, 6), ((-15, 14, -3), 2.6, 250, 5)]


def pane(c):
    for y in range(c.h):
        for x in range(c.w):
            if y >= peak(c.w, x):
                edge = x in (0, c.w - 1) or y in (peak(c.w, x), c.h - 1)
                c.set(x, y, '#9fcfff' if edge else '#4a72e6', glow=True, alpha=220 if edge else 60)


f.bone('swarm', 'body', (0, 34, 0))
for i, (p, r, a, _) in enumerate(FREE):
    f.bone(f'free{i}', 'swarm', p)
    f.sheet(f'free{i}', np.array(p) + [0, 0, .6], (8, 13), pane)
    worm(f'spin{i}', f'free{i}', p, r, (0, 40, a), n=5)


# ---------------------------------------------------------------- motion
def swim(a):
    for i, (*_, far) in enumerate(FREE):
        a.move(f'free{i}', x=wave(2, i * .29), y=wave(2.6, i * .37 + .2), z=wave(far, i * .23))
        a.turn(f'free{i}', y=wave(14, i * .31)).turn(f'spin{i}', z=wave(50, i * .21), y=wave(35, i * .4))
    a.turn('crown', z=wave(24, .1)).turn('coil0', z=wave(40, 0)).turn('coil1', z=wave(-46, .2))


def skirt(a, lean, sway, shift=0.):
    """`lean`: how far the doors trail behind when it moves ahead."""
    for i, (x, z, w, h, d) in enumerate(SKIRT):
        ahead = math.cos(math.radians(d))  # 1 in front, -1 behind
        a.turn(f'skirt{i}', x=wave(sway, shift + i * .19, mid=-lean * ahead), z=wave(sway * .5, i * .13))


a = f.anim('idle', 6)
a.move('hips', y=wave(1.1, 0)).turn('chest', x=wave(1.2, .1)).turn('neck', x=wave(1.4, .3)).turn('head', y=wave(4, .55), z=wave(2, .1))
for i in range(3):  # the layers slide in each other like the parts of a lock
    a.move(f'layer{i}', y=wave(.4 + .4 * i, .2 + .17 * i), z=wave(.3 + .35 * i, .4 + .2 * i))
for s, n in SIDE:
    a.turn('leaf_' + n, y=wave(8 * s, .1)).turn('arm_' + n, x=wave(3, .12), z=wave(2.4 * s, .08)).turn('fore_' + n, x=wave(4, 0)).turn('hand_' + n, x=wave(7, -.12))
a.size('light', x=wave(.04, .3, 2, 1), y=wave(.03, .3, 2, 1)).move('stem', y=wave(.6, -.1))
skirt(a, 0, 2.4)
swim(a)

f.stride = 3.2
a = f.anim('walk', 1.6, keys=16)  # it glides, leaning into the way
a.turn('hips', x=wave(1.2, 0, 1, -11)).turn('chest', x=wave(1.2, .1, 1, 3), y=wave(3, .2)).turn('neck', x=6).move('hips', y=wave(.7, .1))
skirt(a, -20, 4.5)
a.turn('stem', x=wave(4, .3, mid=-14))
for i in range(3):
    a.move(f'layer{i}', z=wave(.3, -.1 * i, mid=.5 + .8 * i), y=wave(.4, -.12 * i))
for s, n in SIDE:
    a.turn('arm_' + n, x=wave(6, .25 * s, mid=-16), z=wave(2 * s, .1, mid=5 * s)).turn('fore_' + n, x=wave(5, .25 * s - .1, mid=6)).turn('hand_' + n, x=wave(6, .25 * s - .2, mid=-10))
for i in range(len(FREE)):
    a.move(f'free{i}', z=wave(2, i * .2, mid=4))

a = f.anim('air', 2.4, keys=20)
a.turn('hips', x=wave(1.5, .1, mid=-8)).move('hips', y=wave(1, 0)).turn('chest', x=wave(2, .1, mid=6)).turn('neck', x=4)
skirt(a, -8, 7)
for s, n in SIDE:
    a.turn('arm_' + n, x=wave(4, .1, mid=14), z=wave(6 * s, .05, mid=42 * s)).turn('fore_' + n, x=wave(6, 0, mid=-4), z=wave(5 * s, -.05, mid=12 * s))
    a.turn('hand_' + n, z=wave(9 * s, -.18, mid=14 * s)).turn('leaf_' + n, y=wave(8 * s, .1, mid=-30 * s))
for i in range(3):  # the layers fan out like wings
    a.move(f'layer{i}', y=wave(.8, -.14 * i, mid=1.5 * i), z=wave(.8, -.2 * i, mid=1 + 1.6 * i)).size(f'layer{i}', x=wave(.02, -.1 * i, mid=1 + .07 * i))
a.turn('stem', x=wave(6, .2))
for i in range(len(FREE)):
    a.move(f'free{i}', y=wave(3, i * .3, mid=-1), z=wave(4, i * .2, mid=3))

a = f.anim('attack', .5, loop=False, keys=20)
beat = lambda wind, hit: [(0, 0), (.24, wind), (.48, hit), (.66, hit * .92), (1, 0)]
a.turn('hips', x=beat(5, -9), y=beat(-10, 12)).move('hips', z=beat(1.5, -5)).turn('chest', x=beat(6, -6), y=beat(-14, 14)).turn('neck', y=beat(16, -18))
a.turn('arm_r', x=beat(140, 84), y=beat(0, -8), z=beat(-10, -8)).turn('fore_r', x=beat(34, -14)).turn('hand_r', x=beat(16, 14))
a.turn('arm_l', x=beat(26, -26), z=beat(-10, -26)).turn('fore_l', x=beat(14, 8))
for s, n in SIDE:  # the doors of the chest are thrown open and the light comes out
    a.turn('leaf_' + n, y=[(0, 0), (.22, 50 * s), (.46, -62 * s), (.68, -56 * s), (1, 0)])
a.size('light', x=[(0, 1), (.24, .7), (.48, 1.25), (.68, 1.2), (1, 1)], y=[(0, 1), (.24, .9), (.48, 1.18), (.68, 1.12), (1, 1)])
a.move('light', z=[(0, 0), (.48, -1.2), (.68, -1), (1, 0)])
for i in range(3):  # the lock turns: each layer shoots up behind the one before
    t = .03 * i
    a.move(f'layer{i}', z=[(0, 0), (.24 + t, 1.5 + i), (.5 + t, -.4 * i), (.72, 0), (1, 0)], y=[(0, 0), (.24, -1), (.5 + t, 1.5 + 1.8 * i), (1, 0)])
for i, (at, *_) in enumerate(FREE):
    a.move(f'free{i}', z=[(0, 0), (.24, 3), (.55, -12 - 2 * i), (1, 0)], x=[(0, 0), (.55, -at[0] * .4), (1, 0)])
skirt_back = beat(-6, 14)
for i, (*_, d) in enumerate(SKIRT):
    a.turn(f'skirt{i}', x=[(t, v * math.cos(math.radians(d))) for t, v in skirt_back])

a = f.anim('appear', 1.3, loop=False, keys=26)
for i in (2, 1, 0):  # a slit of light grows into a door, another one in it, and out of the last one steps the giant
    t0 = .1 * (2 - i)
    a.size(f'layer{i}', x=[(0, .02), (t0, .02), (t0 + .26, 1.06), (t0 + .36, 1), (1, 1)], y=[(0, .05), (t0, .05), (t0 + .16, 1), (1, 1)])
late = lambda at: [(0, .02), (at, .02), (at + .26, 1.05), (min(1, at + .36), 1), (1, 1)]
a.size('light', *(late(.3),) * 3).size('head', *(late(.42),) * 3).size('stem', *(late(.5),) * 3)
a.size('hips', *(late(.24),) * 3).turn('neck', x=[(0, -26), (.6, -26), (.94, 3), (1, 0)])
for s, n in SIDE:
    a.size('arm_' + n, *(late(.46),) * 3).turn('arm_' + n, z=[(0, -10 * s), (.6, -10 * s), (.84, 16 * s), (1, 0)])
    a.turn('leaf_' + n, y=[(0, 58 * s), (.36, 58 * s), (.62, -40 * s), (.8, -36 * s), (1, 0)])
for i in range(len(SKIRT)):
    a.size(f'skirt{i}', y=late(.4 + .02 * i))
for i in range(len(FREE)):
    a.size(f'free{i}', *([(0, .02), (.5 + .06 * i, .02), (.72 + .06 * i, 1), (1, 1)],) * 3)
f.export()
