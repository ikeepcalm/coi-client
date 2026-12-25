package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

class WheelPage extends BoardPage {

    private static final int WIDEST_PLATE = 40;
    private static final int MARGIN = 6;

    private int middleX;
    private int middleY;
    private int plate;
    private int radius;

    WheelPage(ControlsScreen screen) {
        super(screen, "wheel", Board.WHEEL);
    }

    @Override
    void addWidgets() {
        super.addWidgets();
        middleX = boardX + boardWidth / 2;
        middleY = y + (height - 2) / 2;
        double room = Math.min(boardWidth, height - 2) / 2.0 - MARGIN;
        // the widest plate whose neighbour on the ring still leaves a pixel between them
        double chord = 2 * Math.sin(Math.PI / AbilityBindings.slots(board));
        plate = (int) Math.min(Math.min(WIDEST_PLATE, room / 2), (room * chord - 1) / (1 + chord / 2)) & ~1;
        radius = (int) room - plate / 2;
        addCounter(middleX, middleY + 8, 8);
    }

    private int slotX(int slot) {
        return middleX + (int) Math.round(Math.sin(angle(slot)) * radius);
    }

    private int slotY(int slot) {
        return middleY - (int) Math.round(Math.cos(angle(slot)) * radius);
    }

    private double angle(int slot) {
        return 2 * Math.PI * slot / AbilityBindings.slots(board);
    }

    @Override
    int slotAt(double mouseX, double mouseY) {
        for (int slot = 0; slot < AbilityBindings.slots(board); slot++) {
            if (Math.hypot(mouseX - slotX(slot), mouseY - slotY(slot)) <= plate / 2.0) return slot;
        }
        return -1;
    }

    @Override
    ScreenRectangle removeButton(int slot) {
        int reach = plate * 3 / 10;
        return new ScreenRectangle(slotX(slot) + reach - 5, slotY(slot) - reach - 6, 11, 11);
    }

    @Override
    void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int hovered = slotAt(mouseX, mouseY);
        for (int slot = 0; slot < AbilityBindings.slots(board); slot++) {
            Binding bound = bound(slot);
            String sprite = slot == hovered ? "slot_round_hover" : bound == null ? "slot_round_empty"
                    : bound.isAvailable() ? "slot_round" : "slot_round_shut";
            BookArt.sprite(graphics, sprite, slotX(slot) - plate / 2, slotY(slot) - plate / 2, plate, plate);
            if (bound == null) continue;
            int icon = plate < 36 ? 16 : 24;
            AbilityIcons.draw(graphics, font, bound, slotX(slot) - icon / 2, slotY(slot) - icon / 2, icon);
            if (slot == hovered) drawRemoveButton(graphics, slot);
        }
        String count = Integer.toString(AbilityBindings.slots(board));
        graphics.text(font, count, middleX - font.width(count) / 2, middleY + 13, BookArt.INK, false);
        if (hovered >= 0) drawName(graphics, bound(hovered));
    }

    @Override
    void drawRemoveButton(GuiGraphicsExtractor graphics, int slot) {
        if (screen.held != null) return;
        ScreenRectangle button = removeButton(slot);
        BookArt.sprite(graphics, "row", button.left(), button.top(), button.width(), button.height());
        super.drawRemoveButton(graphics, slot);
    }

    private void drawName(GuiGraphicsExtractor graphics, Binding bound) {
        int room = 2 * radius - plate - 6;
        List<String> lines = new ArrayList<>();
        if (bound != null) lines.addAll(BookArt.wrap(font, bound.name(), room, 2));
        int names = lines.size();
        String detail = (bound == null ? Component.translatable("screen.coi.empty_slot") : bound.detail()).getString();
        if (!detail.isEmpty()) lines.add(BookArt.cut(font, detail, room));
        int textY = middleY + 5 - lines.size() * 10;
        for (int i = 0; i < lines.size(); i++) {
            int textX = middleX - font.width(lines.get(i)) / 2;
            graphics.text(font, lines.get(i), textX, textY + i * 10, i < names ? BookArt.INK : BookArt.FADED, false);
        }
    }
}
