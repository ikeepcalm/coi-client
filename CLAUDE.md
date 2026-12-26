# CLAUDE.md

The map. Detail lives in `docs/`: read the one file your task touches.

## Project overview

COI Client is a **client-only** Fabric mod for the Mysterria server and its Paper plugin
CircleOfImagination. It does what a server cannot: cast abilities by key, wheel and drawing, switch
passives, show the bound keys on the screen, draw body looks and mythical forms on players, replace the title screen, add the server to
the server list and show a Discord status. All other HUD, the menus and the screen effects belong to the
server; do not add them here.

**Java 25 · one jar for Minecraft 26.4 and 26.4.1 · Fabric.** Versions are in `gradle.properties`,
the accepted range in `fabric.mod.json`.

```bash
./gradlew build                  # unit tests, then build/libs/coi-client-<version>.jar
./gradlew runClient              # dev client (F8 previews traits and forms)
./gradlew runClientGameTest      # opens a real client, clicks through the screens, saves
                                 # build/run/clientGameTest/screenshots
java tools/LinkCheck.java <mod.jar> <minecraft-client.jar> <fabric-api.jar>   # once per Minecraft version
```

A `v*` tag builds a GitHub release (`.github/workflows/build-and-release.yml`). The release is named after
`mod_version` in `gradle.properties`, not after the tag, so set that first.

## Layout

One source root, `src/main/java/dev/ua/ikeepcalm/coi/`, with the entry point `CoiClient`:

| Package    | Holds                                                                                                   |
|------------|---------------------------------------------------------------------------------------------------------|
| `config/`  | the settings and the remembered state on disk                                                           |
| `network/` | the wire: channels, the one JSON payload, the handshake                                                 |
| `domain/`  | what the mod knows: `ability` `appearance` `beyonder` `form` `gesture` `hair`                            |
| `hud/`     | the bound keys on the screen (`KeyHud`) and the screen that arranges them (`KeyHudScreen`)                 |
| `input/`   | the keymappings and what pressing one does                                                              |
| `screen/`  | `controls/` (the K window), `ability/` (the held wheel), `hair/`, `GestureScreen`, `title/`, `debug/`   |
| `ui/`      | drawing shared by the screens: `ControlsArt` (sprites, text colours, tooltip), `AbilityIcons`, `WheelRing`  |
| `mixin/`   | every mixin and accessor                                                                                |
| `util/`    | the logger, JSON and config reads, `duck/`, `hooks/` (Discord)                                          |

Unit tests are in `src/test`, the real-client test in `src/gametest` (a test of a screen sits in that
screen's package). Sprites in `textures/gui/sprites/controls` are written by `tools/controls_art.py`:
change the script, not the pictures. All the mod draws itself wears the look of the server's HUD: ink plates, brass rims (mysterria-hud, the `/hud` window).

## Critical rules

1. **Never lose a player's bindings or settings.** The keymapping ids, the keys of
   `coi_abilities.json` and the field names of `ModConfig.Settings` are saved on players' disks and
   must not be renamed. A binding whose ability is missing stays. → `docs/CONFIG.md`
2. **The wire is shared with the plugin.** Protocol 3 only grows by optional fields and feature ids.
   → `docs/NETWORK_PROTOCOL.md`
3. **Read server JSON through `util/JsonRead`**: an absent field is the caller's default.
4. **State that came from a server is cleared in `CoiClient.resetServerState`.** A holder missing
   there shows the last server's state on the next one.
5. **Duck interfaces live in `util/duck/`, never under `mixin/`.** Mixin owns that whole package and
   refuses to let ordinary code load a class from it.
6. **A mixin's injection point is load-bearing and the comment above it says why.** Read it before
   moving one. A broken mixin only shows at launch: run `runClientGameTest` after any change.
7. **Whatever flashes, pulses or shakes stands still under `epilepsyMode`** ("Calm effects"). The
   same switch is sent to the server as `calm`.
8. **Log through `util/CoiLog`.**
9. **Every lang key is in both `en_us.json` and `uk_ua.json`**, and there are only these two languages.
   `LocaleTest` compares them.
10. **A mythical creature looks like the novel says** (`docs/FORMS_LORE.md`), and its JSON and PNGs are
    written by `tools/forms/<id>.py`: never edit them by hand. → `docs/MYTHICAL_FORMS.md`
11. **Comment only a trap.**

## Documentation

| Doc                                             | Read it when                                                       |
|-------------------------------------------------|--------------------------------------------------------------------|
| [SCREENS.md](docs/SCREENS.md)                   | the controls window, the wheel, the drawing screen, the default keys |
| [NETWORK_PROTOCOL.md](docs/NETWORK_PROTOCOL.md) | anything on the wire                                               |
| [CONFIG.md](docs/CONFIG.md)                     | a setting, a saved binding or a lang key                           |
| [TITLE_SCREEN.md](docs/TITLE_SCREEN.md)         | the title screen or its haunting                                   |
| [MYTHICAL_FORMS.md](docs/MYTHICAL_FORMS.md)     | mythical forms: how they are drawn and played, how to draw one     |
