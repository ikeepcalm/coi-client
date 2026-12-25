package dev.ua.ikeepcalm.coi.ui;

import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** A slot as a row: room for an emblem, the icon on its tile, the name and the mode. */
public class BindingRow {

    public static final int TILE = 20;
    private static final int GAP = 2;
    private static final int INSET = 3;

    private BindingRow() {
    }

    /** The width at which its texts take one line each. */
    public static int width(Font font, Binding bound, int emblemWidth) {
        return 2 * INSET + emblemWidth + GAP + TILE + INSET + Math.max(font.width(bound.name()), font.width(bound.detail()));
    }

    /** @param corner how much of the first line's end something else will cover */
    public static void draw(GuiGraphicsExtractor graphics, Font font, Binding bound, ScreenRectangle row,
                            int emblemWidth, boolean hovered, String emptyTile, int corner) {
        String sprite = hovered ? "row_hover" : bound != null && bound.isShut() ? "row_shut" : "row";
        ControlsArt.sprite(graphics, sprite, row.left(), row.top(), row.width(), row.height());

        int tileX = row.left() + INSET + emblemWidth + GAP;
        int tileY = row.top() + (row.height() - TILE) / 2;
        ControlsArt.sprite(graphics, bound != null ? "tile" : emptyTile, tileX, tileY, TILE, TILE);
        if (bound != null) AbilityIcons.draw(graphics, font, bound, tileX + 2, tileY + 2, 16);
        drawName(graphics, font, bound, row, tileX + TILE + INSET, corner);
    }

    private static void drawName(GuiGraphicsExtractor graphics, Font font, Binding bound, ScreenRectangle row, int textX, int corner) {
        int textWidth = row.right() - INSET + 1 - textX;
        int inside = row.height() - 2;
        int room = Math.min(3, inside / 9);
        String detail = bound == null ? Component.translatable("screen.coi.empty_slot").getString() : bound.detail().getString();
        // "Current" and "on / off" only where the name leaves a line; a fixed mode or a reason always
        boolean optional = bound != null && bound.isPlain() && !bound.isShut();
        List<String> lines = new ArrayList<>();
        if (bound != null) lines.addAll(ControlsArt.wrap(font, bound.name(), textWidth, optional ? room : room - 1));
        int names = lines.size();
        if (!detail.isEmpty() && names < room) lines.add(ControlsArt.cut(font, detail, textWidth));
        lines.set(0, ControlsArt.cut(font, lines.getFirst(), textWidth - corner));

        // three lines stand closer, or the first would touch the lit edge of the row
        int pitch = Math.min(lines.size() > 2 ? 9 : 10, inside / lines.size());
        int textY = row.top() + (row.height() - lines.size() * pitch) / 2 + 1;
        for (int i = 0; i < lines.size(); i++) {
            graphics.text(font, lines.get(i), textX, textY + i * pitch, bound != null && !bound.isShut() && i < names ? ControlsArt.CREAM : ControlsArt.QUIET, false);
        }
    }
}
