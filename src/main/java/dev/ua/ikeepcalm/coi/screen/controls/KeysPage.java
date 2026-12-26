package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.hud.KeyHudScreen;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.KeyName;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import java.util.function.Predicate;

class KeysPage extends RowsPage {

    private static final int ARRANGE_WIDTH = 58;

    private int mouseX;
    private int mouseY;

    KeysPage(ControlsScreen screen) {
        super(screen, "keys", Board.KEYS, KeyCaps.WIDTH, COUNTER_HEIGHT + 3);
    }

    @Override
    void addWidgets() {
        super.addWidgets();
        addCounter(boardX + ARRANGE_WIDTH / 2 + boardWidth / 2, y + height - COUNTER_HEIGHT - 4, 30);
        screen.add(new ControlsButton(boardX + 4, y + height - COUNTER_HEIGHT - 4, ARRANGE_WIDTH, COUNTER_HEIGHT,
                Component.translatable("screen.coi.arrange"), () -> Minecraft.getInstance().gui.setScreen(new KeyHudScreen(screen)))
                .tip(Component.translatable("screen.coi.move_keys")));
    }

    @Override
    void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        this.mouseX = mouseX;
        this.mouseY = mouseY;
        super.drawBoard(graphics, mouseX, mouseY);
        String count = Component.translatable("screen.coi.key_count", AbilityBindings.slots(board)).getString();
        graphics.text(font, count, boardX + (ARRANGE_WIDTH + boardWidth - font.width(count) + 1) / 2, y + height - COUNTER_HEIGHT, ControlsArt.CREAM, false);
    }

    private static ScreenRectangle cap(ScreenRectangle row) {
        return new ScreenRectangle(row.left() + 3, row.top() + (row.height() - KeyCaps.HEIGHT) / 2, KeyCaps.WIDTH, KeyCaps.HEIGHT);
    }

    @Override
    void drawEmblem(GuiGraphicsExtractor graphics, int slot, ScreenRectangle row, int mouseX, int mouseY) {
        boolean hovered = slotAt(mouseX, mouseY) == slot && onCap(slot, mouseX, mouseY);
        screen.keyCaps.draw(graphics, CoiKeyBindings.abilityKey(slot), cap(row), row.width() - 6, hovered);
    }

    @Override
    void drawBoundMark(GuiGraphicsExtractor graphics, int slot, int x, int y) {
        KeyMapping key = CoiKeyBindings.abilityKey(slot);
        if (key.isUnbound()) {
            super.drawBoundMark(graphics, slot, x, y);
            return;
        }
        String text = KeyName.of(key);
        ControlsArt.sprite(graphics, "tray", x, y + TILE - 9, font.width(text) + 3, 9);
        graphics.text(font, text, x + 2, y + TILE - 8, ControlsArt.CREAM, false);
    }

    @Override
    void drawRemoveButton(GuiGraphicsExtractor graphics, int slot, int mouseX, int mouseY) {
        if (!screen.keyCaps.isWaiting(CoiKeyBindings.abilityKey(slot))) super.drawRemoveButton(graphics, slot, mouseX, mouseY);
    }

    @Override
    boolean explainsItself(int slot, double mouseX, double mouseY) {
        return super.explainsItself(slot, mouseX, mouseY) || onCap(slot, mouseX, mouseY);
    }

    private boolean onCap(int slot, double mouseX, double mouseY) {
        return screen.held == null && slot >= 0 && cap(row(slot)).containsPoint((int) mouseX, (int) mouseY);
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        int slot = slotAt(event.x(), event.y());
        if (event.isLeftMouse() && onCap(slot, event.x(), event.y())) {
            screen.keyCaps.ask(CoiKeyBindings.abilityKey(slot));
            return true;
        }
        return super.mouseClicked(event) || pressAbilityKey(key -> key.matchesMouse(event));
    }

    @Override
    boolean keyPressed(KeyEvent event) {
        return !screen.isTyping() && pressAbilityKey(key -> key.matches(event));
    }

    private boolean pressAbilityKey(Predicate<KeyMapping> pressed) {
        Binding tile = hoveredTile(mouseX, mouseY);
        if (screen.held == null && tile == null) return false;
        for (int slot = 0; slot < AbilityBindings.slots(board); slot++) {
            if (!pressed.test(CoiKeyBindings.abilityKey(slot))) continue;
            if (screen.held != null) place(slot);
            else bind(slot, tile);
            return true;
        }
        return false;
    }

    @Override
    Component hint(int mouseX, int mouseY) {
        if (onCap(slotAt(mouseX, mouseY), mouseX, mouseY)) return Component.translatable("screen.coi.hint_cap");
        Binding tile = hoveredTile(mouseX, mouseY);
        if (screen.held != null || tile == null || tile.hasModes()) return super.hint(mouseX, mouseY);
        return Component.translatable(screen.isTyping() ? "screen.coi.hint_tile_typing" : "screen.coi.hint_tile_keys");
    }
}
