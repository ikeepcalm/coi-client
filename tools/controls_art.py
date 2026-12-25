"""Draws the sprites of the mod's own screens (controls window, ability wheel, drawing list, title buttons, server entry) in the look of the
server's HUD: ink plates, brass rims lit from the top left, gold for what is chosen.

    [MYSTERRIA_HOME=<folder with the clones>] python tools/controls_art.py [sheet.png]

Writes src/main/resources/assets/coi-client/textures/gui/sprites/controls/ and the tooltip beside it. A sprite with a border is stretched by the
game as a nine-slice (its .mcmeta); the others are drawn at their own size. The helpers that draw round and outlined shapes come from the
CircleOfImagination clone, which is looked for next to this repo.
"""
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOME = pathlib.Path(os.environ.get('MYSTERRIA_HOME') or ROOT.parent)
sys.path.insert(0, str(HOME / 'CircleOfImagination' / 'tools' / 'gui'))
import grim_sym
from grim_sym import *

OUT = ROOT / 'src/main/resources/assets/coi-client/textures/gui/sprites/controls'
SPRITES = {}

# The HUD's own ramps, dark to light: mysterria-hud tools/gui/settings.py, for GOLD and VIOLET tools/hint_art.py.
BRASS = ramp('#1a1208', '#3f2c10', '#6b4d1c', '#96732c', '#c09a48', '#e8cf8a')
INK = ramp('#050408', '#0c0a12', '#14111c', '#1d1928', '#2c2740', '#443d5e')
BLOOD = ramp('#1d0606', '#3d0c0c', '#5e1414', '#7e1d1b', '#a3302a', '#c9584c')
VERDI = ramp('#06140f', '#0f2e23', '#1a4a39', '#286a52', '#3f8f70', '#7fc39d')
GOLD = ramp('#231703', '#7a5710', '#a67c1c', '#d1a634', '#ecc758', '#fbe99a')
VIOLET = ramp('#120c1f', '#281b44', '#3f2c66', '#584088', '#7a5fae', '#b7a2dc')
CREAM = ramp('#4a3220', '#9c7446', '#c4a06a', '#e0c492', '#f4eeda', '#ffffff')
SLATE = ramp('#050408', '#14111c', '#443d5e', '#6a6485', '#aaa4c4', '#dcd7ec')
WHITE = (255, 255, 255, 255)

# The symbols keep their shapes and take the HUD's materials.
grim_sym.INK = BRASS[O]
grim_sym.BRASS = BRASS
grim_sym.BONE = CREAM
grim_sym.STEEL = SLATE
grim_sym.GREEN = VERDI
grim_sym.RED = BLOOD
grim_sym.SLATE = ramp('#050408', '#0c0a12', '#14111c', '#443d5e', '#6a6485', '#aaa4c4')


def sprite(name, im, border=None):
    SPRITES[name] = im
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f'{name}.png')
    if border is not None:
        scaling = dict(type='nine_slice', width=im.width, height=im.height, border=border, stretch_inner=True)
        (OUT / f'{name}.png.mcmeta').write_text(json.dumps(dict(gui=dict(scaling=scaling)), indent=2) + '\n')


class Box:
    """A small canvas with filled rectangles and rings that are lit from one side."""
    def __init__(self, w, h=None): self.im = canvas(w, h or w); self.d = ImageDraw.Draw(self.im); self.w, self.h = self.im.size
    def rect(self, x, y, w, h, c): self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c); return self
    def fill(self, i, c): return self.rect(i, i, self.w - 2 * i, self.h - 2 * i, c)
    def ring(self, i, top, left, right, bottom):
        n, m = self.w - 2 * i, self.h - 2 * i
        return self.rect(i, i, 1, m, left).rect(i + n - 1, i, 1, m, right).rect(i, i, n, 1, top).rect(i, i + m - 1, n, 1, bottom)
    def nip(self):
        for x, y in ((0, 0), (self.w - 1, 0), (0, self.h - 1), (self.w - 1, self.h - 1)): self.im.putpixel((x, y), (0, 0, 0, 0))
        return self


