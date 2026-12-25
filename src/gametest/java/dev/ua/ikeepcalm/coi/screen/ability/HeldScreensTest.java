package dev.ua.ikeepcalm.coi.screen.ability;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.gametest.ScreenTest;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.screen.GestureScreen;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.dialog.DialogScreen;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.function.BiConsumer;

public class HeldScreensTest extends ScreenTest {

    private static final int OPENING_MILLIS = 700;
    private static final String[] RING = {
            "Holy Light", "Light and Fire", "Holy Light Summoning", "Circle of Purification", "Physical Enhancement", "Holy Oath"};

    private long opened;

    public HeldScreensTest(ClientGameTestContext context, BiConsumer<String, String> server, List<String> received) {
        super(context, server, received);
    }

    public void run() {
        size(1920, 1080, 4);
        server.accept("abilities", abilities());
        context.runOnClient(client -> {
            AbilityBindings.resize(Board.WHEEL, 8);
            for (int slot = 0; slot < RING.length; slot++) AbilityBindings.put(Board.WHEEL, slot, stored(RING[slot]));
            AbilityBindings.put(Board.WHEEL, 6, null);
            AbilityBindings.put(Board.WHEEL, 7, "door:mirror-step - Mirror Step");
            for (int slot = 0; slot < 8; slot++) AbilityBindings.put(Board.DRAWING, slot, AbilityBindings.get(Board.WHEEL, slot));
        });
        casting();
        modes();
        moving();
        sneaking();
        cancelling();
        sharedKey();
        drawing();
        for (int[] size : new int[][]{{1920, 1080, 4}, {1920, 1080, 3}, {1920, 1080, 2}, {1280, 720, 3}, {960, 720, 3}}) {
            size(size[0], size[1], size[2]);
            photograph(size[0] + "x" + size[1] + "_" + size[2]);
        }
    }

    private static String stored(String name) {
        return AbilityInfo.formatStored("sun:" + name.toLowerCase().replace(' ', '-'), name, AbilityInfo.ACTION_EXECUTE);
    }

    private void casting() {
        cast(0, 1, "{\"key\":\"sun:holy-light\"}", "releasing on a slot casts it");
        cast(5, 0.6, "{\"key\":\"sun:holy-oath\"}", "short of the plate counts");
        cast(5, 1.6, "{\"key\":\"sun:holy-oath\"}", "and so does past it");
        cast(4, 1, "{\"key\":\"sun:physical-enhancement\",\"active\":false}", "a passive is asked for the other state");
        cast(0, 0.1, null, "the middle casts nothing");
        cast(6, 1, null, "an empty slot casts nothing");
        open();
        point(towards(6, 1));
        shot("wheel_empty_slot");
        release();
        cast(7, 1, null, "one that is not available casts nothing");
        shot("wheel_unavailable_message");

        server.accept("abilities", abilities().replace("\"locked\":false", "\"locked\":true,\"lockedBy\":\"Locked by Curse of Silence\""));
        open();
        point(towards(2, 1.2));
        check(menu() == null, "a locked one shows no modes");
        shot("wheel_locked");
        release();
        used("{\"key\":\"sun:holy-light-summoning\"}", "the server says why it is locked");
        server.accept("abilities", abilities());
    }

    private void cast(int slot, double distance, String use, String what) {
        open();
        point(towards(slot, distance));
        release();
        used(use, what);
    }

    private void modes() {
        open();
        point(towards(2, 0.9));
        check(menu() == null, "no modes before the mouse is past the slot");
        point(towards(2, 1.2));
        check(menu() != null, "past the slot its modes open");
        point(mode(1));
        shot("wheel_mode");
        release();
        used("{\"key\":\"sun:holy-light-summoning\",\"category\":\"pillar\"}", "a mode is cast");

        open();
        point(towards(2, 1.2));
        point(mode(2));
        point(towards(2, 0.8));
        check(menu() == null, "going back closes the modes");
        release();
        used("{\"key\":\"sun:holy-light-summoning\"}", "on the slot itself the current mode is cast");

        open();
        point(towards(2, 1.2));
        point(mode(2));
        point(towards(3, 1));
        release();
        used("{\"key\":\"sun:circle-of-purification\"}", "another slot takes over");

        context.runOnClient(client -> AbilityBindings.put(Board.WHEEL, 2, AbilityInfo.formatCategory("sun:holy-light-summoning", "Holy Light Summoning · Rain", "rain")));
        open();
        point(towards(2, 1.2));
        check(menu() == null, "a slot with a fixed mode has none to choose");
        shot("wheel_fixed_mode");
        release();
        used("{\"key\":\"sun:holy-light-summoning\",\"category\":\"rain\"}", "and casts that one");
        context.runOnClient(client -> AbilityBindings.put(Board.WHEEL, 2, stored("Holy Light Summoning")));
    }

