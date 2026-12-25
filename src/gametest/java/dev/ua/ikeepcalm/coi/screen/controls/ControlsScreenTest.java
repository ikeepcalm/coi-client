package dev.ua.ikeepcalm.coi.screen.controls;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.domain.ability.service.PassiveSwitches;
import dev.ua.ikeepcalm.coi.gametest.ScreenTest;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.ui.KeyName;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.KeyEvent;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.function.BiConsumer;
import java.util.function.Function;

public class ControlsScreenTest extends ScreenTest {

    private static final int LEFT = InputConstants.MOUSE_BUTTON_LEFT;
    private static final int RIGHT = InputConstants.MOUSE_BUTTON_RIGHT;

    public ControlsScreenTest(ClientGameTestContext context, BiConsumer<String, String> server, List<String> received) {
        super(context, server, received);
    }

    public void run() {
        context.runOnClient(client -> {
            for (Board board : Board.values()) {
                for (int slot = 0; slot < board.most(); slot++) AbilityBindings.put(board, slot, null);
            }
            AbilityBindings.resize(Board.KEYS, 10);
            AbilityBindings.put(Board.KEYS, 8, "door:mirror-step - Mirror Step");
        });
        size(1920, 1080, 4);

        context.getInput().holdKeyFor(CoiKeyBindings.abilityMenu, 2);
        context.waitForScreen(ControlsScreen.class);
        shot("controls_empty");
        server.accept("conditions", "{\"pathway\":\"sun\",\"sequence\":5}");
        server.accept("abilities", abilities());
        server.accept("cooldown", "{\"key\":\"sun:circle-of-purification\",\"ticks\":160}");

        placing();
        modes();
        keys();
        repeats();
        search();
        sets();
        drawings();
        wheelKey();
        passives();
        settings();
        closing();
        photographs();
    }

    private void placing() {
        click(tile("sun:holy-light"), LEFT);
        check(held() && !stored("ability1").startsWith("sun"), "a click picks an ability up and binds nothing");
        point(slot(0));
        shot("controls_held");
        click(slot(0), LEFT);
        check(!held() && stored("ability1").equals("sun:holy-light - Holy Light"), "placed in the first slot");

        press(tile("sun:light-and-fire"));
        point(slot(1));
        release();
        check(!held() && stored("ability2").startsWith("sun:light-and-fire"), "dragged into the second slot");

        click(tile("sun:holy-oath"), LEFT);
        click(slot(0), LEFT);
        check(held() && stored("ability1").startsWith("sun:holy-oath"), "a full slot swaps");
        key(InputConstants.KEY_ESCAPE);
        check(!held() && open() && stored("ability3").startsWith("sun:holy-light"), "Escape keeps the one that was displaced");

        click(slot(2), LEFT);
        check(held() && stored("ability3").startsWith("sun:holy-light"), "a picked up binding stays in the file");
        click(slot(5), LEFT);
        check(!held() && stored("ability3").isEmpty() && stored("ability6").startsWith("sun:holy-light"), "moved");
        click(slot(5), LEFT);
        click(slot(0), LEFT);
        check(stored("ability1").startsWith("sun:holy-light") && stored("ability6").startsWith("sun:holy-oath"), "swapped with where it came from");
        key(InputConstants.KEY_ESCAPE);
        check(stored("ability6").startsWith("sun:holy-oath"), "and stays there");

        click(slot(5), LEFT);
        click(outside(), LEFT);
        check(!held() && stored("ability6").isEmpty(), "dropped outside is removed");
        click(slot(1), RIGHT);
        check(stored("ability2").isEmpty(), "a right click empties");
        point(slot(8));
        shot("controls_unavailable");
        click(at(page -> page.removeButton(8)), LEFT);
        check(stored("ability9").isEmpty(), "the small x empties");

        context.getInput().holdShift();
        click(tile("sun:light-and-fire"), LEFT);
        context.getInput().releaseShift();
        check(stored("ability2").startsWith("sun:light-and-fire"), "shift + click takes the first free slot");
        point(tile("sun:circle-of-purification"));
        key(CoiKeyBindings.abilityKey(3));
        check(stored("ability4").startsWith("sun:circle-of-purification"), "an ability key binds what the mouse points at");

        click(tile("sun:borrowed-spark"), LEFT);
        click(slot(6), LEFT);
        check(held() && stored("ability7").isEmpty(), "a power of this session is refused");
        shot("controls_temporary");
        key(InputConstants.KEY_ESCAPE);
    }

