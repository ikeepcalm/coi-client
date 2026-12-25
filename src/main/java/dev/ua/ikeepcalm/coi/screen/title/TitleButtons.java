package dev.ua.ikeepcalm.coi.screen.title;

import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.CoiStyle;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/**
 * The plate drawn in place of a vanilla button's stone sprite. Only the background is ours — the
 * label comes from vanilla's {@code extractContents} afterwards, so nothing here touches text.
 */
public class TitleButtons {

    private TitleButtons() {
    }

    public static void plate(GuiGraphicsExtractor graphics, int x, int y, int w, int h,
                             boolean hovered, boolean enabled) {
        if (w <= 0 || h <= 0) return;
        String sprite = !enabled ? "button_shut" : hovered ? "button_hover" : "button";
        // a clean player's brass keeps its own colours, the haunting stains it with the accent
        int stain = CoiStyle.lerpArgb(0xFFFFFFFF, TitleTakeover.accent(), TitleTakeover.corruption());
        ControlsArt.sprite(graphics, sprite, x, y, w, h, stain);
    }
}
