package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

abstract class RowsPage extends BoardPage {

    private static final int GAP = 2;
    private static final int NARROWEST_COLUMN = 90;
    private static final int TALLEST_STRIDE = 40;
    private static final int SHORTEST_STRIDE = 24;
    private static final int INSET = 3;

    private final ScrollArea rows = new ScrollArea();
    private final int emblemWidth;
    private final int footer;

    RowsPage(ControlsScreen screen, String name, Board board, int emblemWidth, int footer) {
        super(screen, name, board);
        this.emblemWidth = emblemWidth;
        this.footer = footer;
    }

    abstract void drawEmblem(GuiGraphicsExtractor graphics, int slot, ScreenRectangle row, int mouseX, int mouseY);

    @Override
    void addWidgets() {
        super.addWidgets();
        rows.place(boardX + 6, y + 5, boardWidth - 12, height - 10 - footer);
    }

    private int columns() {
        return (rows.width - GAP) / 2 >= NARROWEST_COLUMN ? 2 : 1;
    }

    private int rowCount() {
        return Math.ceilDiv(AbilityBindings.slots(board), columns());
    }

    private int stride() {
        return Math.clamp((rows.height + GAP) / rowCount(), SHORTEST_STRIDE, TALLEST_STRIDE);
    }

    ScreenRectangle row(int slot) {
        int contentHeight = rowCount() * stride() - GAP;
        rows.setContentHeight(contentHeight);
        int room = rows.width - (contentHeight > rows.height ? ScrollArea.BAR + GAP : 0);
        int columnWidth = (room - GAP * (columns() - 1)) / columns();
        return new ScreenRectangle(rows.x + slot % columns() * (columnWidth + GAP),
                rows.top() + slot / columns() * stride(), columnWidth, stride() - GAP);
    }

    @Override
    int slotAt(double mouseX, double mouseY) {
        if (!rows.contains(mouseX, mouseY)) return -1;
        for (int slot = 0; slot < AbilityBindings.slots(board); slot++) {
            if (row(slot).containsPoint((int) mouseX, (int) mouseY)) return slot;
        }
        return -1;
    }

    @Override
    ScreenRectangle removeButton(int slot) {
        ScreenRectangle row = row(slot);
        return new ScreenRectangle(row.right() - 11, row.top(), 11, 11);
    }

    @Override
    void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int hovered = slotAt(mouseX, mouseY);
        rows.clip(graphics);
        for (int slot = 0; slot < AbilityBindings.slots(board); slot++) {
            drawRow(graphics, slot, slot == hovered, mouseX, mouseY);
        }
        graphics.disableScissor();
        rows.drawBar(graphics);
    }

    private void drawRow(GuiGraphicsExtractor graphics, int slot, boolean hovered, int mouseX, int mouseY) {
        ScreenRectangle row = row(slot);
        Binding bound = bound(slot);
        boolean shut = bound != null && !bound.isAvailable();
        BookArt.sprite(graphics, hovered ? "row_hover" : shut ? "row_shut" : "row", row.left(), row.top(), row.width(), row.height());

        int tileX = row.left() + INSET + emblemWidth + GAP;
        int tileY = row.top() + (row.height() - TILE) / 2;
        String tile = bound != null ? "tile" : hovered && screen.held != null ? "tile_held" : "tile_empty";
        BookArt.sprite(graphics, tile, tileX, tileY, TILE, TILE);
        if (bound != null) AbilityIcons.draw(graphics, font, bound, tileX + 2, tileY + 2, 16);

        drawName(graphics, bound, row, tileX + TILE + INSET, hovered);
        if (hovered) drawRemoveButton(graphics, slot);
        drawEmblem(graphics, slot, row, mouseX, mouseY);
    }

    private void drawName(GuiGraphicsExtractor graphics, Binding bound, ScreenRectangle row, int textX, boolean hovered) {
        int textWidth = row.right() - INSET + 1 - textX;
        int inside = row.height() - 2;
        int room = Math.min(3, inside / 8);
        String detail = bound == null ? Component.translatable("screen.coi.empty_slot").getString() : bound.detail().getString();
        List<String> lines = new ArrayList<>();
        if (bound != null) lines.addAll(BookArt.wrap(font, bound.name(), textWidth, detail.isEmpty() ? room : room - 1));
        int names = lines.size();
        if (!detail.isEmpty()) lines.add(BookArt.cut(font, detail, textWidth));

        int pitch = Math.min(10, inside / lines.size());
        int textY = row.top() + (row.height() - lines.size() * pitch) / 2 + 1;
        for (int i = 0; i < lines.size(); i++) {
            boolean underRemove = i == 0 && hovered && bound != null && screen.held == null;
            String line = underRemove ? BookArt.cut(font, lines.getFirst(), textWidth - 9) : lines.get(i);
            graphics.text(font, line, textX, textY + i * pitch, bound == null ? BookArt.BLANK : i < names ? BookArt.INK : BookArt.FADED, false);
        }
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        return event.isLeftMouse() && rows.grab(event.x(), event.y()) || super.mouseClicked(event);
    }

    @Override
    void mouseDragged(MouseButtonEvent event) {
        super.mouseDragged(event);
        rows.drag(event.y());
    }

    @Override
    void mouseReleased(MouseButtonEvent event) {
        super.mouseReleased(event);
        rows.release();
    }

    @Override
    void mouseScrolled(double mouseX, double notches) {
        super.mouseScrolled(mouseX, notches);
        if (mouseX >= boardX) rows.scroll(notches);
    }
}