    private void moving() {
        Vec3 before = context.computeOnClient(client -> client.player.position());
        context.getInput().holdKey(CoiKeyBindings.abilityWheel);
        context.waitForScreen(AbilityWheelScreen.class);
        context.takeScreenshot("wheel_opening");
        context.getInput().holdKey(options -> options.keyUp);
        context.waitTicks(20);
        context.getInput().releaseKey(options -> options.keyUp);
        release();
        double walked = context.computeOnClient(client -> client.player.position().distanceTo(before));
        check(walked > 1, "the player walks while the wheel is open: " + walked);
    }

    private void sneaking() {
        context.runOnClient(client -> client.options.toggleCrouch().set(true));
        context.getInput().holdKeyFor(options -> options.keyShift, 2);
        open();
        context.waitTicks(5);
        check(isSneaking(), "a toggled sneak lasts while the wheel is open");
        context.getInput().holdKey(options -> options.keyShift);
        for (int tick = 0; tick < 5; tick++) {
            context.waitTick();
            check(tick == 0 || !isSneaking(), "a held key turns it round once");
        }
        context.getInput().releaseKey(options -> options.keyShift);
        release();
        check(!isSneaking(), "and it stays that way");
        context.runOnClient(client -> client.options.toggleCrouch().set(false));
    }

    private boolean isSneaking() {
        return context.computeOnClient(client -> client.options.keyShift.isDown());
    }

    private void cancelling() {
        open();
        point(towards(0, 1));
        context.getInput().pressKey(InputConstants.KEY_ESCAPE);
        // what Windows and Linux do when the mouse is grabbed again
        context.runOnClient(client -> KeyMapping.setAll());
        context.waitTicks(4);
        check(context.computeOnClient(client -> client.gui.screen() == null), "Escape puts the held wheel away for good");
        context.getInput().releaseKey(CoiKeyBindings.abilityWheel);
        context.waitTicks(4);
        used(null, "and casts nothing");
    }

    // the test world has a quick action, as Mysterria does
    private void sharedKey() {
        context.getInput().holdKeyFor(options -> options.keyQuickActions, 2);
        check(context.computeOnClient(client -> client.gui.screen() instanceof DialogScreen<?>), "the quick actions keep their own key");
        context.setScreen(() -> null);
        wheelKey(InputConstants.KEY_G);
        cast(0, 1, "{\"key\":\"sun:holy-light\"}", "on a shared key the wheel comes first");
        wheelKey(InputConstants.KEY_H);
    }

    private void wheelKey(int key) {
        context.runOnClient(client -> {
            CoiKeyBindings.abilityWheel.setKey(InputConstants.Type.KEYBOARD.getOrCreate(key));
            KeyMapping.resetMapping();
        });
    }

    private void drawing() {
        draw(new double[][]{{-60, -50}, {0, 60}, {60, -50}});
        shot("drawing");
        finishDrawing();
        used("{\"key\":\"sun:light-and-fire\"}", "a shape casts");

        draw(new double[][]{{-40, -50}, {-40, 50}, {50, 50}});
        context.getInput().releaseKey(CoiKeyBindings.gestureCast);
        context.waitTicks(3);
        context.takeScreenshot("drawing_unavailable");
        finishDrawing();
        used(null, "a shape whose ability is not available casts nothing");

        server.accept("abilities", abilities().replace("\"locked\":false", "\"locked\":true,\"lockedBy\":\"Locked by Curse of Silence\""));
        draw(new double[][]{{-60, -50}, {0, 60}, {60, -50}});
        shot("drawing_all_locked");
        context.getInput().releaseKey(CoiKeyBindings.gestureCast);
        context.waitTicks(3);
        context.takeScreenshot("drawing_locked");
        finishDrawing();
        used("{\"key\":\"sun:light-and-fire\"}", "the server says why a drawn one is locked");
        server.accept("abilities", abilities());
    }

