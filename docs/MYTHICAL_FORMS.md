# Mythical forms

A player in a mythical form is drawn as one animated creature instead of their own body. The server says who
(`coi-client:mythical`, see [NETWORK_PROTOCOL.md](NETWORK_PROTOCOL.md)); everything else happens here.

## In the mod

| Class (`domain/form`) | Job |
|---|---|
| `MythicalFormManager` | who is in which form, how long, on the ground or in the air; steps the own third person camera back |
| `FormModel` | bakes `assets/coi-client/forms/<id>.json` into a vanilla `Model`, plays its animations, draws the layers and the held items |
| `FormView` | what one frame needs, carried by the render state (`AvatarRenderStateMixin`) |

`LivingEntityRendererMixin` draws the creature in place of the player and widens the box it is culled by; an invisible
player is left to vanilla. `EntityPortraitWidgetMixin` shrinks the creature to a player's size in the inventory.
Submission is deferred and one model serves every player, so `setupAnim` reads only the render state.

Up to three textures per form: `<id>.png` (solid), `<id>_glow.png` (full bright), `<id>_veil.png` (see-through).
The glow uses the game's `eyes` type, the only vanilla one without shading by direction. It shows a face from its outer
side only, so `kit.py` gives a flat glowing sheet a mirrored second face, and see-through pixels that shine are in the glow
picture alone.

| Animation | Plays |
|---|---|
| `idle` | always |
| `walk` | with the vanilla walk position and speed; `stride` = blocks per cycle, so feet do not slide |
| `air` | blended in over 6 ticks while jumping, falling, flying or under water; `walk` fades out |
| `attack` | over one arm swing, about a third of a second |
| `appear` | once when the form starts (every form also grows in over 12 ticks) |

They add up. The head turn is shared between the bones in `look`.

## Drawing one

What each creature looks like comes from the novel, never from our own ideas: [FORMS_LORE.md](FORMS_LORE.md).

The JSON and the PNGs are generated: `tools/forms/<id>.py` is the source, `tools/forms/kit.py` explains the axes and has
the materials, bones, cubes and animation helpers. `abyss.py` is a good one to read first.

```bash
uv venv .venv && uv pip install --python .venv/bin/python numpy pillow
.venv/bin/python tools/forms/abyss.py                         # writes the model, warns about mistakes
.venv/bin/python tools/forms/render.py abyss sheet.png        # all sides and all animations, as the game draws them
COI_FORMS=abyss ./gradlew runClientGameTest                   # real client: build/run/clientGameTest/screenshots/*form*
```

Players without the mod see the same creature through Model Engine (CircleOfImagination `docs/VFX.md`, "Mythical
creatures"). After every change of a form write that version, too, and ship plugin, blueprints and pack together:

```bash
.venv/bin/python tools/forms/meg.py ../CircleOfImagination ../mysterria-resources abyss    # without an id: all of them
```

## Bodily changes (traits)

Only what the novel's wiki names for a pathway, nothing invented (owner, 2026-12-26): hair of the Priest, Tyrant, Fortune,
Hanged, Darkness, Moon and Mother, the horns of the Abyss, the Demoness's body and ears, what grows on the Mother. The
server's `appearance-traits.yml` says from which Sequence (`coi-client:appearance`).

- **Hair** (`domain/hair`) is recoloured on the player's own skin: `HairColour` maps the trait to a ramp and keeps the
  skin's shading, `HairMask.find` guesses the pixels, and what the player marked in "My hair" wins. It is drawn over the
  body as `entityTranslucent`, like the body itself; a cutout is drawn first and vanishes under it.
- **Models** (`AppearanceTraitLayer.MODELS`) are written by `tools/forms/traits.py` with the kit of the forms: root bones
  are named like the player's limbs, `idle` always plays, `walk` with the speed. `TraitModel` draws them, `JsonModel` is
  what it shares with `FormModel`.
- **`female_traits` and `demoness_ears`** are cut from the skin (`SkinTraits`).

```bash
.venv/bin/python tools/forms/traits.py sheet.png horns     # writes and pictures it; without an id: all of them
```

- A new one also goes into `AppearanceTraitLayer.MODELS` and the server's file. At most 90 cubes: a crowd wears them.
- Wings of the Moon, limbs of Darkness, werewolf, zombie, wraith and Devil bodies come from the server for everyone; do not
  draw them again.
- `FormGallery` photographs all of them (`traits_*`).

## Rules for a form

- The hitbox stays the player's (0.6 x 1.8 blocks): keep the trunk over the origin, so that hits land where people aim.
- 2.6 to 4.2 blocks high, trunk up to about 2 blocks wide, wings up to 6, at most 420 cubes, texture at most 512.
- Every form needs `idle`, `walk`, `air`, `attack`, `look`, and `item()` for both hands, a floating place if it has no hands.
- A new pathway also goes into `MythicalFormManager.PATHWAYS`; `FormAssetsTest` checks the files.
