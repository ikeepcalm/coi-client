package dev.ua.ikeepcalm.coi.ui;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.GuiPipeline;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.Locale;
import java.util.Set;

/**
 * Ability icons, from the resource pack's per-ability item model where there is one — the same
 * route the plugin skins its own item with — else the bundled
 * {@code textures/icons/<category>/<tier>.png}.
 */
public class AbilityIcons {

    /**
     * The folders that actually ship: a server-invented category would blit a missing texture.
     */
    private static final Set<String> CATEGORIES = Set.of(
            "analytical", "attack", "buffs", "control", "craft", "debuffs", "defence",
            "exploratory", "mobility", "multitype", "summon", "support", "theft", "uncategorized"
    );
    private static final String FALLBACK_CATEGORY = "uncategorized";

    /** The face of a shut slot: laid over an icon it greys it out without showing an edge. */
    private static final int SHUT_VEIL = 0xB82C2740;
    private static final int COOLDOWN_VEIL = 0xB40C0A12;
    private static final int TIME_OUTLINE = 0xFF050408;

    private AbilityIcons() {
    }

    /** The icon, grey while it cannot be cast. */
    public static void draw(GuiGraphicsExtractor graphics, Binding binding, int x, int y, int size) {
        AbilityInfo info = binding.info();
        if (info == null || !drawItemModel(graphics, info.icon(), x, y, size)) drawCategoryIcon(graphics, info, x, y, size);
        if (binding.isShut()) graphics.fill(x, y, x + size, y + size, SHUT_VEIL);
    }

    /** The icon with everything the server says about it: locked, on, cooling down. */
    public static void draw(GuiGraphicsExtractor graphics, Font font, Binding binding, int x, int y, int size) {
        draw(graphics, font, binding, x, y, size, true);
    }

    public static void draw(GuiGraphicsExtractor graphics, Font font, Binding binding, int x, int y, int size, boolean timed) {
        draw(graphics, binding, x, y, size);
        long cooldown = binding.cooldownMillis();
        if (cooldown > 0) {
            int height = Math.max(1, Math.round(size * binding.cooldownShare()));
            graphics.fill(x, y + size - height, x + size, y + size, COOLDOWN_VEIL);
            // a small one may carry its key in the lower corner
            if (timed) drawTime(graphics, font, shortTime(cooldown), x + size / 2 + 1, size > 16 ? y + size / 2 - 4 : y + 1);
        }
        AbilityInfo info = binding.info();
        if (info == null) return;
        if (info.isUnavailable()) ControlsArt.sign(graphics, "lock", x + size - 2, y + size - 3);
        if (info.active()) ControlsArt.sign(graphics, "lamp", x + size + 1, y);
    }

    /** A slot of the wheel, drawn around its middle. */
    public static void drawPlate(GuiGraphicsExtractor graphics, Font font, Binding bound, boolean hovered, int x, int y, int size) {
        String sprite = hovered ? "slot_round_hover" : bound == null ? "slot_round_empty" : bound.isShut() ? "slot_round_shut" : "slot_round";
        ControlsArt.sprite(graphics, sprite, x - size / 2, y - size / 2, size, size);
        int icon = size < 36 ? 16 : 24;
        if (bound != null) draw(graphics, font, bound, x - icon / 2, y - icon / 2, icon);
    }

    private static String shortTime(long millis) {
        long seconds = (millis + 999) / 1000;
        return seconds < 100 ? Long.toString(seconds)
                : Component.translatable("screen.coi.minutes_short", (seconds + 59) / 60).getString();
    }

    // outlined like the experience level, or it is lost on a pale icon
    private static void drawTime(GuiGraphicsExtractor graphics, Font font, String time, int middleX, int y) {
        int x = middleX - font.width(time) / 2;
        graphics.text(font, time, x - 1, y, TIME_OUTLINE, false);
        graphics.text(font, time, x + 1, y, TIME_OUTLINE, false);
        graphics.text(font, time, x, y - 1, TIME_OUTLINE, false);
        graphics.text(font, time, x, y + 1, TIME_OUTLINE, false);
        graphics.text(font, time, x, y, ControlsArt.CREAM, false);
    }

    /** @return false when the pack defining the model is not loaded */
    private static boolean drawItemModel(GuiGraphicsExtractor graphics, String icon, int x, int y, int size) {
        if (icon == null || icon.isEmpty() || !IconModels.exists(icon)) return false;
        Identifier model = Identifier.tryParse(icon);
        if (model == null) return false;

        ItemStack stack = new ItemStack(Items.GLOWSTONE_DUST);
        stack.set(DataComponents.ITEM_MODEL, model);

        // Item rendering is fixed at 16x16, so the box size comes from the pose
        var pose = graphics.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(size / 16f, size / 16f);
        graphics.fakeItem(stack, 0, 0);
        pose.popMatrix();
        return true;
    }

    private static void drawCategoryIcon(GuiGraphicsExtractor graphics, AbilityInfo info, int x, int y, int size) {
        Identifier texture = Identifier.fromNamespaceAndPath("coi-client",
                "textures/icons/" + category(info) + "/" + AbilityInfo.tierOf(info == null ? -1 : info.sequence()) + ".png");
        graphics.blit(GuiPipeline.TEXTURED, texture, x, y, 0, 0, size, size, size, size);
    }

    public static String category(AbilityInfo info) {
        if (info == null || info.category() == null) return FALLBACK_CATEGORY;
        String category = info.category().toLowerCase(Locale.ROOT);
        return CATEGORIES.contains(category) ? category : FALLBACK_CATEGORY;
    }
}
