"""Error: a Worm of Time. One glassy worm of twelve knots, coiled upright into the face of a clock; its hands grow out of the void."""
import math

import numpy as np

from kit import Form, Mat, aim, degrees, ease, matrix, wave

GLASS = ['#6d7391', '#8f95ab', '#b0b7c2', '#cfd9d6', '#dde5dd', '#e9efe6', '#fbfdf4']     # pale pearl, grey violet in the shade
CORE = Mat(['#4a5080', '#5f6995', '#7a86ab', '#98a5bf', '#b6c2cf'], 'plain', lit=.55, edge=.6, soft=.2, contrast=.5)
SILVER = Mat(['#55585f', '#7e8184', '#a9a8a1', '#d0ccbd', '#f0ebda', '#fffbe8'], 'plain', lit=.72, soft=.1, contrast=.4)
BRONZE = Mat(['#231b11', '#3f3220', '#62502f', '#8b7444', '#b9a166', '#ecdca6'], 'metal', lit=.46, soft=.1)
LINE, LIGHT, DIM = '#8fe6f2', '#e4ffff', '#3f86b4'
SHINE = Mat([LIGHT], 'plain', glow=True, edge=0)
EDGE_LIGHT = Mat([LINE], 'plain', glow=True, edge=0)

CY, R = 30.2, 20.                                # the ring: height of its middle, radius of the worm's axis
TURN = math.tan(math.radians(15))                # half of a twelfth, at radius 1

f = Form('error', scale=.9, stride=1.22, look={'neck1': .25, 'head': .6})
f.bone('base')
f.bone('ring', 'base', (0, 8, 0))


def glass(c, x, y, tone, alpha, glow=False):
    c.set(x, y, GLASS[int(np.clip(tone, 0, .999) * len(GLASS))], glow, int(alpha))


# ---------------------------------------------------------------- the worm: round pieces of glass

def tube(bone, a, b, wide, core=None, extra=1., alpha=110, roll=0, rest=np.eye(3), dorsal=None, rim=None, dial=0):
    """A round (eight-sided) piece from a to b: two boxes, on each the middle strip of its four sides is drawn. The end rows
    are half as thick, because the next piece lies over them: the whole worm stays one smooth cord. `rest`: how the bone is
    turned, for the light from above; `dorsal`: the way its bright back looks instead. `rim`: thickness of the rows at its
    (lower, upper) end; it closes an end that is thicker than 150 with a pane. `dial`: thickness of the milky front behind the numerals."""
    a, b = np.array(a, float), np.array(b, float)
    if dorsal is None:
        m, light = matrix(aim(b - a)) @ matrix((0, roll, 0)), np.array([0, 1., 0])
    else:
        m, light, rest = matrix(aim(b - a, np.cross(b - a, dorsal))), dorsal / np.linalg.norm(dorsal), np.eye(3)
    px = 5 if wide < 5 else min((7, 10, 14), key=lambda n: abs(n - wide))      # only at these sizes the eight strips meet without a gap
    puff, strip = (wide - px) / 2, {5: 3, 7: 3, 10: 4, 14: 6}[px]
    long = max(1, round(float(np.linalg.norm(b - a)) + extra - 2 * puff))
    off = (px - strip) // 2

    for k in (0, 45):
        def draw(face, c, frame=rest @ m @ matrix((0, k, 0))):
            out = frame @ {'front': (0, 0, -1), 'back': (0, 0, 1), 'right': (1, 0, 0), 'left': (-1, 0, 0)}[face]
            up, milk = out @ light, dial and out[2] < -.9
            for y in range(c.h):
                for x in range(c.w):
                    if off <= x < off + strip:
                        if rim and y in (0, c.h - 1):
                            glass(c, x, y, .8 + .19 * up, max(rim[y == 0], dial * milk))
                        elif milk:
                            glass(c, x, y, .8, dial)
                        else:
                            glass(c, x, y, .99 if up > .92 else .56 + .3 * up, (alpha + 50 * (up > .92) * (not rim)) * (.5 if y in (0, c.h - 1) else 1), up > .92 and dorsal is not None)   # moonlight along the back
                    else:
                        c.set(x, y, None)
        lid = {} if not rim or k else {150 < rim[0]: 'bottom', 150 < rim[1]: 'top'}
        f.box(bone, (a + b) / 2, (px, long, px), {}, turn=degrees(m @ matrix((0, k, 0))), only='front back right left ' + lid.get(True, ''), grow=puff,
              draw=lambda face, c: cap(c) if face in ('top', 'bottom') else draw(face, c))
    if core:
        f.box(bone, (a + b) / 2, (core, round(float(np.linalg.norm(b - a)) + 1), core), CORE, turn=degrees(m @ matrix((0, 22, 0))), draw=strands)


def strands(face, c):
    """The light inside: one bright thread along the cord, and fine marks across it like those of a dial."""
    if face in ('front', 'back'):
        c.rect(0, 0, 1, c.h, LINE, glow=True)
        for y in range(1, c.h, 3):
            c.rect(1, y, max(0, c.w - 2), 1, DIM, glow=True)
    elif face in ('right', 'left') and c.w > 2:
        for y in range(1, c.h, 3):
            c.rect(1, y, c.w - 2, 1, '#8fb9cc', glow=True)


