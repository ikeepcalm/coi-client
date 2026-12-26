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
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

/** The bound ability keys on the screen, in one block or each where the player put it. */
public class KeyHud {

    public static final float SMALLEST = 0.5f;
    public static final float LARGEST = 3f;
    public static final int WIDEST_GAP = 16;

    static final int SLOT = 20;
    private static final int NAME = 68;
    private static final int EDGE = 2;
    // half of the hotbar and a gap: the block starts in the corner beside it
    private static final int HOTBAR = 95;
    private static final int SNAP = 4;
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
        for (int slot : shown()) {
            if (!arranging && AbilityBindings.get(Board.KEYS, slot) == null) continue;
            ScreenRectangle place = place(slot, graphics.guiWidth(), graphics.guiHeight());
            draw(graphics, slot, place.left(), place.top(), scale(slot));
        }
    }

    static void draw(GuiGraphicsExtractor graphics, int slot, int x, int y, float scale) {
        var pose = graphics.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        drawSlot(graphics, Binding.of(AbilityBindings.get(Board.KEYS, slot)), CoiKeyBindings.abilityKey(slot));
        pose.popMatrix();
    }

    private static void drawSlot(GuiGraphicsExtractor graphics, Binding bound, KeyMapping key) {
        Font font = Minecraft.getInstance().font;
        Settings settings = ModConfig.getSettings();
        boolean lit = bound != null && (key.isDown() || isFreshlyReady(bound));
        // without its tile a key still shows the press
        if (settings.showKeyTile || lit || bound == null) {
            ControlsArt.sprite(graphics, bound == null ? "tile_empty" : lit ? "tile_held" : "tile", 0, 0, SLOT, SLOT);
        }
        if (bound != null) AbilityIcons.draw(graphics, font, bound, 2, 2, 16, settings.showKeyTime);
        if (bound != null && settings.showKeyName) {
            List<String> lines = ControlsArt.wrap(font, bound.name(), NAME - 5, 2);
            for (int i = 0; i < lines.size(); i++) {
                graphics.text(font, lines.get(i), SLOT + 5, SLOT / 2 - lines.size() * 5 + 1 + i * 10, ControlsArt.CREAM, true);
            }
        }
        if (key.isUnbound() || !settings.showKeybinds) return;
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

    static List<Integer> shown() {
        return slots(false);
    }

    static List<Integer> hidden() {
        return slots(true);
    }

    private static List<Integer> slots(boolean hidden) {
        return IntStream.range(0, AbilityBindings.slots(Board.KEYS))
                .filter(slot -> ModConfig.getSettings().keysHidden.contains(slot) == hidden).boxed().toList();
    }

    private static List<Integer> together() {
        return shown().stream().filter(slot -> !ModConfig.getSettings().keysAlone.containsKey(slot)).toList();
    }

    static ScreenRectangle place(int slot, int width, int height) {
        double[] own = ModConfig.getSettings().keysAlone.get(slot);
        if (own != null) {
            float scale = scale(slot);
            int wide = Math.round(cell() * scale);
            int high = Math.round(SLOT * scale);
            return new ScreenRectangle(at(own[0], width - wide), at(own[1], height - high), wide, high);
        }
        ScreenRectangle block = block(width, height);
        int index = together().indexOf(slot);
        int columns = columns(width);
        return new ScreenRectangle(block.left() + index % columns * stride(cell()), block.top() + index / columns * stride(SLOT),
                scaled(cell()), scaled(SLOT));
    }

    static int slotAt(double x, double y, int width, int height) {
        for (int slot : shown().reversed()) {
            if (place(slot, width, height).containsPoint((int) x, (int) y)) return slot;
        }
        return -1;
    }

    /** Puts one slot at this point; unless it stands alone, the whole block follows. */
    static void move(int slot, int x, int y, int width, int height) {
        ScreenRectangle place = place(slot, width, height);
        Settings settings = ModConfig.getSettings();
        double[] own = settings.keysAlone.get(slot);
        if (own != null) {
            List<ScreenRectangle> others = shown().stream().filter(other -> other != slot).map(other -> place(other, width, height)).toList();
            int snapX = snap(x, place.width(), width, others.stream().map(ScreenRectangle::left).toList());
            int snapY = snap(y, place.height(), height, others.stream().map(ScreenRectangle::top).toList());
            own[0] = share(snapX, width - place.width());
            own[1] = share(snapY, height - place.height());
            return;
        }
        ScreenRectangle block = block(width, height);
        int left = snap(x - place.left() + block.left(), block.width(), width, List.of());
        int top = snap(y - place.top() + block.top(), block.height(), height, List.of());
        settings.keysX = share(left, width - block.width());
        settings.keysY = share(top, height - block.height());
    }

    /** The nearest line within reach: the middle of the screen or the edge of another key. */
    private static int snap(int at, int size, int room, List<Integer> edges) {
        int best = (room - size) / 2;
        for (int edge : edges) if (Math.abs(edge - at) < Math.abs(best - at)) best = edge;
        return Math.abs(best - at) < SNAP ? best : at;
    }

    /** Takes a slot out of the block, leaving it and the rest of the block where they are. */
    static void separate(int slot, int width, int height) {
        Settings settings = ModConfig.getSettings();
        if (settings.keysAlone.containsKey(slot)) return;
        ScreenRectangle place = place(slot, width, height);
        change(width, height, () -> settings.keysAlone.put(slot, new double[]{
                share(place.left(), width - place.width()), share(place.top(), height - place.height()), settings.keysScale}));
    }

    static void resize(int slot, float step) {
        Settings settings = ModConfig.getSettings();
        float scale = Math.clamp(scale(slot) + step, SMALLEST, LARGEST);
        double[] own = settings.keysAlone.get(slot);
        if (own == null) settings.keysScale = scale;
        else settings.keysAlone.put(slot, new double[]{own[0], own[1], scale});
    }

    /** Changes the shape of the block; unless it leans on an edge of the screen, its upper left corner stays. */
    static void change(int width, int height, Runnable change) {
        Settings settings = ModConfig.getSettings();
        ScreenRectangle before = block(width, height);
        change.run();
        ScreenRectangle after = block(width, height);
        if (settings.keysX > 0 && settings.keysX < 1) settings.keysX = share(before.left(), width - after.width());
        if (settings.keysY > 0 && settings.keysY < 1) settings.keysY = share(before.top(), height - after.height());
    }

    private static ScreenRectangle block(int width, int height) {
        int columns = columns(width);
        int count = Math.max(1, together().size());
        int blockWidth = Math.min(count, columns) * stride(cell()) - gap();
        int blockHeight = Math.ceilDiv(count, columns) * stride(SLOT) - gap();
        Settings settings = ModConfig.getSettings();
        return new ScreenRectangle(at(settings.keysX, width - blockWidth), at(settings.keysY, height - blockHeight), blockWidth, blockHeight);
    }

    static int columns(int width) {
        int most = AbilityBindings.slots(Board.KEYS);
        int chosen = ModConfig.getSettings().keysPerRow;
        return Math.clamp(chosen > 0 ? chosen : (width / 2 - HOTBAR + gap()) / stride(cell()), 1, most);
    }

    private static int cell() {
        return ModConfig.getSettings().showKeyName ? SLOT + NAME : SLOT;
    }

    private static int gap() {
        return scaled(ModConfig.getSettings().keysGap);
    }

    private static int stride(int size) {
        return scaled(size) + gap();
    }

    static float scale(int slot) {
        double[] own = ModConfig.getSettings().keysAlone.get(slot);
        return own != null && own.length > 2 ? Math.clamp((float) own[2], SMALLEST, LARGEST) : ModConfig.getSettings().keysScale;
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
