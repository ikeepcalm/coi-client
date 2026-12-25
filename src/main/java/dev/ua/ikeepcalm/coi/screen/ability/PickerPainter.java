package dev.ua.ikeepcalm.coi.screen.ability;

import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import dev.ua.ikeepcalm.coi.screen.ability.PickerModel.Row;
import dev.ua.ikeepcalm.coi.ui.CoiStyle;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;

import java.util.Locale;

/**
 * Stateless: the panel's geometry arrives as arguments, so the same numbers the overlay
 * hit-tests with are the ones that get painted.
 */
final class PickerPainter {

    private static final int HEADER_RULE_ALPHA = 110;

    private PickerPainter() {
    }

    static void headerRow(GuiGraphicsExtractor graphics, Font font, int panelX, int panelW, Row row, int rowY) {
        int rgb = Pathways.pathwayRgb(row.pathway());
        String name = row.pathway().isEmpty()
                ? I18n.get("screen.coi.picker_group_other")
                : row.pathway().toUpperCase(Locale.ROOT);
        Component label = row.sequence() >= 0
                ? Component.translatable("screen.coi.picker_group_seq", name, row.sequence())
                : Component.literal(name);

        int textX = panelX + PickerMetrics.PAD;
        graphics.text(font, label, textX, rowY + 3, EffectPaint.argb(rgb, 255), false);

        int ruleX = textX + font.width(label) + 4;
        int ruleEnd = panelX + panelW - PickerMetrics.PAD;
        if (ruleEnd > ruleX) {
            graphics.fill(ruleX, rowY + 7, ruleEnd, rowY + 8, EffectPaint.argb(rgb, HEADER_RULE_ALPHA));
        }
    }

    /** In pixels, not row counts: headers and ability rows are different heights. */
    static void scrollbar(GuiGraphicsExtractor graphics, int panelX, int panelW,
                          int listTop, int listBottom, int listH, int above, int content) {
        int trackX = panelX + panelW - 5;
        int trackTop = listTop + 1;
        int trackH = listBottom - trackTop - 1;
        if (trackH <= 0) return;
        graphics.fill(trackX, trackTop, trackX + 3, trackTop + trackH, CoiStyle.SCROLL_TRACK);

        int handleH = Math.clamp((long) listH * trackH / Math.max(1, content), Math.min(12, trackH), trackH);
        int handleY = trackTop + (trackH - handleH) * above / Math.max(1, content - listH);
        graphics.fill(trackX, handleY, trackX + 3, handleY + handleH, CoiStyle.BORDER);
    }
}
