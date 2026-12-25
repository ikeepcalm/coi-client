# The title screen

`screen/title/` replaces the vanilla title screen: a slowly turning ring of the 24 pathway emblems, the wordmark and
restyled buttons. It asks no server: `ClientStateStore` remembers the player's pathway, whose emblem is lit, and the
madness, which spoils the colours.

| Class              | Owns                                                                             |
|--------------------|----------------------------------------------------------------------------------|
| `TitleTakeover`    | the on/off check, the clock, the geometry and `accent()`, the one colour all share |
| `TitleScene`       | background, glow, drifting dust                                                  |
| `PathwayWheel`     | the ring, the emblems, the travelling light, the push of the mouse               |
| `TitleLogo`        | wordmark, pathway name, splash text                                              |
| `TitleButtons`     | the plate behind a button's text: the controls window's own `button` sprites, stained by the madness |
| `TitleScreenHaunt` | the splash lines, and with madness of 10 or more a dark edge and eyes            |

What a change must keep:

- **Off is a real path.** `coiTitleScreen` false gives the vanilla screen back in every hook. `LogoRenderer`,
  `SplashRenderer` and `AbstractButton` are used by the whole game, so their mixins also check the screen. The
  haunting still draws over the vanilla screen; `enableHallucinations` turns that off.
- **The ring turns, the emblems stay upright**, and their fractional position goes into the pose, or they jump by
  whole pixels.
- **The mouse pushes from an emblem's undisturbed place.** Measured from where it was pushed to, it swings back and
  forth.
- **The wordmark is placed against vanilla's first button row** (`height / 4 + 48`), not a share of the height, or it
  covers the buttons in a low window.
- **The splash line starts beside the wordmark** and shrinks to the room left there, so that no line crosses the
  letters or the window's edge.
- **Only `drawScene` advances the frame time.** `drawSplash` also runs every frame and would double it.
- **`epilepsyMode` freezes** the twinkle, the splash pulse, the judder and the emblem flicker, and all easing jumps to
  its end. The slow turning and drifting stay.

`LoadingOverlayMixin` swaps the logo of the loading screen, `JoinMultiplayerScreenMixin` adds Mysterria to the server
list and `OnlineServerEntryMixin` draws its row.
