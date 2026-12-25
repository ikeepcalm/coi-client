package dev.ua.ikeepcalm.coi.ui;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.network.chat.Component;

import java.util.Arrays;
import java.util.stream.Collectors;

/** What a key is called where there is only room for a few letters. */
public class KeyName {

    private static final int WIDEST = 16;

    private KeyName() {
    }

    public static String of(KeyMapping mapping) {
        if (mapping.isUnbound()) return "?";
        InputConstants.Key key = KeyMappingHelper.getBoundKeyOf(mapping);
        if (key.getType() == InputConstants.Type.MOUSE) return mouse(key.getValue());
        Font font = Minecraft.getInstance().font;
        String name = key.getDisplayName().getString();
        if (font.width(name) <= WIDEST) return name;
        String[] words = name.split(" ");
        return words.length == 1 ? font.plainSubstrByWidth(name, WIDEST)
                : Arrays.stream(words).map(word -> word.substring(0, 1)).collect(Collectors.joining());
    }

    // the game counts the middle button before the right one, players do not
    private static String mouse(int button) {
        return switch (button) {
            case InputConstants.MOUSE_BUTTON_MIDDLE -> Component.translatable("screen.coi.mouse_middle").getString();
            case InputConstants.MOUSE_BUTTON_RIGHT -> Component.translatable("screen.coi.mouse_right").getString();
            default -> "M" + button;
        };
    }
}
