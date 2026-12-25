package dev.ua.ikeepcalm.coi.screen.controls;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import lombok.RequiredArgsConstructor;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

/** Keymappings as keys of a keyboard; a clicked one waits for the key to change to. */
@RequiredArgsConstructor
class KeyCaps {

    static final int WIDTH = 22;
    static final int HEIGHT = 20;
    private static final int TEXT_WIDTH = 16;
    private static final int TEXT_INK = 0xFF3C3A36;

    private final ControlsScreen screen;
    private final Font font = Minecraft.getInstance().font;
    private KeyMapping waiting;

    void ask(KeyMapping key) {
        waiting = key;
        screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
    }

    boolean isWaiting(KeyMapping key) {
        return waiting == key;
    }

    boolean isWaiting() {
        return waiting != null;
    }

    void forget() {
        waiting = null;
    }

    /** @param waitingWidth how wide it grows to show its question */
    void draw(GuiGraphicsExtractor graphics, KeyMapping key, ScreenRectangle cap, int waitingWidth, boolean hovered) {
        if (isWaiting(key)) {
            BookArt.sprite(graphics, "key_wait", cap.left(), cap.top(), waitingWidth, HEIGHT);
            String prompt = BookArt.cut(font, Component.translatable("screen.coi.press_a_key").getString(), waitingWidth - 6);
            graphics.text(font, prompt, cap.left() + (waitingWidth - font.width(prompt) + 1) / 2, cap.top() + 4, BookArt.INK, false);
            return;
        }
        List<Component> clashes = clashes(key);
        boolean red = key.isUnbound() || !clashes.isEmpty();
        BookArt.sprite(graphics, red ? "key_clash" : hovered ? "key_hover" : "key", cap.left(), cap.top(), WIDTH, HEIGHT);
        String text = text(key);
        graphics.text(font, text, cap.left() + (WIDTH - font.width(text) + 1) / 2, cap.top() + 4, red ? BookArt.CREAM : TEXT_INK, false);
        if (hovered && !isWaiting()) drawTip(graphics, key, clashes);
    }

    private void drawTip(GuiGraphicsExtractor graphics, KeyMapping key, List<Component> clashes) {
        List<Component> lines = new ArrayList<>();
        lines.add((key.isUnbound() ? Component.translatable("screen.coi.no_key") : key.getTranslatedKeyMessage().copy()).withColor(BookArt.GOLD));
        for (Component clash : clashes) {
            lines.add(Component.translatable("screen.coi.key_clash", clash).withColor(BookArt.WARNING));
        }
        BookArt.tooltip(graphics, font, lines, graphics.mouseX(), graphics.mouseY());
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

    String text(KeyMapping mapping) {
        if (mapping.isUnbound()) return "?";
        InputConstants.Key key = KeyMappingHelper.getBoundKeyOf(mapping);
        if (key.getType() == InputConstants.Type.MOUSE) return mouseText(key.getValue());
        String name = key.getDisplayName().getString();
        if (font.width(name) <= TEXT_WIDTH) return name;
        String[] words = name.split(" ");
        return words.length == 1 ? font.plainSubstrByWidth(name, TEXT_WIDTH)
                : Arrays.stream(words).map(word -> word.substring(0, 1)).collect(Collectors.joining());
    }

    // the game counts the middle button before the right one, players do not
    private static String mouseText(int button) {
        return switch (button) {
            case InputConstants.MOUSE_BUTTON_MIDDLE -> Component.translatable("screen.coi.mouse_middle").getString();
            case InputConstants.MOUSE_BUTTON_RIGHT -> Component.translatable("screen.coi.mouse_right").getString();
            default -> "M" + button;
        };
    }

    boolean mouseClicked(MouseButtonEvent event) {
        if (!isWaiting()) return false;
        // the left button only leaves: a click past the cap must not take the attack button away
        if (event.isLeftMouse()) forget();
        else rebind(InputConstants.Type.MOUSE.getOrCreate(event.button()));
        return true;
    }

    boolean keyPressed(KeyEvent event) {
        if (!isWaiting()) return false;
        InputConstants.Key key = InputConstants.getKey(event);
        if (event.isEscape()) forget();
        else if (!key.equals(InputConstants.UNKNOWN)) rebind(key);
        return true;
    }

    private void rebind(InputConstants.Key key) {
        waiting.setKey(key);
        KeyMapping.resetMapping();
        Minecraft.getInstance().options.save();
        forget();
        screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
    }
}