    private void modes() {
        click(tile("sun:holy-light-summoning"), LEFT);
        click(choice("sun:holy-light-summoning", "pillar"), LEFT);
        click(slot(2), LEFT);
        check(new Binding(stored("ability3")).category().equals("pillar"), "one mode bound: " + stored("ability3"));
        click(slot(2), LEFT);
        click(choice("sun:holy-light-summoning", "rain"), LEFT);
        key(InputConstants.KEY_ESCAPE);
        check(new Binding(stored("ability3")).category().equals("pillar"), "Escape also keeps the mode");
        click(tile("sun:physical-enhancement"), LEFT);
        click(slot(4), LEFT);
        click(tile("sun:holy-oath"), LEFT);
        click(slot(5), LEFT);
        click(tile("sun:cleave-of-purification"), LEFT);
        click(slot(6), LEFT);
        context.runOnClient(client -> AbilityBindings.put(Board.KEYS, 8, "door:mirror-step - Mirror Step"));
    }

    private void keys() {
        click(cap(6), LEFT);
        shot("controls_press_a_key");
        key(InputConstants.KEY_ESCAPE);
        check(open() && CoiKeyBindings.abilityKey(6).isUnbound(), "Escape leaves the key alone");
        click(cap(6), LEFT);
        key(InputConstants.KEY_R);
        check(saved("key_key.coi.ability7").equals("key.keyboard.r"), "rebound: " + saved("key_key.coi.ability7"));
        click(cap(8), LEFT);
        click(outside(), RIGHT);
        check(saved("key_key.coi.ability9").equals("key.mouse.right") && capText(8).equals("RMB"), "the right button is called so: " + capText(8));
        click(cap(8), LEFT);
        click(outside(), InputConstants.MOUSE_BUTTON_4);
        check(saved("key_key.coi.ability9").startsWith("key.mouse"), "a mouse button: " + saved("key_key.coi.ability9"));
        click(cap(7), LEFT);
        key(InputConstants.KEY_E);
        point(cap(7));
        shot("controls_clash");
        click(cap(7), LEFT);
        key(InputConstants.KEY_U);

        for (int i = 0; i < 6; i++) click(button("More slots"), LEFT);
        check(AbilityBindings.slots(Board.KEYS) == 16 && !widget("More slots").active, "up to sixteen keys");
        context.getInput().scroll(-20);
        point(slot(15));
        shot("controls_sixteen_keys");
        for (int i = 0; i < 6; i++) click(button("Fewer slots"), LEFT);
        check(AbilityBindings.slots(Board.KEYS) == 10, "and back");
    }

    private void repeats() {
        String first = stored("ability1");
        click(tile("sun:holy-oath"), LEFT);
        point(slot(0));
        key(CoiKeyBindings.abilityKey(0));
        check(held() && stored("ability1").startsWith("sun:holy-oath"), "a key swaps like a click");
        for (int i = 0; i < 3; i++) repeat(InputConstants.KEY_Z);
        check(held() && stored("ability1").startsWith("sun:holy-oath"), "and only once, however long it is held");
        key(InputConstants.KEY_ESCAPE);
        context.runOnClient(client -> {
            AbilityBindings.put(Board.KEYS, 0, first);
            AbilityBindings.put(Board.KEYS, 7, null);
        });

        click(cap(6), LEFT);
        repeat(InputConstants.KEY_K);
        check(saved("key_key.coi.ability7").equals("key.keyboard.r"), "a key still held from before is no answer");
        key(InputConstants.KEY_ESCAPE);
    }

