# Screens and keys

## Default keys

| Key              | Id in `options.txt`          | Action                                        |
|------------------|------------------------------|-----------------------------------------------|
| Z X C V B N      | `key.coi.ability1` to `6`    | cast                                          |
| no key           | `key.coi.ability7` to `16`   | cast, once the Keys tab counts that far       |
| K                | `screen.coi.ability_binding` | the controls window                           |
| H, held          | `key.coi.ability_wheel`      | the wheel                                     |
| Left Alt, held   | `key.coi.gesture`            | drawing, when a shape is bound                |
| no key           | `key.coi.next_set`           | the next set, named in the action bar         |
| F8, dev only     | `screen.coi.effect_debug`    | `AppearanceDebugScreen`: traits and forms     |

The wheel is not on G: that is the game's Quick Actions key, which opens Mysterria's emotes. Keys are read at the
start of the client tick, before the game reads its own.

## The controls window (`screen/controls/`)

`ControlsScreen` owns the frame, the tabs, the sets, the hint line and `held`, the binding on the cursor. Each tab is
a `Page`:

| Page           | Shows                                                          |
|----------------|----------------------------------------------------------------|
| `BoardPage`    | abilities on the left, a board on the right; all picking and placing |
| `KeysPage`     | the keys; `KeyCaps` asks for a new key and shows clashes       |
| `WheelPage`    | the ring as in the game, and the wheel's own key               |
| `DrawingPage`  | the nine shapes                                                |
| `PassivesPage` | the switches; waits for the server's `state`                   |
| `SettingsPage` | the gear                                                       |

What a change must keep:

- **It works like the inventory**: click to pick up, click to place, a full slot swaps, right click empties, Shift +
  click uses the first free slot, a click elsewhere puts the held one away. Dragging works too. On the Keys tab a
  press of an ability key binds the ability under the mouse.
- **What is picked up from a slot stays stored there** until it is placed or removed (`HeldBinding`), so closing the
  window or a crash loses nothing.
- **An ability that is not in the list stays bound**, drawn grey. Only the player removes it.
- **A switch shows what the server says**, never what was clicked.
- **It fits** 1920x1080 at gui scale 2, 3 and 4, 1280x720 at 3 and a window of 320x240 gui pixels. The game test
  photographs these, and 1280x720 in Ukrainian too; look at the pictures.

## The keys on the screen (`hud/`)

`KeyHud` draws every bound key of the chosen set: tile, icon, key name, cooldown, lock and lamp (`AbilityIcons`). The
tile is gold while the key is down and for a moment when a cooldown ends (not under calm effects). Nothing is drawn
under F1 or while the server has sent no abilities. The keys stand in one block, by default in the lower right corner
beside the hotbar, where the server's HUD draws nothing. A slot keeps its place when another one is empty.

`KeyHudScreen` ("Arrange" on the Keys tab, or the gear) works on the keys where they stand: drag moves the block, the
mouse wheel resizes it, Shift does either to one key alone, a click hides a key (it waits in the panel's tray), a right
click puts a moved key back. The panel switches the parts of a key and sets keys per row and space. The game and the
editor both ask `KeyHud.place` where a slot is; a hidden or separate key leaves no hole in the block.

## My hair (`screen/hair/`)

`HairScreen`, from the gear: the player's skin unfolded, head and body, inner and outer layer. Left click or drag marks a
pixel as hair, right click unmarks it. Auto goes back to the guess, None keeps the hair as it is. The figure shows the
result. Saved for the skin worn now; Done sends a new `hello`, so that the players around see it.

## The wheel and the drawing screen

Both close and cast when their key is released, read the key from the hardware (`CoiKeyBindings.isKeyDown`) and keep
the player moving (`MovementKeys`), because an open screen swallows the keyboard.

- **`AbilityWheelScreen`**: `WheelRing` holds the angles and plate sizes, also for the Wheel tab. An ability bound
  without a fixed mode opens `ModeMenu` when the mouse goes past its plate.
- **`GestureScreen`**: records the stroke, `GestureRecognizer` compares it with the templates in `GestureType`. The
  bound shapes are listed at the left. A new shape is one entry in `GestureType` and its lang key; its id is saved in
  players' files.

## Icons

`AbilityIcons` draws the item model the server names when the resource pack has it, otherwise
`textures/icons/<category>/<tier>.png`. Lock, lamp and cooldown are drawn over it in the same class.
