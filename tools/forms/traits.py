"""Bodily changes of Beyonders, drawn on the player's own body. Only what the novel's wiki lists for a pathway (owner, 2026-12-26).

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
def locks(t, ramp, back, wavy=0.):
    """Long hair behind, below the player's own: `back` is the length of the locks from right to left. The colour of the hair on the
    skin itself is `HairColour` in the mod; the ramps are the same."""
    m = Mat(ramp, 'fur', size=5, edge=.4, soft=.25)
    head = t.limb('head')
    n = len(back)
    for i, long in enumerate(back):  # it lies on the back, so few degrees, loosely curved
        strand(t, f'back{i}', head, ((i - (n - 1) / 2) * 8.4 / n, 27.4, 4.7 + .3 * (i % 2)), long / 4, m, [(3, 2), (3, 1), (2, 1), (2, 1)],
               [(3, 0, 0), (-2, 0, wavy), (0, 0, -2 * wavy), (-1, 0, 2 * wavy)], sway=1.7, shift=.13 * i, lift=9)
    breathe(t, 5)


@trait
def long_black_hair(t):
    locks(t, ['#050509', '#0d0d14', '#181822', '#272834', '#424456'], [13, 16, 18, 16, 14])


@trait
def long_brown_hair(t):
    locks(t, ['#201008', '#43240f', '#673c1c', '#8c5a2c', '#b98a50'], [12, 15, 16, 14, 12], wavy=5)


# ---------------------------------------------------------------- growths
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