    private void draw(double[][] corners) {
        received.clear();
        context.getInput().holdKey(CoiKeyBindings.gestureCast);
        context.waitForScreen(GestureScreen.class);
        context.waitTicks(3);
        double[] middle = middle();
        for (int corner = 1; corner < corners.length; corner++) {
            double[] from = corners[corner - 1];
            double[] to = corners[corner];
            for (int step = 0; step <= 8; step++) {
                move(middle[0] + from[0] + (to[0] - from[0]) * step / 8, middle[1] + from[1] + (to[1] - from[1]) * step / 8);
                context.waitTick();
            }
        }
    }

    private void finishDrawing() {
        context.getInput().releaseKey(CoiKeyBindings.gestureCast);
        context.waitFor(client -> client.gui.screen() == null);
        context.waitTicks(4);
    }

    private void photograph(String size) {
        photographWheel(size + "_wheel", 2, 1);
        photographWheel(size + "_wheel_16", 11, 1, "Unshadowed Spear");
        photographWheel(size + "_wheel_16_top", 15, 1, "Holy Light Summoning");
        context.runOnClient(client -> {
            AbilityBindings.resize(Board.WHEEL, 8);
            AbilityBindings.put(Board.WHEEL, 0, stored("Holy Light Summoning"));
        });
        photographWheel(size + "_wheel_top", 0, 2);
        context.runOnClient(client -> {
            AbilityBindings.put(Board.WHEEL, 0, stored("Holy Light"));
            AbilityBindings.put(Board.DRAWING, 6, stored("Unshadowed Spear"));
            AbilityBindings.put(Board.DRAWING, 8, stored("Sunlight"));
        });
        draw(new double[][]{{-50, 50}, {0, -50}, {50, 50}});
        shot(size + "_drawing");
        finishDrawing();
    }

    private void photographWheel(String name, int slot, int mode, String ability) {
        context.runOnClient(client -> {
            AbilityBindings.resize(Board.WHEEL, 16);
            AbilityBindings.put(Board.WHEEL, slot, stored(ability));
        });
        photographWheel(name, slot, mode);
    }

    private void photographWheel(String name, int slot, int mode) {
        server.accept("cooldown", "{\"key\":\"sun:circle-of-purification\",\"ticks\":160}");
        open();
        point(towards(slot, 1.15));
        point(mode(mode));
        check(menu().slot() == slot, name + " stays with its slot");
        shot(name);
        point(middle());
        release();
        used(null, name + " is put away");
    }

    private void open() {
        received.clear();
        context.getInput().holdKey(CoiKeyBindings.abilityWheel);
        context.waitForScreen(AbilityWheelScreen.class);
        opened = System.currentTimeMillis();
        // the game does this itself, but only while its window is in front
        point(middle());
    }

    // only pictures have to wait for the slots to arrive, the aim is exact from the first moment
    @Override
    protected void shot(String name) {
        context.waitFor(client -> System.currentTimeMillis() - opened > OPENING_MILLIS);
        super.shot(name);
    }

    private void release() {
        context.getInput().releaseKey(CoiKeyBindings.abilityWheel);
        context.waitFor(client -> client.gui.screen() == null);
        context.waitTicks(4);
    }

    private void used(String json, String what) {
        check(received.equals(json == null ? List.of() : List.of("use " + json)), what + ": " + received);
    }

    private ModeMenu menu() {
        return context.computeOnClient(client -> ((AbilityWheelScreen) client.gui.screen()).modes);
    }

    private double[] mode(int index) {
        ScreenRectangle place = menu().places.get(index);
        return new double[]{place.left() + place.width() / 2.0, place.top() + place.height() / 2.0};
    }

    private double[] middle() {
        return context.computeOnClient(client -> new double[]{client.getWindow().getGuiScaledWidth() / 2, client.getWindow().getGuiScaledHeight() / 2});
    }

    private double[] towards(int slot, double distance) {
        double[] middle = middle();
        return context.computeOnClient(client -> {
            var ring = ((AbilityWheelScreen) client.gui.screen()).ring;
            return new double[]{middle[0] + ring.x(slot) * distance, middle[1] + ring.y(slot) * distance};
        });
    }
}
