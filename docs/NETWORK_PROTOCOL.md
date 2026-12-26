# Wire protocol 3

The plugin's page is the reference for every field: **`docs/CLIENT_PROTOCOL.md` in the CircleOfImagination
repository**, section "Slim mod wire". Change it together with this mod. This page is only the client's side.

Every channel is `coi-client:<name>` and carries one JSON object as a length-prefixed UTF-8 string, at most
1 MiB (`network/payload/JsonPayload`; the plugin states the same cap). A payload that cannot be read is logged
and dropped, the connection stays.

| Channel          | Read or sent by                                                                     |
|------------------|-------------------------------------------------------------------------------------|
| C→S `hello`      | `ClientFeatures.helloJson`: version, protocol, features, `calm`, `hair`             |
| C→S `request`    | `CoiNetworking.requestAbilitiesFromServer`: on join, after `server`, on opening K   |
| C→S `use`        | `CoiKeyBindings.useAbility` (cast), `CoiNetworking.switchPassive` (passive switch)  |
| S→C `server`     | `ServerCapabilities`, or a greeting, see below                                      |
| S→C `abilities`  | `AbilityRegistry`, `AbilityCategories`: the whole list, replaces the last one       |
| S→C `state`      | `AbilityRegistry`: on or off, chosen mode, `refused`                                |
| S→C `cooldown`   | `AbilityRegistry`                                                                   |
| S→C `conditions` | `BeyonderState`: madness, pathway, Sequence (title screen and Discord)              |
| S→C `appearance` | `AppearanceState`: the traits of one player                                         |
| S→C `mythical`   | `MythicalFormManager`: the form of one player                                       |

- **Order**: `hello` always goes before the first `request`, so the server knows what to send.
- **`server` with `greet`**: the proxy can move a player to another server without a join event. The new server
  then asks for a hello; the client drops everything it knew about the old one and sends `hello`.
- **`hair`**: up to three `<skin path>:<mask>`, the pixels marked in "My hair". The server returns them among the traits
  as `hair:<skin path>:<mask>`; one counts only for the skin it names. Without one every client guesses the same pixels.
- **Passives**: `use` carries the wanted state in `active`, so a repeated packet cannot flip it back. The server
  always answers with `state`. `PassiveSwitches` sends one every two ticks, because the server drops more than
  20 uses a second without a word, and gives up waiting for an answer after two seconds.
- **`temporary` abilities** can be cast but never bound: their key ends with the session.
- **A new feature** is an id in `ClientFeatures.SUPPORTED` and in the plugin's `ClientFeature` enum. Check the
  server's side with `ServerCapabilities.has`.
