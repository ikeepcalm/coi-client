package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.BindingRow;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;

abstract class RowsPage extends BoardPage {

    private static final int GAP = 2;
    private static final int NARROWEST_COLUMN = 90;
    private static final int TALLEST_STRIDE = 40;
    private static final int SHORTEST_STRIDE = 24;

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
        boolean placing = hovered && screen.held != null;
        boolean removable = hovered && !placing && bound != null;
        BindingRow.draw(graphics, font, bound, row, emblemWidth, hovered, placing ? "tile_held" : "tile_empty", removable ? 9 : 0);
        if (hovered) drawRemoveButton(graphics, slot, mouseX, mouseY);
        drawEmblem(graphics, slot, row, mouseX, mouseY);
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