HEAD, FOOT = 36, 26                                         # the header band with its rule and the foot: ControlsScreen.HEAD and FOOT, 2 px outside


def window():
    """The /hud window: black line, three pixels of brass, notched corners, a header band over a brass rule. The brass darkens downwards in
    the steps of the stretched middle."""
    b = Box(28, HEAD + 4 + FOOT); w, h = b.w, b.h
    b.fill(0, (0, 0, 0, 255)).fill(1, BRASS[O])
    for y in range(2, h - 2):
        tone = BRASS[L if y < HEAD else B if y < HEAD + 3 else S]
        b.rect(2, y, 1, 1, BRASS[H]).rect(3, y, 2, 1, tone).rect(w - 5, y, 2, 1, tone).rect(w - 3, y, 1, 1, BRASS[S])
    b.rect(2, 2, w - 4, 1, BRASS[H]).rect(3, 3, w - 6, 2, BRASS[L]).rect(3, h - 5, w - 6, 3, BRASS[S])
    b.fill(5, BRASS[O]).fill(6, INK[B])
    b.rect(6, 6, w - 12, HEAD - 9, INK[D]).rect(6, HEAD - 3, w - 12, 1, BRASS[S]).rect(6, HEAD - 2, w - 12, 1, BRASS[O]).rect(6, HEAD - 1, w - 12, 1, INK[S])
    b.rect(6, h - FOOT + 1, w - 12, 1, INK[O]).rect(6, h - FOOT + 2, w - 12, FOOT - 8, INK[D])
    for x, dx in ((1, 1), (w - 2, -1)):
        for y, dy in ((1, 1), (h - 2, -1)):
            for i in range(7):
                for j in range(3):
                    c = BRASS[O if i in (0, 6) or j in (0, 2) else L]
                    b.im.putpixel((x + dx * i, y + dy * j), c); b.im.putpixel((x + dx * j, y + dy * i), c)
            b.im.putpixel((x + dx, y + dy), BRASS[H])
    return b.im


def panel(): return Box(20).fill(0, INK[B]).ring(0, INK[O], INK[O], INK[L], INK[L]).ring(1, INK[S], INK[S], INK[B], INK[B]).im


def well(size, face=INK[D]): return Box(size).fill(0, face).ring(0, INK[O], INK[O], INK[L], INK[L]).im


def button(face, rim, lit=None):
    """The server's button (mysterria-resources tools/gui/vanilla.py, bevel): face is its upper, middle and lower colour, rim its light from the
    top down."""
    b = Box(20); top, left, low, right, dark = rim
    b.fill(0, BRASS[O]).rect(1, 1, 18, 18, low).rect(1, 1, 17, 17, top).rect(1, 2, 17, 16, left).rect(2, 17, 16, 1, low).rect(2, 18, 17, 1, dark).rect(18, 2, 1, 17, right)
    b.rect(2, 2, 16, 15, BRASS[O]).rect(3, 3, 14, 13, face[1]).rect(3, 3, 14, 2, face[0]).rect(3, 12, 14, 4, face[2])
    if lit: b.rect(3, 3, 14, 1, lit)
    return b.nip().im


PLAIN = BRASS[H], BRASS[L], BRASS[B], BRASS[S], BRASS[D]
LIT = CREAM[L], BRASS[H], BRASS[L], BRASS[B], BRASS[S]
CHOSEN = GOLD[H], GOLD[L], GOLD[B], GOLD[S], GOLD[D]


def lacquer(rp): return rp[B], rp[B], rp[S]                   # its light is one line, or the letters of a low button would stand in it


def shut():
    im = button([INK[D]] * 3, PLAIN); dull = Image.blend(im, Image.new('RGBA', im.size, INK[S]), .6); dull.putalpha(im.getchannel('A')); return dull


