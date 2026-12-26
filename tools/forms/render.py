"""Pictures of an exported form, drawn like the game does it (same bone maths, same light, nearest pixels).

    python render.py sun sheet.png                        the whole sheet: all sides, night, and frames of every animation
    python render.py sun one.png --view q34 --size 900    one picture: front q34 side back34 back top low, or an angle like 120
           --anim walk --t .25      in that pose            --at 0 40 -6 --far 40    close up on a point (units)     --night
A grey figure of a player's size stands beside the creature; the floor squares are one block.
"""
import argparse
import json
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[2] / 'src/main/resources/assets/coi-client'
LIGHTS = [np.array(v) / np.linalg.norm(v) for v in ((.2, 1, -.7), (-.2, 1, .7))]
VIEWS = {'front': (0, 8), 'q34': (35, 14), 'side': (90, 6), 'back34': (145, 16), 'back': (180, 8), 'top': (20, 62), 'low': (25, -14)}


def rot(x, y, z):
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def sample(rows, t):
    """Minecraft's own Catmull-Rom between key frames, clamped at both ends."""
    i = max(0, next((k for k, r in enumerate(rows) if t <= r[0]), len(rows)) - 1)
    j = min(len(rows) - 1, i + 1)
    k = 0 if i == j else min(1, max(0, (t - rows[i][0]) / (rows[j][0] - rows[i][0])))
    a, b, c, d = (np.array(rows[n][1:]) for n in (max(0, i - 1), i, j, min(len(rows) - 1, j + 1)))
    return .5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3)


class Model:
    folder = 'forms'

    def __init__(self, id):
        self.id, self.data = id, json.loads((ASSETS / f'{self.folder}/{id}.json').read_text())
        folder = ASSETS / 'textures/entity' / self.folder
        n = self.data['texture'][0]
        self.tex, self.glow, self.base = np.zeros((n, n, 4)), np.zeros((n, n), bool), np.zeros((n, n), bool)
        for layer in self.data['layers']:
            im = np.asarray(Image.open(folder / (id + ('' if layer == 'solid' else '_' + layer) + '.png')).convert('RGBA')).astype(float)
            if layer == 'glow':
                self.glow = im[..., 3] > 0
            else:
                self.base |= im[..., 3] > 0
            self.tex = np.where(im[..., 3:] > 0, im, self.tex)

    def quads(self, poses):
        """(corner, u edge, v edge, uv rect, normal, culled) in units of author space. `poses`: [(animation, time 0..1, weight)]."""
        out, world, s = [], {}, self.data['scale']
        for b in self.data['bones']:
            at, turn, size = np.array(b['at'], float), np.array(b['turn'], float), np.ones(3)
            for name, t, weight in poses:
                a = self.data['animations'].get(name)
                for kind, rows in (a or {'bones': {}})['bones'].get(b['name'], {}).items():
                    v = sample(rows, t * a['length']) * weight
                    if kind == 'turn':
                        turn = turn + v
                    elif kind == 'move':
                        at = at + v
                    else:
                        size = size + v
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = rot(*turn) @ np.diag(size), at
            m = world[b['name']] = world[b['parent']] @ m if 'parent' in b else m
            for c in b['cubes']:
                x, y, z, w, h, d, u, v, g = c[:9]
                kept = c[9].split() if len(c) > 9 else None
                X, Y, Z = x + w + g, y + h + g, z + d + g
                x, y, z = x - g, y - g, z - g
                for face, o, a_, b_, r in (
                        ('top', (x, y, Z), (X, y, Z), (x, y, z), (u + d, v, w, d)), ('bottom', (x, Y, Z), (X, Y, Z), (x, Y, z), (u + d + w, v, w, d)),
                        ('right', (x, y, Z), (x, y, z), (x, Y, Z), (u, v + d, d, h)), ('front', (x, y, z), (X, y, z), (x, Y, z), (u + d, v + d, w, h)),
                        ('left', (X, y, z), (X, y, Z), (X, Y, z), (u + d + w, v + d, d, h)), ('back', (X, y, Z), (x, y, Z), (X, Y, Z), (u + 2 * d + w, v + d, w, h))):
                    if kept and face not in kept or r[2] == 0 or r[3] == 0:
                        continue
                    p = [(m @ [*q, 1])[:3] for q in (o, a_, b_)]
                    p = [np.array([-q[0], 24 - q[1], q[2]]) * s for q in p]
                    n = np.cross(p[2] - p[0], p[1] - p[0]) * (-1 if face == 'bottom' else 1)
                    long = np.linalg.norm(n)
                    if long > 1e-9:
                        out.append((p[0], p[1] - p[0], p[2] - p[0], r, n / long, kept is None))
        return out


