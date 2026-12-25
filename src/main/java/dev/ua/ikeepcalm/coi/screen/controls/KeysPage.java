package dev.ua.ikeepcalm.coi.screen.controls;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.Predicate;
import java.util.stream.Collectors;

class KeysPage extends RowsPage {

    private static final int CAP_WIDTH = 22;
    private static final int CAP_HEIGHT = 20;
    private static final int CAP_TEXT = 16;
    private static final int NOBODY = -1;

    private int waiting = NOBODY;
    private int mouseX;
    private int mouseY;

    KeysPage(ControlsScreen screen) {
        super(screen, "keys", Board.KEYS, CAP_WIDTH, COUNTER_HEIGHT + 3);
    }

    @Override
    void addWidgets() {
        super.addWidgets();
        waiting = NOBODY;
        addCounter(boardX + boardWidth / 2, y + height - COUNTER_HEIGHT - 6, 30);
    }

    @Override
    void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        this.mouseX = mouseX;
        this.mouseY = mouseY;
        super.drawBoard(graphics, mouseX, mouseY);
        String count = Component.translatable("screen.coi.key_count", AbilityBindings.slots(board)).getString();
        graphics.text(font, count, boardX + (boardWidth - font.width(count) + 1) / 2, y + height - COUNTER_HEIGHT - 2, BookArt.CREAM, false);
    }

    private static ScreenRectangle cap(ScreenRectangle row) {
        return new ScreenRectangle(row.left() + 3, row.top() + (row.height() - CAP_HEIGHT) / 2, CAP_WIDTH, CAP_HEIGHT);
    }

    @Override
    void drawEmblem(GuiGraphicsExtractor graphics, int slot, ScreenRectangle row, int mouseX, int mouseY) {
        ScreenRectangle cap = cap(row);
        if (slot == waiting) {
            int wide = row.width() - 6;
            BookArt.sprite(graphics, "key_wait", cap.left(), cap.top(), wide, CAP_HEIGHT);
            String prompt = BookArt.cut(font, Component.translatable("screen.coi.press_a_key").getString(), wide - 6);
            graphics.text(font, prompt, cap.left() + (wide - font.width(prompt) + 1) / 2, cap.top() + 4, BookArt.ON_GOLD, false);
            return;
        }
        KeyMapping key = CoiKeyBindings.abilityKey(slot);
        List<Component> clashes = clashes(key);
        boolean red = key.isUnbound() || !clashes.isEmpty();
        boolean hovered = slotAt(mouseX, mouseY) == slot && cap.containsPoint(mouseX, mouseY) && screen.held == null;
        BookArt.sprite(graphics, red ? "key_clash" : hovered ? "key_hover" : "key", cap.left(), cap.top(), CAP_WIDTH, CAP_HEIGHT);
        String text = capText(key);
        graphics.text(font, text, cap.left() + (CAP_WIDTH - font.width(text) + 1) / 2, cap.top() + 4, BookArt.CREAM, false);
        if (hovered && waiting == NOBODY) drawKeyTip(graphics, key, clashes, mouseX, mouseY);
    }

    private void drawKeyTip(GuiGraphicsExtractor graphics, KeyMapping key, List<Component> clashes, int mouseX, int mouseY) {
        List<Component> lines = new ArrayList<>();
        lines.add((key.isUnbound() ? Component.translatable("screen.coi.no_key") : key.getTranslatedKeyMessage().copy()).withColor(BookArt.GOLD));
        for (Component clash : clashes) {
            lines.add(Component.translatable("screen.coi.key_clash", clash).withColor(BookArt.WARNING));
        }
        drawTip(graphics, lines, mouseX, mouseY);
    }

    // as in Minecraft's controls, two keys on their defaults do not clash
    private static List<Component> clashes(KeyMapping key) {
        if (key.isUnbound()) return List.of();
        return Arrays.stream(Minecraft.getInstance().options.keyMappings)
                .filter(other -> other != key && key.same(other) && !(key.isDefault() && other.isDefault()))
                // the debug letters only work together with F3
                .filter(other -> other.getCategory() != KeyMapping.Category.DEBUG || other == Minecraft.getInstance().options.keyDebugModifier)
                .<Component>map(other -> Component.translatable(other.getName()))
                .toList();
    }

    private String capText(KeyMapping mapping) {
        if (mapping.isUnbound()) return "?";
        InputConstants.Key key = KeyMappingHelper.getBoundKeyOf(mapping);
        if (key.getType() == InputConstants.Type.MOUSE) return "M" + key.getValue();
        String name = key.getDisplayName().getString();
        if (font.width(name) <= CAP_TEXT) return name;
        String[] words = name.split(" ");
        return words.length == 1 ? font.plainSubstrByWidth(name, CAP_TEXT)
                : Arrays.stream(words).map(word -> word.substring(0, 1)).collect(Collectors.joining());
    }

    @Override
    void drawBoundMark(GuiGraphicsExtractor graphics, int slot, int x, int y) {
        KeyMapping key = CoiKeyBindings.abilityKey(slot);
        if (key.isUnbound()) {
            super.drawBoundMark(graphics, slot, x, y);
            return;
        }
        String text = capText(key);
        BookArt.sprite(graphics, "tray", x, y + TILE - 9, font.width(text) + 3, 9);
        graphics.text(font, text, x + 2, y + TILE - 8, BookArt.CREAM, false);
    }

    @Override
    void drawRemoveButton(GuiGraphicsExtractor graphics, int slot) {
        if (slot != waiting) super.drawRemoveButton(graphics, slot);
    }

    @Override
    boolean onSlotButton(int slot, double mouseX, double mouseY) {
        return super.onSlotButton(slot, mouseX, mouseY) || onCap(slot, mouseX, mouseY);
    }

    private boolean onCap(int slot, double mouseX, double mouseY) {
        return slot >= 0 && cap(row(slot)).containsPoint((int) mouseX, (int) mouseY);
    }

    @Override
    boolean takesClick(MouseButtonEvent event) {
        if (waiting == NOBODY) return false;
        // the left button only leaves: a click past the cap must not take the attack button away
        if (event.isLeftMouse()) waiting = NOBODY;
        else rebind(InputConstants.Type.MOUSE.getOrCreate(event.button()));
        return true;
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        int slot = slotAt(event.x(), event.y());
        if (event.isLeftMouse() && screen.held == null && onCap(slot, event.x(), event.y())) {
            waiting = slot;
            screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
            return true;
        }
        return super.mouseClicked(event) || pressAbilityKey(key -> key.matchesMouse(event));
    }

    @Override
    boolean keyPressed(KeyEvent event) {
        if (waiting == NOBODY) return !screen.isTyping() && pressAbilityKey(key -> key.matches(event));
        InputConstants.Key key = InputConstants.getKey(event);
        if (event.isEscape()) waiting = NOBODY;
        else if (!key.equals(InputConstants.UNKNOWN)) rebind(key);
        return true;
    }

    private void rebind(InputConstants.Key key) {
        CoiKeyBindings.abilityKey(waiting).setKey(key);
        KeyMapping.resetMapping();
        Minecraft.getInstance().options.save();
        waiting = NOBODY;
        screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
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
        if (waiting != NOBODY) return Component.translatable("screen.coi.hint_press_a_key");
        if (screen.held == null) {
            if (onCap(slotAt(mouseX, mouseY), mouseX, mouseY)) return Component.translatable("screen.coi.hint_cap");
            if (hoveredTile(mouseX, mouseY) != null) return Component.translatable("screen.coi.hint_tile_keys");
        }
        return super.hint(mouseX, mouseY);
    }
}
