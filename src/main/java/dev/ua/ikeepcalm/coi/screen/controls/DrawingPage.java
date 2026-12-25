package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;

import java.util.List;

class DrawingPage extends RowsPage {

    DrawingPage(ControlsScreen screen) {
        super(screen, "drawing", Board.DRAWING, GestureType.PAPER, 0);
    }

    @Override
    void drawEmblem(GuiGraphicsExtractor graphics, int slot, ScreenRectangle row, int mouseX, int mouseY) {
        GestureType shape = GestureType.values()[slot];
        int paperX = row.left() + 3;
        int paperY = row.top() + (row.height() - GestureType.PAPER) / 2;
        shape.drawOnPaper(graphics, paperX, paperY);
        if (contains(paperX, paperY, GestureType.PAPER, GestureType.PAPER, mouseX, mouseY) && screen.held == null) {
            BookArt.tooltip(graphics, font, List.of(shape.displayName()), mouseX, mouseY);
        }
    }

    @Override
    boolean explainsItself(int slot, double mouseX, double mouseY) {
        return super.explainsItself(slot, mouseX, mouseY) || slot >= 0 && mouseX < row(slot).left() + 3 + GestureType.PAPER;
    }
}