def dummy(x):
    out = []
    for lo, hi, shade in (((-4, 0, -2), (4, 12, 2), 118), ((-8, 12, -2), (8, 24, 2), 140), ((-4, 24, -4), (4, 32, 4), 160)):
        lo, hi = np.array(lo, float) + [x, 0, 0], np.array(hi, float) + [x, 0, 0]
        for k in range(3):
            for sign in (0, 1):
                n = np.zeros(3)
                n[k] = 1 if sign else -1
                i, j = (k + 1) % 3, (k + 2) % 3
                o = np.where(n > 0, hi, lo)
                o[i], o[j] = lo[i], lo[j]
                a, b = np.zeros(3), np.zeros(3)
                a[i], b[j] = hi[i] - lo[i], hi[j] - lo[j]
                out.append((o, a, b, shade, n, True))
    return out


def draw(model, poses, view, size, at=None, far=None, night=False, figure=False, box=None):
    w, h = size
    quads = model.quads(poses)
    pts = np.array([q[0] + a * q[1] + b * q[2] for q in (box or quads) for a in (0, 1) for b in (0, 1)])
    low, high = pts.min(0), pts.max(0)
    low[1] = min(low[1], 0)
    mid = (low + high) / 2 if at is None else np.array(at, float)
    if figure:
        quads = quads + dummy(low[0] - 14)
        low = low - [22, 0, 0]
        mid = (low + high) / 2 if at is None else mid
    k = math.tan(math.radians(16))
    yaw, pitch = (math.radians(v) for v in (VIEWS[view] if view in VIEWS else (float(view), 12)))
    f = -np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), -math.cos(yaw) * math.cos(pitch)])
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    up = np.cross(r, f)
    if far is None:  # the nearest spot from which everything fits
        q = np.concatenate([pts, [[low[0], 0, 0], [low[0], 32, 0]] if figure else pts[:1]]) - mid
        far = max((np.abs(q @ r) / (k * w / h) - q @ f).max(), (np.abs(q @ up) / k - q @ f).max()) * 1.04 + 2
    eye = mid - f * far
    ys, xs = np.mgrid[0:h, 0:w]
    rays = f + ((xs + .5) / w * 2 - 1)[..., None] * k * w / h * r + (1 - (ys + .5) / h * 2)[..., None] * k * up
    colour = np.empty((h, w, 3))
    colour[:] = (20, 24, 40) if night else (150, 178, 214)
    depth = np.full((h, w), 1e9)
    with np.errstate(divide='ignore', invalid='ignore'):  # the floor
        d = -eye[1] / rays[..., 1]
        hit = eye + rays * d[..., None]
        near = (d > 0) & (np.hypot(hit[..., 0] - mid[0], hit[..., 2] - mid[2]) < 90)
        tile = (np.floor(hit[..., 0] / 16) + np.floor(hit[..., 2] / 16)) % 2 == 0
    for on, c in ((tile, (104, 138, 78)), (~tile, (96, 128, 72))):
        colour[near & on] = np.array(c) * (.25 if night else 1)
    if eye[1] > 0:
        depth[near] = d[near]
    ambient = .28 if night else 1.
    later = []
    for o, a, b, rect, n, culled in quads:
        side = n @ (o - eye)
        if culled and side >= 0:
            continue
        p = np.array([o, o + a, o + b, o + a + b]) - eye
        z = p @ f
        if (z < 1).any():
            continue
        px, py = (p @ r / z / (k * w / h) + 1) / 2 * w, (1 - p @ up / z / k) / 2 * h
        x0, x1, y0, y1 = max(0, int(px.min())), min(w, int(px.max()) + 2), max(0, int(py.min())), min(h, int(py.max()) + 2)
        if x0 >= x1 or y0 >= y1 or abs(side) < 1e-9:
            continue
        ray = rays[y0:y1, x0:x1]
        with np.errstate(divide='ignore', invalid='ignore'):
            d = side / (ray @ n)
        q = eye + ray * d[..., None] - o
        ab, aa, bb = a @ b, a @ a, b @ b  # a squashed bone skews its faces, so the edges need not be at right angles
        i, j = ((q @ a) * bb - (q @ b) * ab) / (aa * bb - ab * ab), ((q @ b) * aa - (q @ a) * ab) / (aa * bb - ab * ab)
        ok = (i >= 0) & (i < 1) & (j >= 0) & (j < 1) & (d > 0) & (d < depth[y0:y1, x0:x1] + 1e-6)
        if not ok.any():
            continue
        light = min(1, .4 + .6 * sum(max(0, n @ l) for l in LIGHTS)) * ambient
        if not isinstance(rect, tuple):
            depth[y0:y1, x0:x1][ok], colour[y0:y1, x0:x1][ok] = d[ok], rect * light
            continue
        u = np.where(ok, rect[0] + i * rect[2], 0).astype(int)
        v = np.where(ok, rect[1] + j * rect[3], 0).astype(int)
        c = model.tex[v, u]
        if side >= 0:  # the game leaves out the glow of a face seen from its inner side
            c = np.where((model.glow & ~model.base)[v, u][..., None], 0, c)
        shine = np.where(model.glow[v, u] & (side < 0), 1., light)[..., None]
        solid = ok & (c[..., 3] >= 250)
        depth[y0:y1, x0:x1][solid], colour[y0:y1, x0:x1][solid] = d[solid], (c[..., :3] * shine)[solid]
        thin = ok & (c[..., 3] > 8) & ~solid
        if thin.any():
            later.append((-float(z.mean()), y0, y1, x0, x1, thin, d, c, shine))
    for _, y0, y1, x0, x1, thin, d, c, shine in sorted(later, key=lambda t: t[0]):
        ok = thin & (d < depth[y0:y1, x0:x1] + 1e-6)
        share = c[..., 3:] / 255
        area = colour[y0:y1, x0:x1]
        area[ok] = (area * (1 - share) + c[..., :3] * shine * share)[ok]
    return Image.fromarray(colour.clip(0, 255).astype('uint8'))