    private void search() {
        click(button("Search abilities..."), LEFT);
        context.getInput().typeChars("cleave");
        context.waitTicks(2);
        String before = stored("ability2");
        double[] tile = tile("sun:cleave-of-purification");
        point(tile);
        shot("controls_search");
        check(hint(tile).contains("press Enter"), "the hint says how to stop typing: " + hint(tile));
        key(CoiKeyBindings.abilityKey(1));
        check(open() && stored("ability2").equals(before), "a letter typed over a tile binds nothing");
        key(InputConstants.KEY_RETURN);
        key(CoiKeyBindings.abilityKey(1));
        check(stored("ability2").startsWith("sun:cleave"), "after Enter the keys bind again");
        click(button("Search abilities..."), LEFT);
        for (int i = 0; i < 6; i++) key(InputConstants.KEY_BACKSPACE);
        key(InputConstants.KEY_ESCAPE);
        check(open(), "Escape first stops the typing");
        click(tile("sun:light-and-fire"), LEFT);
        click(slot(1), LEFT);
        key(InputConstants.KEY_ESCAPE);
    }

    private void sets() {
        String first = stored("ability1");
        click(button("II"), LEFT);
        check(stored("ability1").equals(first) && AbilityBindings.get(Board.KEYS, 0) == null, "the second set starts empty");
        click(tile("sun:holy-oath"), LEFT);
        click(slot(0), LEFT);
        check(stored("set2_ability1").startsWith("sun:holy-oath") && stored("ability1").equals(first), "and is kept beside the first");
        click(button("I"), LEFT);
        check(AbilityBindings.get(Board.KEYS, 0).equals(first), "back to the first");

        click(slot(0), LEFT);
        click(button("II"), LEFT);
        click(slot(0), LEFT);
        check(stored("set2_ability1").equals(first) && stored("ability1").equals(first), "into another set goes a copy");
        key(InputConstants.KEY_ESCAPE);
        click(button("I"), LEFT);
    }

    private void drawings() {
        click(button("Drawing"), LEFT);
        click(tile("sun:holy-light"), LEFT);
        click(slot(0), LEFT);
        double[] paper = cap(0);
        click(paper, LEFT);
        check(held() && stored("gesture_circle").startsWith("sun:holy-light"), "a click on the paper picks the shape's ability up");
        key(InputConstants.KEY_ESCAPE);
        check(hint(paper).startsWith("Click to move it"), hint(paper));
        double[] remove = at(page -> page.removeButton(0));
        point(remove);
        shot("controls_remove");
        check(hint(remove).equals("Click to empty it."), hint(remove));
        click(remove, LEFT);
        check(stored("gesture_circle").isEmpty(), "only the small x empties it");
    }

    private void wheelKey() {
        click(button("Wheel"), LEFT);
        double[] cap = at(page -> ((WheelPage) page).cap());
        click(cap, LEFT);
        shot("controls_wheel_key");
        key(InputConstants.KEY_G);
        check(saved("key_key.coi.ability_wheel").equals("key.keyboard.g"), "the wheel's key is changed on its board");
        point(cap);
        shot("controls_wheel_clash");
        click(cap, LEFT);
        key(InputConstants.KEY_H);
        check(saved("key_key.coi.ability_wheel").equals("key.keyboard.h"), "and back");

        double[] tile = tile("sun:holy-light-summoning");
        check(hint(tile).contains("choose a mode below"), hint(tile));
        click(tile, LEFT);
        check(hint(tile).contains("choose a mode on the left"), hint(tile));
        key(InputConstants.KEY_ESCAPE);
    }

