# Files on disk and texts

All three files are in the player's `config/` folder. An empty or unreadable `coi_abilities.json` or
`coi_hud.json` is copied to `<name>.bak` before defaults replace it.

## `coi_abilities.json` (`AbilityBindings`)

| Key                                     | Meaning                                     |
|-----------------------------------------|---------------------------------------------|
| `ability1` to `ability16`               | the ability keys                            |
| `wheel1` to `wheel16`                   | the slots of the wheel                      |
| `gesture_<id>`                          | the shapes, by `GestureType.id()`           |
| `set2_` or `set3_` before any of these  | the same in set II or III; set I has no prefix |
| `set`                                   | the chosen set: `I`, `II` or `III`          |

A value is `<ability key> - <remembered name>`. The key may end in `#left_click` or
`#category=<mode id in base64url>`. The name is shown while the ability is not in the server's list.

- Lowering the number of keys or slots hides bindings and keeps them in the file.
- Unknown keys survive a save.
- Values from before protocol 3 (`sun-9-0`) match nothing on the server. They are removed once, after a copy to
  `coi_abilities.json.pre-2.0.bak`, and the player is told in chat.

The keyboard keys themselves are vanilla keymappings in `options.txt` and are the same for all sets.

## `coi_hud.json` (`ModConfig`)

The name is from the time of the HUD and stays, so that old settings keep working.

| Key                     | Default | In the settings                 |
|-------------------------|---------|---------------------------------|
| `showAbilityHud`        | `true`  | Show ability keys on the screen |
| `keysX`, `keysY`        | `1`     | place of the key block (Arrange ability keys, as all below down to `showKeyName`) |
| `keysScale`             | `1`     | its size, 0.5 to 3             |
| `keysAlone`             | `{}`    | slots moved alone: slot, then x, y and, since the size is its own, scale |
| `keysHidden`            | `[]`    | slots the player hid            |
| `keysPerRow`            | `0`     | 0 fits them beside the hotbar   |
| `keysGap`               | `4`     | space between them, 0 to 16     |
| `showKeyTile`, `showKeybinds`, `showKeyTime`, `showKeyName` | `true`, `true`, `true`, `false` | parts of a key: frame, letter, cooldown time, ability name |
| `hair`                  | `{}`    | My hair: skin path to the marked pixels (base64, `HairMask`); empty text is no hair, no entry is automatic |
| `coiTitleScreen`        | `true`  | Mysterria title screen          |
| `enableHallucinations`  | `true`  | Whispers on the title screen    |
| `epilepsyMode`          | `false` | Calm effects                    |
| `enableDiscordPresence` | `true`  | Discord status                  |
| `presenceShowMadness`   | `true`  | Show madness in Discord         |
| `activeAbilitySlots`    | `6`     | number of keys, 1 to 16 (Keys)  |
| `wheelSlots`            | `8`     | number of slots, 2 to 16 (Wheel) |

Places are saved from 0 to 1, as a share of the free room, so they hold at any window size.

A new switch is a field in `ModConfig.Settings`, an `Option` in `SettingsPage` and a lang key.

## `coi_client_state.json` (`ClientStateStore`)

Not settings: the last madness and pathway for the title screen, and whether the player still has to be told about
removed bindings.

## Texts

`assets/coi-client/lang/en_us.json` and `uk_ua.json`, always both. Keys: `key.coi.*`, `screen.coi.*`,
`title.coi.*`. Names and descriptions of abilities, modes and refusals come translated from the server.
