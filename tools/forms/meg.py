"""The same creatures for players without the mod, moved by Model Engine and drawn from the server's resource pack.

    python tools/forms/meg.py ../CircleOfImagination ../mysterria-resources            all of them
    python tools/forms/meg.py ../CircleOfImagination ../mysterria-resources sun moon   some

Run it after every change of a form. It writes three things that belong together:
  - the server plugin's `resourcepack/vfx/blueprints/coi_form_<id>.bbmodel`: bones and animations, without a single cube
  - its `src/main/resources/mythical-creatures.yml`: the numbers it needs, and which bones it has to show
  - the pack's `creature/<id>`: texture, one model per shown bone, and one item that picks the model by a number

The shapes stay out of the blueprints because Model Engine makes an entity of every turned cube, unless
`Use-New-Rotation` is on, and that would write all other models on the server anew, too.

A bone that never moves is folded into the next moving one above it, because every bone with cubes is one item display.
Model Engine adds the turns and moves of all running animations up like the mod does, but it multiplies their sizes.
"""
import json
import math
import shutil
import sys
import uuid
from pathlib import Path

import numpy as np
from PIL import Image

from render import ASSETS, Model, rot

FLIP = np.diag([-1., -1., 1.])  # the game's model space has y pointing down
SIDE = {'front': 'north', 'back': 'south', 'right': 'east', 'left': 'west', 'top': 'up', 'bottom': 'down'}
ACROSS = {'front': 'back', 'back': 'front', 'right': 'left', 'left': 'right', 'top': 'bottom', 'bottom': 'top'}
AXIS = {'front': 2, 'back': 2, 'right': 0, 'left': 0, 'top': 1, 'bottom': 1}
CHANNEL = {'turn': 'rotation', 'move': 'position', 'size': 'scale'}
SLACK = {'turn': .4, 'move': .03, 'size': .01}  # degrees, units, share: a key this close to the line between its neighbours goes
HIDDEN = .0005  # below Model Engine's Lower-Scale-Limit; not 0, or no other animation could bring the bone back
REACH = 24  # a model's cubes may lie at most this far from its middle; larger ones are written smaller and shown larger
PACK = 'pack/external_packs/CircleOfImagination/assets/circleofimagination'
HELD = [-90, 0, 0]  # how an item lies in a hand, in the bone's own space: FormModel#submitItem


def uid():
    return str(uuid.uuid4())


def euler(m):
    """Degrees x, y, z with m = Rz Ry Rx, the order of Blockbench, Model Engine and the game."""
    y = math.asin(max(-1, min(1, -m[2, 0])))
    if abs(m[2, 0]) < 1 - 1e-7:
        x, z = math.atan2(m[2, 1], m[2, 2]), math.atan2(m[1, 0], m[0, 0])
    else:
        x, z = 0., math.atan2(-m[0, 1], m[1, 1])
    return [round(math.degrees(v), 3) + 0. for v in (x, y, z)]


