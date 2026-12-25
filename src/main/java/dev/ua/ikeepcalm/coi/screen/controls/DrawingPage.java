package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;

import java.util.List;

class DrawingPage extends RowsPage {

    private static final int PAPER = 22;
    private static final int SHAPE = 12;

    DrawingPage(ControlsScreen screen) {
        super(screen, "drawing", Board.DRAWING, PAPER, 0);
    }

    @Override
    void drawEmblem(GuiGraphicsExtractor graphics, int slot, ScreenRectangle row, int mouseX, int mouseY) {
        GestureType shape = GestureType.values()[slot];
        int paperX = row.left() + 3;
        int paperY = row.top() + (row.height() - PAPER) / 2;
        BookArt.sprite(graphics, "paper", paperX, paperY, PAPER, PAPER);
        shape.drawPreview(graphics, paperX + (PAPER - SHAPE) / 2, paperY + (PAPER - SHAPE) / 2, SHAPE, BookArt.INK, 2);
        if (contains(paperX, paperY, PAPER, PAPER, mouseX, mouseY) && screen.held == null) {
            drawTip(graphics, List.of(shape.displayName()), mouseX, mouseY);
        }
    }

    @Override
    boolean onSlotButton(int slot, double mouseX, double mouseY) {
        return super.onSlotButton(slot, mouseX, mouseY) || slot >= 0 && mouseX < row(slot).left() + 3 + PAPER;
    }
}
