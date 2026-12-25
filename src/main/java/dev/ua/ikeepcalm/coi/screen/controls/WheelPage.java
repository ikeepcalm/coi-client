package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import dev.ua.ikeepcalm.coi.ui.WheelRing;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

class WheelPage extends BoardPage {

    private static final int MARGIN = 6;
    private static final int WAITING_CAP = 110;

    private int middleX;
    private int middleY;
    private WheelRing ring;

    WheelPage(ControlsScreen screen) {
        super(screen, "wheel", Board.WHEEL);
    }

    @Override
    void addWidgets() {
        super.addWidgets();
        middleX = boardX + boardWidth / 2;
        middleY = y + (height - 2) / 2;
        ring = new WheelRing(AbilityBindings.slots(board), Math.min(boardWidth, height - 2) / 2 - MARGIN);
        addCounter(middleX, middleY + 8, 8);
    }

    /** The key that opens the wheel in the game. */
    ScreenRectangle cap() {
        return new ScreenRectangle(boardX + MARGIN, y + MARGIN, KeyCaps.WIDTH, KeyCaps.HEIGHT);
    }

    private boolean onCap(double mouseX, double mouseY) {
        return screen.held == null && cap().containsPoint((int) mouseX, (int) mouseY);
    }

    @Override
    int slotAt(double mouseX, double mouseY) {
        return ring.plateAt(mouseX - middleX, mouseY - middleY);
    }

    @Override
    ScreenRectangle removeButton(int slot) {
        int reach = ring.plate() * 3 / 10;
        return new ScreenRectangle(middleX + ring.x(slot) + reach - 5, middleY + ring.y(slot) - reach - 6, 11, 11);
    }

    @Override
    void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int hovered = slotAt(mouseX, mouseY);
        for (int slot = 0; slot < ring.slots(); slot++) {
            Binding bound = bound(slot);
            AbilityIcons.drawPlate(graphics, font, bound, slot == hovered, middleX + ring.x(slot), middleY + ring.y(slot), ring.plate());
            if (bound != null && slot == hovered) drawRemoveButton(graphics, slot, mouseX, mouseY);
        }
        String count = Integer.toString(ring.slots());
        graphics.text(font, count, middleX - font.width(count) / 2, middleY + 13, BookArt.INK, false);
        if (hovered >= 0) drawName(graphics, bound(hovered));
        screen.keyCaps.draw(graphics, CoiKeyBindings.abilityWheel, cap(), WAITING_CAP, onCap(mouseX, mouseY));
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        if (!event.isLeftMouse() || !onCap(event.x(), event.y())) return super.mouseClicked(event);
        screen.keyCaps.ask(CoiKeyBindings.abilityWheel);
        return true;
    }

    @Override
    Component hint(int mouseX, int mouseY) {
        return onCap(mouseX, mouseY) ? Component.translatable("screen.coi.hint_wheel_cap") : super.hint(mouseX, mouseY);
    }

    @Override
    void drawRemoveButton(GuiGraphicsExtractor graphics, int slot, int mouseX, int mouseY) {
        if (screen.held != null) return;
        ScreenRectangle button = removeButton(slot);
        BookArt.sprite(graphics, "row", button.left(), button.top(), button.width(), button.height());
        super.drawRemoveButton(graphics, slot, mouseX, mouseY);
    }

    private void drawName(GuiGraphicsExtractor graphics, Binding bound) {
        int room = 2 * ring.radius() - ring.plate() - 6;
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