def job(args):
    model, poses, view, size, more = args
    return draw(model, poses, view, size, **more)


def sheet(id):
    model = Model(id)
    anims, idle = model.data['animations'], [('idle', 0, 1)]
    rest = model.quads([])
    shots = [('front', idle, 'front', dict(figure=True)), ('three quarters', idle, 'q34', {}), ('side', idle, 'side', {}), ('back three quarters', idle, 'back34', {}),
             ('night', idle, 'q34', dict(night=True))]
    rows = [((380, 440), shots)]
    for name, view, n in (('idle', 'q34', 8), ('walk', '70', 8), ('attack', '30', 8), ('air', '50', 8), ('appear', 'q34', 8)):
        if name in anims:
            loop = anims[name]['loop']
            ts = [i / n if loop else i / (n - 1) for i in range(n)]
            base = [('walk', 0, .15), ('idle', 0, 1)] if name == 'air' else [('idle', 0, 1)] if name != 'idle' else []
            rows.append(((237, 262), [(f'{name} {t:.2f}', base + [(name, t, 1)], view, dict(box=rest)) for t in ts]))
    jobs = [(model, poses, view, size, more) for size, row in rows for _, poses, view, more in row]
    with Pool() as pool:
        pictures = iter(pool.map(job, jobs, chunksize=2))
    out = Image.new('RGB', (1900, sum(size[1] for size, _ in rows)))
    y = 0
    for (w, h), row in rows:
        for i, (title, *_) in enumerate(row):
            im = next(pictures)
            ImageDraw.Draw(im).text((5, 3), title, (255, 255, 255) if title == 'night' else (0, 0, 0))
            out.paste(im, (i * w, y))
        y += h
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('id')
    p.add_argument('out')
    p.add_argument('--view')
    p.add_argument('--anim', default='idle')
    p.add_argument('--t', type=float, default=0.)
    p.add_argument('--size', type=int, default=900)
    p.add_argument('--at', type=float, nargs=3)
    p.add_argument('--far', type=float)
    p.add_argument('--night', action='store_true')
    a = p.parse_args()
    if a.view:
        poses = [(a.anim, a.t, 1)] + ([('idle', 0, 1)] if a.anim != 'idle' else [])
        draw(Model(a.id), poses, a.view, (a.size, a.size), at=a.at, far=a.far, night=a.night).save(a.out)
    else:
        sheet(a.id).save(a.out)