def tile(ring, face, line=INK[O]):
    """The place of one ability: 20 px, the icon covers all but the outer two."""
    return Box(20).fill(0, face).ring(0, line, line, line, line).ring(1, *ring).im


def chosen_tile():
    """The selection of the HUD's hotbar."""
    return Box(20).fill(0, INK[D]).ring(0, GOLD[L], GOLD[B], GOLD[B], GOLD[D]).ring(1, GOLD[S], GOLD[S], GOLD[S], GOLD[S]).im


def row(ring, face, line=INK[O]): return Box(16).fill(0, face).ring(0, line, line, line, line).ring(1, *ring).nip().im


EDGE = INK[H], INK[H], INK[S], INK[S]                         # the violet-grey light of the /hud window's slots


def keycap(face, rim, foot):
    """A key of a keyboard, as the HUD's hint cards draw one: the top it is pressed on over the foot it stands on."""
    b = Box(20).fill(0, BRASS[O]).rect(1, 1, 18, 14, face).rect(1, 1, 18, 1, rim[0]).rect(1, 2, 1, 13, rim[1]).rect(18, 2, 1, 13, rim[2]).rect(1, 14, 18, 1, rim[2])
    return b.rect(1, 15, 18, 1, BRASS[O]).rect(1, 16, 18, 1, foot[0]).rect(1, 17, 18, 1, foot[1]).rect(1, 18, 18, 1, foot[2]).nip().im


def plate(rim, face, light, line=BRASS[O]):
    """A round place of the wheel, 40 px: a two-pixel rim lit from the top left around a flat face. rim is its light from the lit side on."""
    im = canvas(40, 40)
    for y in range(40):
        for x in range(40):
            u, v = x - 19.5, y - 19.5; r = math.hypot(u, v); away = (u + v) / (r or 1)
            c = None if r > 20 else line if r > 18.9 or 16 < r <= 17 else rim[0 if away < -1 else 1 if away < 0 else 2 if away < 1 else 3] if r > 17 else light if r > 15 and away < -.35 else face
            if c: im.putpixel((x, y), c)
    return im


def tip():
    """Behind a tooltip: ink in one brass line that darkens downwards. The game draws it 9 px wider than the padded text on every side."""
    b = Box(40).fill(6, BRASS[O]).fill(8, INK[D])
    for y in range(7, 33):
        c = BRASS[L if y < 20 else B if y < 28 else S]; b.rect(7, y, 1, 1, c).rect(32, y, 1, 1, c)
    b.rect(7, 7, 26, 1, BRASS[L]).rect(7, 32, 26, 1, BRASS[S])
    for x, y in ((6, 6), (33, 6), (6, 33), (33, 33)): b.im.putpixel((x, y), (0, 0, 0, 0))
    return b.im


def hint_card(rim, caps, band, light, rule):
    """The HUD's hint card in the 36 px of a server entry, with a rim of one line: the name in the band, the two lines under the rule, the
    server's picture in the well."""
    b = Box(56, 36); w, h = b.w, b.h; top, low = rim
    b.fill(0, BRASS[O]).ring(1, top, top, low, low).fill(2, INK[S])
    b.rect(2, 2, w - 4, 10, band).rect(2, 2, w - 4, 1, light).rect(2, 12, w - 4, 1, rule)
    b.rect(2, 2, 32, 32, INK[D]).rect(34, 2, 1, 32, rule)
    for x, dx in ((0, 1), (w - 1, -1)):
        for y, dy in ((0, 1), (h - 1, -1)):
            for i in range(1, 8):
                c = caps if i < 7 else BRASS[O]; b.im.putpixel((x + dx * i, y + dy), c); b.im.putpixel((x + dx, y + dy * i), c)
    return b.im


def sign(rows): return outlined(pixels(rows, {'#': CREAM[L], 's': CREAM[B]}), BRASS[O])


