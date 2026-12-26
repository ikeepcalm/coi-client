"""Bodily changes of Beyonders, drawn on the player's own body: hair, horns, scales, and from Sequence 4 a first piece of the
pathway's mythical creature (docs/FORMS_LORE.md).

    python traits.py                 writes them all
    python traits.py sheet.png       and a picture of each, front and back
    python traits.py sheet.png horns fool_tentacles

A trait is a `Trait` with root bones named like the player's limbs. The player stands in author space: feet at 0, head from
24 to 32, arms from 4 to 8, face to -z, his right hand on +x. Skin's second layer reaches .5 out of the head and .25 out of the rest.
"""
import math
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import render
from kit import Form, Mat, aim, matrix, wave

LIMBS = {'head': (0, 24, 0), 'body': (0, 24, 0), 'right_arm': (5, 22, 0), 'left_arm': (-5, 22, 0), 'right_leg': (1.9, 12, 0), 'left_leg': (-1.9, 12, 0)}
SIDE = ((1, 'right'), (-1, 'left'))
TRAITS = {}


class Trait(Form):
    folder = 'traits'

    def limb(self, name):
        if name not in self.bones:
            self.bone(name, None, LIMBS[name])
        return name

    def lint(self, low, high, size):
        cubes = sum(len(b['cubes']) for b in self.bones.values())
        print(f'{self.id}: {cubes} cubes, texture {size}')
        for name, b in self.bones.items():
            assert b['parent'] or name in LIMBS, f'{self.id}: {name} hangs on no limb'
        assert cubes <= 90, 'too many cubes for something a whole crowd wears'


def trait(make):
    TRAITS[make.__name__] = make
    return make


def write(id):
    t = Trait(id)
    TRAITS[id](t)
    t.export()


def lit(colours, down=True):
    """Glowing cube faces, from the first colour to the last."""
    def draw(face, c):
        for y in range(c.h):
            k = (y if down else c.h - 1 - y) * len(colours) // c.h
            c.rect(0, y, c.w, 1, colours[k], glow=True)
    return draw


def strand(t, name, parent, at, steps, mat, sizes, bend, turn=(0, 0, 0), sway=5., pace=1, shift=0., lift=0., draw=None):
    """A chain hanging or curling from `at`, swaying: hair, tails, tentacles. `sizes`: (wide, deep) of each piece. `bend`: how far each
    joint turns, or a list of turns. Returns the bones."""
    bends = bend if isinstance(bend, list) else [bend] * len(sizes)

    def piece(i, bone, p, step):
        w, d = sizes[i]
        t.beam(bone, p + step, p, w, d, mat, extra=1, draw=draw, grow=-.03 * i)
    bones = t.chain(name, parent, at, [((0, -steps, 0), b) for b in bends], piece, turn=turn)
    MOVES.append((bones, sway, pace, shift, lift))
    return bones


MOVES = []


def breathe(t, seconds=4):
    """The idle and the walking sway of every strand made so far."""
    a = t.anim('idle', seconds)
    for bones, sway, pace, shift, _ in MOVES:
        for i, b in enumerate(bones):
            a.turn(b, x=wave(sway * (.5 + .3 * i), shift - .14 * i, pace), z=wave(sway * (.3 + .25 * i), shift + .3 - .14 * i, pace))
    if any(m[4] for m in MOVES):
        w = t.anim('walk', 1)
        for bones, sway, _, shift, lift in MOVES:
            if lift:
                for i, b in enumerate(bones):
                    w.turn(b, x=wave(sway * .8, shift - .15 * i, 1, lift / (1 + i)))
    MOVES.clear()
    return a


# ---------------------------------------------------------------- hair
def hair(t, ramp, back, side=6, fringe=2, wavy=0., spiky=False):
    """A cap over the player's own hair, a fringe, locks beside the face and `back`: the lengths of the locks behind, right to left."""
    m = Mat(ramp, 'fur', size=5, edge=.4, soft=.25)
    head = t.limb('head')
    t.box(head, (0, 32.4, .2), (9, 1, 9), m, grow=.15)
    t.box(head, (0, 28.6, 4.5), (9, 7, 1), m, grow=.12)
    for s, n in SIDE:
        t.box(head, (s * 4.55, 29.6, 1.9), (1, 6, 5), m, grow=.1)
        long = side + t_noise(t, n, 2)
        strand(t, f'lock_{n}', head, (s * 4.7, 32, -2.6), long / 2, m, [(1, 3), (1, 2)], (0, 0, 0), turn=(3, 0, s * 2), sway=1.5, shift=.1 * s, lift=4)
    for i, x in enumerate((-3.4, -1.5, .6, 2.6, 3.9)):
        long = fringe + (i * 7 + len(ramp)) % 2
        t.cube(head, (x - .9, 32.6 - long, -5), (2, long, 1), m, grow=.05 * (i % 2 + 1), turn=(0, 0, (x - .5) * 3), pivot=(x, 32.6, -4.5))
    if spiky:
        for i in range(11):
            a = i * 2.4
            r = 1 + .33 * i
            p = np.array([r * math.sin(a), 32.4, r * math.cos(a) + .6])
            t.beam(head, p, p + [math.sin(a) * 1.5, 2.6 - .1 * i, math.cos(a) * 1.5 + 1.2], 2, 2, m, grow=-.1 - .02 * i)
    n = len(back)
    for i, long in enumerate(back):
        x = (i - (n - 1) / 2) * 8.4 / n
        if long < 7:
            strand(t, f'back{i}', head, (x, 26.6, 4.6 + .3 * (i % 2)), long / 2, m, [(2, 1), (2, 1)], (4, 0, 0), sway=1.5, shift=.1 * i, lift=5)
        else:  # it lies on the back, so it must not turn with a small move of the head: few degrees, loosely curved
            strand(t, f'back{i}', head, (x, 29, 4.9 + .35 * (i % 2)), long / 4, m, [(3, 2), (3, 1), (2, 1), (2, 1)],
                   [(3, 0, 0), (-2, 0, wavy), (0, 0, -2 * wavy), (-1, 0, 2 * wavy)], sway=1.7, shift=.13 * i, lift=9)
    breathe(t, 5)


def t_noise(t, key, n):
    return sum(map(ord, t.id + str(key))) % (n + 1)


BLACK = ['#08080e', '#101019', '#191a27', '#262838', '#3a3d52']


@trait
def red_hair(t):
    hair(t, ['#4a0a0c', '#7a1410', '#a92a16', '#d04a20', '#ee7a34'], [5, 4, 6, 4, 5], side=4, fringe=3, spiky=True)


@trait
def blue_hair(t):
    hair(t, ['#0a1c38', '#103059', '#184a7c', '#23689c', '#3a8fbe'], [6, 5, 6, 6, 5], side=5, fringe=3)


@trait
def silver_hair(t):
    hair(t, ['#6a7288', '#8d96ab', '#b0b9ca', '#d0d8e4', '#f0f5fb'], [11, 13, 14, 12, 11], side=8, fringe=2)


@trait
def black_hair(t):
    hair(t, BLACK, [6, 6, 5, 6, 6], side=7, fringe=1)


@trait
def long_black_hair(t):
    hair(t, BLACK, [17, 20, 21, 19, 18], side=10, fringe=2)


@trait
def long_brown_hair(t):
    hair(t, ['#2c170b', '#472711', '#643a1a', '#855226', '#a8713a'], [16, 18, 19, 18, 15], side=9, fringe=2, wavy=5)


