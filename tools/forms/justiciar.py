"""Justiciar: the pillar of law. A colossal floating column of aged brass, engraved with rules in letters of mercury; its four
drums turn against each other in exact quarter steps like a lock, thin plates slide out of the shaft, and the lines light up
from top to bottom like a verdict being read."""
import itertools
import math
import random

import numpy as np

from kit import Form, Mat, ease, wave


class Brass(Mat):
    """Cast metal: soft clouds, brushed lines along the turn, a few dents."""

    def but(self, **change):
        m = super().but(**change)
        m.__class__ = Brass
        return m

    def _cast(self, face, w, h, x, y, rnd):
        t = .2 * self._noise(w, h, rnd, 5) + .05 * self._noise(w, h, rnd)
        if face not in ('top', 'bottom'):
            t += np.array([rnd.choice((-.05, 0, 0, .05)) for _ in range(h)])[:, None]
        for _ in range(w * h // 80):
            a, b = rnd.randrange(h), rnd.randrange(w)
            t[a, b:b + rnd.randrange(1, 4)] -= .13
            if a + 1 < h:
                t[a + 1, b] += .1
        return t


class Sunk(Mat):
    """The ground of the text: polished sheet brass, a little darker towards its upper edge, with one soft slanting sheen."""

    def tone(self, face, w, h, rnd):
        y, x = np.mgrid[0:h, 0:w]
        return np.where(abs(x + .6 * (y - h / 2) - w * .36) < 1.9, .85, .52 + .1 * y / max(h - 1, 1) + .4 * self._noise(w, h, rnd, 6))


BRASS = Brass(['#2a1c0c', '#4e3712', '#785717', '#a07626', '#c49731', '#e0b646', '#f1ce62', '#ffe694'], 'cast', soft=.35, lit=.5)
BRIGHT = BRASS.but(lit=.6)   # worn by hands and weather: corners, steps
SHADE = BRASS.but(lit=.34)
AXLE = BRASS.but(lit=.16)
TOPS = Mat(['#543c13', '#6f5218', '#84641d', '#987425'], 'plain', edge=.4, soft=.3)  # the drums' own ends: no gold ledges at the joints
FIELD = Sunk(['#64490f', '#836321', '#a07d2b', '#bd993b'], soft=0)
LIP = '#2e2110'  # the shadow under an upper edge

# mercury, light from above and the dark ground mirrored at the lower right: top, body, foot, last pixel
SILVER = ('#e9ecef', '#b6bcc4', '#8d949d', '#4b515a')
LIT = ('#ffffff', '#dfe4ea', '#a9b2bd', '#66707c')
CALM = ('#d5dade', '#a4abb4', '#7b838d', '#4b535d')  # the ring before the verdict has come down to it

# invented letters: 1 or 2 x 3 for the lines of law, 3 x 5 for the headings, 5 x 7 for the seals and the ring
SCRIPT = ['#. ## .#', '## .# #.', '.# ## #.', '#. ## #.', '.# ## .#', '## #. #.', '## .# ##', '.# #. ##', '#. .# ##', '#. #. ##', '# # #', '# . #', '# # .', '. # #']
SMALL = ['#.. ### .#. .## .#.', '.## .#. ##. .#. ##.', '#.# ### .#. .#. .##', '##. .#. .## .#. ##.', '..# .## ##. .#. .##', '#.. #.# ### ..# .##', '.#. ##. .#. .## .#.',
         '#.# #.# ### .#. ##.', '##. .## .#. ##. .##', '.#. ### .#. ##. #..', '.## ##. .#. .#. ###', '#.# .## .#. ##. #.#', '### .#. ##. .#. .##', '.#. .## ##. #.# ..#']
LARGE = ['..#.. .#.#. ##### #...# .##.# ..#.. .#...', '#.#.# #.### ##... .#.#. .###. ...#. .##..', '.###. #.#.# #.### ##... .#.#. ..##. .#..#',
         '#...# ##.## .#.#. ..#.# ####. #.... ##...', '..##. .#... ##### .#.#. ##.#. #..## ..#..', '##..# .#..# .#### ##... .#.## .#..# ..##.',
         '#.#.. ####. #.#.# ..### .##.. #..#. .##..', '.#... ####. .#..# ##.## ..#.. #.### ##...', '...## .##.. #.#.# #.### ##... .#.#. ..##.',
         '##.## .#.#. ..### .##.. #.#.# #...# .##..', '#..#. .##.# ..### ###.. #.#.. ..#.# ..##.', '.##.. ##.## #.#.. ..### .##.# #.#.. #..##']

f = Form('justiciar', scale=.705, stride=6, look={'gaze': .06})
rows = {}  # bones of the lines that light up, top to bottom: how far they are from the axis
SIDES = ('front', 'right', 'back', 'left')


def glyph(c, x, y, art, ink=SILVER, glow=False):
    art = art.split()
    dots = [(i, j) for j, row in enumerate(art) for i, dot in enumerate(row) if dot == '#']
    for i, j in dots:
        if len(art) == 7 and not glow and (i, j - 1) not in dots:
            c.set(x + i, y + j - 1, '#4a3610')  # cut into the metal: the upper edge throws a shadow
    for i, j in dots:
        tone = 0 if j == 0 else 2 if j >= len(art) * .66 else 1
        if glow and tone == 0 and len(art) == 3 and i:
            tone = 1  # pure white stays a glint
        c.set(x + i, y + j, ink[3 if (i, j) == dots[-1] and len(art[0]) > 1 else tone], glow)


def heading(c, xs, y, key, ink=SILVER, glow=False):
    """An invented letter at every x; the same `key` always gives the same ones."""
    rnd, last = random.Random(key), None
    for x in xs:
        last = rnd.choice([g for g in SMALL if g != last])
        glyph(c, x, y, last, ink, glow)


def script(c, x, y, w, key, ink=SILVER, glow=False):
    """A row of small letters, exactly `w` pixels long: every letter stands alone, a long row is parted into words."""
    rnd = random.Random(key)
    while True:
        line, end, word, last = [], 0, rnd.randrange(2, 5) if w > 9 else 9, None
        while end < w:
            last = rnd.choice([g for g in SCRIPT if g != last])
            word -= 1
            line.append((end, last))
            end += last.index(' ') + 1
            if end - 1 == w:
                for at, g in line:
                    glyph(c, x + at, y, g, ink, glow)
                return
            if not word:
                end, word = end + 1, rnd.randrange(2, 5)


def page(c, j, key, y, ink=SILVER, glow=False):
    """Row `j` of a drum's side: two columns, each a rule of three rows with a short last one."""
    for n, x in enumerate((2, 14)):  # two pixels of clear metal on either side of a column
        w = 7 if j < 2 else random.Random(f'{key}{n}').choice((4, 5))
        script(c, x, y, w, f'{key}{n}{j}', ink, glow)


def octagon(a, w):
    """How far the cut corners of a square column are from its middle; `a`: its width, `w`: the width of its broad sides."""
    return (a + w) / 2 / math.sqrt(2)


def cross(bone, y, h, a, w, skin, **more):
    """The four broad sides of a column with cut corners, as two boxes."""
    f.box(bone, (0, y + h / 2, 0), (w, h, a), skin, **more)
    f.box(bone, (0, y + h / 2 - .05, 0), (a, h, w), skin, **more)


def around(bone, y, far, size, skin, start=0, **more):
    """One box on each of the four sides, its front `far` from the middle. `y`: its middle."""
    for k in range(4):
        r = math.radians(90 * k + start)
        d = far - size[2] / 2
        f.box(bone, (d * math.sin(r), y, -d * math.cos(r)), size, skin, turn=(0, -90 * k - start, 0), **more)


def swell(bone, y0, a0, w0, y1, a1, w1):
    """A smooth moulding between two octagons: eight slanted panels that lap over each other at the joints."""
    def bands(c):
        for y in range(c.h):
            out = c.h - 1 - y if a0 > a1 else y  # 0 at the wide end
            c.rect(0, y, c.w, 1, '#f1ce62' if out == 0 else '#c49731' if out < 3 else '#8a6420')

    for k in range(8):
        r = math.radians(45 * k)
        s = np.array([math.sin(r), 0, -math.cos(r)])
        r0, r1 = (octagon(a0, w0), octagon(a1, w1)) if k % 2 else (a0 / 2, a1 / 2)
        low, high = ((a0 - w0) / math.sqrt(2), (a1 - w1) / math.sqrt(2)) if k % 2 else (w0, w1)

        def panel(face, c):
            bands(c)
            c.rect(0, 0 if a0 > a1 else c.h - 1, c.w, 1, None)  # its inner end would poke out beside the shaft
            for x in range(c.w):
                for y in range(c.h):
                    if abs(x + .5 - c.w / 2) > (high + (low - high) * y / (c.h - 1)) / 2 + .6:
                        c.set(x, y, None)
        f.beam(bone, s * (r0 - 1) + [0, y0, 0], s * (r1 - 1) + [0, y1, 0], math.ceil(max(low, high)), 2, BRASS, side=(math.cos(r), 0, math.sin(r)), extra=1, only='front', draw=panel)


IN, OUT = -.09, .07  # how far a lit line stands off the metal, in units; attack and appear add OUT - IN on top of what idle does


def shine(name, parent, y, a, w, h, draw):
    """A line of law a second time, in light, on all four sides. It hides in the metal until idle or attack lets it out."""
    f.bone(name, parent, (0, y, 0))
    for k, side in enumerate(SIDES):
        r = math.radians(90 * k)
        f.box(name, (a / 2 * math.sin(r), y + h / 2, -a / 2 * math.cos(r)), (w, h, 0), {}, turn=(0, -90 * k, 0), draw=lambda face, c: draw(c, side))
    rows[name] = a / 2


# ---------------------------------------------------------------- base: the foot of the pillar and the face of the stamp
f.bone('body', None, (0, 7, 0))
f.bone('base', 'body', (0, 7, 0))


def sunk(c, x, y, w, h):
    mask = np.zeros((c.h, c.w), bool)
    mask[y:y + h, x:x + w] = True
    c.fill(FIELD, mask)


def seal(side):
    """The two ends of the pillar are engraved like a seal: a sunk square of large letters."""
    def draw(face, c):
        if face != side:
            return
        c.rect(1, 1, c.w - 2, c.h - 2, '#f1ce62')
        c.rect(2, 2, c.w - 4, c.h - 4, LIP)
        sunk(c, 2, 3, c.w - 4, c.h - 5)
        rnd = random.Random(side)
        for j in range(3):
            for i in range(4):
                glyph(c, c.w // 2 - 13 + 7 * i, c.h // 2 - 12 + 9 * j, rnd.choice(LARGE))
    return draw


def slab(key):
    """A square slab, 7 high, whose four sides carry one line of headings between two worn edges."""
    def draw(face, c):
        if face in ('top', 'bottom'):
            return
        c.rect(0, 0, c.w, c.h, '#c49731')
        c.rim('#a07626', 'bottom')
        c.rim('#e0b646', 'top')
        c.rim('#e0b646', 'left right')
        for x in (0, 1, 2, 9, 10, c.w - 14, c.w - 2, c.w - 1):  # rubbed bare
            c.set(x, 0, '#ffd566')
        sunk(c, 2, 1, c.w - 4, 5)
        heading(c, spread(c.w), 1, key + face)
    return draw


def worn(face, c):
    """The plain edge of the plinth, rubbed bright along the top and most of all at its corners."""
    if face in ('top', 'bottom'):
        return
    c.rim('#e0b646', 'top')
    c.rim('#a07626', 'bottom')
    for x in range(c.w):
        end = min(x, c.w - 1 - x)
        if end < 4 or c.rnd.random() < .12:
            c.set(x, 0, '#ffe694' if end < 2 else '#f1ce62')


def recess(face, c):
    c.rim(LIP, 'top')
    c.rim('#a07626', 'bottom')


def spread(w, n=7):
    return [(w - n * 5 + 2) // 2 + 5 * k for k in range(n)]


f.box('base', (0, 7.5, 0), (36, 1, 36), SHADE, draw=seal('bottom'))
f.box('base', (0, 9, 0), (40, 2, 40), BRASS, draw=worn)
f.box('base', (0, 11.5, 0), (38, 3, 38), SHADE, only='front back right left', draw=recess)
f.box('base', (0, 14, 0), (40, 2, 40), BRIGHT, draw=worn)
f.box('base', (0, 16, 0), (36, 2, 36), BRIGHT, top=BRASS)
swell('base', 17, 35, 25, 21, 30, 23)

# ---------------------------------------------------------------- shaft: four equal drums on an axle, each a page of law on every side
W, A = 23, 29
DRUMS = [(1, 21), (2, 36), (3, 51), (4, 66)]  # number from below, lowest y


def tablet(face, c):
    """One broad side of a drum: a sunk page, a groove down its middle, two columns of three rows."""
    if face in ('top', 'bottom') or c.w != W:
        return
    c.fill(FIELD)
    c.rect(0, 0, c.w, 2, LIP)
    c.rect(11, 2, 1, c.h - 2, '#64490f')  # a shallow line parts the columns
    c.rect(12, 2, 1, c.h - 2, '#bd993b')
    for j in range(3):
        page(c, j, f'{number}{face}', 2 + 4 * j)


def lip(face, c):
    """The raised edge over and under a page."""
    if face == 'front':
        c.rect(0, 0, c.w, 1, '#b48a2c')
        for x in range(c.w):
            if min(x, c.w - 1 - x) < 3 or c.rnd.random() < .16:
                c.set(x, 0, '#dbb14a')


corner = itertools.count()


def pilaster(face, c):
    """The round moulding on the corner of a drum: one narrow glint beside a dark side."""
    if face not in ('front', 'back'):
        return
    for x, tone in enumerate(('#5a4014', '#a07626', '#ffcb50', '#c49731', '#785717')):
        c.rect(x, 0, 1, c.h, tone)
    for _ in range(2):  # dents take the glint away, wear makes it white
        c.set(2, c.rnd.randrange(1, c.h - 1), '#ffd566')
        c.set(2, c.rnd.randrange(1, c.h - 1), '#c49731')
    if face == 'front' and next(corner) in (1, 4, 6, 11, 15):  # rain ran down from the recess above and left verdigris
        x, long = c.rnd.choice(((0, 4), (4, 5), (4, 3)))
        for k in range(long):
            c.set(x, 1 + k, '#7d9468' if k > long - 3 else '#5d7f5e')


def axle(bone, y, number):
    """The dark core across the joint at height `y`, on the part below it. It stands up into the next, so nothing hangs out when `appear` folds the pillar."""
    f.box(bone, (0, y, 0), (19, 16, 19), AXLE, grow=.1 * number)
    cross(bone, y - 1, 1, 25, 19, AXLE)  # a dark seam without daylight


up = 'base'
for number, y in DRUMS:
    lift, drum = f'lift{number}', f'drum{number}'
    f.bone(lift, up, (0, y, 0))
    axle(up, y, number)
    up = lift
    f.bone(drum, lift, (0, y, 0))
    cross(drum, y, 14, A, W, BRASS, draw=tablet, top=TOPS, bottom=SHADE)
    around(drum, y + 6.9, octagon(A, W) + .7, (5, 14, 4), BRIGHT, 45, draw=pilaster, top=TOPS, bottom=SHADE)
    for h in (.44, 13.56):
        around(drum, y + h, A / 2 + .5, (W, 1, 1), BRASS, draw=lip, top=TOPS)

# ---------------------------------------------------------------- capital
f.bone('crown', 'lift4', (0, 81, 0))
axle('lift4', 81, 5)
cross('crown', 81, 2, 30, W, BRIGHT)
around('crown', 81.9, octagon(30, W) + .1, (6, 2, 4), BRIGHT, 45)
swell('crown', 83, 28, 22, 87, 36, 26)
f.box('crown', (0, 90.5, 0), (39, 7, 39), BRASS, draw=slab('abacus'))
f.box('crown', (0, 94.5, 0), (34, 1, 34), BRASS, draw=seal('top'))

shine('law_top', 'crown', 88, 39, 35, 5, lambda c, side: heading(c, spread(35), 0, 'abacus' + side, LIT, True))
for number, y in DRUMS[::-1]:
    for j in range(3):
        shine(f'law{number}{j}', f'drum{number}', y + 9 - 4 * j, A, W, 3, lambda c, side: page(c, j, f'{number}{side}', 0, LIT, True))

# ---------------------------------------------------------------- thin sheets in the shaft


def plate(face, c):
    if face not in ('front', 'back'):
        c.fill(BRIGHT)
        return
    c.rect(0, 0, c.w, c.h, '#a07d2b')
    c.rim('#e0b646', 'left right bottom')
    c.rim('#f1ce62', 'top')
    for j in (0, 1):  # out only while its drum is lit, so it is always lit itself
        script(c, 2, 1 + 4 * j, c.w - 4, f'{name}{face}{j}', LIT, True)


plates = []
# right and back, left and front by turns: a pair at one height would look like arms. None on drum 2, beside the held items
for number, sides in ((4, (0, 3)), (3, (2, 1)), (1, (0, 3))):
    y = dict(DRUMS)[number] + 7
    for q in sides:
        case = f.bone(f'case{number}{q}', f'drum{number}', (0, y, 0), (0, 90 * q, 0))  # appear folds the case, walk and air the slot
        slot = f.bone(f'slot{number}{q}', case, (0, y, 0))
        for leaf in (0, 1):
            name = f.bone(f'plate{number}{q}{leaf}', slot, (0, y, 0))
            f.box(name, (2, y, 2.6 + 1.7 * leaf - A / 2), (22, 9, 1), BRIGHT, draw=plate)
            plates.append((name, number, leaf))

# ---------------------------------------------------------------- the ring of floating mercury letters
f.bone('gaze', 'base', (0, 10.5, 0))  # the pillar never tilts: the ring alone leans a little to where it looks


def ring(name, parent, y, radius, n, ink):
    f.bone(name, parent, (0, y, 0))
    for k in range(n):
        r = math.radians(360 / n * k)
        f.box(name, (radius * math.sin(r), y, -radius * math.cos(r)), (5, 7, 0), {}, turn=(0, -360 / n * k, 0),
              draw=lambda face, c: glyph(c, 0, 0, LARGE[(k * 5 + n) % len(LARGE)], ink, True))


f.bone('orbit', 'gaze', (0, 10.5, 0))
ring('calm', 'orbit', 10.5, 42, 26, CALM)  # one of the two is always folded away
ring('told', 'orbit', 10.5, 42, 26, LIT)

BURST = 20
for k in range(BURST):  # one more ring waits inside the plinth; the stamp drives it out
    r = math.radians(360 / BURST * (k + .5))
    f.bone(f'burst{k}', 'base', (8 * math.sin(r), 11.5, -8 * math.cos(r)), (0, -360 / BURST * (k + .5), 0))
    f.box(f'burst{k}', (8 * math.sin(r), 11.5, -8 * math.cos(r)), (5, 7, 0), {}, draw=lambda face, c: glyph(c, 0, 0, LARGE[k * 5 % len(LARGE)], LIT, True))

f.bone('hands', 'body', (0, 43, 0))
for s, hand in ((1, 'right'), (-1, 'left')):
    f.item(hand, 'hands', (s * 34, 41, -2), size=1.9)

# ---------------------------------------------------------------- motion


def keyed(a, kind, bone, points, axis=1):
    """Exact keys: (time 0..1, value) on one axis. A pair of keys a moment apart keeps the rest before and after it dead still."""
    a.tracks[kind, bone] = [(t, *(v if j == axis else 1. if kind == 'size' else 0. for j in range(3))) for t, v in points]


def clicks(a, bone, steps, long, kind='turn', axis=1, n=5):
    """Rest, move, rest: `steps` are (start, value after it). It starts softly and stops dead, as a bolt does. A track that ends on
    a full turn jumps back to 0 on the very last key, which is never drawn."""
    eps, last, points = .002 / a.seconds, 0., [(0., 0.)]
    for t0, v in steps:
        points += [(t0 - eps, last)] + [(t0 + long * k / n, last + (v - last) * (1 - math.cos(math.pi * .5 * k / n) if k < n else 1)) for k in range(n + 1)] + [(t0 + long + eps, v)]
        last = v
    points.append((1., last))
    if last:
        assert last % 360 == 0, bone
        points += [(1., last), (1., 0.)]
    keyed(a, kind, bone, points, axis)


def spin(a, bone, whole, n=32):
    """An even turn that never stops."""
    keyed(a, 'turn', bone, [(k / n, whole * k / n) for k in range(n + 1)] + [(1., whole * (1 + 1 / n)), (1., 0.)])


def switch(a, name, times, on, off):
    """A line of light jumps out of the metal or back into it: (time, lit?)."""
    eps, now, points = .002 / a.seconds, times[-1][1], []
    points.append((0., on if now else off))
    for t, lit in times:
        points += [(t, on if now else off), (t + eps, on if lit else off)]
        now = lit
    points.append((1., on if now else off))
    a.tracks['size', name] = [(t, v, 1., v) for t, v in points]


slots = [name for name in f.bones if name.startswith('slot')]
a = f.anim('idle', 16)
a.move('body', y=wave(.7, .1, times=2))
for i in range(1, 5):
    a.move(f'lift{i}', y=wave(.22, -.06 * i, times=4, mid=.1))
for i, name in enumerate(rows):  # the verdict is read from the top line to the bottom line, stands, and goes out
    switch(a, name, sorted([((.865 + .02 * i) % 1, True), (.36, False)]), 1 + OUT / rows[name], 1 + IN / rows[name])
for name, lit in (('told', True), ('calm', False)):  # the ring is the last line
    switch(a, name, [(.15, lit), (.36, not lit)], 1, .001)
for k in range(4):  # the lock: four rounds, every drum a quarter each, neighbours against each other
    way = 90 if k % 2 else -90
    clicks(a, f'drum{4 - k}', [(.38 + .105 * i + .025 * k, way * (i + 1)) for i in range(4)], .02)
for name, number, leaf in plates:  # a drum that has been read puts out its thin sheets, the second a moment after the first
    out, back = {4: (.93, 1.33), 3: (.99, 1.3), 1: (.11, .33)}[number]
    far, late = 15 - 4 * leaf, .006 * leaf
    slide = ease([(out + late, 0), (out + late + .03, far), (back - late, far), (back - late + .02, 0)])
    a.move(name, x=lambda t, slide=slide: max(slide(t), slide(t + 1)), keys=200)
spin(a, 'orbit', -360)

# it glides: nothing leans, one step of the lock climbs the shaft, drum by drum, and later the next one takes it home
a = f.anim('walk', 1.4)
for k in range(1, 5):
    way = 90 if k % 2 else -90
    clicks(a, f'drum{k}', [(.035 + .11 * (k - 1), way), (.535 + .11 * (k - 1), 0)], .13)
a.move('orbit', z=3)  # only the ring shows the way it goes: it lags
for name in slots:
    a.size(name, x=.01)

# off the ground the joints of the shaft open and the lock runs without a pause
a = f.anim('air', 2.4)
for i in range(1, 5):
    a.move(f'lift{i}', y=wave(.5, -.08 * i, mid=1.6))
a.move('crown', y=wave(.5, -.4, mid=1.6))
for k in range(1, 5):
    way = 90 if k % 2 else -90
    clicks(a, f'drum{k}', [(.02 + .25 * i + .015 * k, way * (i + 1)) for i in range(4)], .16)
a.move('orbit', y=-7).size('orbit', x=.86, z=.86)
for name in slots:
    a.size(name, x=.01)

# the verdict: it rises and winds the lock up, comes down like a stamp, and a ring of letters bursts out of the seal
a = f.anim('attack', .5, loop=False, keys=50)
UP, DOWN = .3, .46
a.move('body', y=ease([(0, 0), (UP, 21), (UP + .06, 21), (DOWN, -7), (.74, -7), (1, 0)]))
for i in range(1, 5):
    a.move(f'lift{i}', y=ease([(0, 0), (UP - .03 * (4 - i), 4), (UP + .06, 4), (DOWN + .025 * i, -1), (.72, -1), (1, 0)]))
a.move('crown', y=ease([(0, 0), (UP, 4), (UP + .06, 4), (DOWN + .125, 0), (1, 0)]))
for k in range(1, 5):
    way = 90 if k % 2 else -90
    a.turn(f'drum{k}', y=ease([(0, 0), (UP, way), (UP + .06, way), (DOWN, 0), (1, 0)]))
for i, name in enumerate(rows):
    switch(a, name, [(.03 + .02 * i, True), (.86, False)], 1 + (OUT - IN) / rows[name], 1)
for k in range(BURST):
    r = math.radians(360 / BURST * (k + .5))
    def far(t):  # out of the plinth at once, then slower and slower
        return 0 if t < DOWN - .01 or t > .99 else 22 + 58 * (1 - (1 - min(1, (t - DOWN) / .36)) ** 4)
    a.move(f'burst{k}', x=lambda t: far(t) * math.sin(r), y=ease([(0, 0), (DOWN - .02, 0), (DOWN, 2), (.52, 6), (.98, 7), (1, 0)]), z=lambda t: -far(t) * math.cos(r))
    big = ease([(0, 1), (DOWN - .02, 1), (DOWN, 1.6), (.52, 2.3), (.82, 2.3), (.96, .01), (1, .01)])
    a.size(f'burst{k}', x=big, y=big)
a.move('orbit', y=ease([(0, 0), (UP, -6), (UP + .06, -5), (DOWN, 0), (1, 0)]))
wide = ease([(0, 1), (UP, .8), (DOWN - .02, .7), (DOWN, .01), (.8, .01), (1, 1)])  # the ring itself is driven into the plinth and bursts out of it
a.size('orbit', x=wide, y=wide, z=wide)
a.turn('hands', x=ease([(0, 0), (UP, 32), (UP + .06, 32), (DOWN, -38), (.7, -34), (1, 0)]))

# it opens out of its own seal, drum after drum, and every drum locks home
a = f.anim('appear', 1.2, loop=False, keys=48)
for k, name in enumerate(('crown', 'lift4', 'lift3', 'lift2', 'lift1')):
    a.move(name, y=ease([(.06 + .12 * k, (0, -14.5, -14.5, -14.5, -13.8)[k]), (.24 + .12 * k, 0)]))
for k in range(1, 5):
    a.turn(f'drum{k}', y=ease([(.06 + .12 * (5 - k), 180 if k % 2 else -180), (.3 + .12 * (5 - k), 0)]))
for name in slots:  # should idle have the sheets out just now
    a.size(name.replace('slot', 'case'), x=ease([(.8, .01), (.97, 1)]))
wide = ease([(.5, .02), (.86, 1)])
a.size('orbit', x=wide, y=wide, z=wide)
for i, name in enumerate(rows):
    switch(a, name, [(.6 + .024 * i, True), (.97, False)], 1 + (OUT - IN) / rows[name], 1)

for name, a in f.anims.items():  # two keys at one moment are safe only as the last, never reached pair of a loop
    for (kind, bone), keys in a.tracks.items():
        times = [round(k[0] * a.seconds, 3) for k in keys]
        assert times[0] == 0 and all(p < q or p == q == a.seconds for p, q in zip(times, times[1:])), f'{name}: keys of {bone} {kind}'
f.export()