    private void passives() {
        click(button("Passives"), LEFT);
        received.clear();
        click(row("sun:justice-halo"), LEFT);
        check(last("use").get("active").getAsBoolean(), "asks for on");
        check(waiting("sun:justice-halo"), "waits for the server");
        server.accept("state", "{\"key\":\"sun:justice-halo\",\"active\":true}");
        check(!waiting("sun:justice-halo") && info("sun:justice-halo").active(), "on once the server says so");

        click(row("sun:spirit-vision"), LEFT);
        server.accept("state", "{\"key\":\"sun:spirit-vision\",\"active\":false,\"refused\":\"Only one sense at a time\"}");
        check(!waiting("sun:spirit-vision") && !info("sun:spirit-vision").active(), "snaps back when refused");
        shot("controls_refused");
        click(button("Search..."), LEFT);
        check(PassiveSwitches.refusal().isEmpty(), "the next click puts the refusal away");
        click(row("sun:calm-mind"), LEFT);
        context.waitTicks(50);
        check(!waiting("sun:calm-mind"), "gives up after two seconds");
        click(row("sun:sun-prayer"), LEFT);
        shot("controls_locked");

        received.clear();
        click(button("All off"), LEFT);
        context.waitTicks(30);
        List<String> uses = received.stream().filter(line -> line.startsWith("use")).toList();
        check(uses.size() == 8 && uses.stream().allMatch(line -> line.contains("\"active\":false")), "all off: " + uses);
        shot("controls_waiting");
        context.waitTicks(45);
        context.getInput().scroll(-20);
        context.waitTick();
        received.clear();
        check(hint(row("sun:order-authority")).startsWith("Always on"), hint(row("sun:order-authority")));
        click(row("sun:order-authority"), LEFT);
        check(received.isEmpty(), "one without a switch is not asked for: " + received);
        shot("controls_always_on");
        context.getInput().scroll(20);
        context.waitTick();
        click(row("sun:spirit-vision"), LEFT);
    }

    private void settings() {
        click(button("Settings"), LEFT);
        received.clear();
        click(context.computeOnClient(client -> {
            ScreenRectangle row = ((SettingsPage) ((ControlsScreen) client.gui.screen()).page).row(3);
            return new double[]{row.left() + 20, row.top() + row.height() / 2};
        }), LEFT);
        check(ModConfig.getSettings().epilepsyMode && last("hello").get("calm").getAsBoolean(), "calm is told to the server");
        shot("controls_settings");
        click(button("Reset"), LEFT);
        check(!ModConfig.getSettings().epilepsyMode && !last("hello").get("calm").getAsBoolean(), "reset turns it off again");
        check(ModConfig.getSettings().activeAbilitySlots == 10, "reset leaves the boards alone");
    }

    private void closing() {
        click(button("Keys"), LEFT);
        String first = stored("ability1");
        click(slot(0), LEFT);
        key(CoiKeyBindings.abilityMenu);
        check(!open() && stored("ability1").equals(first), "the key closes the window and nothing is lost");

        context.runOnClient(client -> {
            CoiKeyBindings.nextSet.setKey(InputConstants.Type.KEYBOARD.getOrCreate(InputConstants.KEY_J));
            KeyMapping.resetMapping();
        });
        nextSet();
        check(AbilityBindings.set() == 1, "the key goes to the next set");
        shot("controls_next_set");
        nextSet();
        nextSet();
        check(AbilityBindings.set() == 0, "and round to the first");
    }

    // in the world a key is read once a tick
    private void nextSet() {
        context.getInput().holdKeyFor(CoiKeyBindings.nextSet, 2);
        context.waitTicks(2);
    }

