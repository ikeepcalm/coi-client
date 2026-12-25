package dev.ua.ikeepcalm.coi.hud;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.config.ModConfig.Settings;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.KeyName;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.resources.Identifier;

import java.util.HashMap;
import java.util.Map;

/** The bound ability keys on the screen, in one block or each where the player put it. */
public class KeyHud {

    public static final float SMALLEST = 0.75f;
    public static final float LARGEST = 2f;

    private static final int SLOT = 20;
    private static final int GAP = 4;
    private static final int EDGE = 2;
    // half of the hotbar and a gap: the block starts in the corner beside it
    private static final int HOTBAR = 95;
    private static final long READY_MILLIS = 400;

    private static final Map<Binding, Long> readyAt = new HashMap<>();

    private KeyHud() {
    }

    public static void register() {
        HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, Identifier.fromNamespaceAndPath("coi-client", "abilities"), graphics -> {
            Minecraft client = Minecraft.getInstance();
            if (client.player == null || client.gui.hud.isHidden() || client.gui.screen() instanceof KeyHudScreen
                    || !ModConfig.getSettings().showAbilityHud || AbilityRegistry.getAbilities().isEmpty()) return;
            draw(graphics, false);
        });
    }

    public static void reset() {
        readyAt.clear();
    }

    /** @param arranging also shows the keys without an ability */
    static void draw(GuiGraphicsExtractor graphics, boolean arranging) {
        for (int slot = 0; slot < AbilityBindings.slots(Board.KEYS); slot++) {
            Binding bound = Binding.of(AbilityBindings.get(Board.KEYS, slot));
            if (bound == null && !arranging) continue;
            ScreenRectangle place = place(slot, graphics.guiWidth(), graphics.guiHeight());
            var pose = graphics.pose();
            pose.pushMatrix();
            pose.translate(place.left(), place.top());
            pose.scale(place.width() / (float) SLOT, place.height() / (float) SLOT);
            drawSlot(graphics, bound, CoiKeyBindings.abilityKey(slot));
            pose.popMatrix();
        }
    }

    private static void drawSlot(GuiGraphicsExtractor graphics, Binding bound, KeyMapping key) {
        Font font = Minecraft.getInstance().font;
        String tile = bound == null ? "tile_empty" : key.isDown() || isFreshlyReady(bound) ? "tile_held" : "tile";
        ControlsArt.sprite(graphics, tile, 0, 0, SLOT, SLOT);
        if (bound != null) AbilityIcons.draw(graphics, font, bound, 2, 2, 16);
        if (key.isUnbound()) return;
        String name = KeyName.of(key);
        ControlsArt.sprite(graphics, "tray", 0, SLOT - 9, font.width(name) + 3, 9);
        graphics.text(font, name, 2, SLOT - 8, ControlsArt.CREAM, false);
    }

    private static boolean isFreshlyReady(Binding bound) {
        long now = System.currentTimeMillis();
        long cooldown = bound.cooldownMillis();
        if (cooldown > 0) {
            readyAt.put(bound, now + cooldown);
            return false;
        }
        // the server may end a cooldown early
        Long ready = readyAt.computeIfPresent(bound, (_, at) -> Math.min(at, now));
        return ready != null && now - ready < READY_MILLIS && !ModConfig.getSettings().epilepsyMode;
    }

    static ScreenRectangle place(int slot, int width, int height) {
        int size = scaled(SLOT);
        double[] own = ModConfig.getSettings().keysAlone.get(slot);
        if (own != null) return new ScreenRectangle(at(own[0], width - size), at(own[1], height - size), size, size);
        ScreenRectangle block = block(width, height);
        int columns = columns(width);
        return new ScreenRectangle(block.left() + slot % columns * stride(), block.top() + slot / columns * stride(), size, size);
    }

    static int slotAt(double x, double y, int width, int height) {
        for (int slot = AbilityBindings.slots(Board.KEYS) - 1; slot >= 0; slot--) {
            if (place(slot, width, height).containsPoint((int) x, (int) y)) return slot;
        }
        return -1;
    }

    /** Puts one slot at this point; unless it stands alone, the whole block follows. */
    static void move(int slot, boolean alone, int x, int y, int width, int height) {
        Settings settings = ModConfig.getSettings();
        int size = scaled(SLOT);
        if (alone) {
            settings.keysAlone.put(slot, new double[]{share(x, width - size), share(y, height - size)});
            return;
        }
        ScreenRectangle block = block(width, height);
        int columns = columns(width);
        settings.keysX = share(x - slot % columns * stride(), width - block.width());
        settings.keysY = share(y - slot / columns * stride(), height - block.height());
    }

    private static ScreenRectangle block(int width, int height) {
        int columns = columns(width);
        int blockWidth = columns * stride() - scaled(GAP);
        int blockHeight = Math.ceilDiv(AbilityBindings.slots(Board.KEYS), columns) * stride() - scaled(GAP);
        Settings settings = ModConfig.getSettings();
        return new ScreenRectangle(at(settings.keysX, width - blockWidth), at(settings.keysY, height - blockHeight), blockWidth, blockHeight);
    }

    private static int columns(int width) {
        return Math.clamp((width / 2 - HOTBAR + scaled(GAP)) / stride(), 1, AbilityBindings.slots(Board.KEYS));
    }

    private static int stride() {
        return scaled(SLOT) + scaled(GAP);
    }

    private static int scaled(int pixels) {
        return Math.round(pixels * ModConfig.getSettings().keysScale);
    }

    // saved as a share of the free room, so a place holds at any window size and nothing leaves the screen
    private static int at(double share, int room) {
        return EDGE + (int) Math.round(Math.clamp(share, 0.0, 1.0) * Math.max(0, room - 2 * EDGE));
    }

    private static double share(int at, int room) {
        return room <= 2 * EDGE ? 0 : Math.clamp((at - EDGE) / (double) (room - 2 * EDGE), 0.0, 1.0);
    }
}