def glass():
    p = Pic(12, 12); p.line(BRASS, 2.4, (7.6, 7.6), (11, 11)); p.ell(BRASS, 0, 0, 9, 9); p.ell(SLATE, 1.7, 1.7, 7.3, 7.3, flat=B, line=False); p.dot(CREAM[L], (3, 3), (4, 3), (3, 4)); return p.done()


def cog(rp):
    """13 px and no outline, so that the face of its button shows all round it."""
    rows = ['.....###.....', '.##..###..##.', '.###########.', '..#########..', '..###...###..', '####.....####', '####.....####', '####.....####', '..###...###..', '..#########..', '.###########.', '.##..###..##.', '.....###.....']
    on = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}; im = canvas(13, 13)
    for x, y in on: im.putpixel((x, y), rp[H if (x, y - 1) not in on else S if (x, y + 1) not in on else L if (x - 1, y) not in on else B])
    return im


def keyboard():
    """Three keys in a corner, as on a keyboard."""
    im = canvas(17, 13)
    for x, y in ((5, 0), (0, 6), (6, 6), (12, 6)):
        k = Box(5, 6).fill(0, BRASS[B]).rect(0, 0, 5, 4, CREAM[L]).rect(0, 0, 5, 1, CREAM[H]).rect(0, 5, 5, 1, BRASS[S]).im; im.alpha_composite(k, (x, y))
    return outlined(im, BRASS[O])


def ring():
    """Eight beads around a middle: the ability wheel."""
    p = Pic(16, 16); p.ell(BRASS, 6, 6, 10, 10)
    for i in range(8):
        a = math.radians(45 * i); x, y = 8 + 6 * math.cos(a), 8 + 6 * math.sin(a); p.ell(GOLD if i == 6 else CREAM, x - 1.9, y - 1.9, x + 1.9, y + 1.9)
    return p.done()


def dressed(draw, **ramps):
    """The symbol with some of its materials changed."""
    before = {n: getattr(grim_sym, n) for n in ramps}; vars(grim_sym).update(ramps); im = draw(); vars(grim_sym).update(before); return im


def remove():
    b = Box(9).fill(0, BLOOD[O]).fill(1, BLOOD[B]).rect(1, 1, 7, 2, BLOOD[L]).rect(1, 7, 7, 1, BLOOD[S])
    b.im.alpha_composite(pixels(['#...#', '.#.#.', '..#..', '.#.#.', '#...#'], {'#': CREAM[L]}), (2, 2)); return b.nip().im