    private void photographs() {
        context.runOnClient(client -> {
            String[] ring = {"holy-light", "light-and-fire", "holy-light-summoning", "circle-of-purification", "physical-enhancement", "holy-oath"};
            for (int i = 0; i < ring.length; i++) {
                AbilityBindings.put(Board.WHEEL, i, Binding.plain(AbilityRegistry.getAbilityInfo("sun:" + ring[i])).stored());
                AbilityBindings.put(Board.DRAWING, i, AbilityBindings.get(Board.WHEEL, i));
            }
            AbilityBindings.put(Board.WHEEL, 7, "door:mirror-step - Mirror Step");
        });
        server.accept("abilities", abilities());
        server.accept("cooldown", "{\"key\":\"sun:circle-of-purification\",\"ticks\":4000}");
        for (int[] size : new int[][]{{1920, 1080, 4}, {1920, 1080, 3}, {1920, 1080, 2}, {1280, 720, 3}, {960, 720, 3}}) {
            size(size[0], size[1], size[2]);
            photograph(size[0] + "x" + size[1] + "_" + size[2]);
        }
        context.runOnClient(client -> {
            client.getLanguageManager().setSelected("uk_ua");
            client.options.languageCode = "uk_ua";
            client.reloadResourcePacks();
        });
        context.waitTicks(100);
        size(1280, 720, 3);
        photograph("uk_1280x720_3");
    }

    private void photograph(String size) {
        context.setScreen(ControlsScreen::new);
        point(slot(2));
        shot("controls_" + size + "_keys");
        for (int tab = 1; tab < 5; tab++) {
            int index = tab;
            context.runOnClient(client -> {
                ControlsScreen screen = (ControlsScreen) client.gui.screen();
                var buttons = screen.children().stream().filter(ControlsButton.class::isInstance).map(ControlsButton.class::cast).toList();
                // the corner comes first: close, gear, III, II, I
                (index == 4 ? buttons.get(1) : buttons.get(5 + index)).onPress(null);
            });
            context.waitTicks(2);
            point(tab < 3 ? slot(2) : tab == 3 ? row("sun:justice-halo") : new double[]{-1, -1});
            shot("controls_" + size + "_" + List.of("wheel", "drawing", "passives", "settings").get(tab - 1));
        }
        context.runOnClient(client -> {
            ControlsScreen screen = (ControlsScreen) client.gui.screen();
            screen.children().stream().filter(ControlsButton.class::isInstance).map(ControlsButton.class::cast).toList().get(6).onPress(null);
            AbilityBindings.resize(Board.WHEEL, 16);
            screen.refresh();
        });
        context.waitTicks(2);
        point(tile("sun:cleave-of-purification"));
        shot("controls_" + size + "_wheel_16");
        context.runOnClient(client -> AbilityBindings.resize(Board.WHEEL, 8));
        context.setScreen(() -> null);
    }

    private void click(double[] place, int button) {
        point(place);
        context.getInput().pressMouse(button);
        context.waitTicks(2);
    }

    private void press(double[] place) {
        point(place);
        context.getInput().holdMouse(LEFT);
        context.waitTicks(2);
    }

    private void release() {
        context.getInput().releaseMouse(LEFT);
        context.waitTicks(2);
    }

    private void key(int code) {
        context.getInput().pressKey(code);
        context.waitTicks(3);
    }

    // the test input sends none
    private void repeat(int code) {
        context.runOnClient(client -> client.gui.screen().keyPressed(new KeyEvent(code, 0, 0, true)));
    }

    private String capText(int slot) {
        return context.computeOnClient(client -> KeyName.of(CoiKeyBindings.abilityKey(slot)));
    }

    private String hint(double[] place) {
        return context.computeOnClient(client -> ((ControlsScreen) client.gui.screen()).page.hint((int) place[0], (int) place[1]).getString());
    }

    private void key(KeyMapping mapping) {
        context.getInput().pressKey(mapping);
        context.waitTicks(3);
    }

    private static BoardPage board(Minecraft client) {
        return (BoardPage) ((ControlsScreen) client.gui.screen()).page;
    }

    private double[] tile(String ability) {
        for (int turn = 0; turn < 12; turn++) {
            double[] place = context.computeOnClient(client -> visibleTile(board(client), ability));
            if (place != null) return place;
            point(new double[]{60, 100});
            context.getInput().scroll(turn == 0 ? 20 : -1);
            context.waitTicks(2);
        }
        throw new AssertionError("no tile for " + ability);
    }

