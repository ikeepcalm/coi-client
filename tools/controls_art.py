"""Draws the sprites of the mod's own screens (controls book, settings, wheel) in the look of the server's grimoire,
with the grimoire's drawing kit from the CircleOfImagination clone next to this repo.

    MC_CLIENT_JAR=<client.jar> python tools/controls_art.py [sheet.png]

Writes src/main/resources/assets/coi-client/textures/gui/sprites/controls/ and the tooltip beside it. A sprite with a border is stretched by the
game as a nine-slice (its .mcmeta); the others are drawn at their own size.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'CircleOfImagination' / 'tools' / 'gui'))
from grim_parts import *

OUT = ROOT / 'src/main/resources/assets/coi-client/textures/gui/sprites/controls'
SPRITES = {}


def sprite(name, im, border=None):
    SPRITES[name] = im
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f'{name}.png')
    if border is not None:
        scaling = dict(type='nine_slice', width=im.width, height=im.height, border=border, stretch_inner=True)
        (OUT / f'{name}.png.mcmeta').write_text(json.dumps(dict(gui=dict(scaling=scaling)), indent=2) + '\n')


class Box:
    """A small canvas with filled and hollow rectangles."""
    def __init__(self, w, h=None): self.im = canvas(w, h or w); self.d = ImageDraw.Draw(self.im); self.w, self.h = self.im.size
    def rect(self, x, y, w, h, c): self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c); return self
    def rim(self, i, c): self.d.rectangle((i, i, self.w - 1 - i, self.h - 1 - i), outline=c); return self
    def fill(self, i, c): return self.rect(i, i, self.w - 2 * i, self.h - 2 * i, c)
    def nip(self):
        for x, y in ((0, 0), (self.w - 1, 0), (0, self.h - 1), (self.w - 1, self.h - 1)): self.im.putpixel((x, y), (0, 0, 0, 0))
        return self


def book():
    b = Box(40); n = 40
    b.fill(0, INK).fill(1, COVER[O]).fill(2, COVER[B])
    b.rect(2, 2, n - 4, 1, COVER[H]).rect(2, 2, 1, n - 4, COVER[H]).rect(2, n - 3, n - 4, 1, COVER[D]).rect(n - 3, 2, 1, n - 4, COVER[D])
    for sx, x0 in ((1, 3), (-1, n - 4)):
        for sy, y0 in ((1, 3), (-1, n - 4)):
            for i in range(7):
                for j in range(2):
                    b.im.putpixel((x0 + sx * i, y0 + sy * j), GOLD[L if j == 0 else S]); b.im.putpixel((x0 + sx * j, y0 + sy * i), GOLD[L if j == 0 else S])
    return b.nip().im


def page():
    b = Box(20)
    b.fill(0, PAGE[O]).rect(1, 1, 18, 18, PAGE[S]).rect(1, 1, 18, 16, PAGE[O]).rect(1, 1, 18, 15, PAGE[H]).rect(2, 2, 16, 13, PAGE[L]).rect(1, 17, 18, 1, PAGE[B])
    return b.im


def tray(): b = Box(12); b.fill(0, CLOTHN[O]).fill(1, CLOTHN[D]).rect(1, 10, 10, 1, CLOTHN[B]).rect(1, 1, 10, 1, CLOTHN[O]); return b.im


def button(rp, rim=GOLD, pressed=False):
    b = Box(20)
    b.fill(0, rim[O]).fill(1, rim[B]).rect(1, 1, 18, 1, rim[H]).rect(1, 18, 18, 1, rim[S]).fill(2, rp[O])
    if pressed: b.fill(3, rp[S]).rect(3, 3, 14, 2, rp[D]).rect(3, 16, 14, 1, rp[B])
    else: b.fill(3, rp[B]).rect(3, 3, 14, 1, rp[H]).rect(3, 4, 1, 11, rp[L]).rect(16, 4, 1, 11, rp[S]).rect(3, 15, 14, 1, rp[S]).rect(3, 16, 14, 1, rp[D])
    return b.nip().im


def flat(): b = Box(12); b.fill(0, SHUT[O]).fill(1, SHUT[S]).rect(1, 1, 10, 1, SHUT[D]).rect(1, 10, 10, 1, SHUT[B]); return b.nip().im


def tile(rim, face=CLOTHN[D], low=CLOTHN[B]):
    """The place of one ability: 20 px, sunk."""
    b = Box(20); b.fill(0, CLOTHN[O]).rim(1, rim).fill(2, face).rect(2, 2, 16, 1, CLOTHN[O]).rect(2, 17, 16, 1, low); return b.im


def row(face, rim):
    b = Box(16); b.fill(0, rim).fill(1, face[0]).rect(1, 1, 14, 1, face[1]).rect(1, 14, 14, 1, face[2]); return b.nip().im


def keycap(rp):
    """A key of a keyboard: light top, darker skirt."""
    b = Box(20); b.fill(0, INK).fill(1, rp[S]).rect(1, 1, 18, 1, rp[L]).rect(1, 16, 18, 3, rp[D]).rect(3, 2, 14, 13, rp[L]).rect(3, 2, 14, 1, rp[H]).rect(3, 14, 14, 1, rp[B]); return b.nip().im


def disc_(d, rim, face, foot, top):
    p = Pic(d, d); c = d / 2
    p.ell(ramp('#140b07', '#140b07', '#140b07', '#140b07', '#140b07', '#140b07'), 0, 0, d, d, flat=B)
    p.ell(rim, 1, 1, d - 1, d - 1); p.ell(STRAP, 3, 3, d - 3, d - 3, flat=O, line=False)
    on = p.mask('ell', ((4, 4), (d - 4, d - 4)))
    for x, y in on:
        p.im.putpixel((x, y), top if (x, y - 1) not in on else foot if (x, y + 1) not in on or (x, y + 2) not in on else face)
    return p.im


def tip():
    """Behind a tooltip: the game draws it 9 px wider than the padded text on every side."""
    b = Box(40); b.fill(6, INK).fill(7, GOLD[B]).rect(7, 7, 26, 1, GOLD[H]).rect(7, 32, 26, 1, GOLD[S]).fill(8, CLOTHN[S])
    for x, y in ((6, 6), (33, 6), (6, 33), (33, 33)): b.im.putpixel((x, y), (0, 0, 0, 0))
    return b.im


def field(): b = Box(12); b.fill(0, GOLD[O]).fill(1, GOLD[B]).fill(2, PAGE[H]).rect(2, 2, 8, 1, PAGE[S]); return b.im


def sign(rows): return outlined(pixels(rows, {'#': BONE[H], 's': BONE[S]}), INK)


def glass():
    p = Pic(12, 12); p.line(WOOD, 2.4, (7.6, 7.6), (11, 11)); p.ell(BRASS, 0, 0, 9, 9); p.ell(SKY, 1.7, 1.7, 7.3, 7.3, flat=L, line=False); p.dot(SKY[H], (3, 3), (4, 3), (3, 4)); return p.done()


def keyboard():
    """Three keys in a corner, as on a keyboard."""
    im = canvas(17, 13)
    for x, y in ((5, 0), (0, 6), (6, 6), (12, 6)):
        k = canvas(5, 6); d = ImageDraw.Draw(k); d.rectangle((0, 0, 4, 5), fill=BONE[S]); d.rectangle((0, 0, 4, 3), fill=BONE[L]); d.rectangle((0, 0, 4, 0), fill=BONE[H]); im.alpha_composite(k, (x, y))
    return outlined(im, INK)


def ring():
    """Eight beads around a middle: the ability wheel."""
    p = Pic(16, 16); p.ell(BRASS, 6, 6, 10, 10)
    for i in range(8):
        a = math.radians(45 * i); x, y = 8 + 6 * math.cos(a), 8 + 6 * math.sin(a); p.ell(FIRE if i == 6 else BONE, x - 1.9, y - 1.9, x + 1.9, y + 1.9)
    return p.done()


def drawing(): return quill(.58)
def toggles(): return switch(1)


sprite('book', book(), 12); sprite('page', page(), dict(left=3, top=3, right=3, bottom=5)); sprite('tray', tray(), 3)
sprite('button', button(STRAP), 5); sprite('button_hover', button(ramp('#2c1609', '#573416', '#744a22', '#8f5f30', '#ad7a48', '#d9ab70'), GOLD), 5)
sprite('button_down', button(STRAP, pressed=True), 5); sprite('button_shut', flat(), 3)
sprite('button_green', button(PINE_F), 5); sprite('button_green_hover', button(ramp('#0a2812', '#1a4a24', '#276832', '#388442', '#5cab58', '#a4dc92')), 5)
sprite('tile', tile(CLOTHN[S])); sprite('tile_hover', tile(GOLD[H], CLOTHN[S])); sprite('tile_empty', tile(CLOTHN[O], CLOTHN[O], CLOTHN[D])); sprite('tile_held', tile(FIRE[L], CLOTHN[O], CLOTHN[D]))
sprite('row', row((PAGE[H], PAGE[H], PAGE[B]), PAGE[S]), 3); sprite('row_hover', row(((255, 249, 232, 255), (255, 255, 255, 255), PAGE[B]), GOLD[S]), 3); sprite('row_shut', row((PAGE[B], PAGE[B], PAGE[B]), PAGE[S]), 3)
sprite('key', keycap(BONE), dict(left=4, top=3, right=4, bottom=5)); sprite('key_hover', keycap(ramp('#5a4210', '#b98a24', '#d8c48c', '#e8dcb8', '#fff9e8', '#ffffff')), dict(left=4, top=3, right=4, bottom=5)); sprite('key_wait', keycap(FIRE), dict(left=4, top=3, right=4, bottom=5)); sprite('key_clash', keycap(RED), dict(left=4, top=3, right=4, bottom=5))
sprite('paper', row((PAPER[H], (255, 255, 255, 255), PAPER[B]), PAPER[D]), 3); sprite('field', field(), 3)
sprite('slot_round', disc_(40, BRASS, STRAP[B], STRAP[D], STRAP[H])); sprite('slot_round_hover', disc_(40, FIRE, STRAP[L], STRAP[S], (255, 233, 190, 255)))
sprite('slot_round_shut', disc_(40, SHUT, SHUT[S], SHUT[D], SHUT[B])); sprite('slot_round_empty', disc_(40, CLOTHN, CLOTHN[D], CLOTHN[O], CLOTHN[S]))
sprite('scroll_track', tray(), 3); sprite('scroll_thumb', row((GOLD[B], GOLD[H], GOLD[S]), GOLD[O]), 3)
sprite('switch_on', switch(1)); sprite('switch_off', switch(0)); sprite('switch_wait', switch(.5)); sprite('lock', lock())
sprite('lamp', outlined(pixels(['.hh.', 'hLLb', 'LLLb', '.bb.'], dict(h=GREEN[H], L=GREEN[L], b=GREEN[B])), INK))
sprite('modes', outlined(pixels(['h..h..h', 'b..b..b'], dict(h=BONE[H], b=BONE[S])), INK))
sprite('bound', outlined(pixels(['hl', 'lb'], dict(h=GOLD[H], l=GOLD[L], b=GOLD[B])), INK))
sprite('gear', gear(.6)); sprite('close', close(.6)); sprite('glass', glass())
sprite('plus', sign(['..##..', '..##..', '######', 'ss##ss', '..##..', '..ss..'])); sprite('minus', sign(['######', 'ssssss']))
sprite('tab_keys', keyboard()); sprite('tab_wheel', ring()); sprite('tab_drawing', drawing()); sprite('tab_passives', toggles())
sprite('../tooltip/controls_background', tip(), 12); sprite('../tooltip/controls_frame', canvas(40, 40))
sprite('remove', outlined(pixels(['#...#', '.#.#.', '..#..', '.#.#.', '#...#'], {'#': RED[L]}), INK))

if len(sys.argv) > 1:
    sheet = Image.new('RGBA', (300, 260), (110, 120, 100, 255)); x = y = 6; tall = 0
    for n, im in SPRITES.items():
        if x + im.width > 294: x, y, tall = 6, y + tall + 6, 0
        sheet.alpha_composite(im, (x, y)); x += im.width + 6; tall = max(tall, im.height)
    sheet.crop((0, 0, 300, y + tall + 6)).resize((1200, 4 * (y + tall + 6)), Image.NEAREST).save(sys.argv[1])