# ---------------------------------------------------------------- the twelve knots

NUMERALS = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def cap(c):
    """The clear pane that closes the end of a knot."""
    for y in range(c.h):
        for x in range(c.w):
            dx, dy = abs(x + .5 - c.w / 2), abs(y + .5 - c.h / 2)
            if max(dx, dy, (dx + dy) / math.sqrt(2)) < c.w / 2 - .5:
                glass(c, x, y, .7, 36)


def engraved(up):
    """One stroke of a numeral, worn bright at the end that is higher up."""
    tones = ['#d9c58c', '#b9a166', '#a08850', '#8b7444', '#776239', '#62502f', '#4d3f27']

    def draw(face, c):
        for y in range(c.h):
            for x in range(c.w):
                c.set(x, y, (tones if up else tones[::-1])[y])
    return draw


def numeral(bone, at, text, up):
    """Bronze strokes let into the glass, read from the middle of the clock outwards; they spread like its rays. Behind each
    one stands a cold light, seen as a thin line along one side: that is what can be read at night."""
    wide = {'I': 1.85, 'V': 3.3, 'X': 4.2} if 'VII' in text else {'I': 2.2, 'V': 3.7, 'X': 4.2}     # the long ones close up
    x = sum(wide[c] for c in text) / 2            # the viewer's left is +x
    y, z = .9, at[2] - 7.6
    for c in text:
        m = x - wide[c] / 2
        for s in (0,) if c == 'I' else (1, -1):
            u = m + (s * .85 if c == 'V' else 0)
            turn = (0, 0, s * (-12 if c == 'V' else 21) - math.degrees(math.atan(u / (R + y))))
            p = np.array((at[0] + u, at[1] + y, z - .06 * s))
            f.box(bone, p, (1, 7, 0), {}, draw=engraved(up), turn=turn)       # flat, so that from the side the strokes do not close into a fence
            f.box(bone, p + matrix(turn) @ (.45, .1, .17), (1, 7, 0), EDGE_LIGHT, turn=turn)
        x -= wide[c]


BROKEN = ('..ddd.d..',
          '.d.....d.',
          'd..ddd..d',
          'd.d.....d',
          '..d.a.d..',
          'd...b.d.d',
          'd..ddd..d',
          '.d.....d.',
          '..d.ddd..')
GLASSES = ('..ddddd..',                          # an hourglass, drawn in one loop
           '.d.....d.',
           '.d.....d.',
           '..d...d..',
           '...dad...',
           '..d.b.d..',
           '.d.....d.',
           '.d.....d.',
           '..ddddd..')
WHIRL = ('...dddd..',
         '.dd....d.',
         '.d..dd..d',
         'd..d..d.d',
         'd.d.a.d.d',
         'd.d.b.d.d',
         'd..d...d.',
         '.d..ddd..',
         '..d......')
TINT = {'a': LIGHT, 'b': LINE, 'd': DIM}


def cord(face, c):
    """The worm's own core, one thin thread through all the knots."""
    if face in ('front', 'back', 'top'):
        c.rect(0, 1, c.w, 1, '#66b4d6', glow=True)


FAULT = {4: ((0, 4.5, 0), (0, 0, 20)), 8: ((0, -1, -2.4), (-12, 0, -8))}   # out of step: moved, turned


def place(k):
    a = math.radians(30 * k)
    z = -2.6 + .45 * k + (1. if k == 11 else 0)
    return np.array([-math.sin(a) * R, CY + math.cos(a) * R, z])


knots, frames = [], []
for k in range(12):
    slip, twist = FAULT.get(k, ((0, 0, 0), (0, 14 if k == 11 else 0, 0)))
    at = place(k) + matrix((0, 0, 30 * k)) @ slip
    b = f.bone(f'knot{k}', 'ring', at, np.add(twist, (0, 0, 30 * k)))
    knots.append(b)
    frames.append((at, matrix(np.add(twist, (0, 0, 30 * k)))))
    up = frames[k][1].T @ (0, 1, 0)
    tube(b, at - [3, 0, 0], at + [3, 0, 0], 14.6, extra=0, alpha=52, dorsal=up + [0, 0, .01], rim=(96, 96), dial=135)       # the swelling
    for s in (1, -1):                            # and its two ends, turned with the ring
        axis = matrix((0, 0, -10 * s)) @ [s, 0, 0]
        end = at + [s * 4.6, 0, 0]
        tube(b, end - axis * 2.8, end, 12.7, extra=0, alpha=42, dorsal=up + [0, 0, .01], rim=(40, 210), dial=135)
    f.box(b, at, (10, 4, 4), CORE, turn=(22, 0, 0), draw=cord)
    art = (WHIRL, BROKEN, GLASSES)[k % 3]
    for name, y, z, axis in (('curl', -1.6, -2, 'z'), ('whirl', 2.4, 1.2, 'y')):      # time turning in the glass
        f.bone(f'{name}{k}', b, at + [0, y, z])
        f.sheet(f'{name}{k}', at + [0, y, z], (9, 9), lambda c: c.art(art, TINT, glow='abd'), axis=axis)
    if k not in (3, 4, 11):                      # the waist between two knots
        j = at + matrix((0, 0, 15)) @ [0, R / math.cos(math.radians(15)) - .6, 0] - [0, R, 0]
        side = matrix((0, 0, 15)) @ [1.4, 0, 0]
        tube(b, j - side, j + side, 7.6, extra=0, alpha=120, dorsal=up + [0, 0, .01])
    numeral(b, at, NUMERALS[k], math.cos(math.radians(30 * k)) > -.1)