sprite('window', window(), dict(left=12, top=HEAD, right=12, bottom=FOOT)); sprite('panel', panel(), 3)
sprite('button', button((INK[B], INK[B], INK[S]), PLAIN), 5); sprite('button_hover', button([INK[L]] * 3, LIT), 5)
sprite('button_down', button([VIOLET[S]] * 3, CHOSEN, VIOLET[L]), 5); sprite('button_shut', shut(), 5)
sprite('button_green', button(lacquer(VERDI), PLAIN, VERDI[L]), 5); sprite('button_green_hover', button(lacquer(VERDI), LIT, VERDI[H]), 5)
sprite('tile', tile(EDGE, INK[B])); sprite('tile_hover', tile((BRASS[H], BRASS[L], BRASS[B], BRASS[B]), INK[L], BRASS[O]))
sprite('tile_empty', tile((INK[O], INK[O], INK[S], INK[S]), INK[D])); sprite('tile_held', chosen_tile())
sprite('row', row(EDGE, INK[B]), 3); sprite('row_hover', row((BRASS[H], BRASS[L], BRASS[S], BRASS[S]), INK[L], BRASS[O]), 3); sprite('row_shut', row([INK[B]] * 4, INK[S]), 3)
CAP = dict(left=4, top=3, right=4, bottom=5)
sprite('key', keycap(INK[H], (SLATE[B], SLATE[B], INK[L]), (BRASS[L], BRASS[B], BRASS[S])), CAP)
sprite('key_hover', keycap(INK[H], (BRASS[H], BRASS[L], BRASS[B]), (BRASS[H], BRASS[L], BRASS[B])), CAP)
sprite('key_wait', keycap(GOLD[B], (GOLD[H], GOLD[L], GOLD[S]), (BRASS[L], BRASS[B], BRASS[S])), CAP)
sprite('key_clash', keycap(BLOOD[L], (BLOOD[H], BLOOD[H], BLOOD[B]), (BRASS[L], BRASS[B], BRASS[S])), CAP)
sprite('plate', well(16), 3); sprite('field', well(12), 3)
sprite('slot_round', plate((BRASS[H], BRASS[L], BRASS[B], BRASS[S]), INK[B], INK[H])); sprite('slot_round_hover', plate((GOLD[H], GOLD[L], GOLD[L], GOLD[B]), VIOLET[S], VIOLET[L], GOLD[O]))
sprite('slot_round_shut', plate((SLATE[B], INK[H], INK[H], INK[L]), INK[S], INK[B], INK[O])); sprite('slot_round_empty', plate((BRASS[S], BRASS[S], BRASS[D], BRASS[D]), INK[D], INK[O]))
sprite('tray', well(12), 3); sprite('scroll_track', well(12), 3); sprite('scroll_thumb', row((BRASS[H], BRASS[H], BRASS[S], BRASS[S]), BRASS[L], BRASS[O]), 3)
sprite('switch_on', switch(1)); sprite('switch_wait', dressed(lambda: switch(.5), GREEN=BRASS))
sprite('switch_off', dressed(lambda: switch(0), BONE=SLATE, RED=INK)); sprite('lock', lock())
sprite('lamp', outlined(pixels(['.hh.', 'hLLb', 'LLLb', '.bb.'], dict(h=CREAM[L], L=VERDI[H], b=VERDI[L])), INK[O]))
sprite('modes', outlined(pixels(['h..h..h', 'b..b..b'], dict(h=CREAM[L], b=CREAM[B])), INK[O]))
sprite('bound', outlined(pixels(['hl', 'lb'], dict(h=GOLD[H], l=GOLD[L], b=GOLD[B])), INK[O]))
sprite('gear', cog(ramp('#050408', '#443d5e', '#6a6485', '#9a93b6', '#c4bfd8', '#ffffff'))); sprite('gear_chosen', cog(GOLD)); sprite('close', mark((13, 13), (((2, 2), (10, 10)), ((10, 2), (2, 10))), 2)); sprite('glass', glass())
sprite('plus', sign(['..##..', '..##..', '######', 'ss##ss', '..##..', '..ss..'])); sprite('minus', sign(['######', 'ssssss']))
sprite('tab_keys', keyboard()); sprite('tab_wheel', ring()); sprite('tab_drawing', quill(.58)); sprite('tab_passives', switch(1))
sprite('../tooltip/controls_background', tip(), 12); sprite('../tooltip/controls_frame', canvas(40, 40))
sprite('remove', remove())
CARD = dict(left=36, top=14, right=9, bottom=9)
sprite('server', hint_card((BRASS[B], BRASS[S]), BRASS[H], INK[B], INK[L], BRASS[S]), CARD)
sprite('server_hover', hint_card((BRASS[H], BRASS[L]), CREAM[L], INK[L], INK[H], BRASS[B]), CARD)
sprite('server_chosen', hint_card((WHITE, GOLD[H]), WHITE, VIOLET[S], VIOLET[L], BRASS[L]), CARD)

if len(sys.argv) > 1:
    sheet = Image.new('RGBA', (300, 360), (29, 25, 40, 255)); x = y = 6; tall = 0
    for n, im in SPRITES.items():
        if x + im.width > 294: x, y, tall = 6, y + tall + 6, 0
        sheet.alpha_composite(im, (x, y)); x += im.width + 6; tall = max(tall, im.height)
    sheet.crop((0, 0, 300, y + tall + 6)).resize((1200, 4 * (y + tall + 6)), Image.NEAREST).save(sys.argv[1])
