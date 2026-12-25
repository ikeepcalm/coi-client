"""Death: the Feathered Serpent. Nearly black green scales as big as shields, dirty white feathers soaked with yellow oil that
break out between them, white bones where the scales are gone, a horned skull with pale fire in its sockets, one pair of broad
wings, and thin black tubes that run from the feathers into the void.

The whole serpent is one line in space (`REST`, from tail tip to skull). A pose is that line pushed about; `play` cuts it into
segments of fixed length and turns them into bone tracks, so the body can never tear."""
import math
import random

import numpy as np

from kit import Form, Mat, degrees, ease, matrix, wave

GREEN = ['#070b10', '#0b1417', '#11201f', '#192f29', '#264437', '#3d644b', '#6b9068', '#a8c08d']
WHITE = ['#3a4038', '#6b6d5e', '#a09d88', '#cfcbb5', '#e9e6d5', '#f7f5e9', '#fffef8']
OIL = ['#8f7a3a', '#bfa455', '#dfca7c', '#efe2a6']
STARK = ['#2f3a3a', '#5d6b66', '#93a096', '#c3cbbd', '#e2e7d9', '#f4f7ec', '#ffffff']
SCALE = Mat(GREEN, 'shingle', size=6, lit=.34, soft=0, edge=.5, contrast=1.2)
BELLY = Mat(['#14201d', '#253630', '#3c4f40', '#5a6b51', '#7f8c68', '#a9b088'], 'plain', lit=.5, soft=.3)
BONE = Mat(STARK, 'plain', lit=.66, soft=.15, edge=1.2, contrast=.7)
VOID = Mat(['#060b0d', '#0c1616', '#13221f', '#1b302a'], 'plain', lit=.3, edge=0)
HORN = Mat(['#0d1214', '#1b2526', '#33403c', '#566257', '#8a917a', '#c4c4a2', '#ecead0'], 'plain', lit=.4, soft=.3, edge=1.4)
FEATHER = Mat(WHITE, 'plain', soft=.3)
FIRE = ['#7fb0ae', '#b9dcd8', '#e6f7f3', '#ffffff']