# ---------------------------------------------------------------- the first signs
@trait
def horns(t):
    """Curved ram horns, as a full Devil has them."""
    head = t.limb('head')
    m = Mat(['#0c090e', '#19131b', '#2a1f28', '#40303a', '#614a50'], 'bark', size=2, edge=1.2)

    for s, n in SIDE:
        at = np.array([s * 3.6, 31, -1.6])
        for i in range(10):  # up and back, round the ear and forward to the point
            a = math.radians(60 - i * 36)
            step = np.array([s * (1.1 if i < 3 else .45), math.sin(a) * 2, math.cos(a) * 2]) * (1.15 - .05 * i)
            wide = (4, 4, 3, 3, 3, 2, 2, 2, 1, 1)[i]
            t.beam(head, at - step * .15, at + step, wide, wide, m, side=(0, -step[2], step[1]), grow=(0, -.25, .15, -.05, -.25, .15, 0, -.2, .15, -.1)[i],
                   draw=lambda face, c: i < 8 and c.rect(0, c.h - 1, c.w, 1, '#5e1016'))
            at = at + step


@trait
def mushroom(t):
    head = t.limb('head')
    stem = Mat(['#a98d63', '#c9ad7c', '#e3cd9f', '#f3e5c3'], 'plain')
    cap = Mat(['#5c0a0c', '#8c1312', '#b3201a', '#d23a26'], 'plain', edge=1.4)
    gill = Mat(['#8a6a48', '#b9966a', '#dcc096'], 'bark', size=2)
    for n, (x, z, h, w, lean) in enumerate(((1.4, .8, 4, 6, -7), (-2.3, 1.8, 2, 4, 12), (-1.2, -2.2, 1, 3, 9))):
        b = t.bone(f'cap{n}', head, (x, 32, z), (-4 * n, 20 * n, lean))
        t.box(b, (x, 32 + h / 2, z), (2 if w > 3 else 1, h + 1, 2 if w > 3 else 1), stem)

        def spots(face, c):
            if face != 'bottom':
                for k in range(max(1, c.w * c.h // 9)):
                    a, d = c.rnd.randrange(c.w), c.rnd.randrange(c.h)
                    c.set(a, d, '#f6ead0')
                    if c.w > 4 and c.h > 2:
                        c.set(a + 1, d, '#e6d3ae')
        t.box(b, (x, 32.6 + h, z), (w, 2 if w > 3 else 1, w), cap, bottom=gill, draw=spots, grow=.1)
        t.box(b, (x, 33.9 + h if w > 3 else 33.4 + h, z), (w - 2, 1, w - 2), cap, draw=spots, grow=.15)
    moss = Mat(['#26401a', '#3a5c22', '#55802f', '#78a544'], 'fur', size=2)
    for x, z in ((2.6, -1.6), (-3, -.2), (.2, 3)):
        t.box(head, (x, 32.6, z), (3, 1, 2), moss, turn=(0, x * 20, 0))


# ---------------------------------------------------------------- pieces of the creatures
@trait
def moon_traits(t):
    """The phantom crimson Moon behind the back; the bat wings come from the server."""
    body = t.limb('body')
    m = t.bone('moon', body, (0, 23, 6))

    def moon(c):
        r = c.w / 2
        for y in range(c.h):
            for x in range(c.w):
                d = math.hypot(x + .5 - r, y + .5 - r)
                if d < r:
                    dark = math.hypot(x + .5 - r * .62, y + .5 - r * .8) < r * .2 or math.hypot(x + .5 - r * 1.3, y + .5 - r * 1.35) < r * .24
                    c.set(x, y, '#ff8a80' if d > r - 1.2 else '#9c1626' if dark else '#d62a38', glow=True, alpha=230 if d > r - 1.2 else 120)
    t.sheet(m, (0, 23, 6), (22, 22), moon)

    def halo(c):
        r = c.w / 2
        for y in range(c.h):
            for x in range(c.w):
                d = math.hypot(x + .5 - r, y + .5 - r) / r
                if .8 < d < 1:
                    c.set(x, y, '#e0384a', glow=True, alpha=round(90 * (1 - d) / .2) + 8)
    t.sheet(m, (0, 23, 6.3), (28, 28), halo)
    t.anim('idle', 8).move(m, y=wave(.5)).size(m, x=wave(.03, .2, 2, 1), y=wave(.03, .2, 2, 1))


@trait
def corrosive_claws(t):
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        for i, z in enumerate((-1.5, -.2, 1.1)):
            a = np.array([s * 6.6, 12.4, z])
            t.beam(arm, a, a + [s * .5, -2.6, -.4], 1, 1, {}, draw=lit(['#7a0f1c', '#b3182a']), grow=.05)
            t.beam(arm, a + [s * .5, -2.4, -.4], a + [-s * .4, -4.8, -1], 1, 1, {}, draw=lit(['#e2374a', '#ff9a90']), grow=-.2)


@trait
def mother_traits(t):
    """Golden ears of wheat, vines and a few flowers growing from shoulders and head."""
    vine = Mat(['#1f3514', '#31511d', '#4a7329', '#6b9a3c'], 'bark', size=2)
    wheat = Mat(['#8a5a16', '#b98122', '#e0ad3a', '#f8d870'], 'scales', size=3)
    body, head = t.limb('body'), t.limb('head')

    def ear(bone, name, at, lean, long):
        b = t.bone(name, bone, at, lean)
        at = np.array(at, float)
        t.beam(b, at, at + [0, long, 0], 1, 1, vine, grow=-.28)
        t.box(b, at + [0, long + 1.5, 0], (2, 4, 2), wheat, grow=-.12)
        for k in (-1, 1):
            t.beam(b, at + [k * .5, long + 2, 0], at + [k * 1.8, long + 5, 0], 1, 1, wheat, grow=-.36)
        MOVES.append(([b], 5, 1, sum(at) * .13 % 1, 6))
    for s, n in SIDE:
        for i, (x, z, a, long) in enumerate(((5.4, .6, -26, 4), (6.8, -.6, -44, 3), (4, 1.6, -12, 5))):
            ear(body, f'wheat_{n}{i}', (s * x, 24, z), (8 * i, 0, s * a), long)
        pts = [np.array(p, float) for p in ((s * 4.2, 24.4, -1), (s * 2.6, 21, -2.7), (s * 3.4, 17.5, -2.8), (s * 1.2, 14.4, -2.8), (s * 2, 12, -2.8))]
        for a, b in zip(pts, pts[1:]):
            t.beam(body, a, b, 1, 1, vine, extra=1, grow=-.15)
        for i, p in enumerate(pts[1:]):
            t.sheet(body, p + [s * .8, .4, -.5], (3, 2), lambda c: c.art(['.ab', 'aab'], {'a': '#5d8c33', 'b': '#86b84c'}), turn=(0, 0, 30 * s * (-1) ** i))
    for i, (x, z) in enumerate(((3.8, -4.7), (-1.5, -4.9), (-4.6, 1), (4.7, 2))):
        t.sheet(head, (x, 31.6, z), (3, 3), lambda c: c.art(['.f.', 'fyf', '.f.'], {'f': '#f3e3ec' if i % 2 else '#e9a53a', 'y': '#ffd95a'}), axis='x' if abs(x) > 4.5 else 'z')
    t.ring(head, (0, 31.6, 0), 5, 8, (5, 1, 1), vine, axis='y', grow=-.1)
    breathe(t)


@trait
def abyss_flames(t):
    """Pale blue sulphur flames from horns and shoulders, black skin splitting on the forearms."""
    skin = Mat(['#050507', '#0c0b10', '#17141c', '#252029'], 'stone', veins=False, edge=1)
    head = t.limb('head')
    bones = []

    def flame(bone, name, at, size):
        b = t.bone(name, bone, at)
        w, h = size

        def draw(c):
            for y in range(c.h):
                for x in range(c.w):
                    k = 1 - y / c.h
                    if abs(x + .5 - c.w / 2 + math.sin(k * 5 + sum(at)) * k * 1.2) < (c.w / 2) * (1 - k) ** .7 * (1.1 if k > .15 else .8):
                        c.set(x, y, ('#f2feff', '#b4ecff', '#62bdf2', '#2f73cf')[min(3, int(k * 4.4))], glow=True, alpha=(240, 225, 190, 140)[min(3, int(k * 4.4))])
        for turn in (45, -45):
            t.sheet(b, np.array(at) + [0, h / 2, 0], size, draw, turn=(0, turn, 0))
        bones.append(b)
    for s, n in SIDE:
        flame(head, 'tip_' + n, (s * 5.4, 33.6, 1.4), (5, 7))
        arm = t.limb(n + '_arm')
        flame(arm, 'shoulder_' + n, (s * 6.4, 24, .4), (5, 8))

        def cracks(face, c):
            if face in ('top', 'bottom'):
                return
            x = c.rnd.randrange(c.w)
            for y in range(c.h):
                if c.rnd.random() < .8:
                    c.set(x, y, '#7fd4ff' if c.rnd.random() < .6 else '#3a86d8', glow=True)
                x = max(0, min(c.w - 1, x + c.rnd.choice((-1, 0, 1))))
        t.box(arm, (s * 6, 15, 0), (4, 6, 4), skin, draw=cracks, grow=.32)
        for i in range(3):
            p = np.array([s * 8.2, 18.6 - i * 2.6, .4 * i])
            t.beam(arm, p, p + [s * 2.2, 1.6, .6], 1, 1, skin, grow=-.05 * i)
    a = t.anim('idle', 1.6)
    for i, b in enumerate(bones):
        a.size(b, x=wave(.12, .3 * i, 2, 1), y=wave(.16, .27 * i, 1, 1), z=wave(.12, .3 * i, 2, 1)).turn(b, x=wave(6, .2 * i), z=wave(6, .21 * i, 2))


@trait
def gorgon_snakes(t):
    """Black hair thick as snakes, their tips snake heads or rolling eyes."""
    m = Mat(BLACK, 'scales', size=3, edge=.7)
    head = t.limb('head')
    t.box(head, (0, 32.4, .2), (9, 1, 9), m, grow=.2)
    t.box(head, (0, 29, 4.5), (9, 6, 1), m, grow=.15)
    for s in (1, -1):
        t.box(head, (s * 4.6, 29.8, 1.6), (1, 5, 6), m, grow=.12)
    spots = [(-3.6, 31.6, -1, -70, 35), (3.6, 31.6, -1, 70, 35), (-4.4, 30, 2.5, -48, -10), (4.4, 30, 2.5, 48, -10), (-2.8, 30.6, 4.8, -20, -50), (2.8, 30.6, 4.8, 20, -50),
             (0, 29.4, 5, 0, -34), (-1.8, 32.6, 1, -120, -10), (1.8, 32.6, 1, 120, -10)]
    for i, (x, y, z, out, ahead) in enumerate(spots):
        n = 4 if i < 7 else 3
        curl = (18, -10, 24, 30)
        bones = strand(t, f's{i}_', head, (x, y, z), 2.9, m, [(2, 2)] * n, [(0, 0, 0)] + [(curl[k] * (1 if i % 2 else -.6), 0, (-1 if out > 0 else 1) * curl[(k + i) % 4] * .8) for k in range(1, n)],
                       turn=(ahead * .7, 0, out * .7), sway=7, pace=1 + i % 2, shift=i * .17, lift=6)
        tip = bones[-1]
        p = t.bones[tip]['at'] + [0, -3.9, 0]
        if i % 3 == 2:  # an eye
            def eye(face, c):
                c.rect(0, 0, c.w, c.h, '#e9e4d8')
                if face in ('front', 'bottom', 'left', 'right', 'back'):
                    c.rect(1, 1, 1, 1, '#0a0a0c')
            t.box(tip, p, (3, 3, 3), Mat(['#e9e4d8']), draw=eye, grow=-.1)
        else:
            def face_(face, c):
                if face in ('left', 'right'):
                    c.set(1, 1, '#ffcf3a', glow=True)
                if face == 'bottom':
                    c.rect(0, 0, c.w, 1, '#6b1420')
            t.box(tip, p + [0, .2, 0], (3, 4, 2), m, draw=face_, grow=.05)
            t.box(tip, p + [0, -2.8, 0], (1, 2, 0), {}, draw=lambda face, c: c.rect(0, 0, 1, 2, '#d8283c'))
    breathe(t, 5)


@trait
def wolf_traits(t):
    """Of the Demonic Wolf: ears, a ruff of short black fur and a tail."""
    m = Mat(['#060609', '#0e0e14', '#181922', '#262834', '#3b3e4e'], 'fur', size=3, edge=.5)
    inner = Mat(['#2a1c26', '#44303c', '#5c4450'], 'fur', size=2)
    head, body = t.limb('head'), t.limb('body')
    for s, n in SIDE:
        e = t.bone('ear_' + n, head, (s * 2.7, 32.2, .4), (-8, s * -14, s * -12))
        for k, (w, h) in enumerate(((4, 2), (3, 2), (2, 1), (1, 1))):
            y = 32 + (0, 2, 4, 5)[k]
            t.cube(e, (s * 2.7 - w / 2, y, .4 - (1 if k < 2 else .5)), (w, h, 2 if k < 2 else 1), m, front=inner if 0 < k < 3 else m, grow=.05)
        MOVES.append(([e], 5, 2, .25 * s, 0))
    for i in range(12):  # the ruff round the neck
        a = i / 12 * 2 * math.pi
        p = np.array([math.sin(a) * 4.9, 24.4, math.cos(a) * 3])
        t.beam(body, p + [math.sin(a) * 1.4, -3 - i % 2, math.cos(a) * 1.6], p, 3, 1, m, side=(math.cos(a), 0, -math.sin(a)), grow=.05 * (i % 3))
    strand(t, 'tail', body, (0, 13, 2), 4, m, [(2, 2), (3, 3), (4, 4), (2, 2)], [(-46, 0, 0), (14, 0, 0), (14, 0, 0), (-16, 0, 0)], sway=6, lift=-14)
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        t.box(arm, (s * 6, 15.6, 0), (4, 4, 4), m, grow=.4)
        for z in (-1.3, 0, 1.3):
            t.beam(arm, (s * 6.4, 12, z), (s * 6.1, 9.8, z - .5), 1, 1, Mat(['#1c1a1e', '#4b4850', '#8c8890']), grow=-.15)
    breathe(t, 4)


@trait
def death_feathers(t):
    """Of the Feathered Serpent: dark green scales on neck and forearms, white feathers stained with pale yellow oil between them."""
    scale = Mat(['#04100c', '#0a1f17', '#123024', '#1d4634', '#2f6149'], 'scales', size=3, edge=1)
    body = t.limb('body')

    def feather(bone, a, b, wide=3):
        a, b = np.array(a, float), np.array(b, float)
        long = round(float(np.linalg.norm(b - a)))

        def vane(c):
            for y in range(c.h):
                w = c.w / 2 * min(1, (y + 1.4) / 3) * (1 if y < c.h - 2 else .6)
                for x in range(c.w):
                    if abs(x + .5 - c.w / 2) < w:
                        c.set(x, y, '#c9bd8e' if x == c.w // 2 else '#f4f1e4' if y < c.h * .6 else '#ded3a4')
        t.sheet(bone, (a + b) / 2, (wide, max(2, long)), vane, turn=aim(b - a, (a[1] - b[1], b[0] - a[0], 0)))
    t.box(body, (0, 23.2, 0), (8, 2, 4), scale, grow=.45)
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        t.box(arm, (s * 6, 16, 0), (4, 7, 4), scale, grow=.3)
        t.box(arm, (s * 6, 23, 0), (4, 3, 4), scale, grow=.35)
        for i in range(5):
            feather(arm, (s * 8, 19.4 - i * 1.5, 1.4), (s * (10.6 - .25 * i), 22 - i * 2.1, 4.6 - .2 * i))
        for i in range(4):
            feather(arm, (s * (5 + i), 24, 1), (s * (6.6 + 1.6 * i), 28.4 - 1.1 * i, 3.4), 3)
        for i in range(3):
            feather(body, (s * (1 + 1.3 * i), 23.6, 2.6), (s * (1.6 + 2.2 * i), 29.4 - i, 5.6), 3)
    # thin illusory tubes run from the feathers into the void
    for i, x in enumerate((-5, -2, 2, 5)):
        strand(t, f'tube{i}', body, (x, 22, 3), 4, {}, [(1, 1)] * 4, (-16, 0, 6 * (-1) ** i), turn=(-50, 0, -x * 5), sway=6, shift=i * .23,
               draw=lambda face, c: c.rect(0, 0, c.w, c.h, '#0b0d0c', alpha=130))
    breathe(t, 5)


@trait
def door_stars(t):
    """Three illusory star-doors one inside the other behind the head, and Worms of Star round the shoulders."""
    head, body = t.limb('head'), t.limb('body')
    peak = lambda w, x: round(w * (.866 - math.sqrt(max(0, 1 - (.5 + abs(x + .5 - w / 2) / w) ** 2))))
    for i, (w, h, z, colour) in enumerate(((11, 14, 5.4, '#cfe9ff'), (15, 19, 6.6, '#7fb0ff'), (19, 24, 7.8, '#8a76f0'))):
        def gate(c):
            for y in range(c.h):
                for x in range(c.w):
                    top = peak(c.w, x)
                    if y >= top:
                        rim = x in (0, c.w - 1) or y == top or y < peak(c.w, max(0, x - 1)) or y < peak(c.w, min(c.w - 1, x + 1))
                        fade = min(1, (c.h - y) / (c.h * .5))
                        c.set(x, y, colour if rim else '#141a4e', glow=rim, alpha=round((250 if rim else 90) * fade))
            for _ in range(3 + 2 * i):
                x, y = c.rnd.randrange(2, c.w - 2), c.rnd.randrange(c.h // 3, c.h * 2 // 3)
                c.set(x, y, '#ffffff', glow=True)
        b = t.bone(f'gate{i}', head, (0, 29, z))
        t.sheet(b, (0, 24 + h / 2 - i, z), (w, h), gate)
    star = ['#ffffff', '#dff3ff', '#aed8ff', '#9a9cff', '#a680f2']
    for i, (x, y, z, r, a) in enumerate(((8, 27, 1, 2, 40), (-8.4, 25.6, -.6, 2.2, 200), (6.6, 14, -4, 1.8, 120), (-6, 17, 4.6, 2, 300))):
        b = t.bone(f'worm{i}', body, (x, y, z), (0, 30 * i, a))
        at = lambda k: np.array([x, y, z]) + matrix((0, 0, 190 * (.5 - k / 5))) @ np.array([0, r, 0])
        for k in range(5):
            t.beam(b, at(k), at(k + 1), 1, 1, {}, grow=-.1 - .05 * k, draw=lambda face, c, k=k: c.rect(0, 0, c.w, c.h, star[k], glow=True))
    a = t.anim('idle', 6)
    for i in range(3):
        a.move(f'gate{i}', y=wave(.3 + .2 * i, .2 * i), z=wave(.3 + .2 * i, .3 + .2 * i))
    for i in range(4):
        a.move(f'worm{i}', x=wave(1, .3 * i), y=wave(1.6, .27 * i), z=wave(2, .19 * i + .1)).turn(f'worm{i}', z=wave(60, .2 * i), y=wave(40, .3 * i))


@trait
def emperor_crown(t):
    """The dark crown, and the black fur of the baboon on arms and shoulders."""
    dark = Mat(['#050508', '#0d0c12', '#191720', '#2b2835', '#4a4558'], 'metal', edge=1.5)
    fur = Mat(['#070709', '#111116', '#1d1d25', '#2d2d38', '#444453'], 'fur', size=3)
    head, body = t.limb('head'), t.limb('body')
    crown = t.bone('crown', head, (0, 32, 0), (-4, 0, 3))
    t.ring(crown, (0, 32.1, 0), 4.8, 8, (4, 2, 1), dark, axis='y', draw=lambda face, c: face in ('front', 'back') and c.set(c.w // 2, 0, '#7a4cc8', glow=True), start=22.5)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        p = np.array([math.sin(a) * 4.8, 32.7, -math.cos(a) * 4.8])
        long = 5 if i == 0 else 4 if i % 2 == 0 else 2.6
        t.beam(crown, p, p + [math.sin(a) * .9, long, -math.cos(a) * .9], 2 if i % 2 == 0 else 1, 1, dark, side=(math.cos(a), 0, math.sin(a)), grow=-.1)
        t.beam(crown, p + [math.sin(a) * .9, long - .3, -math.cos(a) * .9], p + [math.sin(a) * .7, long + 1.6, -math.cos(a) * .7], 1, 1, dark, grow=-.22)
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        t.box(arm, (s * 6, 22.6, 0), (4, 4, 4), fur, grow=.45)
        t.box(arm, (s * 6, 15.6, 0), (4, 5, 4), fur, grow=.38)
        for i in range(5):
            p = np.array([s * 8.2, 24.2 - 1.9 * i, (-1, 1, 0, -1, 1)[i]])
            t.beam(arm, p, p + [s * 1.3, -2.6, .5], 1, 2, fur, grow=.05)
    for i in range(7):
        x = (i - 3) * 1.9
        t.beam(body, (x, 24.4, 2.2), (x * 1.15, 20.4 - i % 2, 3.4), 3, 1, fur, grow=.04 * (i % 3))
    t.anim('idle', 5).move(crown, y=wave(.25, 0, 1, .2))


@trait
def time_worm(t):
    """A Worm of Time, transparent rings with twelve segments, wound round the left arm; a clock face without hands behind it."""
    arm, body = t.limb('left_arm'), t.limb('body')
    at = lambda k: np.array([-6 + math.cos(k * .95) * 3.4, 23.4 - k * .92, math.sin(k * .95) * 3.4])
    for k in range(12):
        def ring(face, c, k=k):
            for y in range(c.h):
                for x in range(c.w):
                    edge = y == 0
                    c.set(x, y, '#e8f4ff' if edge else ('#a9bfe0', '#8aa2cc')[(x + y) % 2], glow=edge, alpha=255 if edge else 150)
        t.beam(arm, at(k), at(k + 1), 2, 2, {}, draw=ring, grow=.25 - .035 * abs(k - 4), side=(0, 1, 0))
    p = at(0) + [0, 1.2, 0]
    t.box(arm, p, (2, 2, 2), Mat(['#8aa2cc', '#c5d8f2', '#eef7ff']), draw=lambda face, c: face == 'front' and c.set(0, 0, '#20263c'), grow=.35)
    clock = t.bone('clock', body, (0, 22, 5))

    def dial(c):
        r = c.w / 2
        for y in range(c.h):
            for x in range(c.w):
                d = math.hypot(x + .5 - r, y + .5 - r)
                k = math.degrees(math.atan2(x + .5 - r, r - y - .5)) % 30
                if d < r and (d > r - 1.1 or r * .62 < d < r * .62 + 1):
                    c.set(x, y, '#dfeaff', glow=True, alpha=200)
                elif r * .72 < d < r - 1.5 and min(k, 30 - k) < 5:
                    c.set(x, y, '#b9cdf6', glow=True, alpha=220)
                elif d < r - 1:
                    c.set(x, y, '#aebfe6', alpha=38)
    t.sheet(clock, (0, 22, 5), (21, 21), dial)
    hand = t.bone('hand', clock, (0, 22, 4.8))
    t.beam(hand, (0, 21, 4.8), (0, 29, 4.8), 1, 1, {}, draw=lit(['#ffffff', '#c9dcff']), grow=-.3)
    a = t.anim('idle', 12, keys=48)
    a.turn('hand', z=wave(38, 0, 2)).move('clock', y=wave(.4, 0, 2))


@trait
def fool_tentacles(t):
    """The ends of the Fool's cloak: slick, half transparent tentacles that writhe out of the back."""
    body = t.limb('body')

    def slick(face, c):
        for y in range(c.h):
            for x in range(c.w):
                k = (x * 2 + y * 3 + c.rnd.randrange(3)) % 9
                c.set(x, y, '#b7b3cf' if k == 0 else ('#1a1626', '#241e34', '#332b47')[min(2, x * 3 // c.w)], glow=k == 0 and c.rnd.random() < .4, alpha=205)
    for i, (x, y, out, up) in enumerate(((3, 21, 38, 40), (-3, 21, -38, 40), (3.4, 17, 52, 6), (-3.4, 17, -52, 6), (1.6, 14, 18, -14), (-1.6, 14, -18, -14))):
        k = 1 if out > 0 else -1
        strand(t, f't{i}_', body, (x, y, 2.4), 3.6, {}, [(3, 3), (3, 3), (2, 2), (2, 2), (1, 1), (1, 1)],
               [(0, 0, 0), (12, 0, k * 14), (16, 0, k * 16), (10, 0, -k * 22), (-22, 0, -k * 30), (-26, 0, -k * 30)], turn=(-60 - up, 0, out), sway=6, pace=1, shift=i * .19, lift=8, draw=slick)
    breathe(t, 6)


@trait
def fortune_wheel(t):
    """Half a wheel behind the head, as the Snake of Mercury carries it, and mercury with symbols on the cheeks and arms."""
    head = t.limb('head')
    silver = Mat(['#4a5266', '#77819a', '#a9b3c8', '#d5dcea', '#ffffff'], 'metal', edge=1.2)
    wheel = t.bone('wheel', head, (0, 28.5, 5.6))
    for r, w, g in ((9, 5, 0), (5.4, 4, -.1)):
        n = 9 if r > 6 else 6
        for k in range(n):
            a = math.radians(-90 + 180 * (k + .5) / n)
            t.box(wheel, (math.sin(a) * r, 28.5 + math.cos(a) * r, 5.6), (round(math.pi * r / n) + 1, 1, 1), silver, turn=(0, 0, -math.degrees(a)), grow=g,
                  draw=lambda face, c, k=k: face == 'front' and k % 2 == 0 and c.set(c.w // 2, 0, '#ff5a5a', glow=True))
    for k in range(7):
        a = math.radians(-90 + 30 * k)
        d = np.array([math.sin(a), math.cos(a), 0])
        t.beam(wheel, np.array([0, 28.5, 5.6]) + d * 2, np.array([0, 28.5, 5.6]) + d * 10.8, 1, 1, silver, grow=-.2)
    for s, n in SIDE:
        arm = t.limb(n + '_arm')

        def marks(face, c):
            if face in ('top', 'bottom'):
                return
            for y in range(1, c.h - 1):
                for x in range(c.w):
                    if (x * x + y * 5 + x * y) % 7 < 2:
                        c.set(x, y, '#5b647c')
        t.box(arm, (s * 6, 15, 0), (4, 6, 4), silver, grow=.3, draw=marks)
        t.box(arm, (s * 6, 18.8, 0), (4, 1, 4), silver, grow=.42)
    a = t.anim('idle', 8)
    a.turn(wheel, z=wave(9))


@trait
def giant_eye(t):
    """The single vertical eye of the giants, and their grey-blue sinews round the right arm, lit by twilight at the hand."""
    head, arm = t.limb('head'), t.limb('right_arm')

    def eye(c):
        c.art(['..h..', '.hwh.', 'hyoyh', 'hyryh', 'hokoh', 'hokoh', 'hyryh', '.hoh.', '..h..'],
              {'h': '#14202e', 'w': '#ffe0a0', 'y': '#ffc04a', 'o': '#ff8a2a', 'r': '#e2481c', 'k': '#170806'}, glow='wyor')
    t.sheet(head, (0, 28.9, -4.75), (5, 9), eye)
    sinew = Mat(['#131d2b', '#22344a', '#36506b', '#52708c', '#7e9ab0'], 'bark', size=2, edge=.8)
    t.box(arm, (6, 19.6, 0), (4, 9, 4), sinew, grow=.3)
    for i in range(9):
        a, b = i * .75, i * .75 + 1.5
        y = 23.6 - i * 1.1
        p = lambda q, y: np.array([6 + math.cos(q) * 2.9, y, math.sin(q) * 2.9])
        t.beam(arm, p(a, y), p(b, y - 1.4), 2, 1, sinew, extra=1, grow=.12 * (i % 3), side=(0, 1, 0))
    glow = ['#8c2f2a', '#d85a26', '#ff9a3a', '#ffd27a']
    t.box(arm, (6, 13.6, 0), (4, 4, 4), {}, grow=.36, draw=lambda face, c: [c.rect(0, y, c.w, 1, glow[min(3, y * 4 // c.h) if face not in ('top', 'bottom') else 3 * (face == 'bottom')], glow=True) for y in range(c.h)])
    for i in range(5):
        q = i * 1.25
        t.beam(arm, (6 + math.cos(q) * 2.6, 15, math.sin(q) * 2.6), (6 + math.cos(q) * 3, 17.6 + i % 2, math.sin(q) * 3), 1, 1, {}, draw=lit(['#a8402a', '#f0802e']), grow=-.1)


@trait
def hanged_flesh(t):
    """Black shadow and writhing flesh with eyes in it, spreading from the left shoulder."""
    m = Mat(['#0a0306', '#1c070c', '#350d14', '#541520', '#7a2430'], 'flesh', edge=.6)
    arm, body = t.limb('left_arm'), t.limb('body')
    lumps = []

    def eye(face, c):
        x, y = c.w // 2, c.h // 2
        c.rect(x - 1, y - 1, 3 if c.w > 3 else 2, 2, '#efe3c8')
        c.set(x, y - 1, '#c21a1a', glow=True)
        c.set(x, y, '#1a0204')
    for i, (bone, p, s) in enumerate(((arm, (-6, 23.2, 0), (5, 4, 5)), (arm, (-7.4, 19.6, .6), (3, 5, 4)), (arm, (-5.8, 15.4, -.4), (4, 5, 5)), (body, (-3, 22.6, -1.8), (4, 3, 2)),
                                      (body, (-2.6, 19, -2.2), (3, 4, 1)), (body, (-2.4, 21, 2.2), (5, 6, 1)), (arm, (-6, 26, .4), (3, 2, 3)))):
        b = t.bone(f'lump{i}', bone, p)
        t.box(b, p, s, m, grow=.25 + .06 * (i % 3), draw=lambda face, c, i=i: eye(face, c) if c.w > 2 and c.h > 2 and face == ('front', 'left', 'front', 'front', 'back', 'back', 'x')[i] else None)
        lumps.append(b)
    shadow = lambda face, c: c.rect(0, 0, c.w, c.h, '#08050a', alpha=190)
    for i, (x, z) in enumerate(((-7.6, -1.6), (-5, 2.2), (-7.8, 1.6), (-4.6, -2.2))):
        strand(t, f'drip{i}', arm, (x, 14, z), 2.6, {}, [(2, 2), (1, 1), (1, 1)], (0, 0, 0), sway=5, shift=i * .27, draw=shadow)
    a = breathe(t, 3)
    for i, b in enumerate(lumps):
        a.size(b, x=wave(.05, .21 * i, 1, 1), y=wave(.06, .21 * i + .3, 1, 1), z=wave(.05, .21 * i + .1, 1, 1))


@trait
def hermit_eyes(t):
    """The pair of ruthless, lashless, almost transparent eyes of the Hidden Sage, and a flux of information round the arms."""
    head = t.limb('head')
    for s, n in SIDE:
        b = t.bone('eye_' + n, head, (s * 7.6, 33.5, 3), (0, s * -12, s * 8))

        def eye(c):
            for y in range(c.h):
                for x in range(c.w):
                    u, v = (x + .5) / c.w * 2 - 1, (y + .5) / c.h * 2 - 1
                    lid = 1 - u * u
                    d = math.hypot(u * c.w / c.h, v)
                    if abs(v) < lid:
                        rim = abs(v) > lid - .3
                        colour, alpha = ('#f4fbff', 230) if rim else ('#0d1430', 235) if d < .22 else ('#9f8cff', 200) if d < .62 else ('#cfe0ff', 70)
                        c.set(x, y, colour, glow=True, alpha=alpha)
        t.sheet(b, (s * 7.6, 33.5, 3), (11, 7), eye)
    signs = ['a.aa', 'aa.a', '.aa.', 'a..a', 'aaa.', '.a.a']
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        for i in range(2):
            b = t.bone(f'text_{n}{i}', arm, (s * 6, 19 - 5 * i, 0))

            def text(face, c):
                if face in ('top', 'bottom'):
                    return
                for y in range(c.h):
                    for x in range(c.w):
                        if signs[(y * 2 + x // 4 + i) % 6][x % 4] == 'a' and y % 2 == 0:
                            c.set(x, y, '#d7c8ff' if (x + y) % 3 else '#8f7dff', glow=True, alpha=230)
            t.box(b, (s * 6, 19 - 5 * i, 0), (6, 3, 6), {}, draw=text, grow=.1)
    a = t.anim('idle', 7)
    for s, n in SIDE:
        a.move('eye_' + n, y=wave(.7, .1), x=wave(.4, .2 * s)).size('eye_' + n, y=[(0, 1), (.55, 1), (.59, .08), (.63, 1), (1, 1)], keys=50)
        for i in range(2):
            a.turn(f'text_{n}{i}', y=wave(70, .25 * i + .1 * s))


@trait
def brass_plates(t):
    """Thin brass sheets with rules in letters like mercury, hanging in the air round shoulders and back."""
    brass = Mat(['#4a3010', '#76501a', '#a57a2a', '#cfa548', '#f0d484'], 'metal', edge=1.5, rivets=True)
    body = t.limb('body')

    def law(face, c):
        if face in ('front', 'back') and c.w > 3:
            for y in range(2, c.h - 1, 2):
                for x in range(1, c.w - 1):
                    if (x * 3 + y * 5 + c.w) % 7 not in (1, 4):
                        c.set(x, y, '#e6eef6', glow=True)
    plates = []
    for i, (x, y, z, w, h, turn) in enumerate(((9.6, 24.5, 0, 5, 8, (0, 78, -12)), (-9.6, 24.5, 0, 5, 8, (0, -78, 12)), (10.6, 19, 2.6, 4, 6, (0, 62, -6)), (-10.6, 19, 2.6, 4, 6, (0, -62, 6)),
                                               (0, 23, 5, 8, 12, (0, 0, 0)), (6.4, 21, 5.4, 5, 9, (0, 20, -8)), (-6.4, 21, 5.4, 5, 9, (0, -20, 8)))):
        b = t.bone(f'plate{i}', body, (x, y, z), turn)
        t.box(b, (x, y, z), (w, h, 1), brass, draw=law, grow=-.12)
        plates.append(b)
    head = t.limb('head')
    t.box(head, (0, 30.6, -4.7), (9, 1, 1), brass, grow=.05)
    t.box(head, (0, 31.6, -4.8), (3, 3, 1), brass, draw=lambda face, c: face == 'front' and c.art(['.a.', 'aaa', '.a.'], {'a': '#e6eef6'}, glow='a'))
    for s in (1, -1):
        t.box(head, (s * 4.7, 30.6, 0), (1, 1, 9), brass, grow=.05)
    t.box(head, (0, 30.6, 4.7), (9, 1, 1), brass, grow=.05)
    a = t.anim('idle', 6)
    for i, b in enumerate(plates):
        a.move(b, y=wave(.8, i * .21), z=wave(.4, i * .33)).turn(b, z=wave(3, i * .17))


@trait
def civilisation_scroll(t):
    """An overlapping scroll of civilisation, its pictures drifting round the waist, and small turning wheels at the shoulder."""
    body = t.limb('body')
    paper = Mat(['#8c6c3c', '#b8955a', '#dcc088', '#f2e2b4'], 'plain', edge=1)
    art = [['..a..', '.aaa.', 'a.a.a', 'aaaaa'], ['a.a.a', 'aaaaa', 'aa.aa', 'aa.aa'], ['.aa..', 'a..a.', 'a..a.', '.aa.a'], ['..a..', '..aa.', '..aaa', 'aaaaa'], ['a...a', '.a.a.', '..a..', '.a.a.'], ['.aaa.', '.a.a.', '.aaa.', 'a.a.a']]
    for band, (y, r, lean, n) in enumerate(((14.6, 8.2, 9, 12), (19.4, 9.6, -13, 14))):
        tilt = t.bone(f'tilt{band}', body, (0, y, 0), (lean, 0, lean * .7))
        b = t.bone(f'band{band}', tilt, (0, y, 0))
        for k in range(n):
            if band and k > 9:
                continue
            a = 2 * math.pi * k / n
            wide = round(2 * math.pi * r / n) + 1

            def picture(c, k=k):
                c.rect(0, 0, c.w, c.h, '#e8d29a', alpha=235)
                c.rect(0, 0, c.w, 1, '#a8803e')
                c.rect(0, c.h - 1, c.w, 1, '#a8803e')
                c.art(art[(k + band * 2) % 6], {'a': '#5a3a1c' if k % 3 else '#c8641c'}, x=0, y=1, glow='')
            t.sheet(b, (math.sin(a) * r, y, math.cos(a) * r), (wide, 6), picture, turn=(0, math.degrees(a), 0))
    brass = Mat(['#4a2f12', '#80561f', '#b58436', '#e0b65c'], 'metal')
    arm = t.limb('right_arm')
    for i, (y, r) in enumerate(((23, 3), (18.6, 2))):
        g = t.bone(f'gear{i}', arm, (8.9, y, 0))
        t.ring(g, (8.9, y, 0), r - .3, 8, (2, 1, 1), brass, axis='x', grow=.05)
        t.box(g, (8.9, y, 0), (1, 2, 2), brass, draw=lambda face, c: face in ('left', 'right') and c.rect(0, 0, 1, 1, '#ffb347', glow=True))
        for k in range(4):
            q = k * math.pi / 2
            t.beam(g, (8.9, y, 0), (8.9, y + math.cos(q) * (r + .9), math.sin(q) * (r + .9)), 1, 1, brass, grow=-.2)
    a = t.anim('idle', 14, keys=28)
    spin(a, 'band0', y=1)
    spin(a, 'band1', y=-1)
    spin(a, 'gear0', x=2)
    spin(a, 'gear1', x=-3)


def spin(a, bone, x=0, y=0, z=0):
    """Whole turns: the loop closes although the last angle is not the first."""
    n = a.keys * max(abs(x), abs(y), abs(z), 1)
    a.tracks['turn', bone] = [(k / n, *(360 * v * k / n for v in (x, y, z))) for k in range(n + 1)]


@trait
def calamity_flames(t):
    """Iron-black, charred forearms, cracks glowing in them, and the purple flames of the calamity giant."""
    iron = Mat(['#08070a', '#121015', '#1e1a22', '#312b36'], 'stone', veins=False, edge=1.3)
    bones = []

    def cracks(face, c):
        for _ in range(2):
            x, y = c.rnd.randrange(c.w), 0
            while y < c.h:
                c.set(x, y, c.rnd.choice(('#ff6a3a', '#c23cff', '#ffb070')), glow=True)
                x = max(0, min(c.w - 1, x + c.rnd.choice((-1, 0, 0, 1))))
                y += c.rnd.choice((1, 1, 2))

    def flame(c):
        for y in range(c.h):
            for x in range(c.w):
                k = 1 - y / c.h
                if abs(x + .5 - c.w / 2 + math.sin(k * 6 + c.w) * k * 1.4) < c.w / 2 * (1 - k) ** .6:
                    j = min(3, int(k * 4.2))
                    c.set(x, y, ('#ffe0ff', '#e58cff', '#a63cf0', '#5a1aa8')[j], glow=True, alpha=(245, 225, 190, 130)[j])
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        t.box(arm, (s * 6, 15, 0), (4, 6, 4), iron, draw=cracks, grow=.35)
        t.box(arm, (s * 6, 23, 0), (5, 3, 5), iron, draw=cracks, grow=.12)
        for k in range(3):
            t.beam(arm, (s * (7.4 + .5 * k), 24, 1.6 - 1.6 * k), (s * (9.6 + .4 * k), 27 - k, 2 - 1.8 * k), 2 if k < 2 else 1, 1, iron)
        for i, (p, size) in enumerate((((s * 6, 24.4, 0), (7, 10)), ((s * 6, 17.6, 0), (7, 6)))):
            b = t.bone(f'fire_{n}{i}', arm, p)
            for turn in (45, -45):
                t.sheet(b, np.array(p) + [0, size[1] / 2 - 1, 0], size, flame, turn=(0, turn, 0))
            bones.append(b)
    a = t.anim('idle', 1.4)
    for i, b in enumerate(bones):
        a.size(b, x=wave(.1, .3 * i, 2, 1), y=wave(.18, .27 * i, 1, 1), z=wave(.1, .3 * i, 2, 1)).turn(b, x=wave(5, .2 * i), z=wave(6, .21 * i, 2))


@trait
def sun_feathers(t):
    """Of the Sunbird: small wings of golden flame at the shoulder blades and a sun between them."""
    body = t.limb('body')
    fire = ['#ffffff', '#fff2b0', '#ffd050', '#ff9a24', '#e2600f']
    for s, n in SIDE:
        wing = t.bone('wing_' + n, body, (s * 1.6, 21.6, 2.6), (0, s * 24, 0))
        for i in range(8):
            a = math.radians(68 - i * 19)
            d = np.array([s * math.cos(a), math.sin(a), .16])
            long = (8, 10, 11, 11, 10, 8, 7, 5)[i]
            p = np.array([s * (1.8 + .35 * i if i < 5 else 3), 21.8 - .25 * i, 2.8 + .12 * i])

            def vane(c):
                for y in range(c.h):
                    k = y / (c.h - 1)  # 0 at the tip
                    w = c.w / 2 * min(1, .25 + k * 2.2) * (1 if k < .85 else .7)
                    for x in range(c.w):
                        if abs(x + .5 - c.w / 2) < w:
                            c.set(x, y, fire[min(4, int((1 - k) * 4.6))] if x != c.w // 2 else fire[max(0, int((1 - k) * 4.6) - 1)], glow=True)
            t.sheet(wing, p + d * long / 2, (3, long), vane, turn=aim(d, (-d[1], d[0], 0)))
    sun = t.bone('sun', body, (0, 21.4, 3.6))
    for turn in ((0, 0, 0), (0, 0, 45)):
        t.box(sun, (0, 21.4, 3.6), (4, 4, 1), {}, turn=turn, draw=lambda face, c: c.rect(0, 0, c.w, c.h, '#fff6cc' if face in ('front', 'back') else '#ffd050', glow=True), grow=.1 if turn[2] else 0)
    for k in range(8):
        d = matrix((0, 0, 45 * k)) @ np.array([0, 1, 0])
        t.beam(sun, np.array([0, 21.4, 3.6]) + d * 2.6, np.array([0, 21.4, 3.6]) + d * (5.4 if k % 2 == 0 else 4.2), 1, 1, {}, draw=lit(['#ff9a24', '#ffd050']), grow=-.15)
    a = t.anim('idle', 3)
    for s, n in SIDE:
        a.turn('wing_' + n, y=wave(9 * s, .1), z=wave(5 * s))
    a.turn(sun, z=wave(22, 0))


@trait
def book_eyes(t):
    """Thick books of the illusory tower circling the player, a brass eye on each."""
    body = t.limb('body')
    orbit = t.bone('orbit', body, (0, 22, 0))
    covers = (['#1a0f16', '#2c1a24', '#442835', '#5c3a48'], ['#0d1420', '#17233a', '#243452', '#38507a'], ['#1c1408', '#33260f', '#4e3a18', '#6f5526'], ['#0c0a10', '#17131e', '#241e2e', '#362e44'])
    for i in range(4):
        a = i * math.pi / 2 + .4
        p = np.array([math.sin(a) * 12, 23 + (2, -4, 4, -1)[i], math.cos(a) * 12])
        b = t.bone(f'book{i}', orbit, p, (0, math.degrees(a) + 180, (12, -9, 7, -14)[i]))
        cover = Mat(covers[i], 'plain', edge=1.2)
        page = Mat(['#a08a62', '#c9b48a', '#e6d6b0'], 'cloth', size=1)

        def eye(face, c):
            if face == 'front':
                c.art(['.bbb.', 'bwywb', 'bykyb', 'bwywb', '.bbb.'], {'b': '#a87a2a', 'w': '#f0d080', 'y': '#ffcf4a', 'k': '#0a0508'}, x=0, y=1, glow='wy')
            if face == 'back':
                c.rect(1, 2, c.w - 2, 1, '#a87a2a')
        t.box(b, p, (5, 7, 3), cover, right=page, top=page, bottom=page, draw=eye)
        t.box(b, p + [0, -4, -1.2], (1, 2, 0), {}, draw=lambda face, c: c.rect(0, 0, 1, 2, '#050308'))
    a = t.anim('idle', 16, keys=32)
    spin(a, 'orbit', y=1)
    for i in range(4):
        a.move(f'book{i}', y=wave(1.4, .25 * i, 2)).turn(f'book{i}', z=wave(6, .25 * i, 2))


@trait
def tyrant_tentacles(t):
    """Thick octopus arms from the back, silver-white lightning between them."""
    body = t.limb('body')
    m = Mat(['#071b2c', '#0d2f47', '#164a66', '#246b87', '#4297ac'], 'flesh', size=3, edge=.8)

    def suckers(face, c):
        if face == 'front':
            for y in range(0, c.h, 2):
                c.set(c.w // 2, y, '#bfe0dc')
                if c.w > 2:
                    c.set(c.w // 2 - 1, y, '#8fbdc0')
    for i, (x, y, out, up) in enumerate(((3, 21.6, 58, 30), (-3, 21.6, -58, 30), (3, 17, 46, -6), (-3, 17, -46, -6))):
        k = 1 if out > 0 else -1
        strand(t, f'arm{i}_', body, (x, y, 2.6), 4, m, [(4, 4), (3, 3), (3, 3), (2, 2), (2, 2), (1, 1)],
               [(0, 0, 0), (10, 0, k * 12), (14, 0, k * 14), (8, 0, -k * 30), (0, 0, -k * 40), (0, 0, -k * 44)], turn=(-58 - up, 0, out), sway=5, shift=i * .23, lift=7, draw=suckers)
    a = breathe(t, 5)
    for i, s in enumerate((1, -1)):
        b = t.bone(f'bolt{i}', body, (s * 8, 21, 5))

        def bolt(c, i=i):
            x = c.w // 2
            for y in range(c.h):
                c.set(x, y, '#ffffff', glow=True)
                c.set(x + 1, y, '#a9c8ff', glow=True, alpha=150)
                x = max(0, min(c.w - 1, x + c.rnd.choice((-2, -1, 1, 1))))
        t.sheet(b, (s * 8, 21, 5), (9, 15), bolt, turn=(0, s * 20, s * 24))
        flash = lambda p, i=i: 1 if (p * 10 + i * 3.4) % 5 < .55 else .01
        a.size(b, x=flash, y=flash, z=flash, keys=60)


@trait
def dragon_scales(t):
    """Of the Mind Dragon: scales like grayish-white slabs with engraved signs, small wings with metallic bones, a tail."""
    slab = Mat(['#4d4f56', '#6e7178', '#92959b', '#b6b9bd', '#dadcdd'], 'stone', edge=1.7, veins=False)
    bone = Mat(['#4a4438', '#7a6f58', '#a89c7c', '#d2c8a4'], 'metal')
    body = t.limb('body')

    def sign(face, c):
        if c.w > 2 and c.h > 2 and face not in ('top', 'bottom'):
            c.set(c.w // 2, c.h // 2, '#e8c860', glow=True)
            c.set(c.w // 2 - 1, c.h // 2 - 1, '#54565e')
            c.set(c.w // 2, c.h // 2 - 1, '#54565e')
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        for i, (y, w, out) in enumerate(((24, 5, 0), (21.4, 4, .5), (17.6, 4, .3), (15, 4, .5), (12.6, 3, .3))):
            t.box(arm, (s * (7.6 + out * .4), y - .4, 0), (2, 4 if i < 2 else 3, w), slab, turn=(0, 0, s * (24 if i < 2 else 12)), draw=sign, grow=.05 * (i % 2))
        wing = t.bone('wing_' + n, body, (s * 1.8, 21, 2.4), (0, s * 26, 0))
        root = np.array([s * 1.8, 21, 2.6])
        elbow, tip = root + [s * 5, 5, 1], root + [s * 12, 3.6, 1]
        t.beam(wing, root, elbow, 2, 1, bone)
        t.beam(wing, elbow, tip, 1, 1, bone)

        def skin(c, s=s):
            pts = [(0, 6), (6, 0), (14, 2), (11, 6), (12, 11), (7, 9), (5, 14), (2, 10)]
            pts = pts if s < 0 else [(c.w - x, y) for x, y in pts]
            c.shape(pts, Mat(['#4a4b52', '#62646b', '#7c7e85'], 'plain'), outline='#3a3b42')
            for x, y in ((11, 5), (11, 10), (6, 8), (4, 12)):
                x = x if s < 0 else c.w - x
                c.line(6 if s < 0 else c.w - 7, 1, x, y, '#b7ab84')
        t.sheet(wing, root + [s * 6, -1.6, .7], (14, 15), skin)
    for i in range(4):
        t.box(body, (0, 23.4 - 2.9 * i, 2.5), (4 - i % 2, 3, 1), slab, draw=sign, turn=(-14, 0, 0), grow=.1)
    strand(t, 'tail', body, (0, 13, 2), 3.6, slab, [(4, 3), (3, 3), (3, 2), (2, 2), (1, 1)], [(-34, 0, 0), (-8, 0, 0), (-10, 0, 0), (-14, 0, 0), (-14, 0, 0)], sway=4, lift=-8)
    head = t.limb('head')
    for s in (1, -1):
        for i in range(3):
            t.beam(head, (s * 4.4, 31 - i * 2.2, 1 + i * .6), (s * 5.6, 32.4 - i * 2.4, 4.6 - i * .4), 2 - (i > 1), 1, slab, side=(0, 1, 0), grow=-.05 * i)
    a = breathe(t, 5)
    for s, n in SIDE:
        a.turn('wing_' + n, y=wave(7 * s, .1), z=wave(4 * s))


@trait
def mummy_bandages(t):
    """The vessel that binds the curses: yellowing bandages round arms, neck and one eye, roots and thorns growing through them."""
    cloth = Mat(['#6d5b38', '#94804f', '#b9a56f', '#d8c893', '#ece0b6'], 'bark', size=3, edge=.8, soft=.2)
    root = Mat(['#1f130a', '#342111', '#4f351c', '#6e4d2b'], 'bark', size=2)
    head, body = t.limb('head'), t.limb('body')

    def wraps(face, c):
        if face in ('top', 'bottom'):
            return
        for y in range(c.h):
            for x in range(c.w):
                if (y * 2 + (x if face in ('front', 'left') else -x)) % 5 == 0:
                    c.set(x, y, '#5e4d2e')
    for s, n in SIDE:
        arm = t.limb(n + '_arm')
        t.box(arm, (s * 6, 16, 0), (4, 8, 4), cloth, draw=wraps, grow=.32)
        for i, (y, z) in enumerate(((13, 2.3), (17, -2.2))):
            strand(t, f'end_{n}{i}', arm, (s * 7, y, z), 2.6, cloth, [(2, 1), (2, 1), (1, 1)], (-8, 0, s * 6), sway=8, shift=.25 * i + .1 * s, lift=-20)
    t.box(body, (0, 23.4, 0), (8, 3, 4), cloth, draw=wraps, grow=.36)
    t.box(body, (0, 17.6, 0), (8, 3, 4), cloth, draw=wraps, grow=.3)
    t.box(head, (0, 28, 0), (8, 2, 8), cloth, draw=wraps, turn=(0, 0, 14), grow=.85)
    strand(t, 'knot', head, (-3, 27, 5), 3, cloth, [(2, 1), (2, 1), (1, 1)], (-6, 0, 0), turn=(-14, 0, -8), sway=7, lift=-18)
    for i, (p, d) in enumerate((((3, 22, 2.6), (3, 4, 3.4)), ((-2, 20, 2.6), (-4, 2.4, 3)), ((1, 17, 2.6), (2, -1.6, 4)), ((-4, 24, 0), (-2, 4, 1)))):
        p, d = np.array(p, float), np.array(d, float)
        t.beam(body, p, p + d, 2, 1, root)
        t.beam(body, p + d * .9, p + d * 1.5 + [d[1] * .3, 1, 0], 1, 1, root)
        t.beam(body, p + d * .6, p + d * .6 + [-d[1] * .4, 1.6, .6], 1, 1, root, grow=-.2)
        if i % 2 == 0:
            t.box(body, p + d * 1.5 + [d[1] * .3, 1.4, 0], (2, 2, 2), Mat(['#4a0812', '#8a1420', '#c22a34']), turn=(20, 45, 10))
    breathe(t, 4)


# ---------------------------------------------------------------- pictures
class Worn(render.Model):
    folder = 'traits'

    def quads(self, poses):
        return super().quads(poses) + render.dummy(0)


def picture(id):
    m = Worn(id)
    box = render.dummy(0) + [(np.array([-13., 4, -8]), np.array([26., 0, 0]), np.array([0, 34., 16]), 0, np.array([0, 0, 1.]), True)]
    im = Image.new('RGB', (780, 300))
    for i, view in enumerate(('front', 'q34', 'back34')):
        im.paste(render.draw(m, [('idle', .3, 1)], view, (260, 300), box=box), (260 * i, 0))
    ImageDraw.Draw(im).text((5, 3), id, (0, 0, 0))
    return im


if __name__ == '__main__':
    asked = sys.argv[2:] or list(TRAITS)
    for id in asked:
        write(id)
    if sys.argv[1:]:
        with Pool() as pool:
            pictures = pool.map(picture, asked)
        columns = min(3, len(pictures))
        sheet = Image.new('RGB', (780 * columns, 300 * math.ceil(len(pictures) / columns)))
        for i, im in enumerate(pictures):
            sheet.paste(im, (780 * (i % columns), 300 * (i // columns)))
        sheet.save(sys.argv[1])