for k, s in ((3, -1), (5, 1)):                   # the knot IV is torn out of the row and hangs on the stretched thread
    (p, m), (q, n) = frames[k], frames[4]
    p, q = p + m @ [s * 4.5, 0, 0], q + n @ [-s * 4.5, 0, 0]
    b = f.bone(f'link{k}', 'ring', p, aim(q - p))
    long = round(float(np.linalg.norm(q - p)))
    f.cube(b, p - [1, 0, 1], (2, long, 2), Mat([DIM, LINE, LIGHT], 'plain', glow=True, lit=.6, edge=0, soft=.1))

# ---------------------------------------------------------------- tail: behind the ring, down, and once around on the ground


def spline(pts, n=24):
    p = np.array([2 * pts[0] - pts[1], *pts, 2 * pts[-1] - pts[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for k in np.arange(n) / n:
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3))
    return np.array(out + [pts[-1]])


BEHIND = [(340, 20, 4.4), (358, 20, 8), (390, 20, 9), (425, 20, 9.6), (460, 20, 10.2), (495, 20, 11), (525, 20, 12)]
UPPER = [np.array([-math.sin(math.radians(a)) * r, CY + math.cos(math.radians(a)) * r, z]) for a, r, z in BEHIND]
GROUND = [np.array(p, float) for p in ((8, 6.5, 13), (14.5, 4.2, 4), (12.5, 3.6, -8), (0, 3.6, -15), (-12.5, 3.6, -9), (-16, 3.6, 2),
                                       (-12, 3.6, 11), (0, 3.6, 17.5), (12, 3.6, 19), (21, 3.2, 16), (28, 2.5, 10), (34, 2.6, 3))]


def wide(s):
    """Thickness along the tail, s = 0..1."""
    return float(np.interp(s, [0, .4, .5, .7, .8, .88, .94, 1], [6.4, 6.4, 6.1, 6, 5.5, 4.6, 3.6, 2]))


LONG = []                                        # lengths of the pieces, as shares of the whole
total = np.linalg.norm(np.diff(spline(UPPER + GROUND), axis=0), axis=1).sum()
s = 0
while s < total - 1:
    LONG.append(min(total - s, wide(s / total) * .5 + 3))
    s += LONG[-1]
EDGE = np.cumsum([0] + LONG) / total


def lay(upper, ground):
    """[(middle, frame, length)] of every piece of the tail along the curve."""
    line = spline(list(upper) + list(ground))
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    joint = np.stack([np.interp(EDGE * far[-1], far, line[:, i]) for i in range(3)], 1)
    out, side = [], np.array([0, 1., 0])
    for i, (a, b) in enumerate(zip(joint, joint[1:])):
        m = matrix(aim(b - a, side))
        side = m[:, 0]
        out.append(((a + b) / 2, m @ matrix((0, ROLL[i], 0)), float(np.linalg.norm(b - a))))
    return out


def tau(x):
    return math.sin(math.tau * x)


CREEP = 5.4


def creep(i, p, t):
    late = .36 * (p[2] + 12) / 28
    x = (t - late) % 1
    z = CREEP * (1 - 4 * x if x < .5 else 4 * x - 3)     # forward in the air, back on the ground
    soft = CREEP * math.cos(math.tau * x)
    share = min(1, i / 1.5)
    return p + np.array([0, 2. * max(0, tau(x)) * share, (.6 * z + .4 * soft) * (.5 + .5 * share)])


def screw(i, p, t):
    if i == 0:
        return p + np.array([-3, 1, 3])
    n = i - 1
    r, ang = min(11, 6 + 2 * n) * (1 if n < 8 else 1 - (n - 7) * .14), math.tau * (.1 + n * .17) + .75 * tau(t - .07 * n)
    return np.array([r * math.cos(ang), 11 - n * .2 + r * .7 * math.sin(ang), 13 + 3 * n])


# every piece is rolled about its own axis so that in no pose its turns come near the gimbal lock
ROLL = [0] * len(LONG)
FRAMES = [lay(UPPER, GROUND)] + [lay(UPPER, [move(i, p, t / 16) for i, p in enumerate(GROUND)]) for move in (creep, screw) for t in range(16)]
ROLL = [min(range(0, 180, 5), key=lambda r: max(abs((pose[i][1] @ matrix((0, r, 0)))[2, 0]) for pose in FRAMES)) for i in range(len(LONG))]
REST = lay(UPPER, GROUND)
tail = []
for i, (p, m, n) in enumerate(REST):
    b = f.bone(f'tail{i}', 'base', p, degrees(m))
    tail.append(b)
    w = wide((EDGE[i] + EDGE[i + 1]) / 2)
    if w > 2.9:
        tube(b, p - [0, n / 2, 0], p + [0, n / 2, 0], w, core=max(1, round(w - 4)), roll=-ROLL[i], rest=m)
    else:
        f.box(b, p, (2, round(n + 1.4), 2), {}, draw=lambda face, c: [glass(c, x, y, .8, 170) for x in range(c.w) for y in range(c.h)])

# ---------------------------------------------------------------- neck and head

NECK = [np.array(p, float) for p in ((4.4, 51.6, -2.6), (6.6, 57.2, -1), (6.4, 62.2, -2), (4, 65.4, -6.2), (.8, 65, -11.6))]
f.bone('neck0', 'ring', NECK[0])
f.bone('neck1', 'neck0', NECK[1])
f.bone('neck2', 'neck1', NECK[2])
CURVE = np.array([1, 57, -11.])                  # what the neck bends round: its back looks away from there
for i, (a, b) in enumerate(zip(NECK, NECK[1:])):
    tube(f'neck{min(i, 2)}', a, b, (7.4, 8.6, 9.6, 10.6)[i], core=4, alpha=125, dorsal=(a + b) / 2 - CURVE)
h = NECK[4]
f.bone('head', 'neck2', h, (-5, 5, 0))
tube('head', h + [0, 0, 1], h - [0, 0, 3.4], 12, core=4, alpha=125, dorsal=np.array([0, 1., 0]))
tube('head', h - [0, 0, 2.8], h - [0, 0, 9], 13.6, core=5, alpha=125, dorsal=np.array([0, 1., 0]))


def spiral(pitch, arm, far, tones, glow, dark=None):
    """A spiral like the one in the pathway's sign, bright in the middle."""
    def draw(c):
        for y in range(c.h):
            for x in range(c.w):
                dx, dy = x + .5 - c.w / 2, y + .5 - c.h / 2
                r = math.hypot(dx, dy)
                if r > far:
                    continue
                if (math.atan2(dy, dx) / math.tau - r / pitch) % 1 < arm:
                    c.set(x, y, tones[min(len(tones) - 1, int(r / far * len(tones)))], glow=glow)
                elif dark:
                    c.set(x, y, dark, alpha=int(190 * (1 - r / far) ** .8))
    return draw


def flap(widths, up, tones=(.74,), inside=('#3b4a78', '#4f86ac', '#8fc7d6')):
    """A piece of a lip, narrower from row to row (the front is at the lower edge); eight of them close the head like a bud,
    and leave a narrow seam between each two."""
    def draw(face, c):
        for y in range(c.h):
            n = widths[y] if face in ('top', 'bottom') else widths[-1]
            first = (c.w - n) // 2
            for x in range(c.w):
                if not first <= x < first + n or face in ('right', 'left', 'back'):
                    c.set(x, y, None)
                elif face == 'bottom':
                    c.set(x, y, inside[y * 3 // c.h], alpha=170)
                else:
                    glass(c, x, y, tones[y * len(tones) // c.h] + .12 * up - .22 * (n < 6 and x in (first, first + n - 1)), 190)
    return draw


def gorge(tones):
    """An eight-sided plug; `tones`: from back to front, the last one paints the front itself."""
    def draw(face, c):
        for y in range(c.h):
            for x in range(c.w):
                dx, dy = abs(x + .5 - c.w / 2), abs(y + .5 - c.h / 2)
                side = {'top': dx, 'bottom': dx, 'right': dy, 'left': dy}.get(face)
                if face == 'back' or (dx + dy > c.w * .7 if side is None else side > c.h * .207 if face in ('right', 'left') else side > c.w * .207):
                    c.set(x, y, None)
                else:
                    c.set(x, y, tones[-1] if face == 'front' else tones[(y if face in ('top', 'bottom') else x) * (len(tones) - 1) // 2], glow=face == 'front')
    return draw


def throat(c):
    """The open mouth: a round dark throat with a bright spiral."""
    for y in range(c.h):
        for x in range(c.w):
            if math.hypot(x + .5 - c.w / 2, y + .5 - c.h / 2) < c.w / 2:
                c.set(x, y, '#1a1f45')
    c.art(GULLET, dict(TINT, c='#66bfd8', d='#2c5f94'), glow='abcd')


GULLET = ('...dddd..',
          '..d....d.',
          '.d.ccc..d',
          'd.c...c.d',
          'd.c.ab..d',
          'd.c.a..d.',
          'd..cccc..',
          '.d.......',
          '..ddd....')
f.bone('mouth', 'head', h - [0, 0, 8.4])
for roll in (0, 45):                             # what shows dimly through the seams of the closed lips
    f.box('mouth', h - [0, 0, 9.6], (10, 10, 2), {}, draw=gorge(['#7a86ab', '#4c5580', '#2b587e']), turn=(0, 0, roll))
f.bone('gullet', 'mouth', h - [0, 0, 11])        # as good as gone until it strikes
f.sheet('gullet', h - [0, 0, 11], (9, 9), throat)
for i in range(8):
    a = matrix((0, 0, 45 * i))
    long = [5, 5, 4, 4, 4, 4, 4, 5][i]
    at = h + a @ [0, 5.6, 0] - [0, 0, 8.4]
    b = f.bone(f'lip{i}', 'mouth', at, degrees(a @ matrix((-17, 0, 0))))
    f.box(b, at + [0, 1, .8 - long / 2], (6, 1, long), {}, draw=flap((6,) * long, a[1, 1]))
    tip = at + [0, .9, .8 - long]
    f.bone(f'tip{i}', b, tip, (-28, 0, 0))
    f.box(f'tip{i}', tip + [0, 0, -1.4], (6, 1, 3), {}, draw=flap((4, 4, 3), a[1, 1]))
    f.bone(f'end{i}', f'tip{i}', tip + [0, 0, -2.8], (-35, 0, 0))
    f.box(f'end{i}', tip + [0, 0, -4.2], (6, 1, 3), {}, draw=flap((2, 2, 1), a[1, 1], (.74, .7, .62), ('#6f9fbc', '#4f86ac', '#4a6c94')))

# ---------------------------------------------------------------- the hands, out of nothing

MID = np.array([0, CY, 0.])
FRONT = {'hour': -9.8, 'minute': -12.4}
f.bone('void', 'ring', MID + [0, 0, -8.4])
f.sheet('void', MID + [0, 0, -8.4], (15, 15), spiral(4.7, .27, 7.4, ['#ffffff', '#d8ffff', '#a4dfe9', '#6fa9c6', '#48769c'], True, dark='#0c1028'))


def silver(face, c):
    """Old silver, all light in front, bronze on its edges."""
    for y in range(c.h):
        c.rect(0, y, c.w, 1, ('#fffbe8', '#f0ebda', '#d0ccbd')[min(2, y * 3 // c.h)] if face in ('front', 'back') else '#8b7444')


def born(face, c):
    """The root of a hand thins out into nothing."""
    for y in range(c.h):
        c.rect(0, y, c.w, 1, '#d0ccbd', alpha=210 - 190 * y // (c.h - 1))


def part(name, r, size, turn=None, **more):
    f.box(name, MID + [0, r, FRONT[name]], size, more.pop('skin', SILVER), turn=turn, **{'draw': silver, **more})


for name, turn in (('hour', -60), ('minute', 60)):
    f.bone(name, 'ring', MID + [0, 0, FRONT[name]], (0, 0, turn))
    part(name, 2.5, (2, 4, 1), only='front back right left', draw=born)
part('hour', 5.7, (2, 4, 1), grow=-.05)          # a slim spear with a leaf for its blade
part('hour', 9, (2, 4, 1), grow=.03)
for s in (1, -1):
    for low, top, a, b in ((6.6, 9.4, .3, 1.15), (8.6, 13.6, 1.15, .1)):
        f.beam('hour', MID + [s * a, low, FRONT['hour'] + .04 * s], MID + [s * b, top, FRONT['hour'] + .04 * s], 1, 1, SILVER, draw=silver)
part('minute', 8.7, (2, 9, 1), grow=-.05)
f.ring('minute', MID + [0, 9.4, FRONT['minute']], 1.9, 8, (2, 1, 1), SILVER, grow=.02, draw=silver)
part('minute', 16.6, (1, 9, 1), grow=.12)
part('minute', 21.6, (1, 2, 1), grow=-.1)
for name, r, long in (('hour', 7.6, 11), ('minute', 11.8, 19)):   # a line of light from the root to the tip
    for s in (1, -1):
        f.box(name, MID + [0, r, FRONT[name] - .45 * s], (1, long, 1), SHINE, grow=-.27)

for s, n in ((1, 'right'), (-1, 'left')):
    f.bone('held_' + n, 'base', (s * 30, 29, -6))
    f.item(n, 'held_' + n, (s * 30, 29, -6), size=1.3)

# ---------------------------------------------------------------- motion

TICK = .001


def keyed(a, kind, bone, rows):
    """Key frames at any time, for ticks and jerks: [(t, x, y, z), ...]."""
    assert (kind, bone) not in a.tracks and bone in f.bones, bone
    a.tracks[kind, bone] = rows = [tuple(map(float, r)) for r in sorted(rows)]
    times = [round(r[0] * a.seconds, 3) for r in rows]
    assert all(s < t for s, t in zip(times, times[1:])), f'{kind} of {bone}: two keys at one time {times}'


def spin(a, bone, points, axis=2):
    """Whole turns: the last key jumps back by them within a millisecond, where nobody can see it."""
    end = points[-1][1]
    assert end % 360 == 0
    rows = [(t, *(v if i == axis else 0 for i in range(3))) for t, v in points if t < 1]
    e = TICK / a.seconds
    keyed(a, 'turn', bone, rows + [(1 - k * e, *(end * (k > 0) if i == axis else 0 for i in range(3))) for k in (2, 1, 0)])


def steady(turns, n=12):
    return [(k / n, 360 * turns * k / n) for k in range(n + 1)]


def out(k, far):
    """`far` units away from the middle of the clock, for the knot k."""
    a = math.radians(30 * k)
    return -math.sin(a) * far, math.cos(a) * far


def sway(a, keys, turn=lambda t: (0, 0, 0), move=lambda t: (0, 0, 0), ground=lambda i, p, t: p):
    """Turns and moves the ring about its lowest point and lays the tail anew, so that the two never part.
    ground(i, p, t): where the i-th point of GROUND lies."""
    a.turn('ring', *(lambda t, q=q: turn(t)[q] for q in range(3)), keys=keys)
    a.move('ring', *(lambda t, q=q: move(t)[q] for q in range(3)), keys=keys)
    foot = f.bones['ring']['at']
    turned = np.array([degrees(m) for _, m, _ in REST])
    rows, last = [], turned
    for k in range(keys + 1):
        t = k / keys
        m = matrix(turn(t))
        now = lay([m @ (p - foot) + foot + move(t) for p in UPPER], [np.array(ground(i, p, t), float) for i, p in enumerate(GROUND)])
        new = np.array([degrees(m) for _, m, _ in now])
        ways = [last + (w - last + 180) % 360 - 180 for w in (new, new * [1, -1, 1] + 180)]
        last = np.where((np.abs(ways[0] - last).sum(1) <= np.abs(ways[1] - last).sum(1))[:, None], *ways)
        rows.append([(t, *(last[i] - turned[i]), *(now[i][0] - REST[i][0]), now[i][2] / REST[i][2]) for i in range(len(tail))])
    for i, b in enumerate(tail):
        track = [r[i] for r in rows]
        if a.loop and max(abs(u - v) for u, v in zip(track[0][1:4], track[-1][1:4])) > .01:
            e = TICK / a.seconds                 # the same turn written in another way: change over where nobody can see it
            track = track[:-1] + [(1 - 2 * e, *track[-1][1:]), (1 - e, *track[-1][1:]), (1, *track[0][1:])]
        keyed(a, 'turn', b, [r[:4] for r in track])
        keyed(a, 'move', b, [(r[0], *r[4:7]) for r in track])
        if max(abs(r[7] - 1) for r in track) > .04:
            keyed(a, 'size', b, [(r[0], 1, r[7], 1) for r in track])


def follow(a, far, near=lambda t, k: 0):
    """Moves every knot `far(t, k)` units out of the ring and `near(t, k)` to the back; the thread and the neck go with them."""
    for bone, k in [*zip(knots, range(12)), ('link3', 3), ('link5', 5), ('neck0', 0)]:
        a.move(bone, *(lambda t, k=k, q=q: (*out(k, far(t, k)), near(t, k))[q] for q in range(3)))


def bump(t, at, before, after):
    """0, up to 1 at `at`, and back."""
    if at - before < t < at + after:
        x = (t - at) / (before if t < at else after)
        return (1 + math.cos(math.pi * x)) / 2
    return 0.


# ---- idle: twelve seconds. The hour hand steps from knot to knot, and the knot it reaches swells
a = f.anim('idle', 12, keys=24)
sway(a, 24, lambda t: (1.6 * tau(3 * t), 1.5 * tau(t), .8 * tau(2 * t + .2)), lambda t: (0, .35 * tau(3 * t + .25), 0),
     lambda i, p, t: p + ([0, 0, 0] if i < 8 else np.array([1.1 * tau(2 * t - i * .08), .5 * max(0, i - 10) * (1 + tau(3 * t - i * .1)) / 2, 1.3 * tau(2 * t - i * .08 + .25)]) * (i - 7) / 3))
hour = []
for i in range(12):
    t, v = i / 12, 30 * i
    if i == 6:                                   # it slips back a step and has to do it again
        hour += [(t, v), (t + .012, v - 32), (t + .022, v - 30), (t + .042, v - 30), (t + .052, v + 33), (t + .062, v + 30)]
    else:
        hour += [(t, v), (t + .01, v + 33), (t + .02, v + 30)]
spin(a, 'hour', hour + [(1, 360)])
minute = [(k / 48, 30 * k) for k in range(26)] + [(.531, 720), (.541, 750), (.552, 720), (.562, 748), (.573, 690), (.60, 690), (.625, 780)]
spin(a, 'minute', minute + [(k / 48, 780 + (k - 30) * 36.67) for k in range(32, 48, 2)] + [(1, 1440)])
spin(a, 'void', steady(-2))
a.size('gullet', .001, .001, .001)
for k, b in enumerate(knots):
    spin(a, f'curl{k}', steady(3 if k in FAULT else -4))      # in the knots out of step time runs backwards
    spin(a, f'whirl{k}', steady(3 if k in FAULT else -4))
    hit = ((k - 11) % 12) / 12 + .012
    times = sorted({*(i / 24 for i in range(25)), *(hit + d for d in (-.012, 0, .02, .05) if 0 < hit + d < 1)})
    push = (lambda t: -4.5 * (.19 < t < .25 or .27 < t < .46)) if k == 4 else lambda t: 0   # for a moment it is where it belongs
    if k == 4:
        times = sorted({*times, *(e + d for e in (.19, .25, .27, .46) for d in (-.004, .004))})
    beat = lambda t: .45 * tau(3 * t - k / 12) + 1.5 * bump(t, hit, .012, .06) + push(t)
    keyed(a, 'move', b, [(t, *out(k, beat(t)), 0) for t in times])
    keyed(a, 'size', b, [(t, *[1 + .07 * bump(t, hit, .012, .06)] * 3) for t in sorted({0, max(0, hit - .02), hit, hit + .02, hit + .06, 1})])
spin(a, knots[8], [(0, 0), (.3, 0), (.32, -100), (.33, -90), (.36, -90), (.38, -190), (.39, -180), (.45, -180), (.455, -150), (.465, -180), (.5, -180), (.52, -280), (.53, -270),
                   (.55, -270), (.57, -370), (.58, -360), (.7, -360), (1, -360)], axis=0)
keyed(a, 'turn', knots[4], [(t, *v) for t, *v in ((0, 0, 0, 0), (.186, 0, 0, 0), (.194, 0, 0, -20), (.246, 0, 0, -20), (.254, 0, 0, 0), (.266, 0, 0, 0), (.274, 0, 0, -20),
                                                 (.456, 0, 0, -20), (.464, 0, 0, 6), (.475, 0, 0, 0), (1, 0, 0, 0))])
for b in ('link3', 'link5'):                     # in its place the thread is not stretched
    keyed(a, 'size', b, [(t, 1, v, 1) for t, v in ((0, 1), (.186, 1), (.194, .2), (.246, .2), (.254, 1), (.266, 1), (.274, .2), (.456, .2), (.464, 1), (1, 1))])
a.turn('neck0', x=wave(2, .1, 3), z=wave(2.5, 0, 2)).turn('neck1', x=wave(2.5, 0, 3), y=wave(4, .1)).turn('neck2', x=wave(2, -.1, 3), y=wave(5, .05))
a.turn('head', x=lambda t: 4 * tau(2 * t - .1) + 2 * tau(3 * t - .2), y=lambda t: 11 * tau(t) + 5 * tau(3 * t), z=wave(5, .3))
for i in range(8):                               # it tastes the air
    a.turn(f'lip{i}', x=wave(2, i / 8, 3)).turn(f'tip{i}', x=lambda t, i=i: 3 * tau(3 * t + i / 8) + 24 * bump(t, .52, .05, .09) + 16 * bump(t, .7, .04, .06), keys=48)
for s, n in ((1, 'right'), (-1, 'left')):
    a.move('held_' + n, y=wave(.9, .25 * s, 3))

# ---- walk: it creeps; the front of the coil reaches out, then the rest is drawn after it, and the wave runs up into the clock
a = f.anim('walk', 1, keys=16)
sway(a, 16, lambda t: (4.5 * tau(t + .1) - 3, 3 * tau(t), 1.5 * tau(t + .3)), lambda t: (0, 1.1 * tau(t - .1) + .6, 2.2 * math.cos(math.tau * (t - .2))), creep)
follow(a, lambda t, k: 2.5 * tau(t - k / 12), lambda t, k: 2 * tau(t - k / 12 + .25))   # one hump, running up into the head
for k, b in enumerate(knots):
    a.turn(b, x=wave(7, .1 - k / 12))
a.turn('neck0', x=wave(5, -.15), z=wave(3, .1)).turn('neck1', x=wave(6, -.25)).turn('neck2', x=wave(6, -.35)).turn('head', x=wave(-9, -.4), y=wave(4, .1))
for i in range(8):
    a.turn(f'tip{i}', x=wave(5, i / 8))
for s, n in ((1, 'right'), (-1, 'left')):
    a.move('held_' + n, y=wave(1.2, .25 * s), z=wave(2 * s, .1))

# ---- air: the foot lets go and trails behind as a loose, swinging spring; the hands run backwards
a = f.anim('air', 1.6, keys=20)
sway(a, 20, lambda t: (-13 + 2.5 * tau(t), 0, 3 * tau(t + .2)), lambda t: (0, 3 + .8 * tau(t + .25), 1), screw)
spin(a, 'minute', steady(-2, 8))
spin(a, 'hour', steady(-1, 8))
follow(a, lambda t, k: .9 + 1.6 * tau(t - k / 12), lambda t, k: 1.5 * tau(t - k / 12 + .25))
for k, b in enumerate(knots):
    a.turn(b, x=wave(7, .1 - k / 12))
a.turn('neck0', x=wave(4, -.1, mid=-6)).turn('neck1', x=wave(5, -.2, mid=-4)).turn('neck2', x=wave(5, -.3, mid=4)).turn('head', x=wave(6, -.4, mid=14))
for i in range(8):
    a.turn(f'lip{i}', x=wave(2, i / 8, mid=2)).turn(f'tip{i}', x=wave(4, i / 8, mid=2))
for s, n in ((1, 'right'), (-1, 'left')):
    a.move('held_' + n, y=wave(1.5, .25 * s, mid=2))

# ---- attack: everything draws back, the hands race, the head is thrown forward with its mouth open
a = f.anim('attack', .5, loop=False, keys=16)
lean, shove = ease([(0, 0), (.25, 9), (.5, -15), (.68, -12), (1, 0)]), ease([(0, 0), (.25, 3), (.5, -5), (.68, -4), (1, 0)])
sway(a, 16, lambda t: (lean(t), 0, 0), lambda t: (0, 0, shove(t)), lambda i, p, t: p + np.array([0, 0, shove(t) * .3]))
spin(a, 'minute', [(0, 0), (.12, -20), (.25, 60), (.4, 480), (.55, 900), (.7, 1080), (.8, 1086), (.88, 1080), (1, 1080)])
spin(a, 'hour', [(0, 0), (.12, -10), (.25, 20), (.4, 150), (.55, 300), (.7, 366), (.8, 360), (1, 360)])
late = lambda k: .55 - .035 * k                  # from the tail to the head
follow(a, lambda t, k: 2.6 * bump(t, late(k), .14, .2))
for k, b in enumerate(knots):
    if k not in FAULT:
        a.turn(b, x=lambda t, hit=late(k): 14 * bump(t, hit, .14, .2))
a.turn('neck0', x=ease([(0, 0), (.25, 16), (.48, -20), (.68, -18), (1, 0)])).turn('neck1', x=ease([(0, 0), (.28, 20), (.52, -24), (.7, -20), (1, 0)]))
a.move('neck1', z=ease([(0, 0), (.25, .8), (.5, -1.4), (.7, -1.2), (1, 0)])).move('neck2', z=ease([(0, 0), (.25, .8), (.5, -1.8), (.7, -1.4), (1, 0)]))
a.turn('neck2', x=ease([(0, 0), (.3, 14), (.54, 8), (.7, 6), (1, 0)])).turn('head', x=ease([(0, 0), (.3, -26), (.54, 34), (.7, 28), (1, 0)]))
for i in range(8):
    a.turn(f'lip{i}', x=ease([(0, 0), (.25, -5), (.45, 34), (.68, 32), (.85, -4), (1, 0)])).turn(f'tip{i}', x=ease([(0, 0), (.25, -14), (.48, 48), (.7, 42), (.86, -8), (1, 0)])).turn(f'end{i}', x=ease([(0, 0), (.25, -6), (.5, 62), (.7, 52), (.86, -6), (1, 0)]))
spin(a, 'gullet', [(0, 0), (.3, 0), (.75, 360), (1, 360)])
keyed(a, 'size', 'gullet', [(t, v, v, v) for t, v in ((0, 1), (.3, 1), (.46, 2), (.68, 2), (.76, 1), (1, 1))])     # idle takes one away
a.turn('held_right', x=ease([(0, 0), (.25, 70), (.5, -40), (.7, -30), (1, 0)])).move('held_right', y=ease([(0, 0), (.25, 7), (.5, 0), (1, 0)]), z=ease([(0, 0), (.25, 3), (.5, -9), (.7, -7), (1, 0)]))

# ---- appear: a point of nothing, the hands, one knot after the other, then the head and the tail
a = f.anim('appear', 1.2, loop=False, keys=16)


def grows(bone, start, long, over=1.12):
    sizes = {0: .001, start - .01: .001, start: .001, start + long * .6: over, start + long: 1, 1: 1}
    keyed(a, 'size', bone, [(t, v, v, v) for t, v in sizes.items() if t >= 0])


grows('void', 0, .2, 1.4)
for name, start, turns in (('hour', .06, 1), ('minute', .1, 3)):
    grows(name, start, .2)
    spin(a, name, [(k / 8, 360 * turns * ease([(0, 0), (.85, 1)])(k / 8)) for k in range(9)])
for k, b in enumerate(knots):
    start = .14 + .045 * ((k - 1) % 12)
    grows(b, start, .16)
    a.turn(b, x=ease([(start, -120), (start + .2, 8), (min(1, start + .27), 0)]))
for b in ('link3', 'link5'):
    grows(b, .36, .16, 1)
for i, b in enumerate(tail):
    start = .3 + .4 * i / len(tail)
    grows(b, start, .2, 1.05)
grows('neck0', .66, .2)
a.turn('neck0', x=ease([(.6, 50), (.86, -8), (1, 0)])).turn('neck1', x=ease([(.6, 40), (.88, -8), (1, 0)])).turn('head', x=ease([(.6, -50), (.88, 12), (1, 0)]))
for i in range(8):
    a.turn(f'tip{i}', x=ease([(.7, -30), (.88, 24), (1, 0)]))
f.export()