def shingle(self, face, w, h, x, y, rnd):
    """Small round scales in clean flat tones, the free edges light."""
    s = self.size
    high = s - 1
    r = (y // high).astype(int)
    u, v = np.abs((x + r % 2 * (s // 2)) % s - (s - 1) / 2), y % high
    tip, corner = v == high - 1, u > s / 2 - 1
    t = np.where(v == 0, -.1, 0.) + np.where(tip & ~corner | (v == high - 2) & corner, .16, 0.) - np.where(tip & corner, .16, 0.)
    return t


Mat._shingle = shingle
f = Form('death', scale=.84, stride=2.8, tag=4.2)
SIDES = ((1, 'r'), (-1, 'l'))

# ---------------------------------------------------------------- the line of the body

hoop = lambda a, y, r: (r * math.sin(math.radians(a)), y, -r * math.cos(math.radians(a)))
UP, BACK = (0, 1, 0), (0, 0, 1)
LIFT = 3.6  # how much higher the wings stand than they were drawn
WIDE = 17.6  # radius of the lower ring; a small one lies on top of it
TAIL_END = [((46.5, 14.5, 25), (-.4, .3, -1)), ((42.4, 6.6, 28.4), (-.3, .8, -.6)), ((34.6, 3, 30), UP), ((25, 3.4, 29.6), UP), ((14.4, 4.8, 27.4), UP), ((4, 6.2, 23.4), UP)]
NAPE = [((-9, 21.4, 2.4), (0, 1, .1)), ((-7.4, 25.2, -3), (0, .8, .6)), ((-4.4, 30.2, -5.8), (0, .3, 1)), ((-1.6, 35.8, -5), BACK), ((0, 41.2, -1.6), BACK),
        ((2.8, 46.2, 1.4), BACK), ((5, 51.2, 3), (0, .1, 1)), ((3.8, 56, 2.8), (0, .4, 1)), ((.8, 59.6, .4), (0, 1, .7)), ((0, 60.4, -5), UP)]  # an S, also from the front
RINGS = [(212, 7.4, 18.8), (248, 7.6, WIDE), (284, 7.6, WIDE), (320, 7.6, WIDE), (356, 7.6, WIDE), (392, 7.6, WIDE), (428, 7.6, WIDE), (464, 7.6, WIDE), (498, 8.6, 17.2), (532, 12.4, 14.8), (565, 17.4, 12.4),
         (600, 20.6, 11)]
UPPER = [(x, y + .11 * z + 20.6, z + 2.6 * min(1, (a - 600) / 60)) for a in (640, 680, 720, 760, 800, 840, 880, 920, 950) for x, y, z in [hoop(a, 0, 10.4)]]  # it leans to the front
# (place, where its back faces, never along the line itself), from the tail tip over a wide ring and a small one to the back of the skull
REST = TAIL_END + [(hoop(a, y, r), UP) for a, y, r in RINGS] + [(p, UP) for p in UPPER] + NAPE
COILED, ROOT = len(TAIL_END), len(TAIL_END) + len(RINGS) + len(UPPER)  # the points where the coil and where the neck begin
FINE = 16  # samples between two points


def curve(points):
    """Smooth line through the points, `FINE` samples per span."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    k = (np.arange(FINE) / FINE)[:, None]
    rows = [.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.vstack([*rows, p[-2:-1]])


LINE, FACING = curve([p for p, _ in REST]), curve([d for _, d in REST])
START = ROOT * FINE
length = lambda line: np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
NECK = [length(LINE[START:]) / 9] * 9
BODY = np.array([7.6] * 13 + [8.9] * 10 + [8.4, 8.2, 8, 7.4, 6.8, 6.2, 5.8, 5.4])
BODY = [round(v, 3) for v in BODY * length(LINE[:START + 1]) / BODY.sum()]
FAT_NECK = [14, 15, 15, 16, 15, 13, 12, 11, 12]
FAT_BODY = [13] * 10 + [14] * 3 + [15] * 9 + [14, 12, 10, 9, 8, 7, 6, 5, 4]
HOLE = 17, 18  # where the lower ring lies open, to the left of its front
SPIRIT = {27: 178, 28: 178, 29: 115, 30: 115}  # the end of the tail is hardly there any more: how solid, 0..255
assert len(BODY) == len(FAT_BODY)


def march(line, start, lengths, way):
    """Joints along the line from sample `start`, each `lengths[i]` from the last one."""
    out, at, k = [line[start]], [float(start)], start
    for long in lengths:
        p = out[-1]
        while 0 <= k + way < len(line) and np.linalg.norm(line[k + way] - p) < long:
            k += way
        a = line[k]
        d = line[k + way] - a if 0 <= k + way < len(line) else a - line[k - way]
        d = d / np.linalg.norm(d)
        q = (a - p) @ d
        out.append(a + d * (-q + math.sqrt(max(0, q * q - (a - p) @ (a - p) + long * long))))  # where the line leaves the ball of that radius
        at.append(k)
    return out, at


TWIST = {}


def frames(line, up=False, level=False):
    """(lower joint, upper joint, turn matrix) of every body segment and every neck segment: +y runs to the head, +z is the back.
    The back is carried along from the root without twisting, so it can never flip over; the twist on top of that is measured
    once, on the rest line, where `FACING` says it. `up`: the back looks to the sky instead, for a line that never stands
    upright. `level`: the neck does not roll, its right side stays on the right, for a line that never runs sideways there."""
    done = []
    for lengths, way in ((BODY, -1), (NECK, 1)):
        joints, at = march(line, START, lengths, way)
        row, last, back = [], None, FACING[START]
        for i in range(len(lengths)):
            lo, hi = (joints[i + 1], joints[i]) if way < 0 else (joints[i], joints[i + 1])
            y = (hi - lo) / np.linalg.norm(hi - lo)
            if last is not None:
                axis = np.cross(last, y)
                back = back * (last @ y) + np.cross(axis, back) + axis * (axis @ back) / (1 + last @ y)
            if level and way > 0:
                back = np.cross([1, 0, 0], y)
            back = back - (back @ y) * y
            back, last = back / np.linalg.norm(back), y
            key = way, i, level
            if key not in TWIST:
                goal = FACING[int((at[i] + at[i + 1]) / 2)]
                TWIST[key] = math.atan2(np.cross(back, goal) @ y, back @ goal - (back @ y) * (goal @ y))
            c, s = math.cos(TWIST[key]), math.sin(TWIST[key])
            z = back * c + np.cross(y, back) * s
            if up:
                z = np.array([0, 1., 0]) - y[1] * y
                z /= np.linalg.norm(z)
            row.append((lo, hi, np.stack([np.cross(y, z), y, z], 1)))
        done.append(row)
    return done


# ---------------------------------------------------------------- scales, feathers, bones, tubes

dice = random.Random(915)
SIGNS = [[(2, 5), (3, 5), (4, 5), (5, 2)], [(2, 5), (3, 5), (4, 5), (5, 5), (5, 4), (3, 3)], [(3, 1), (3, 2), (3, 3), (3, 4), (3, 5)],
         [(1, 6), (2, 6), (3, 6), (4, 6), (3, 4), (4, 4), (5, 4)], [(2, 5), (3, 5), (4, 5), (4, 4), (5, 2)], [(2, 4), (3, 4), (3, 3), (5, 5), (4, 5), (2, 6)]]  # one half of each, the other is its mirror
MARK = '#7d9f7e'


def shield(size, k, broken=None):
    """The outer face of one huge scale: it stands on its corner, so its tip is the picture's lower left corner. `broken`: its
    'tip' or its 'head' has cracked away."""
    tone = dice.uniform(-.05, .05)

    def crack(c):
        for y in range(size):
            for x in range(size):
                deep = (x + size - 1 - y if broken == 'tip' else y + size - 1 - x) - (0, 2, 1, 3, 0, 1)[(x + y) // 2 % 6]
                if deep < size * .28:
                    c.set(x, y, None)
                elif deep < size * .28 + 1:
                    c.set(x, y, GREEN[7])

    def draw(face, c):
        if face == 'back' or broken:
            v, u = np.mgrid[0:c.h, 0:c.w]
            d = (c.w - 1 - u + v) / (c.w + c.h - 2)
            t = .29 + tone + .2 * d
            t = t + np.where(u + v == c.w - 1, .1, 0) - np.where(u + v < c.w - 1, .05, 0)
            t[:, 1], t[-2, :] = t[:, 1] - .07, t[-2, :] - .07
            t[:, 0], t[-1, :] = .8 + tone, .7 + tone
            t[0, 1:], t[1:, -1] = .1, .1
            c.px[:] = SCALE.ink(t, c.w, c.h)
            if size > 6:
                for x, y in SIGNS[k % len(SIGNS)]:
                    x, y = x + (size - 8) // 2, y + (size - 7) // 2
                    c.set(x, y, MARK), c.set(size - 1 - y, size - 1 - x, MARK)
            if broken:  # a flat piece: its picture is made from within
                crack(c)
                c.px[:] = c.px[:, ::-1]
        elif face in ('left', 'bottom'):
            c.rect(0, 0, c.w, c.h, GREEN[5])
            c.rim(GREEN[2], 'left right' if face == 'left' else 'top bottom')
    return draw


def around(foot, a, up, out):
    """The point beside a segment that stands on `foot`: `a` degrees round from the back to its right, `up` along it, `out` from its middle."""
    return np.array(foot) + matrix((0, a, 0)) @ np.array([0, up, out], float)


def scale(bone, foot, a, up, out, size, k, lift=10, thick=2, broken=None):
    f.box(bone, around(foot, a, up, out), (size, size, 0 if broken else thick), SCALE.but(lit=.3), draw=shield(size, k, broken),
          turn=degrees(matrix((0, a, 0)) @ matrix((-lift, 0, 0)) @ matrix((0, 0, 45))), grow=0 if broken else .02 * (k % 4))


RUNES = [['x.x', 'xxx', '.x.', 'xx.', '.x.'], ['.x.', '.xx', 'xx.', '.x.', 'x.x'], ['xxx', 'x.x', '.xx', '.x.', 'xx.'], ['x..', 'xxx', '.x.', '.xx', '..x'],
         ['.xx', 'x.x', 'xx.', '.x.', '.xx'], ['x.x', 'x.x', 'xxx', '.x.', 'xx.']]


def vane(wide, long, oil=.5, rune=None, ghost=0, lit=0., page='front'):
    """One feather, tip up in the picture: an outline with splits, barbs, a shaft, grey at the root, oil that has run along it."""
    mid = (wide - 1) / 2
    left, right = [], []
    for v in range(long):
        half = min(wide / 2, .6 + v * (.75 if wide > 3 else 1)) if v < long - 2 else max(1, wide / 2 - .5 * (v - long + 3))
        left.append(math.ceil(mid - half + .5 - 1e-6))
        right.append(math.floor(mid + half - .5 + 1e-6))
    for _ in range(1 + long // 16):  # splits
        v, n = dice.randrange(3, max(4, long - 3)), 1
        edge = left if dice.random() < .5 else right
        for k in range(n):
            if v + k < long:
                edge[v + k] += 1 if edge is left else -1
    spots = [(dice.uniform(mid - 1, mid + 1), dice.uniform(long * .15, long * .85), dice.uniform(1, wide * .4), dice.uniform(2, 2 + long * .22)) for _ in range(2) if dice.random() < oil]

    def draw(face, c):
        if face in ('front', 'back'):
            v, u = np.mgrid[0:long, 0:wide].astype(float)
            if face == 'front':
                u = wide - 1 - u
            low = np.clip((v - long * .55) / (long * .45), 0, 1)
            t = .86 + lit - .52 * low ** 1.4 - np.where(u > mid, .12, 0) - np.where(u == wide - 1, .13, 0)
            c.px[:] = FEATHER.but(soft=.12).ink(t, c.w, c.h)
            stain = np.zeros((long, wide))
            for x, y, a, b in spots:
                stain = np.maximum(stain, 1 - ((u - x) / a) ** 2 - ((v - y) / b) ** 2)
            deep = Mat(OIL, soft=0).ink(np.clip(1 - .45 * stain - .5 * low - np.where(u > mid, .15, 0), 0, 1), c.w, c.h)
            c.px[stain > 0] = deep[stain > 0]
            for y in range(2, long):
                c.set(int(mid) + (wide % 2 == 0 and face == 'back'), y, WHITE[3] if y < long * .6 else WHITE[2])
            if rune is not None and face == page:
                for j, row in enumerate(RUNES[rune % len(RUNES)]):
                    for i, s in enumerate(row):
                        if s == 'x':
                            c.set(int(mid) - 1 + i + (wide % 2 == 0 and face == 'back'), 8 + j, '#66746a')
            for y in range(long):
                for x in range(wide):
                    k = wide - 1 - x if face == 'front' else x
                    if not left[y] <= k <= right[y]:
                        c.set(x, y, None)
            for y in range(min(ghost, long)):
                c.px[y, :, 3] = np.where(c.px[y, :, 3] > 0, 90 if y < ghost * .45 else 178, 0)
        elif face in ('right', 'left'):
            c.rect(0, 0, c.w, c.h, WHITE[3])
            for y in range(long):
                if (right[y] < wide - 1) if face == 'right' else (left[y] > 0):
                    c.set(0, y, None)
                elif y < ghost:
                    c.px[y, :, 3] = 90 if y < ghost * .45 else 178
        else:
            c.rect(0, 0, c.w, c.h, None)
    return draw


def feather(bone, root, tip, wide, side=(1, 0, 0), **more):
    long = max(1, round(float(np.linalg.norm(np.subtract(tip, root)))))
    f.beam(bone, root, tip, wide, 1, FEATHER, side=side, draw=vane(wide, long, **more))


def ruff(bone, foot, up, out, angles, long, wide=4, lean=38, **more):
    """Feathers that break out round a segment, their tips to the tail and away from it."""
    ends = []
    for n, a in enumerate(angles):
        l = long - (2 if n % 2 else 0)
        r = math.radians(lean + (7 if n % 2 else 0))
        root, end = around(foot, a, up + n % 2, out), around(foot, a + dice.uniform(-5, 5), up + n % 2 - l * math.cos(r), out + l * math.sin(r))
        feather(bone, root, end, wide, side=matrix((0, a, 0)) @ np.array([1, 0, 0]), **more)
        ends.append((end - (end - root) / l, end - root))
    return ends


tubes = []


def tube(name, bone, at, way, bend, long=(9, 9, 8)):
    """A thin black tube out of a feather, fading into the void. `way`: where it goes, `bend`: degrees more at each joint."""
    at, way = np.array(at, float), np.array(way, float) / np.linalg.norm(way)
    row = []
    for i, l in enumerate(long):
        row.append(f.bone(f'{name}{i}', row[-1] if row else bone, at, (0, 0, 0) if not i else bend))

        def fade(face, c, i=i, l=l):
            for y in range(c.h):
                k = (i + 1 - y / c.h) / len(long)  # how far out, 0..1
                for x in range(c.w):
                    c.set(x, y, ('#0a0b12', '#05060a', '#141522')[(y + x) % 3], alpha=max(12, int(235 * (1 - k) ** .8)))
        thick = 1
        f.beam(row[-1], at, at + way * l, thick, thick, None, draw=fade)
        at = at + way * l
    tubes.append((row, len(tubes)))


# ---------------------------------------------------------------- body and neck

REST_BODY, REST_NECK = frames(LINE)
frames(LINE, level=True)  # measures the twist of that way too
f.bone('body', None, (0, 0, 0))


def scutes(face, c):
    """Belly: broad cross plates."""
    if face == 'front':
        c.fill(BELLY)
        for y in range(1, c.h, 4):
            c.rect(0, y, c.w, 1, '#a9b088')
            c.rect(0, y - 1, c.w, 1, '#101a18')
            c.set(0, y, '#5a6b51'), c.set(c.w - 1, y, '#5a6b51')


def shade(face, c):
    """The flank of a coil: it turns away from the light towards the ground."""
    if face in ('right', 'left'):
        for y in range(c.h):
            for k in range(2 + y % 2):
                c.set(c.w - 1 - k if face == 'right' else k, y, GREEN[0] if k < 2 else GREEN[1])


def core(bone, foot, long, wide, ends, i, lying=False, solid=255):
    """The dark body under the scales: two crossed boxes, so that its edges are cut. `ends`: how much further it runs below and
    above, so that the outer edges of two pieces meet in the bend."""
    side = max(2, round(wide * .72))

    def skin(face, c, belly=False):
        if lying:
            shade(face, c)
        if belly:
            scutes(face, c)
        c.px[..., 3] = solid
    for n, (w, d) in enumerate(((wide, side), (side, wide))[:1 + (wide > 7)]):  # the narrow one reaches less far out, so it runs on less
        lo, hi = np.array(ends) * w / wide
        f.box(bone, np.array(foot) + [0, (long + hi - lo) / 2, 0], (w, math.ceil(long + lo + hi), d), SCALE.but(lit=.42, edge=0), grow=.045 * (i % 5) + .035 * n,
              draw=lambda face, c, n=n: skin(face, c, n == 1))


def hide(bone, foot, long, wide, i, angles, broken=None):
    """The shields of one piece, in rows that run along the whole body: all tips to the tail, each over the next one."""
    size = 10 if wide > 14 else 9 if wide > 12 else 7 if wide > 9 else 5
    for n, a in enumerate(angles):
        if broken and abs(a) > 45:  # flat on the flank, with the whole of its inner side
            scale(bone, foot, -90, long * .5 + {'tip': -4.4, 'head': 4.4}[broken], wide / 2 + .5, size, i + 2 * n, lift=3, broken=broken)
        else:
            scale(bone, foot, a, long * .5, wide / 2 + .3, size - 2 * (a > 80), i + 2 * n, lift=8)


def spine(bone, foot, long, out, n=2, a=0., big=4, lit=.66):
    """Vertebrae in a row, their thorns to the back. `a`: where the back is, seen from the middle."""
    for k in range(n):
        y = long * (k + .5) / n
        f.box(bone, around(foot, a, y, out), (big, max(2, round(long / n) - 1), big), BONE.but(lit=lit), grow=.02, turn=(0, a, 0))
        f.box(bone, around(foot, a, y - .6, out + big / 2 + .8), (1, 2, 3), BONE.but(lit=lit + .2), turn=degrees(matrix((0, a, 0)) @ matrix((-24, 0, 0))))


def joint(bone, foot, long, wide):
    """A bare piece of the tail: one waisted vertebra with a thorn, the cord between them dark."""
    n = max(3, wide - 3)
    f.box(bone, np.add(foot, (0, long / 2, 0)), (n - 2, round(long + 2), n - 2), VOID)
    f.box(bone, np.add(foot, (0, long * .55, 0)), (n, 4, n), BONE, draw=lambda face, c: face not in ('top', 'bottom') and [c.rect(0, 1, c.w, 1, STARK[2]), c.rect(0, 2, c.w, 1, STARK[3])])
    f.box(bone, np.add(foot, (0, long * .4, n / 2 + 1)), (2, 3, 4), BONE.but(lit=.8), turn=(-32, 0, 0))


def rib(bone, points, lit=.84, thick=(2, 2, 1)):
    for k, (a, b) in enumerate(zip(points, points[1:])):
        f.beam(bone, a, b, thick[k], 1, BONE.but(lit=lit - .06 * k), side=(0, 1, 0), extra=1, grow=.04 * k)


def flank(bone, foot, long, wide, puff, ribs):
    """Where the lower ring lies open: a hollow in its outer side, vertebrae above it, ribs down towards the lower edge. `ribs`: (place
    along the piece, length); they lean to the tail and thin out, a short one is broken off."""
    h = wide / 2
    f.box(bone, np.add(foot, (1, long / 2, .5)), (wide - 5, round(long + 5), wide - 6), VOID, grow=puff)
    f.box(bone, np.add(foot, (3.4, long / 2, .4)), (wide - 7, round(long + 4), wide - 2), SCALE, grow=.02 + puff)
    f.box(bone, np.add(foot, (.6, long / 2, 1.6 - h)), (wide - 4, round(long + 5), 3), SCALE, grow=.1 + puff, draw=shade)
    spine(bone, foot, long, h - .9, n=len(ribs), a=-30, lit=.46)
    for place, far in ribs:
        points = []
        for share in (0, .4, .75, 1)[:3 if far < 6 else 4]:
            a, out = -40 - far * share * 7.6, h - (.6, -.2, -.1, .9)[len(points)]
            points.append(around(foot, a, long * (.5 + place * (1 - out * math.sin(math.radians(a)) / WIDE)) - .22 * far * share, out))
        rib(bone, points, lit=.5, thick=(2, 1) if far < 6 else (2, 2, 1))


def inside(face, c):
    """The spine seen from within, deep in the dark."""
    if face == 'front':
        for y in range(c.h):
            if y % 4 < 3:
                c.rect(c.w // 2 - 2, y, 4, 1, ('#52645f', '#3a4b47', '#263632')[y % 4])
                c.set(c.w // 2 - 3, y, '#111a1b'), c.set(c.w // 2 + 2, y, '#111a1b')


trunk, neck = [], []
BARE_TAIL, BARE_NECK = {25, 26}, {2, 3}
RIBS = {17: ((.32, 9), (0, 11.5), (-.32, 11)), 18: ((.22, 5), (-.2, 8.5))}


def ends(i):
    """How far piece `i` of the body must run on at its lower and its upper joint to close the outer side of the bend."""
    axes = [REST_NECK[0][2][:, 1]] + [turn[:, 1] for _, _, turn in REST_BODY] + [REST_BODY[-1][2][:, 1]]
    return [FAT_BODY[i] / 2 * math.tan(math.acos(min(1, axes[i + 1] @ axes[k])) / 2) + .3 for k in (i + 2, i)]


for i, ((lo, hi, turn), long, wide) in enumerate(zip(REST_BODY, BODY, FAT_BODY)):
    f.bone(f'at{i}', 'body', lo, degrees(turn))
    b = f.bone(f'body{i}', f'at{i}', lo)
    trunk.append(b)
    if i in HOLE:
        flank(b, lo, long, wide, .04 * (i % 2), RIBS[i])
    elif i in BARE_TAIL:
        joint(b, lo, long, wide)
    else:
        core(b, lo, long, wide, ends(i), i, lying=wide > 11, solid=SPIRIT.get(i, 255))
        if i not in SPIRIT:  # the row on the right lies inside the coils, it shows in flight
            hide(b, lo, long, wide, i, (-84, 84) if i in (10, 11, 22) else (-8, -84, 84) if 1 < i < 23 and i not in (HOLE[0] - 1, HOLE[1] + 1) else (-8, -84) if i < 23 else (0, -80, 80), broken={HOLE[0] - 1: 'tip', HOLE[1] + 1: 'head'}.get(i))

foot = REST_NECK[0][0]
f.bone('root', 'body', foot, degrees(REST_NECK[0][2]))
feet = []
for i, ((lo, hi, turn), long, wide) in enumerate(zip(REST_NECK, NECK, FAT_NECK)):
    b = f.bone(f'neck{i}', neck[-1] if neck else 'root', foot, degrees(REST_NECK[i - 1][2].T @ turn) if i else (0, 0, 0))
    neck.append(b)
    feet.append(foot)
    if i in BARE_NECK:
        h = wide / 2
        f.box(b, foot + [0, long / 2, .4], (wide // 2 - 1, round(long + 3), wide - 3), VOID, draw=inside)
        f.box(b, foot + [0, long / 2, 0], (wide - 4, round(long + 3), wide // 2), VOID, grow=.03)
        f.box(b, foot + [0, long / 2, 1.9 - h], (1, round(long + 1), 1), BONE.but(lit=.2), grow=.02 * i)  # the breastbone
        spine(b, foot, long, h - 2)
        for k, short in ((1.1, 0), (.5, 1)) if i == 3 else ((.95, 2),):
            for s, _ in SIDES:
                rib(b, [around(foot, s * a, long * k - down, out) for a, down, out in ((60, -1, h - 1.4), (95, 1.2, h - .2), (130, 4 - .3 * short, h - .4), (160 - 8 * short, 6.6 - .8 * short, h - 1.2))], lit=.74 - .05 * short)
    else:
        core(b, foot, long, wide, (1.6, 1.6), i)
        hide(b, foot, long, wide, i, (0, 80, -80))
    foot = foot + [0, long, 0]

# feathers out of the gaps: two closed ruffs round the neck, short rows along the coils
DULL = -.13
ruff(neck[7], feet[7], 5, 5, (-125, -60, 60, 125, 180), 7, wide=5, lean=24, lit=DULL)
ruff(neck[1], feet[1], 3, 7.6, (-130, -86, -43, 0, 43, 86, 130), 9, wide=7, lean=28, lit=DULL)
def tuft(i, *angles, lean=36, up=-1):
    """Two or three feathers out of the gap between the shields of the ridge and those of the flank."""
    return ruff(trunk[i], REST_BODY[i][0], BODY[i] * .5 + up, 6.4, angles, 10, wide=5, lean=lean, lit=DULL)


tuft(16, -84, -64, -42, lean=27, up=4), tuft(6, -66, -48, -30), tuft(4, -58, -38), tuft(9, -54, 44)
side, rear = [[(end, way + [0, 0, 7]) for end, way in row] for row in (tuft(12, -56, -36), tuft(20, -66, -48, -30))]  # their tubes rise
ruff(trunk[24], REST_BODY[24][0], 1, 4.6, (-90, -40, 40, 90), 8, wide=4, lean=26, lit=DULL)
tip = REST_BODY[-1][0]
f.bone('fan', trunk[-1], tip)
fan = []
for k, a in enumerate((-46, -23, 0, 23, 46)):  # the tail ends in a fan
    r = math.radians(a)
    l = 11.5 - abs(a) * .05
    root, end = tip + [math.sin(r), 2, -.6 + .3 * k], tip + [math.sin(r) * l, -math.cos(r) * l, -.6 + .3 * k]
    feather('fan', root, end, 4, ghost=7)
    fan.append((end - (end - root) / l * 2.6, end - root))

# ---------------------------------------------------------------- wings

SHOULDER = 4  # the neck bone that carries them
B = feet[SHOULDER]
f.bone('back', neck[SHOULDER], B, degrees(REST_NECK[SHOULDER][2].T))
_o = REST_NECK[SHOULDER][0]  # where that joint really is: the wings are drawn in world places and moved onto the joint
put = lambda x, y, z: B - _o + np.array([x, y + LIFT, z], float)


def coverts(face, c):
    """Three rows of short round feathers, each lying over the one below it."""
    if face not in ('front', 'back'):
        c.rect(0, 0, c.w, c.h, WHITE[3])
        if face in ('right', 'left'):
            c.rect(0, c.h - 3, c.w, 3, None)
        if face == 'bottom':
            c.rect(0, 0, c.w, c.h, None)
        return
    c.rect(0, 0, c.w, c.h - 4, WHITE[2])
    c.rect(0, c.h - 4, c.w, 4, None)
    rows = (c.h + 1) // 4
    for r in range(rows):
        end = c.h - 4 * r
        for x in range(-(r % 2) * 2 - 1, c.w, 5):
            stained = c.rnd.random() < .2
            for y in range(max(0, end - 7), end):
                for i in range(5):
                    left = end - 1 - y
                    if left == 0 and i in (0, 4):
                        continue
                    k = (4 if r else 5) - (i == 4) - (left == 0) - (y - end + 7 < 1) + (i == 1 and left > 0) * (r == 0)
                    c.set(x + i, y, OIL[min(3, k - 1)] if stained and 0 < i < 4 and left < 5 else WHITE[max(1, min(6, k - (i > 2)))])
    if c.face == 'back':
        c.px[:] = c.px[:, ::-1]


def bands(face, c):
    """The bare skin of an arm: cross folds."""
    if face not in ('top', 'bottom'):
        for y in range(c.h):
            c.rect(0, y, c.w, 1, GREEN[(4, 3, 3, 2)[y % 4]])


tips = {}
for s, n in SIDES:
    p = [(s * 4.5, 41, 5.5), (s * 17, 49.5, 10.5), (s * 29.5, 56, 8.5), (s * 38, 53, 6)]
    names = ['wing_' + n, 'fore_' + n, 'hand_' + n]
    for k, name in enumerate(names):
        f.bone(name, names[k - 1] if k else 'back', put(*p[k]))
        wide = (5, 4, 3)[k]
        f.beam(name, put(*p[k]), put(*p[k + 1]), wide, wide, SCALE.but(lit=.46), extra=1, grow=.05 * k, draw=bands)
        a, b = np.array(p[k]), np.array(p[k + 1])
        for front in (1, -1) if k else ():  # a huge scale before and behind each joint, its tip to the wing's end
            y, z = (a - b) / np.linalg.norm(b - a), np.array([0, .1, -front])
            z = z - y * (y @ z)
            z /= np.linalg.norm(z)
            f.box(name, put(*(a + (b - a) * .12 + z * (wide / 2 + .8))), (7, 7, 1), SCALE, draw=shield(7, k * 2 + (front > 0)),
                  turn=degrees(np.stack([np.cross(y, z), y, z], 1) @ matrix((-9, 0, 0)) @ matrix((0, 0, 45))))
        w, h = round(np.linalg.norm(b - a)), (13, 12, 10)[k]
        x = (b - a) / np.linalg.norm(b - a) * s
        down = -np.array([-x[1], x[0], 0])
        z = np.cross(x, -down / np.linalg.norm(down))
        m = np.stack([x, np.cross(z, x), z], 1)
        f.box(name, put(*((a + b) / 2 - m[:, 1] * h / 2)), (w, h, (3, 3, 2)[k]), FEATHER, turn=degrees(m), draw=coverts, grow=.03 * k)
    f.bone('tip_' + n, 'hand_' + n, put(s * 34.5, 54.3, 7))
    # quills: (bone, root x, root y, angle out of the vertical, length, width)
    row = [(0, 7.5, 39.5, -6, 17, 5), (0, 11, 42, -3, 20, 5), (0, 14.5, 44.5, 0, 22, 5), (1, 18, 46.5, 1, 23, 5), (1, 21.5, 48.5, 3, 24, 5), (1, 25, 50.5, 5, 25, 5), (1, 28, 52, 8, 26, 5),
           (2, 30.5, 53, 13, 26, 5), (2, 33, 53.5, 19, 25, 5), (3, 35, 53.5, 26, 23, 5), (3, 36.7, 53.1, 34, 20, 4), (3, 38, 52.9, 43, 16, 4)]
    for k, (j, x, y, a, l, w) in enumerate(row):
        r = math.radians(a)
        z = 10 - .16 * abs(x - 17) + (.55 if k % 2 else -.55)
        root = np.array([s * x, y, z])
        end = root + np.array([s * math.sin(r), -math.cos(r), .1]) * l
        feather((names + ['tip_' + n])[j], put(*root), put(*end), w, rune=k, page='front' if k % 2 else 'back', ghost=5 if k > 3 else 3, lit=.03 * (k % 2))
        tips[n, k] = put(*(end - (end - root) / l * 2.6))

# ---------------------------------------------------------------- head: built upright, looking along -z

f.bone('poise', neck[-1], foot, degrees(REST_NECK[-1][2].T))
f.bone('head', 'poise', foot, (-6, 0, 0))
at = lambda x, y, z: foot + np.array([x, y, z], float)
SKULL = BONE.but(lit=.62)


def teeth(up, gap=2):
    """A row of pointed teeth cut out of a thin box that runs from back to front."""
    def draw(face, c):
        if face in ('right', 'left'):
            for x in range(c.w):
                k = x if face == 'right' else c.w - 1 - x  # from the back
                deep = (c.h, 1)[k % 2] if k % 4 else c.h - 1
                for y in range(c.h):
                    if (y if up else c.h - 1 - y) >= deep:
                        c.set(x, y, None)
        elif face in ('front', 'back'):
            pass
    return draw


INK, HOLLOW = STARK[1], STARK[2]


def bridge(face, c):
    """The ridge from the nose to the brow: a seam in its middle, two small holes, a sign on the forehead."""
    if face == 'front':  # the upper side of the slope
        c.rect(1, 0, 1, c.h, HOLLOW)
        c.art(['i.i', 'iii', '.i.', '.i.', 'iii'], dict(i=INK), 0, 2)


def nose(face, c):
    """Two slits on the edges of the snout, leaning together towards the top."""
    if face == 'front':
        c.set(0, 0, INK), c.set(2, 0, INK)
    elif face in ('right', 'left'):
        c.rect(2 if face == 'right' else 0, 0, 1, 2, GREEN[0])


f.box('head', at(0, 1.6, -4), (9, 6, 9), SKULL)
f.box('head', at(0, .4, -13), (5, 4, 10), SKULL, turn=(4, 0, 0))
f.box('head', at(0, -.6, -17.8), (5, 3, 5), SKULL, turn=(5, 0, 0), grow=.05, draw=lambda face, c: face in ('right', 'left') and c.art(['..h.h', '.h.h.', '...h.'], dict(h=HOLLOW), 0, 0, flip=face == 'right'))
f.box('head', at(0, -.7, -20.5), (3, 3, 3), SKULL, turn=(25, 0, 0), grow=.08, draw=nose)
f.box('head', at(0, -2.4, -15), (4, 1, 13), VOID)  # the dark roof of the mouth, seen between the teeth
f.beam('head', at(0, .9, -20.2), at(0, 4.6, -7), 3, 2, SKULL.but(lit=.8), draw=bridge)
SOCKET = 28  # degrees the sockets look outwards
FLAME = dict(b=FIRE[0], c=FIRE[1], w=FIRE[2], W=FIRE[3])
sockets = {}
for s, n in SIDES:
    sockets[n] = at(s * 4.5, 1.8, -9.8)
    f.box('head', at(s * 5, 1.7, -5.6), (3, 5, 5), VOID)  # closes the skull behind the socket
    # hollow: open to the front and to the outer side
    f.box('head', sockets[n], (5, 5, 5), VOID.but(lit=.12), turn=(0, s * -SOCKET, 0), only='back top bottom ' + ('left' if s == 1 else 'right'))
    f.beam('head', at(s * 1.9, 3.9, -15), at(s * 7, 5.7, -3.4), 3, 2, SKULL.but(lit=.84), draw=lambda face, c, s=s: face == ('right' if s == 1 else 'left') and c.rect(0, 0, c.w, c.h, HOLLOW))
    f.beam('head', at(s * 8, -2.2, -.6), at(s * 2.8, -1.4, -18), 2, 2, SKULL.but(lit=.74), draw=lambda face, c, s=s: face == ('right' if s == 1 else 'left') and c.rect(0 if s == 1 else 1, 4, 1, 9, HOLLOW))
    f.beam('head', at(s * 5.6, 4.6, -4), at(s * 8, -3, .4), 3, 3, SKULL, draw=lambda face, c: face in ('right', 'left') and c.art(['...', '.h.', 'h..', 'h..', '.h.', '.h.', '...'], dict(h=INK), 0, 1))
    f.box('head', at(s * 3.2, -3.6, -13.4), (1, 3, 10), BONE.but(lit=.95), draw=teeth(True), turn=(0, s * -15, 0))
    f.beam('head', at(s * 2.2, -1.3, -18.7), at(s * 2.7, -3.6, -19.2), 2, 2, BONE.but(lit=.8))
    f.beam('head', at(s * 2.8, -3.2, -19.4), at(s * 2.7, -9.2, -17.6), 1, 1, BONE.but(lit=1))

f.bone('jaw', 'head', at(0, -2.6, -1), (-11, 0, 0))
f.box('jaw', at(0, -4.4, -17.4), (2, 2, 4), SKULL.but(lit=.6))
f.box('jaw', at(0, -4, -9), (3, 1, 15), VOID)
for s, n in SIDES:
    f.beam('jaw', at(s * 7.4, -3, 0), at(s * .6, -4.4, -18.4), 2, 3, SKULL.but(lit=.6))
    f.box('jaw', at(s * 2.2, -2.4, -14.2), (1, 2, 9), BONE.but(lit=.95), draw=teeth(False), turn=(0, s * -17, 0))
    # horns
    p = [(3.4, 3.8, -3.6), (6.2, 7, -.2), (9.6, 9, 4.4), (13.4, 10.4, 7.6), (16.8, 12.8, 8.6), (18.6, 16, 7.4)]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        w = (5, 4, 3, 2, 1)[i]
        f.beam('head', at(s * a[0], *a[1:]), at(s * b[0], *b[1:]), w, w, HORN.but(lit=.3 + .12 * i), extra=1.4, grow=.25 - .05 * i,
               draw=lambda face, c: [(c.rect(0, y, c.w, 1, HORN.ramp[1]), c.rect(0, y + 1, c.w - 1, 1, HORN.ramp[4])) for y in range(0, c.h, 3)] if face not in ('top', 'bottom') and c.w > 2 else None)


# a collar of scales behind the skull, the feather crown behind it
for k, a in enumerate((0, 40, -40, 78, -78)):
    r = math.radians(a)
    f.box('head', at(5.6 * math.sin(r), 1 + 4.4 * math.cos(r), 1.4 + 1.6 * math.cos(r)), (7, 7, 1), SCALE, draw=shield(7, k + 1), grow=.03 * k,
          turn=degrees(matrix((30, 0, 0)) @ matrix((0, 0, 180 - a)) @ matrix((0, 180, 0)) @ matrix((0, 0, 45))))
crowns = [f.bone('crown_' + n, 'head', at(0, 1, 2.4)) for n in 'mrl']
plumes = {}
for k, a in enumerate((0, 17, -17, 34, -34, 51, -51, 69, -69, 88, -88, 108, -108)):
    r, lean = math.radians(a), math.radians(40 + 4 * (k % 2))
    l = 9.5 + 9 * math.sin(abs(r)) ** 1.5 - (3 if abs(a) > 100 else 0)
    way = np.array([math.sin(r), math.cos(r) * math.cos(lean), math.sin(lean) * (.4 + .6 * abs(math.cos(r)))])
    root = np.array([0, 1, 2.6 + .3 * (k % 3)]) + way * 4
    feather(crowns[0 if abs(a) < 20 else 1 if a > 0 else 2], at(*root), at(*(root + way * l)), 5, side=(math.cos(r), -math.sin(r), 0), ghost=2, rune=k if k % 2 else None)
    plumes[a] = at(*(root + way * (l - 1.8))), way

# pale fire: a low flame deep in each socket, three thin tongues that lick back over the brow
CORE = ['.c.', '.Wb', 'bWc']
flames = []
for s, n in SIDES:
    m = matrix((0, s * -SOCKET, 0))
    pit = sockets[n] + m @ np.array([s * .3, -2.4, -.3])
    flames.append(f.bone('flame_' + n, 'head', pit, (0, s * -SOCKET, 0)))
    for axis in 'zx':
        f.sheet(flames[-1], pit + [0, 1.6, 0], (3, 3), lambda c: c.art(CORE, FLAME, glow='bcW'), axis=axis)
    for k, (x, z, high) in enumerate(((.6, -2.7, 3), (2.7, -1.6, 5), (2.9, 1.2, 4))):
        def lick(c, k=k):
            for y in range(c.h):
                c.rect(0 if y > 1 else k % 2, y, 2 if y > 1 else 1, 1, FIRE[1 if y < c.h - 2 else 2], glow=True, alpha=90 + 110 * y // c.h)
        f.sheet(flames[-1], pit + [s * x, 3.6 + high / 2, z], (2, high), lick, turn=(18, s * -45, 0), pivot=pit + [s * x, 3.6, z])

# the tubes that run from the feathers into the void
for s, n in SIDES:
    for k, way in ((3, (s * .25, -1, .5)), (7, (s * .6, -.8, .4)), (10, (s, -.35, .5))):
        tube(f'tube_{n}{k}_', {3: 'fore_', 7: 'hand_', 10: 'tip_'}[k] + n, tips[n, k], way, (-9, 0, s * 13))
    for a in (34, 88):
        end, way = plumes[s * a]
        tube(f'tube_{n}c{a}_', 'crown_' + n, end, way + np.array([0, -.1, .5]), (7, 0, s * -14))
for name, (end, way), bone in (('side', side[1], trunk[12]), ('rear', rear[1], trunk[20]), ('fan', fan[1], 'fan'), ('fans', fan[4], 'fan')):
    tube(f'tube_{name}_', bone, end, way, (14, 0, 9))

for s, n in ((1, 'right'), (-1, 'left')):
    f.bone('float_' + n, 'body', (s * 19, 31, -14))
    f.item(n, 'float_' + n, (s * 19, 31, -14), size=1.3)
f.look = {neck[6]: .3, 'head': .7}

# ---------------------------------------------------------------- motion

TAU = 2 * math.pi
_step = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))])
DOWN = np.maximum(0, _step[START] - _step)  # units from the root of the neck towards the tail tip
RISE = np.clip((_step - _step[START]) / sum(NECK), 0, 1.2)  # 0 at the root of the neck, 1 at the skull
COIL = DOWN[COILED * FINE]  # how much of the body is coiled
TAIL = np.clip((DOWN - COIL) / (DOWN[0] - COIL), 0, 1)  # 0 at the coil, 1 at the tip
FLAT = np.clip(DOWN / 16, 0, 1) * np.clip((COIL + 12 - DOWN) / 24, 0, 1)  # 1 in the coil
AWAY = LINE * [1, 0, 1] / np.maximum(1, np.linalg.norm(LINE * [1, 0, 1], axis=1))[:, None]  # out of the ring
ROUND = np.unwrap(np.arctan2(LINE[:, 0], -LINE[:, 2])) / TAU  # turns round the middle: a wave of this runs through both rings side by side
THICK = np.interp(DOWN, np.cumsum(BODY) - np.array(BODY) / 2, FAT_BODY)
bulge = lambda v: np.sin(TAU * v)


def steady(turns, rest, loop):
    """Matrices as degrees added to the turn `rest`, each written the way that lies nearest to its neighbour, starting where the
    serpent is at rest: between two keys a bone must not take the long way round."""
    rest, last, rows = np.array(rest), np.zeros(3), []
    for m in turns if loop else turns[::-1]:
        x, y, z = degrees(m)
        ways = [last + (np.array(w) - rest - last + 180) % 360 - 180 for w in ((x, y, z), (x + 180, 180 - y, z + 180))]
        last = min(ways, key=lambda w: np.abs(w - last).sum())
        rows.append(last)
    return rows if loop else rows[::-1]


def play(a, pose, keys, middle=None, level=False):
    """`pose(t)`: the line of the body. Every segment is laid on it exactly at every key. `middle`: a line far from rest about
    which the pose swings; the segments' outer bones take that way, so that the swing itself stays small."""
    home = [turn for _, _, turn in (REST_BODY if middle is None else frames(middle, True)[0])]
    shots = [frames(pose(k / keys), middle is not None, level) for k in range(keys + 1)]
    track = lambda kind, bone, rows: getattr(a, kind)(bone, *[lambda t, j=j: rows[round(t * keys)][j] for j in range(3)], keys=keys)
    for i, bone in enumerate(trunk):
        track('move', f'at{i}', [body[i][0] - REST_BODY[i][0] for body, _ in shots])
        track('turn', bone, steady([home[i].T @ body[i][2] for body, _ in shots], (0, 0, 0), a.loop))
        if middle is not None:
            a.turn(f'at{i}', *steady([home[i]], degrees(REST_BODY[i][2]), True)[0])
    track('move', 'root', [up[0][0] - REST_NECK[0][0] for _, up in shots])
    track('turn', neck[0], steady([REST_NECK[0][2].T @ up[0][2] for _, up in shots], (0, 0, 0), a.loop))
    for i in range(1, len(neck)):
        track('turn', neck[i], steady([up[i - 1][2].T @ up[i][2] for _, up in shots], degrees(REST_NECK[i - 1][2].T @ REST_NECK[i][2]), a.loop))
    track('turn', 'poise', steady([up[-1][2].T for _, up in shots], degrees(REST_NECK[-1][2].T), a.loop))


def drift(a, size, times=1, x=0.):
    """The tubes sway, the root first, each to its own beat."""
    for row, k in tubes:
        for i, bone in enumerate(row):
            a.turn(bone, x=wave(size * (.6 + .5 * i), k * .37 - .17 * i, times + k % 2, mid=x * (.4 + i)), z=wave(size * (.7 + .5 * i), k * .23 - .17 * i, times))


def burn(a, times):
    """The fire in the sockets licks and shrinks."""
    for k, bone in enumerate(flames):
        a.size(bone, x=wave(.1, .3 + .4 * k, times), y=lambda t, k=k: 1 + .16 * bulge(times * t + .37 * k) + .1 * bulge(times * 2 * t + .2), keys=32)
        a.tracks['size', bone] = [(t, 1 + x, y, z) for t, x, y, z in a.tracks['size', bone]]
        a.turn(bone, z=wave(6, .1 + .3 * k, times), keys=32)


def flap(a, n, s, wing, fore, hand, tip, keys=None):
    """(x, y, z) of each joint of a wing; y and z are written for the right wing, + y is forwards, + z is up."""
    for bone, v in (('wing_', wing), ('fore_', fore), ('hand_', hand), ('tip_', tip)):
        side = lambda fn: (lambda t: s * fn(t)) if callable(fn) else [(t, s * u) for t, u in fn] if isinstance(fn, list) else s * fn
        a.turn(bone + n, v[0], side(v[1]), side(v[2]), keys=keys)


# idle: it towers and sways like a cobra, the wings breathe, the tail fan stirs
a = f.anim('idle', 6, keys=24)


def pose(t):
    p = LINE.copy()
    p[:, 0] += 1.8 * RISE ** 1.4 * bulge(t - .16 * RISE) + 2.4 * TAIL * bulge(t - .1 - .25 * TAIL)
    p[:, 1] += .8 * RISE * bulge(2 * t) + 1.2 * TAIL ** 2 * bulge(2 * t - .2)
    p[:, 2] += 1.2 * RISE * bulge(2 * t + .2 - .3 * RISE) + 1.4 * TAIL * bulge(t + .25 - .3 * TAIL)
    return p + AWAY * (.4 * FLAT * bulge(2 * ROUND + 2 * t))[:, None]


play(a, pose, 24)
a.turn('head', x=wave(1.8, .1, 2), y=wave(6, .8), z=wave(3, .05)).turn('jaw', x=wave(2.5, .3, 2, mid=1))
for s, n in SIDES:
    flap(a, n, s, (wave(1.5, .2, 2), wave(4, .05, 2), wave(3, .1, 2)), (0, wave(3, -.08, 2), wave(2.4, -.03, 2)), (0, wave(4, -.2, 2), wave(3, -.15, 2)), (0, wave(4, -.32, 2), wave(3, -.28, 2)))
    a.turn('crown_' + n, x=wave(3, .15, 2), y=wave(3 * s, .3))
a.turn('crown_m', x=wave(3, .05, 2)).turn('fan', y=wave(9, -.5), z=wave(5, .1, 2))
drift(a, 7)
burn(a, 5)
for s, n in ((1, 'right'), (-1, 'left')):
    a.move('float_' + n, y=wave(1.1, .25 * s, 2)).turn('float_' + n, y=wave(6, .3 * s), z=wave(3, .1 * s, 2))

# walk: waves run down the coil and push it on, the neck leans into the way and swings against them
a = f.anim('walk', 1.2, keys=16)


def pose(t):
    p = LINE.copy()
    push = -2 * ROUND - t
    p += AWAY * (2.6 * FLAT * bulge(push))[:, None]
    p[:, 1] += 2.4 * FLAT * np.maximum(0, bulge(push + .25)) ** 2
    p[:, 2] += FLAT * (LINE[:, 2] * .08 + 1.5)
    p[:, 0] += 3 * np.sin(np.pi * np.clip(RISE, 0, 1)) * bulge(t - .3 * RISE) - 1.2 * np.clip(RISE, 0, 1) * bulge(t) + 4 * TAIL * bulge(t - .2 - .5 * TAIL) - 3 * np.sin(np.pi * TAIL)
    p[:, 1] += -2.4 * RISE ** 1.5 + .8 * RISE * bulge(2 * t) + 3 * TAIL ** 2 + 1.5 * TAIL ** 2 * bulge(t + .1)
    p[:, 2] += -7 * RISE ** 1.3 + 1.2 * RISE * bulge(2 * t - .2) + 6 * TAIL + 1.5 * TAIL * bulge(t + .3)
    p[:, 1] = np.maximum(p[:, 1], THICK / 2 + .4)  # nothing sinks into the ground
    return p


play(a, pose, 16)
a.turn('head', x=wave(2, .1, 2, mid=3), y=wave(-4, .02), z=wave(-3, .1))
for s, n in SIDES:
    flap(a, n, s, (-6, wave(5, .1 * s, mid=-8), wave(4, .2, 2, mid=-6)), (0, wave(4, .0, 2, mid=-6), wave(3, .1, 2)), (0, wave(5, -.1, 2, mid=-8), wave(4, 0, 2)), (0, wave(4, -.2, 2, mid=-6), 0))
a.turn('fan', y=wave(12, -.7))
drift(a, 5, x=9)

# air: the body winds along behind like a snake in water, under broad wing beats
def stream(t):
    """The flying line at time t: the neck reaches forwards, behind the wings the course swings from side to side in bends that
    run to the tail (it is walked along by its own length, so it always fits the body)."""
    s = DOWN[START::-1]
    k = np.clip(s / 34, 0, 1)
    side = 1.7 * k * k * (3 - 2 * k) * np.sin(TAU * (s / 116 - t))
    dive = -.62 * np.exp(-s / 16) - .03 + .2 * k * np.sin(TAU * (s / 116 - t + .3))
    way = np.stack([np.sin(side) * np.cos(dive), np.sin(dive), np.cos(side) * np.cos(dive)], 1)
    lift = 1.6 * math.sin(TAU * t)
    front = [(0, 24.5, 11), (0, 27.8, 6), (0, 32, .4), (0, 36.6, -4.6), (0, 41, -10), (0, 44, -16), (0, 45.4, -22.4), (0, 45, -28.6), (0, 43.8, -34.6), (0, 42, -41)]
    ahead = curve([(x, y + lift * (1 - .2 * i), z) for i, (x, y, z) in enumerate(front)])
    back = ahead[0] + np.cumsum(way * np.diff(s, prepend=0)[:, None], 0)
    return np.vstack([back[:0:-1], ahead])


a = f.anim('air', 1.2, keys=16)
play(a, stream, 16, middle=stream(0))
a.turn('head', x=wave(3, .3, mid=4))
for s, n in SIDES:
    flap(a, n, s, (wave(17, .1, mid=36), wave(24, .0, mid=-10), wave(4, .3, mid=-20)), (0, wave(10, -.13, mid=-4), wave(6, .02, mid=-6)), (0, wave(9, -.24, mid=-4), wave(8, -.05, mid=14)), (0, wave(9, -.33, mid=-3), 8))
    a.turn('crown_' + n, x=wave(5, .1, mid=16))
a.turn('crown_m', x=wave(5, .2, mid=16)).turn('fan', y=wave(14, -.2))
drift(a, 8, x=16)
for s, n in ((1, 'right'), (-1, 'left')):
    a.move('float_' + n, y=wave(1.5, .1, mid=-6), z=-12, x=-2 * s)

# attack: the neck folds back under rising wings, then all of it shoots out with open jaws, the wings thrown over the prey
def blend(line, points, share):
    return line + (points - LINE) * share


LAIR = [p for p, _ in REST[:ROOT + 1]]
BACKED = curve(LAIR + [(-8, 26.6, .4), (-5.4, 32.2, 2), (-2.4, 37.6, 5.6), (0, 42.8, 10.4), (0, 48.8, 14), (0, 55, 14.8), (0, 60.2, 12), (0, 62.6, 6.4), (0, 62.4, 0)])
STRUCK = curve(LAIR + [(-7.6, 26, -2.4), (-5, 31.4, -7), (-2, 35.6, -12.6), (0, 38, -19), (0, 39.6, -26), (0, 40, -33), (0, 39.2, -40), (0, 37.2, -46.6), (0, 34.4, -53)])
a = f.anim('attack', .5, loop=False, keys=20)
hit = lambda back, on, rest=0: ease([(0, rest), (.26, back), (.48, on), (.64, on * .9 + rest * .1), (1, rest)])
wind, lash = ease([(0, 0), (.26, 1), (.44, 0), (1, 0)]), ease([(0, 0), (.26, 0), (.48, 1), (.62, .93), (1, 0)])


def pose(t):
    p = blend(blend(LINE, BACKED, wind(t)), STRUCK, lash(t))
    p[:, 1] += 7 * TAIL ** 2 * wind(t) - 6 * TAIL ** 6 * lash(t)
    p[:, 2] += 6 * TAIL * wind(t)
    return p


play(a, pose, 20, level=True)
a.turn('jaw', x=hit(-10, -44)).turn('head', x=hit(-8, 12))
for s, n in SIDES:
    flap(a, n, s, (hit(4, 46), hit(-16, -34), hit(28, 30)), (0, hit(-8, -6), hit(14, 4)), (0, hit(-10, -2), hit(16, 8)), (0, hit(-14, 8), hit(12, 10)))
    a.turn('crown_' + n, x=hit(-22, 14), y=hit(-8 * s, 0))
a.turn('crown_m', x=hit(-18, 14))
for s, n in ((1, 'right'), (-1, 'left')):  # what it holds is thrown forward with it
    a.move('float_' + n, y=hit(5, -2), z=hit(5, -14)).turn('float_' + n, x=hit(36, -24))
for bone in flames:
    a.size(bone, x=hit(1.1, 1.25, 1), y=hit(1.2, 1.7, 1))

# appear: asleep in a heap under folded wings; the fire lights up, the neck rises, the wings open last
ASLEEP = curve(LAIR + [(-7, 25, -4), (0, 28.4, -8), (6.6, 31, -4), (6.8, 32.6, 3), (1, 33.6, 7), (-5, 34.4, 4.4), (-6.4, 35, -2), (-3, 35, -8), (0, 35, -13)])
a = f.anim('appear', 1.4, loop=False, keys=28)
low, over = ease([(0, 1), (.2, 1), (.68, 0), (1, 0)]), ease([(0, 0), (.45, 0), (.68, 1), (1, 0)])


def pose(t):
    p = LINE + (ASLEEP - LINE) * np.clip(low(t) * 1.6 - .6 * RISE, 0, 1)[:, None]  # it lifts off from the skull downwards
    p[:, 1] += 2 * RISE * over(t)
    p[:, 2] += 3 * RISE * over(t)
    return p


play(a, pose, 28)
fold = lambda shut, more, t=0.: ease([(0, shut), (.3 + t, shut), (.72 + t, more), (1, 0)])
for s, n in SIDES:
    flap(a, n, s, (0, fold(34, 10), fold(-92, 10)), (0, fold(12, 4, .04), fold(-26, 6, .04)), (0, fold(10, 4, .08), fold(-22, 8, .08)), (0, 0, fold(-26, 6, .1)))
    a.turn('crown_' + n, x=ease([(0, 40), (.5, 40), (.74, -14), (1, 0)]))
a.turn('crown_m', x=ease([(0, 40), (.45, 40), (.7, -14), (1, 0)])).turn('jaw', x=ease([(0, 9), (.5, 9), (.7, -26), (.84, -20), (1, 0)]))
for bone in flames:
    a.size(bone, *[ease([(0, .02), (.16, .02), (.3, 1), (1, 1)])] * 2)
for row, k in tubes:
    a.size(row[0], *[ease([(0, .02), (.45, .02), (.95, 1), (1, 1)])] * 3)
f.export()
