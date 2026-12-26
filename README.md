# Circle of Imagination Client

A small Fabric mod for [Mysterria](https://mysterria.net), a Minecraft server where you become a Beyonder.
You can play without it. With it, casting is easier and you see more.

## What you get

- **Ability keys**: put up to 16 abilities on your own keys. They are shown on the screen with their cooldown;
  press **Arrange** on the Keys tab of the **K** window to move, resize or hide each of them, or turn them all off in the settings (the gear).
- **Ability wheel**: hold a key, point at an ability, let go to cast. You can walk while it is open.
- **Drawing**: hold a key and draw a shape to cast the ability you gave it. There are nine shapes.
- **Passive switches**: turn passive abilities on and off, one by one or all at once.
- **Three sets**: keep three different layouts and change between them at any time.
- **Body looks**: see the hair colour, horns and other signs of a pathway, and mythical forms, on yourself and on other players.
- **My hair**: a pathway recolours the hair of your own skin. If the mod picks the wrong pixels, mark them yourself in the
  settings (the gear in the **K** window).
- **Mysterria title screen**, the server in your server list, and a Discord status. The title screen and
  the Discord status can be turned off.

The rest of the HUD, the menus and the screen effects come from the server, so you have them without the mod too.

## Install

1. Install [Fabric Loader](https://fabricmc.net/use/) 0.20.0 or newer for Minecraft **26.4** or **26.4.1**.
2. Download [Fabric API](https://modrinth.com/mod/fabric-api) for the same Minecraft version.
3. Download COI Client from [Modrinth](https://modrinth.com/mod/coi-client) or from the
   [releases page](https://github.com/ikeepcalm/coi-client/releases). One file works for both versions.
4. Put both files into the `mods` folder and start Minecraft with the Fabric profile.
5. Join `mc.mysterria.net`.

## Keys

| Key                 | What it does                                             |
|---------------------|----------------------------------------------------------|
| **K**               | Open the controls window                                 |
| **Z X C V B N**     | Cast abilities 1 to 6                                    |
| **H** (hold)        | Open the ability wheel                                   |
| **Left Alt** (hold) | Draw a shape, once at least one shape has an ability     |
| no key yet          | Abilities 7 to 16, and "Next Ability Set"                |

You can change all of them in Minecraft's controls, under "Circle of Imagination". The ability keys and the
wheel's key can also be changed in the controls window.

## Put an ability on a key

1. Press **K**.
2. Click an ability on the left, then a key on the right. Right click a key to empty it.
3. The tabs **Wheel** and **Drawing** work the same way. **Passives** has the switches.
4. Click a key cap to change the key itself. **-** and **+** change how many keys you have.
5. The gear opens the settings. **Calm effects** stops flashes and shaking.

Everything is saved at once. Abilities you put on keys before version 2.0 may no longer match the server. The mod
then clears them once, tells you in chat and keeps a copy of the old file. Your keys and settings stay.

## Build it yourself

You need Java 25. Run `./gradlew build`; the jar is in `build/libs/`.

## License

Copyright (c) 2025 ikeepcaIm. All rights reserved.
