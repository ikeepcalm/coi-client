"""Abyss: the Devil. A crooked-legged brute of basalt hide split by lava, ram horns, torn bat wings and a barbed tail."""
from kit import Form, Mat, wave, ease

HIDE = Mat(['#120b10', '#1f1218', '#331a20', '#4a2428', '#643230', '#81453b'], 'flesh', size=4)
DARK = HIDE.but(lit=.36)
HORN = Mat(['#1c1613', '#342922', '#54443a', '#7b6852', '#a8946f', '#d3c294'], 'bone')
LAVA = Mat(['#8f1a08', '#d63a0a', '#ff7414', '#ffb52e', '#ffe98a'], 'flame', glow=True, edge=0, contrast=1.2)
SKIN = Mat(['#170a10', '#2b0f17', '#471620', '#661f27', '#87302d'], 'flesh', size=5, edge=.4)
IRON = Mat(['#14141a', '#26262f', '#3d3d49', '#5a5a68', '#80808e'], 'metal', rivets=True)
MANE = Mat(['#0b080c', '#171018', '#271a24', '#3b2830'], 'fur', size=4)

f = Form('abyss', stride=2.6, look={'neck': .35, 'head': .65})


def cracks(n, deep=5):
    """Lava seams that run down a face and fork."""
    def draw(face, c):
        if face in ('top', 'bottom') or c.w < 4:
            return
        for _ in range(n):
            x, y = c.rnd.randrange(1, c.w - 1), c.rnd.randrange(0, max(1, c.h // 2))
            for k in range(c.rnd.randrange(deep, deep * 2)):
                c.set(x, y, c.rnd.choice(('#ff7414', '#ffb52e', '#d63a0a')) if k % 5 else '#ffe98a', glow=True)
                if c.rnd.random() < .4:
                    c.set(x + 1, y, '#6b1508')
                y += c.rnd.random() < .75
                x += c.rnd.choice((-1, 0, 0, 1))
    return draw


# body: a wedge leaning forward, wide at the shoulders
f.bone('hips', None, (0, 23, 2))
f.box('hips', (0, 23, 2), (13, 7, 9), DARK, draw=cracks(1))
f.box('hips', (0, 18.5, -1.6), (7, 8, 2), IRON, turn=(-6, 0, 0))
f.bone('waist', 'hips', (0, 26, 2), (-10, 0, 0))
f.box('waist', (0, 29, 2), (12, 7, 8), HIDE, draw=cracks(1))
f.bone('chest', 'waist', (0, 32, 2), (-10, 0, 0))
f.box('chest', (0, 38, 1.5), (20, 12, 12), HIDE, draw=cracks(3), grow=.05)
f.box('chest', (0, 37.5, -4.6), (14, 9, 2), HIDE.but(lit=.62), draw=lambda face, c: face == 'front' and c.art(
    ['......hh......', '.....hooh.....', '....hoyyoh....', '...hoywwyoh...', '....hoyyoh....', '.....hooh.....', '......hh......', '......h.......', '.....h........'],
    dict(h='#8f1a08', o='#ff7414', y='#ffb52e', w='#fff2b0'), glow='oyw'))
for s in (1, -1):
    f.box('chest', (s * 5.5, 42.6, -1.5), (9, 4, 9), HIDE.but(lit=.6), turn=(0, 0, s * 16))
    f.beam('chest', (s * 4, 44, 6), (s * 7, 49, 11), 2, 2, HORN)
for i in range(4):
    f.beam('chest', (0, 44 - i * 4, 7), (0, 48 - i * 4.4, 12 - i * .6), 2, 2, HORN)
f.box('chest', (0, 43.5, 4), (15, 5, 8), MANE, turn=(18, 0, 0))

# head
f.bone('neck', 'chest', (0, 43, -2), (6, 0, 0))
f.box('neck', (0, 45, -3), (8, 7, 7), DARK, turn=(-24, 0, 0))
f.bone('head', 'neck', (0, 47, -5), (14, 0, 0))
f.box('head', (0, 50, -7), (10, 9, 9), HIDE, draw=lambda face, c: face == 'front' and c.art(
    ['..........', '.d......d.', '.dd....dd.', '.oyd..dyo.', '.doy..yod.', '..d....d..', '..........', '.d.d..d.d.'],
    dict(d='#120b10', o='#ff7414', y='#ffe98a'), glow='oy'))
f.box('head', (0, 53, -11.4), (11, 2, 2), DARK, turn=(-14, 0, 0))
f.box('head', (0, 48.2, -13), (6, 5, 5), HIDE.but(lit=.62), draw=lambda face, c: face == 'front' and c.art(
    ['......', '.k..k.', '......', 'kkkkkk'], dict(k='#120b10')))
f.bone('jaw', 'head', (0, 46.6, -6), (12, 0, 0))
f.box('jaw', (0, 45.2, -11), (7, 2, 9), DARK, top=LAVA)
for s in (1, -1):
    for z in (-14.6, -12.4):
        f.box('jaw', (s * 2.9, 47, z), (1, 2, 1), HORN)
    f.box('jaw', (0, 43.6, -14 + s), (3 - s, 4, 1), MANE)
    # ram horns: a spiral of shrinking blocks
    a, r, at = 0, 0, (s * 4.5, 53, -5)
    path = [(4.5, 53, -5), (8, 56.5, -3.5), (12, 57, 0), (14, 54, 3), (14, 50, 3.5), (13, 47.4, .5), (13, 48, -4), (14, 50.6, -6.6)]
    for i, (p, q) in enumerate(zip(path, path[1:])):
        w = [6, 6, 5, 5, 4, 3, 2][i]
        f.beam('head', (s * p[0], *p[1:]), (s * q[0], *q[1:]), w, w, HORN.but(lit=.42 + .05 * i), extra=1,
               draw=lambda face, c: [c.rect(0, y, c.w, 1, '#342922') for y in range(1, c.h, 3)] if face not in ('top', 'bottom') else None)
    f.box('head', (s * 6.5, 50.4, -5), (5, 3, 1), HIDE, turn=(0, s * 24, s * -18))

# arms
for s, n in ((1, 'r'), (-1, 'l')):
    f.bone('arm_' + n, 'chest', (s * 11, 42, 1), (-6, 0, s * 12))
    f.box('arm_' + n, (s * 13, 41.5, 1), (8, 8, 9), HIDE, turn=(0, 0, s * -14), draw=cracks(1))
    f.beam('arm_' + n, (s * 13, 46, 1), (s * 17, 51, 3), 3, 3, HORN)
    f.beam('arm_' + n, (s * 15.4, 44, 1), (s * 20, 47, 3), 2, 2, HORN)
    f.box('arm_' + n, (s * 13.5, 34, 1), (6, 10, 6), DARK, draw=cracks(1))
    f.bone('fore_' + n, 'arm_' + n, (s * 13.5, 30, 1), (24, 0, s * -6))
    f.box('fore_' + n, (s * 13.5, 24.5, 1), (7, 12, 7), HIDE, draw=cracks(2, 6))
    f.box('fore_' + n, (s * 13.5, 27, 1), (8, 4, 8), IRON)
    f.beam('fore_' + n, (s * 14, 28, 4), (s * 15, 33, 8), 2, 2, HORN)
    f.box('fore_' + n, (s * 13.5, 16.8, .4), (6, 4, 6), DARK)
    for i, x in enumerate((-2.4, 0, 2.4)):
        f.beam('fore_' + n, (s * 13.5 + x, 15.4, -1.6), (s * 13.5 + x * 1.3, 10.4, -3.4), 1, 2, HORN.but(lit=.7))
    f.beam('fore_' + n, (s * 10.6, 17, -1), (s * 9.4, 12.6, -3), 1, 2, HORN.but(lit=.7))
    f.item('right' if s == 1 else 'left', 'fore_' + n, (s * 13.5, 15.6, -1.5), size=1.3)

# legs: thigh forward, shank back, hoof
for s, n in ((1, 'r'), (-1, 'l')):
    f.bone('leg_' + n, 'hips', (s * 5, 22, 2), (28, 0, s * 4))
    f.box('leg_' + n, (s * 5.4, 17.5, 2), (8, 12, 9), MANE.but(lit=.6))
    f.bone('shin_' + n, 'leg_' + n, (s * 5.4, 12.5, 1), (-56, 0, 0))
    f.box('shin_' + n, (s * 5.4, 7.5, 1), (5, 12, 6), MANE)
    f.bone('foot_' + n, 'shin_' + n, (s * 5.4, 2.5, 1), (28, 0, 0))
    f.box('foot_' + n, (s * 5.4, .6, .4), (6, 6, 6), MANE.but(lit=.42))
    f.box('foot_' + n, (s * 5.4, -2.8, -.6), (6, 3, 8), HORN.but(lit=.25), draw=lambda face, c: face == 'front' and c.rect(c.w // 2 - 1, 0, 2, c.h, '#120b10'))

# tail
tail = f.chain('tail', 'hips', (0, 21, 6), [((0, 0, 6), (-28, 0, 0))] + [((0, 0, 6), (9, 0, 0))] * 6,
               lambda i, b, at, step: f.box(b, at + step / 2, (6 - i * .7 // 1, 6 - i * .7 // 1, 7), HIDE.but(lit=.5 - i * .02), draw=None))
end = f.bones[tail[-1]]['at'] + [0, 0, 6]
f.sheet(tail[-1], end + [0, 0, 4], (9, 9), lambda c: c.shape([(4.5, 0), (9, 6), (6, 5), (4.5, 9), (3, 5), (0, 6)], HORN), axis='y')

# wings: three struts with torn skin between them
for s, n in ((1, 'r'), (-1, 'l')):
    f.bone('wing_' + n, 'chest', (s * 5, 42, 7), (0, s * -24, s * 14))
    f.beam('wing_' + n, (s * 5, 42, 7), (s * 22, 54, 9), 4, 4, HIDE)
    f.bone('hand_' + n, 'wing_' + n, (s * 22, 54, 9), (0, s * -10, 0))
    f.beam('hand_' + n, (s * 22, 54, 9), (s * 21, 60, 7), 2, 2, HORN)
    f.beam('hand_' + n, (s * 22, 54, 9), (s * 44, 50, 10), 3, 3, DARK)
    f.beam('hand_' + n, (s * 22, 53, 9), (s * 36, 27, 10), 2, 2, DARK)

    def skin(c, pts):
        c.shape(pts, SKIN)
        c.ragged(3)
        for _ in range(3):
            x, y = c.rnd.randrange(4, c.w - 4), c.rnd.randrange(c.h // 3, c.h - 5)
            c.rect(x, y, c.rnd.randrange(1, 3), c.rnd.randrange(2, 5), None)
    mir = lambda pts, w: pts if s == -1 else [(w - x, y) for x, y in pts]
    f.sheet('wing_' + n, (s * 14, 36, 8.4), (18, 36), lambda c: skin(c, mir([(0, 12), (18, 0), (18, 26), (13, 24), (10, 31), (5, 28), (0, 36)], 18)))
    f.sheet('hand_' + n, (s * 34, 38, 9.6), (24, 32), lambda c: skin(c, mir([(0, 0), (23, 4), (21, 14), (18, 16), (14, 27), (9, 24), (0, 30)], 24)))

# ---------------------------------------------------------------- motion
a = f.anim('idle', 4)
a.move('hips', y=wave(.5, .25))
a.turn('chest', x=wave(1.6)).turn('neck', x=wave(1.5, .4)).turn('jaw', x=wave(3, .1, mid=-1)).turn('waist', y=wave(1.5, .1))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('arm_' + n, x=wave(2, .15), z=wave(1.6 * s, .1)).turn('fore_' + n, x=wave(3, .3))
    a.turn('wing_' + n, y=wave(5 * s, .05), z=wave(3 * s, .1)).turn('hand_' + n, y=wave(6 * s, -.1))
for i, b in enumerate(tail):
    a.turn(b, x=wave(1.5, -.1 * i), y=wave(5, -.12 * i))

a = f.anim('walk', 1.1)
a.move('hips', y=wave(1, .1, times=2)).turn('hips', y=wave(5), z=wave(2, .25)).turn('chest', y=wave(-8), x=-4)
for s, n in ((1, 'r'), (-1, 'l')):
    p = 0 if s == 1 else .5
    a.turn('leg_' + n, x=wave(30, p, mid=-2)).turn('shin_' + n, x=wave(24, p + .3, mid=-6)).turn('foot_' + n, x=wave(18, p + .55))
    a.turn('arm_' + n, x=wave(-24, p)).turn('fore_' + n, x=wave(10, p + .1, mid=6))
    a.turn('wing_' + n, y=wave(4 * s, 0, times=2)).turn('hand_' + n, y=wave(5 * s, .2, times=2))
for i, b in enumerate(tail):
    a.turn(b, y=wave(7, -.1 * i))

a = f.anim('air', 1.2)
a.turn('hips', x=-24).turn('neck', x=14)
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('wing_' + n, y=wave(12 * s, .3, mid=16 * s), z=wave(32 * s, 0, mid=8 * s)).turn('hand_' + n, z=wave(22 * s, -.18), y=wave(10 * s, .1))
    a.turn('leg_' + n, x=wave(6, .1 * s, mid=-26)).turn('shin_' + n, x=-14).turn('arm_' + n, x=-14, z=8 * s)
for i, b in enumerate(tail):
    a.turn(b, x=wave(5, -.1 * i, mid=3))

a = f.anim('attack', .5, loop=False)
a.turn('chest', y=ease([(0, 0), (.25, -22), (.55, 34), (1, 0)]), x=ease([(0, 0), (.25, 8), (.55, -16), (1, 0)]))
a.turn('arm_r', x=ease([(0, 0), (.25, 130), (.55, 20), (1, 0)]), z=ease([(0, 0), (.25, 24), (.55, -22), (1, 0)]))
a.turn('fore_r', x=ease([(0, 0), (.25, 34), (.55, 6), (1, 0)])).turn('jaw', x=ease([(0, 0), (.35, -22), (.7, -18), (1, 0)]))
for s, n in ((1, 'r'), (-1, 'l')):
    a.turn('wing_' + n, y=ease([(0, 0), (.3, 26 * s), (.6, -10 * s), (1, 0)]))
f.export()