def thin(rows, slack):
    """The rows a straight line between keys needs, Douglas-Peucker."""
    keep, todo = {0, len(rows) - 1}, [(0, len(rows) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        t = (rows[a + 1:b, 0] - rows[a, 0]) / max(1e-9, rows[b, 0] - rows[a, 0])
        off = np.abs(rows[a + 1:b, 1:] - (rows[a, 1:] + t[:, None] * (rows[b, 1:] - rows[a, 1:]))).max(1)
        if off.max() > slack:
            k = a + 1 + int(off.argmax())
            keep.add(k)
            todo += [(a, k), (k, b)]
    rows = rows[sorted(keep)]
    return rows[:1] if np.ptp(rows[:, 1:], axis=0).max() <= slack / 10 else rows


def track(kind, rows, scale, base):
    """Blueprint values of one channel. `base`: the bone's size in idle, which always runs underneath."""
    rows = np.array(rows, float)
    if kind == 'turn':
        rows[:, 1:] = np.degrees(rows[:, 1:])
    elif kind == 'move':
        rows[:, 1:] *= [scale, -scale, scale]
    else:
        rows[:, 1:] = (base + rows[:, 1:]).clip(HIDDEN) / base if base is not None else (1 + rows[:, 1:]).clip(HIDDEN)
    return thin(rows, SLACK[kind] / (HIDDEN if kind == 'size' and base is not None and base.max() <= HIDDEN else 1))


def moving(animations, bones):
    """Bones that leave their rest pose. One that only idle holds at a fixed size counts, too."""
    return {b for a in animations.values() for b, tracks in a['bones'].items() if b in bones
            for rows in tracks.values() if np.abs(np.array(rows)[:, 1:]).max() > 1e-3}


def convert(id):
    model = Model(id)
    data, s = model.data, model.data['scale']
    bones = {b['name']: b for b in data['bones']}
    parent = {n: b.get('parent') for n, b in bones.items()}
    hands = {side: item for side, item in data['items'].items() if item}
    live = moving(data['animations'], bones) | set(data['look']) | {item['bone'] for item in hands.values()}
    kept = set(live)
    for bone in live:
        while bone := parent[bone]:
            kept.add(bone)
    names = {n: f'b{i}' for i, n in enumerate(bones)}

    def rest(bone):
        b = bones[bone]
        return FLIP @ np.array(b['at'], float) * s, FLIP @ rot(*b['turn']) @ FLIP

    def group(name, origin, rotation):
        return dict(name=name, origin=[round(v, 3) for v in origin], rotation=rotation, uuid=uid(), export=True, isOpen=False, children=[])

    root = group('root', [0, 0, 0], [0, 0, 0])
    groups, origin, shapes = {None: root}, {None: np.array([0., 24 * s, 0.])}, {}
    for n in (b for b in bones if b in kept):
        t, r = rest(n)
        origin[n] = origin[parent[n]] + t
        groups[n] = group(names[n], origin[n], euler(r))
        groups[parent[n]]['children'].append(groups[n])
    for side, item in hands.items():
        # the prefix makes it a bone that shows a held item; Model Engine drops it from the name
        groups[item['bone']]['children'].append(group({'right': 'ir_right', 'left': 'il_left'}[side], origin[item['bone']], HELD))

    glow, shown = model.glow, model.tex[..., 3] > 8
    for n, b in bones.items():
        at, turn, home = np.zeros(3), np.eye(3), n
        while home is not None and home not in live:
            t, r = rest(home)
            at, turn, home = r @ at + t, r @ turn, parent[home]
        at = at + origin[home]
        for x, y, z, w, h, d, u, v, grow, *sides in b['cubes']:
            sides = sides[0].split() if sides else None
            low, high = FLIP @ [x + w, y + h, z] * s + at, FLIP @ [x, y, z + d] * s + at
            plain, lit = {}, {}
            for side, uv in dict(top=(u + d + w, v + d, u + d, v), bottom=(u + d + 2 * w, v, u + d + w, v + d), right=(u, v + d, u + d, v + d + h),
                                 front=(u + d, v + d, u + d + w, v + d + h), left=(u + d + w, v + d, u + 2 * d + w, v + d + h),
                                 back=(u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h)).items():
                if sides and side not in sides or uv[0] == uv[2] or uv[1] == uv[3]:
                    continue
                a0, b0, a1, b1 = uv
                pixels = slice(int(min(b0, b1)), int(max(b0, b1))), slice(int(min(a0, a1)), int(max(a0, a1)))
                faces = {side: uv}
                if sides and ACROSS[side] not in sides and (high - low)[AXIS[side]] < 1e-6:  # a sheet, seen from behind as well
                    faces[ACROSS[side]] = (a0, b1, a1, b0) if side in ('top', 'bottom') else (a1, b0, a0, b1)
                if (shown & ~glow)[pixels].any():
                    plain |= faces
                if (shown & glow)[pixels].any():
                    lit |= faces
            for texture, faces in enumerate((plain, lit)):
                if not faces:
                    continue
                more = grow * s + (.02 if texture and plain else 0)
                turned = dict(zip('xyz', euler(turn)), origin=at - origin[home])
                shapes.setdefault(home, []).append(dict(
                    {'from': low - origin[home] - more, 'to': high - origin[home] + more}, rotation=turned, light_emission=15 * texture,
                    faces={SIDE[side]: dict(uv=[round(v * 16 / data['texture'][0], 4) for v in uv], texture=f'#{texture}') for side, uv in faces.items()}))

    models, parts = {}, {}
    for home, cubes in shapes.items():
        size = max(1, math.ceil(max(np.abs([c[end] for c in cubes for end in ('from', 'to')]).max() / REACH, 1)))
        parts[names[home]] = size
        for cube in cubes:
            for holder, key in ((cube, 'from'), (cube, 'to'), (cube['rotation'], 'origin')):
                holder[key] = [round(v, 4) + 0. for v in holder[key] / size + 8]
        used = sorted({face['texture'][1:] for c in cubes for face in c['faces'].values()})
        textures = {i: f'circleofimagination:item/creature/{id}{["", "_glow"][int(i)]}' for i in used}
        models[int(names[home][1:])] = dict(textures=dict(textures, particle='#' + used[0]), elements=cubes)

    still = {b: (1 + np.array(t['size'][0][1:])).clip(HIDDEN) for b, t in data['animations']['idle']['bones'].items()
             if 'size' in t and np.ptp(np.array(t['size'])[:, 1:], axis=0).max() < 1e-3}
    animations = []
    for name, a in data['animations'].items():
        animators = {}
        for b, tracks in a['bones'].items():
            if b not in kept:
                continue
            keys = [dict(channel=CHANNEL[kind], time=round(row[0], 3), interpolation='linear', data_points=[dict(zip('xyz', (round(v, 4) for v in row[1:])))])
                    for kind, rows in tracks.items() for row in track(kind, rows, s, still.get(b) if name != 'idle' else None).tolist()]
            animators[groups[b]['uuid']] = dict(name=names[b], type='bone', keyframes=keys)
        animations.append(dict(uuid=uid(), name=name, loop='loop' if a['loop'] else 'once', override=False, length=round(a['length'], 3), snapping=20, animators=animators))

    blueprint = dict(meta=dict(format_version='4.9', model_format='free', box_uv=False), name=f'coi_form_{id}', resolution=dict(width=16, height=16),
                     elements=[], outliner=[root], textures=[], animations=animations)
    numbers = dict(height=data['tag'], stride=data['stride'], look={names[b]: share for b, share in data['look'].items()},
                   hands={side: item['size'] for side, item in hands.items()}, parts=parts)
    pictures = {name: Image.fromarray(np.where(mask[..., None], model.tex, 0).astype('uint8')) for name, mask in ((id, ~glow), (f'{id}_glow', glow))}
    return blueprint, numbers, models, pictures


def write(file, content):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(content, separators=(',', ':')))


if __name__ == '__main__':
    plugin, pack = Path(sys.argv[1]), Path(sys.argv[2]) / PACK
    table = plugin / 'src/main/resources/mythical-creatures.yml'
    rows = dict(line.split(': ', 1) for line in table.read_text().splitlines() if line[:1].isalpha()) if table.exists() else {}
    for id in sys.argv[3:] or sorted(p.stem for p in (ASSETS / 'forms').glob('*.json')):
        blueprint, numbers, models, pictures = convert(id)
        file = plugin / f'resourcepack/vfx/blueprints/coi_form_{id}.bbmodel'
        write(file, blueprint)
        rows[id] = json.dumps(numbers)
        shutil.rmtree(pack / f'models/item/creature/{id}', ignore_errors=True)
        for number, shape in models.items():
            write(pack / f'models/item/creature/{id}/{number}.json', shape)
        entries = [dict(threshold=n, model=dict(type='minecraft:model', model=f'circleofimagination:item/creature/{id}/{n}')) for n in sorted(models)]
        write(pack / f'items/creature/{id}.json', dict(model=dict(type='minecraft:range_dispatch', property='minecraft:custom_model_data', entries=entries)))
        (pack / 'textures/item/creature').mkdir(parents=True, exist_ok=True)
        for name, picture in pictures.items():
            picture.save(pack / f'textures/item/creature/{name}.png', optimize=True)
        print(f'{id:10} {len(models):4} entities, {sum(len(m["elements"]) for m in models.values()):4} cubes, {file.stat().st_size // 1024:5} KB')
    table.write_text('# Written by coi-client tools/forms/meg.py together with the blueprints coi_form_<id>; never edit by hand.\n'
                     + ''.join(f'{id}: {rows[id]}\n' for id in sorted(rows)))
