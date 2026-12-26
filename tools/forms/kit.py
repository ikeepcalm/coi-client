"""Models, textures and animations of the mythical forms, written as Python and exported for the mod's `FormModel`.

Author space: +y up, the creature looks along -z, its RIGHT hand is on +x, 16 units are one block, feet at y = 0.
Turns are degrees (x, y, z), applied Rz Ry Rx: +x leans back / looks up, +y turns to its left, +z tips to its left.
Bone pivots and cubes are absolute coordinates in the un-turned model, as in Blockbench; a bone's rest turn carries its
cubes and its children. The export turns everything half round z into Minecraft's own model space (y down).

One texture pixel is one unit. Colours come from ramps (dark to light, shift the hue along the way), light from above.
"""
import json
import math
import random
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'src/main/resources/assets/coi-client'
FACES = ('front', 'back', 'right', 'left', 'top', 'bottom')
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in range(0, 6, 2))
    return tuple(int(v) for v in c[:3])


# ---------------------------------------------------------------- materials

class Mat:
    """A ramp plus a grain. `ramp`: 3 to 8 colours, dark to light. `glow`: lit at night. `veil`: 0..1, see-through body.
    `lit`: how light the middle of a face is (0..1). `soft`: 0 hard flat steps, 1 more dither. `edge`: strength of the rim light."""

    def __init__(self, ramp, grain='plain', glow=False, veil=None, lit=.55, contrast=1., edge=1., soft=.5, size=4, **opt):
        self.ramp, self.grain, self.glow, self.veil = [rgb(c) for c in ramp], grain, glow, veil
        self.lit, self.contrast, self.edge, self.soft, self.size, self.opt = lit, contrast, edge, soft, size, opt

    def but(self, **change):
        m = Mat.__new__(Mat)
        m.__dict__ = dict(self.__dict__, opt=dict(self.opt))
        for k, v in change.items():
            if k == 'ramp':
                v = [rgb(c) for c in v]
            if k in m.__dict__:
                setattr(m, k, v)
            else:
                m.opt[k] = v
        return m

    def paint(self, face, w, h, rnd):
        t = self.tone(face, w, h, rnd)
        return self.ink(t, w, h)

    def ink(self, t, w, h):
        """Tones 0..1 to ramp colours with a little ordered dither."""
        d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] * self.soft
        n = len(self.ramp)
        i = np.clip(np.floor(np.clip(t, 0, .999) * n + d), 0, n - 1).astype(int)
        out = np.zeros((h, w, 4), np.uint8)
        out[..., :3] = np.array(self.ramp, np.uint8)[i]
        out[..., 3] = 255 if self.veil is None else round(255 * self.veil)
        return out

    def tone(self, face, w, h, rnd):
        y, x = np.mgrid[0:h, 0:w].astype(float)
        base = self.lit + {'top': .16, 'bottom': -.24, 'front': .03, 'back': -.03}.get(face, 0.)
        t = np.full((h, w), base)
        if face not in ('top', 'bottom') and h > 2:
            t += .13 * (.5 - y / (h - 1))
        t += self.contrast * getattr(self, '_' + self.grain)(face, w, h, x, y, rnd)
        if self.edge and w > 3 and h > 3:
            e = .13 * self.edge
            t[0, :] += e
            t[-1, :] -= e * 1.2
            t[:, 0] += e * .4
            t[:, -1] -= e * .5
        return t

    def _noise(self, w, h, rnd, cell=1.):
        g = np.array([[rnd.random() for _ in range(int(w / cell) + 3)] for _ in range(int(h / cell) + 3)])
        ys, xs = np.mgrid[0:h, 0:w] / cell
        y0, x0 = ys.astype(int), xs.astype(int)
        fy, fx = ys - y0, xs - x0
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
        b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
        return a * (1 - fy) + b * fy - .5

    def _plain(self, face, w, h, x, y, rnd):
        return .16 * self._noise(w, h, rnd, 3) + .06 * self._noise(w, h, rnd)

    def _flesh(self, face, w, h, x, y, rnd):
        n = self._noise(w, h, rnd, 4)
        return .34 * n + .1 * self._noise(w, h, rnd, 1.5) - .22 * (np.abs(self._noise(w, h, rnd, 5)) < .035)

    def _fur(self, face, w, h, x, y, rnd):
        """Hanging tufts: columns of 1 to 2 px, each lock light on top and dark at its tip."""
        t = np.zeros((h, w))
        c = 0
        while c < w:
            n = rnd.choice((1, 1, 2))
            row = -rnd.randrange(self.size + 2)
            while row < h:
                long = rnd.randrange(self.size, self.size * 2 + 1)
                for k in range(max(row, 0), min(row + long, h)):
                    t[k, c:c + n] = .17 - .36 * (k - row) / long
                row += long
            c += n
        return t + .08 * self._noise(w, h, rnd)

    def _scales(self, face, w, h, x, y, rnd):
        """Staggered shingles, `size` px wide."""
        s = max(3, self.size)
        high = max(2, round(s * .75))
        r = (y // high).astype(int)
        u = (x + (r % 2) * (s // 2)) % s
        v = y % high
        t = .16 - .3 * v / max(high - 1, 1)
        corner = (v == high - 1) & ((u == 0) | (u == s - 1))
        t = np.where((u == 0) & (v > 0), t - .2, t)
        t = np.where(corner, t - .16, t)
        t = np.where((v == 0) & (u == s // 2), t + .12, t)
        return t + .1 * self._noise(w, h, rnd, 5)

    def _feathers(self, face, w, h, x, y, rnd):
        """Long overlapping vanes with a pale shaft."""
        s = max(3, self.size)
        high = s * 2
        r = (y // high).astype(int)
        u = (x + (r % 2) * (s // 2)) % s
        v = y % high
        t = .18 - .34 * v / (high - 1)
        t = np.where(u == s // 2, t + .13, t)
        t = np.where(u == 0, t - .22, t)
        return t + .07 * self._noise(w, h, rnd, 2)

    def _metal(self, face, w, h, x, y, rnd):
        """Brushed plate: a diagonal sheen, fine scratches, `rivets` in the corners."""
        t = .2 * np.sin((x + y * .6) / max(w, h, 6) * 5 + rnd.random() * 6) * .6 + .07 * self._noise(w, h, rnd)
        for _ in range(w * h // 90):
            a, b = rnd.randrange(h), rnd.randrange(w)
            t[a, b:b + rnd.randrange(2, 5)] += rnd.choice((-.14, .12))
        if self.opt.get('rivets') and w > 5 and h > 5:
            for a, b in ((1, 1), (1, w - 2), (h - 2, 1), (h - 2, w - 2)):
                t[a, b] += .3
                if a + 1 < h:
                    t[a + 1, b] -= .2
        return t

    def _cloth(self, face, w, h, x, y, rnd):
        """Folds falling down, deeper towards the hem."""
        if face in ('top', 'bottom'):
            return .1 * self._noise(w, h, rnd, 3)
        p, q = rnd.random() * 6, rnd.random() * 6
        k = 6.28 / max(self.size + 2, 3)
        deep = .35 + .65 * y / max(h - 1, 1)
        return .19 * deep * (np.sin(x * k + p + .5 * np.sin(y * .25 + q)) + .4 * np.sin(x * k * 2.3 + q)) + .05 * self._noise(w, h, rnd)

    def _bone(self, face, w, h, x, y, rnd):
        t = .15 * self._noise(w, h, rnd, 3) + .05 * self._noise(w, h, rnd)
        for _ in range(w * h // 70):  # pits and hair cracks
            a, b = rnd.randrange(h), rnd.randrange(w)
            for _ in range(rnd.randrange(1, 5)):
                t[a, b] -= .24
                a, b = min(h - 1, a + 1), min(w - 1, max(0, b + rnd.choice((-1, 0, 1))))
        return t

    def _bark(self, face, w, h, x, y, rnd):
        """Ridges along the grain with dark clefts and a knot now and then."""
        n = self._noise(w, h, rnd, 6)
        ridge = np.sin(x * 6.28 / max(self.size, 2) + n * 7 + rnd.random() * 6)
        t = .17 * ridge + .1 * self._noise(w, h, rnd, 2) - .2 * (ridge < -.8)
        if w > 6 and h > 8 and rnd.random() < .5:
            cy, cx = rnd.uniform(3, h - 4), rnd.uniform(3, w - 4)
            d = np.hypot((x - cx), (y - cy) * .7)
            t = np.where(d < 2.6, .15 * np.cos(d * 3) - .16, t)
        return t

    def _stone(self, face, w, h, x, y, rnd):
        """Marble or rock: soft clouds, thin `veins`."""
        n = self._noise(w, h, rnd, 5) + .5 * self._noise(w, h, rnd, 2.5)
        t = .22 * n
        if self.opt.get('veins', True):
            t -= .2 * (np.abs(self._noise(w, h, rnd, 7) + .12 * self._noise(w, h, rnd, 2)) < .03)
        return t

    def _crystal(self, face, w, h, x, y, rnd):
        s = max(self.size, 3)
        a = ((x + y * .8 + rnd.randrange(9)) // s) % 3
        b = ((x - y * .6 + rnd.randrange(9)) // (s + 2)) % 2
        return .16 * (a - 1) + .1 * b + .05 * self._noise(w, h, rnd)

    def _flame(self, face, w, h, x, y, rnd):
        """Hot at the bottom, tongues going up."""
        if face in ('top', 'bottom'):
            return .2 * self._noise(w, h, rnd, 2)
        n = self._noise(w, h, rnd, 3)
        return .5 * (y / max(h - 1, 1) - .5) + .3 * n + .12 * np.sin(x * 2.1 + n * 6)

    def _stars(self, face, w, h, x, y, rnd):
        """Night: slow clouds; the stars themselves are set by `specks`."""
        return .3 * self._noise(w, h, rnd, 6) + .1 * self._noise(w, h, rnd, 2)


# ---------------------------------------------------------------- one face of a cube, or a flat picture

class Canvas:
    """`px`: colour and alpha; `lit`: which pixels glow. (0, 0) is top left, seen from outside; on top and bottom faces the
    creature's front is at the lower edge."""

    def __init__(self, face, w, h, rnd, px=None, lit=False):
        self.face, self.w, self.h, self.rnd = face, w, h, rnd
        self.px = np.zeros((h, w, 4), np.uint8) if px is None else px
        self.lit = np.full((h, w), bool(lit))

    def set(self, x, y, colour, glow=False, alpha=255):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y, x] = (*rgb(colour), alpha) if colour is not None else (0, 0, 0, 0)
            self.lit[y, x] = glow and colour is not None

    def rect(self, x, y, w, h, colour, glow=False, alpha=255):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.set(i, j, colour, glow, alpha)

    def line(self, x0, y0, x1, y1, colour, glow=False, alpha=255):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for k in range(n + 1):
            self.set(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n), colour, glow, alpha)

    def art(self, rows, pal, x=0, y=0, glow='', flip=False):
        """Pixel art as strings; `pal`: letter to colour, '.' or ' ' leaves the pixel, '!' cuts a hole; letters in `glow` shine."""
        for j, row in enumerate(rows):
            for i, c in enumerate(row[::-1] if flip else row):
                if c == '!':
                    self.set(x + i, y + j, None)
                elif c not in '. ':
                    self.set(x + i, y + j, pal[c], c in glow)

    def fill(self, mat, mask=None):
        """Lay a material over the canvas, only where `mask` (h x w bool) is true."""
        px = mat.paint(self.face, self.w, self.h, self.rnd)
        mask = np.ones((self.h, self.w), bool) if mask is None else mask
        self.px[mask] = px[mask]
        self.lit[mask] = mat.glow

    def shape(self, pts, mat, outline=None):
        """A filled polygon with crisp pixels; `outline`: colour of its rim. Good for wings, flames, hair, fins on flat sheets."""
        y, x = np.mgrid[0:self.h, 0:self.w] + .5
        inside = np.zeros((self.h, self.w), bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 == y1:
                continue
            cross = (y0 > y) != (y1 > y)
            inside ^= cross & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        self.fill(mat, inside)
        if outline:
            pad = np.pad(inside, 1)
            core = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
            rim = inside & ~core
            self.px[rim] = (*rgb(outline), 255)
        return inside

    def specks(self, n, colours, glow=True):
        for _ in range(n):
            self.set(self.rnd.randrange(self.w), self.rnd.randrange(self.h), self.rnd.choice(colours), glow)

    def rim(self, colour, sides='bottom', thick=1, glow=False):
        for side in sides.split():
            x, y, w, h = {'top': (0, 0, self.w, thick), 'bottom': (0, self.h - thick, self.w, thick),
                          'left': (0, 0, thick, self.h), 'right': (self.w - thick, 0, thick, self.h)}[side]
            self.rect(x, y, w, h, colour, glow)

    def ragged(self, deep=3, side='bottom'):
        """Eat an uneven edge out of the sheet."""
        long = self.w if side in ('bottom', 'top') else self.h
        d = self.rnd.randrange(deep + 1)
        for i in range(long):
            if self.rnd.random() < .6:
                d = max(0, min(deep, d + self.rnd.choice((-1, 1, -2, 2))))
            for k in range(d):
                self.set(*{'bottom': (i, self.h - 1 - k), 'top': (i, k), 'left': (k, i), 'right': (self.w - 1 - k, i)}[side], None)


# ---------------------------------------------------------------- turns

def matrix(turn):
    x, y, z = (math.radians(v) for v in turn)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def degrees(m):
    sy = -m[2, 0]
    if abs(sy) > .999999:
        return (math.degrees(math.atan2(math.copysign(1, sy) * m[0, 1], m[1, 1])), math.copysign(90., sy), 0.)
    return tuple(math.degrees(v) for v in (math.atan2(m[2, 1], m[2, 2]), math.asin(sy), math.atan2(m[1, 0], m[0, 0])))


def aim(direction, side=(1, 0, 0)):
    """The turn that lays a box's +y along `direction`, with its x as near to `side` as it can be."""
    y = np.asarray(direction, float)
    y = y / np.linalg.norm(y)
    x = np.asarray(side, float)
    if abs(x @ y) > .98 * np.linalg.norm(x):
        x = np.array([0, 0, 1.])
    x = x - (x @ y) * y
    x /= np.linalg.norm(x)
    return degrees(np.stack([x, y, np.cross(x, y)], 1))


# ---------------------------------------------------------------- the model

class Form:
    folder = 'forms'

    def __init__(self, id, scale=1., tag=None, stride=2.4, look=None):
        """`tag`: height of the name tag in blocks (default: the top of the model). `stride`: blocks walked per walk cycle, so
        that feet do not slide. `look`: bone -> share (0..1) of the head's turn it takes, e.g. {'neck': .4, 'head': .6}."""
        self.id, self.scale, self.tag, self.stride, self.look = id, scale, tag, stride, look or {}
        self.bones, self.items, self.anims, self.sheets = {}, {}, {}, []
        self.count = 0

    # -- bones and cubes
    def bone(self, name, parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
        assert name not in self.bones, f'{self.id}: bone {name} twice'
        assert parent is None or parent in self.bones, f'{self.id}: {name} hangs on missing {parent}'
        self.bones[name] = dict(parent=parent, at=np.array(at, float), turn=tuple(map(float, turn)), cubes=[])
        return name

    def item(self, hand, bone, at, turn=(0, 0, 0), size=1.):
        """Where the held item sits: 'right' or 'left'. At turn 0 the arm is taken to hang down and the tool points forward."""
        self.items[hand] = dict(bone=self.bone('item_' + hand, bone, at, turn), size=size)

    def cube(self, bone, at, size, skin, turn=None, pivot=None, grow=0., draw=None, only=None, **faces):
        """A box from its lowest corner `at` (x, y, z) with whole-number `size`. `skin`: a Mat, or {face: Mat, 'all': Mat}
        (also by keyword: top=..., front=...). `turn` spins it about `pivot` (default: its middle). `grow` puffs it up without
        changing the texture; use it (.02 to .3) to keep faces of overlapping boxes from flickering. `draw(face, canvas)` adds
        details. `only`: the faces to build, e.g. 'front back'."""
        size = tuple(int(v) for v in size)
        assert min(size) >= 0 and sorted(size)[1] > 0, f'{self.id}/{bone}: size {size}'
        at = np.array(at, float)
        if turn is not None and any(turn):
            pivot = at + np.array(size) / 2 if pivot is None else np.array(pivot, float)
            self.count += 1
            bone = self.bone(f'{bone}~{self.count}', bone, pivot, turn)
        skins = skin if isinstance(skin, dict) else {'all': skin}
        skins = {**skins, **faces}
        flat = size.index(0) if 0 in size else None
        kept = ('right', 'top', 'front')[flat:flat + 1] if flat is not None else tuple(only.split()) if only else FACES
        w, h, d = size
        pictures = {}
        for face in kept:
            fw, fh = {'front': (w, h), 'back': (w, h), 'right': (d, h), 'left': (d, h), 'top': (w, d), 'bottom': (w, d)}[face]
            rnd = random.Random(zlib.crc32(f'{self.id}{bone}{len(self.bones[bone]["cubes"])}{face}'.encode()))
            mat = skins.get(face, skins.get('all'))
            c = Canvas(face, fw, fh, rnd, mat.paint(face, fw, fh, rnd) if mat else None, mat.glow if mat else False)
            if draw:
                draw(face, c)
            pictures[face] = c
        self.bones[bone]['cubes'].append(dict(at=at, size=size, grow=grow, pictures=pictures, all=kept == FACES))
        return bone

    def box(self, bone, middle, size, skin, **more):
        """A cube given by its middle."""
        return self.cube(bone, np.array(middle, float) - np.array(size) / 2, size, skin, **more)

    def beam(self, bone, a, b, wide, deep, skin, side=(1, 0, 0), extra=0, **more):
        """A box laid from point a to point b (its top end is b), `wide` along `side`."""
        a, b = np.array(a, float), np.array(b, float)
        long = max(1, round(float(np.linalg.norm(b - a)) + extra))
        return self.box(bone, (a + b) / 2, (wide, long, deep), skin, turn=aim(b - a, side), **more)

    def sheet(self, bone, middle, size, draw, turn=None, axis='z', pivot=None):
        """A flat picture seen from both sides, clear where nothing is drawn: `draw(canvas)`. `size`: (wide, high). `axis`: what it
        faces: 'z' (left edge = its right hand side, +x), 'x' (right edge = front) or 'y' (lying; lower edge = front)."""
        w, h = size
        full = {'z': (w, h, 0), 'x': (0, h, w), 'y': (w, 0, h)}[axis]
        return self.box(bone, middle, full, {}, turn=turn, pivot=pivot, draw=lambda face, c: draw(c))

    def chain(self, name, parent, at, steps, make, turn=(0, 0, 0)):
        """Bones one after the other, for tails, necks, tentacles, locks of hair. `steps`: list of (offset to the next joint, rest
        turn of this joint). `make(i, bone, at, step)` puts the cubes on. Returns the bone names."""
        names, at = [], np.array(at, float)
        for i, (step, bend) in enumerate(steps):
            bend = np.array(bend, float) + (np.array(turn, float) if i == 0 else 0)
            names.append(self.bone(f'{name}{i}', names[-1] if names else parent, at, bend))
            make(i, names[-1], at.copy(), np.array(step, float))
            at = at + np.array(step, float)
        return names

    def ring(self, bone, middle, radius, n, size, skin, axis='z', start=0., grow=0., **more):
        """`n` boxes on a circle, their x along it and their y pointing out. axis: what the ring's hole looks along."""
        for k in range(n):
            a = 360 / n * k + start
            out = matrix((0, 0, a)) @ np.array([0, 1, 0])
            turn = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]) if axis == 'z' else matrix((90, 0, 0)) if axis == 'y' else matrix((0, 90, 0))
            self.box(bone, np.array(middle, float) + turn @ out * radius, size, skin, turn=degrees(turn @ matrix((0, 0, a))), grow=grow, **more)

    # -- animation
    def anim(self, name, seconds, loop=True, keys=16):
        """idle, walk, air loop; attack and appear play once. docs/MYTHICAL_FORMS.md says when each one runs."""
        assert name in ('idle', 'walk', 'air', 'attack', 'appear'), name
        self.anims[name] = a = Anim(self, seconds, loop, keys)
        return a

    # -- output
    def export(self):
        rects, atlas, lit, size, behind = self.pack()
        # what shines is in the glow layer only: drawn twice, it would be dull at night
        shown = np.where(lit[..., None], 0, atlas).astype(np.uint8)
        solid = atlas[..., 3] >= 250
        base, veil = shown.copy(), shown.copy()
        base[~solid] = 0
        veil[solid] = 0
        shines = lit & solid & ~behind
        base[shines] = atlas[shines]  # but a solid pixel needs its place in the depth of the picture
        glow = atlas.copy()
        glow[~lit] = 0
        out = ASSETS / 'textures/entity' / self.folder
        out.mkdir(parents=True, exist_ok=True)
        layers = []
        for layer, picture in (('', base), ('_glow', glow), ('_veil', veil)):
            path = out / f'{self.id}{layer}.png'
            path.unlink(missing_ok=True)
            if picture[..., 3].any():
                Image.fromarray(picture, 'RGBA').save(path, optimize=True)
                layers.append(layer.strip('_') or 'solid')
        bones, k = [], 0
        for name, b in self.bones.items():
            joint = self.bones[b['parent']]['at'] if b['parent'] else np.zeros(3)
            d = b['at'] - joint
            cubes = []
            for c in b['cubes']:
                lo, s = c['at'] - b['at'], np.array(c['size'])
                row = [-lo[0] - s[0], -lo[1] - s[1], lo[2], *c['size'], *rects[k], c['grow']]
                cubes.append([round(float(v), 3) for v in row] + ([] if c['all'] else [' '.join(c['pictures'])]))
                k += 1
            x, y, z = b['turn']
            bones.append(dict(name=name, **({'parent': b['parent']} if b['parent'] else {}),
                              at=[round(float(v), 3) for v in ((-d[0], (0 if b['parent'] else 24) - d[1], d[2]))],
                              turn=[round(math.radians(v), 4) for v in (-x, -y, z)], cubes=cubes))
        low, high = self.extent()
        data = dict(texture=[size, size], layers=layers, scale=self.scale, tag=round(self.tag or high[1] * self.scale / 16 + .3, 2), stride=self.stride,
                    look=self.look, items=self.items, bones=bones, animations={n: a.data() for n, a in self.anims.items()})
        path = ASSETS / self.folder / f'{self.id}.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, separators=(',', ':')) + '\n')
        self.lint(low, high, size)
        return data

    def world(self):
        """Rest matrix (4x4) of every bone in author space."""
        out = {}
        for name, b in self.bones.items():
            m = np.eye(4)
            m[:3, :3] = matrix(b['turn'])
            joint = self.bones[b['parent']]['at'] if b['parent'] else np.zeros(3)
            m[:3, 3] = b['at'] - joint
            out[name] = out[b['parent']] @ m if b['parent'] else m
        return out

    def extent(self):
        pts = []
        for name, m in self.world().items():
            b = self.bones[name]
            for c in b['cubes']:
                lo = c['at'] - b['at']
                for k in range(8):
                    p = lo + np.array(c['size']) * [(k >> i) & 1 for i in range(3)]
                    pts.append((m @ [*p, 1])[:3])
        return np.min(pts, 0), np.max(pts, 0)

    def lint(self, low, high, size):
        cubes = sum(len(b['cubes']) for b in self.bones.values())
        s = self.scale / 16
        print(f'{self.id}: {cubes} cubes, {len(self.bones)} bones, texture {size}, {(high[0] - low[0]) * s:.1f} wide x {high[1] * s:.1f} high x '
              f'{(high[2] - low[2]) * s:.1f} deep blocks, animations {" ".join(self.anims)}')
        for bad, text in ((cubes > 420, 'too many cubes (420)'), (size > 512, 'texture over 512'), (low[1] < -1.5, f'goes {-low[1]:.1f} units into the ground'),
                          (not {'idle', 'walk', 'air', 'attack'} <= set(self.anims), 'needs idle, walk, air and attack'),
                          (not {'right', 'left'} <= set(self.items), 'needs item() for right and left'), (not self.look, 'needs look')):
            if bad:
                print('  !!', text)
        for b in self.look:
            assert b in self.bones, f'look: no bone {b}'

    def pack(self):
        boxes = []
        for b in self.bones.values():
            for c in b['cubes']:
                w, h, d = c['size']
                boxes.append((2 * (w + d), d + h, c))
        order = sorted(range(len(boxes)), key=lambda i: (-boxes[i][1], -boxes[i][0]))
        size = 64
        while True:
            spots, sky = {}, [0] * size
            for i in order:
                w, h, _ = boxes[i]
                best = None
                for x in range(0, size - w + 1):
                    y = max(sky[x:x + w])
                    if y + h <= size and (best is None or y < best[1]):
                        best = (x, y)
                        if y == 0:
                            break
                if best is None:
                    break
                spots[i] = best
                for x in range(best[0], best[0] + w):
                    sky[x] = best[1] + h
            if len(spots) == len(boxes):
                break
            size *= 2
            assert size <= 1024, 'texture too large'
        atlas, lit, behind = np.zeros((size, size, 4), np.uint8), np.zeros((size, size), bool), np.zeros((size, size), bool)
        for i, (_, _, c) in enumerate(boxes):
            (u, v), (w, h, d) = spots[i], c['size']
            place = {'top': (u + d, v), 'bottom': (u + d + w, v), 'right': (u, v + d), 'front': (u + d, v + d),
                     'left': (u + d + w, v + d), 'back': (u + 2 * d + w, v + d)}
            for face, p in list(c['pictures'].items()):
                x, y = place[face]
                atlas[y:y + p.h, x:x + p.w] = p.px
                shines = p.lit & (p.px[..., 3] > 0)
                lit[y:y + p.h, x:x + p.w] = shines
                if 0 not in c['size'] or not shines.any():
                    continue
                # the game draws the glow of a face on its outer side only, so a sheet gets a second one for its back
                behind[y:y + p.h, x:x + p.w] = shines
                other = {'front': 'back', 'right': 'left', 'top': 'bottom'}[face]
                x, y = place[other]
                turned = slice(None, None, 1 if face == 'top' else -1)
                picture = p.px[:, turned].copy()
                picture[~shines[:, turned]] = 0
                atlas[y:y + p.h, x:x + p.w] = picture
                lit[y:y + p.h, x:x + p.w] = behind[y:y + p.h, x:x + p.w] = shines[:, turned]
                c['pictures'][other] = p
        return [spots[i] for i in range(len(boxes))], atlas, lit, size, behind


def wave(size, shift=0., times=1, mid=0.):
    """A sine over the animation: `times` whole waves, shifted by a share of one."""
    return lambda t: mid + size * math.sin(2 * math.pi * (times * t + shift))


def ease(points):
    """(time 0..1, value) pairs joined by soft curves."""
    def at(t):
        if t <= points[0][0]:
            return points[0][1]
        for (a, u), (b, v) in zip(points, points[1:]):
            if t <= b:
                k = (t - a) / (b - a)
                return u + (v - u) * k * k * (3 - 2 * k)
        return points[-1][1]
    return at


class Anim:
    def __init__(self, form, seconds, loop, keys):
        self.form, self.seconds, self.loop, self.keys, self.tracks = form, seconds, loop, keys, {}

    def _track(self, kind, bone, x, y, z, keys):
        assert bone in self.form.bones, f'{self.form.id}: animation of missing bone {bone}'
        assert (kind, bone) not in self.tracks, f'{self.form.id}: {kind} of {bone} twice in one animation'
        fns = [v if callable(v) else ease(v) if isinstance(v, (list, tuple)) else (lambda t, v=v: v) for v in (x, y, z)]
        n = keys or self.keys
        self.tracks[kind, bone] = [(k / n, *(fn(k / n) for fn in fns)) for k in range(n + 1)]
        return self

    def turn(self, bone, x=0., y=0., z=0., keys=None):
        """Degrees added to the rest turn. A number, a function of t (0..1), or [(t, value), ...]."""
        return self._track('turn', bone, x, y, z, keys)

    def move(self, bone, x=0., y=0., z=0., keys=None):
        """Units, in the parent's frame."""
        return self._track('move', bone, x, y, z, keys)

    def size(self, bone, x=1., y=1., z=1., keys=None):
        return self._track('size', bone, x, y, z, keys)

    def data(self):
        bones = {}
        for (kind, bone), rows in self.tracks.items():
            if self.loop and max(abs(a - b) % 360 for a, b in zip(rows[0][1:], rows[-1][1:])) > .01:
                print(f'  !! {self.form.id}: {kind} of {bone} jumps where the loop closes')
            if not self.loop and kind != 'size' and max(map(abs, rows[-1][1:])) > .01:
                print(f'  !! {self.form.id}: {kind} of {bone} does not end at rest')
            made = {'turn': lambda x, y, z: (math.radians(-x), math.radians(-y), math.radians(z)),
                    'move': lambda x, y, z: (-x, -y, z), 'size': lambda x, y, z: (x - 1, y - 1, z - 1)}[kind]
            bones.setdefault(bone, {})[kind] = [[round(t * self.seconds, 3), *(round(v, 4) + 0. for v in made(*v))] for t, *v in rows]
        return dict(length=self.seconds, loop=self.loop, bones=bones)