    private static double[] visibleTile(BoardPage page, String ability) {
        for (int y = 0; y < page.screen.height - 16; y++) {
            for (int x = 0; x < page.screen.width; x++) {
                Binding tile = page.hoveredTile(x, y);
                if (tile != null && tile.abilityId().equals(ability) && tile.equals(page.hoveredTile(x + 8, y + 8))) {
                    return new double[]{x + 8, y + 8};
                }
            }
        }
        return null;
    }

    private double[] slot(int slot) {
        return at(page -> {
            for (int y = 0; y < page.screen.height; y++) {
                for (int x = 0; x < page.screen.width; x++) {
                    if (page.slotAt(x, y) != slot) continue;
                    if (page instanceof WheelPage) return new ScreenRectangle(x, y + 10, 1, 1);
                    return new ScreenRectangle(x + 60, y + 14, 1, 1);
                }
            }
            throw new AssertionError("no slot " + slot);
        });
    }

    private double[] cap(int slot) {
        double[] place = slot(slot);
        return new double[]{place[0] - 45, place[1]};
    }

    private double[] at(Function<BoardPage, ScreenRectangle> place) {
        return context.computeOnClient(client -> {
            ScreenRectangle found = place.apply(board(client));
            return new double[]{found.left() + found.width() / 2, found.top() + found.height() / 2};
        });
    }

    private double[] choice(String ability, String mode) {
        return context.computeOnClient(client -> {
            for (var choice : board(client).choices.entrySet()) {
                if (choice.getValue().abilityId().equals(ability) && choice.getValue().category().equals(mode)) {
                    return new double[]{choice.getKey().left() + 5, choice.getKey().top() + 5};
                }
            }
            throw new AssertionError("no button for " + mode);
        });
    }

    private double[] row(String passive) {
        return context.computeOnClient(client -> {
            PassivesPage page = (PassivesPage) ((ControlsScreen) client.gui.screen()).page;
            for (var place : page.places.entrySet()) {
                if (place.getValue().abilityId().equals(passive)) return new double[]{place.getKey().left() + 60, place.getKey().top() + 12};
            }
            throw new AssertionError("no row for " + passive);
        });
    }

    private double[] outside() {
        return context.computeOnClient(client -> new double[]{client.gui.screen().width / 2.0, client.gui.screen().height - 10});
    }

    private AbstractWidget widget(String name) {
        return context.computeOnClient(client -> client.gui.screen().children().stream()
                .filter(AbstractWidget.class::isInstance).map(AbstractWidget.class::cast)
                .filter(widget -> widget.getMessage().getString().equals(name)).findFirst()
                .orElseThrow(() -> new AssertionError("no button " + name)));
    }

    private double[] button(String name) {
        AbstractWidget widget = widget(name);
        return new double[]{widget.getX() + widget.getWidth() / 2.0, widget.getY() + widget.getHeight() / 2.0};
    }

    private boolean held() {
        return context.computeOnClient(client -> ((ControlsScreen) client.gui.screen()).held != null);
    }

    private boolean open() {
        return context.computeOnClient(client -> client.gui.screen() instanceof ControlsScreen);
    }

    private static AbilityInfo info(String ability) {
        return AbilityRegistry.getAbilityInfo(ability);
    }

    private boolean waiting(String ability) {
        return context.computeOnClient(client -> PassiveSwitches.isWaiting(info(ability)));
    }

    private static String stored(String key) {
        JsonObject file = JsonParser.parseString(read("coi_abilities.json", true)).getAsJsonObject();
        return file.has(key) ? file.get(key).getAsString() : "";
    }

    private static String saved(String option) {
        return read("options.txt", false).lines().filter(line -> line.startsWith(option + ":")).findFirst()
                .map(line -> line.substring(option.length() + 1)).orElse("");
    }

    private static String read(String name, boolean config) {
        Path directory = config ? FabricLoader.getInstance().getConfigDir() : FabricLoader.getInstance().getGameDir();
        try {
            return Files.readString(directory.resolve(name));
        } catch (IOException e) {
            throw new AssertionError(e);
        }
    }
}
