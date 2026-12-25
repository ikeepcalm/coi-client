package dev.ua.ikeepcalm.coi.ui;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.GuiPipeline;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.data.AtlasIds;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Vector2i;
import org.joml.Vector2ic;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class ControlsArt {

    // the colours of the server's HUD; on ink a text gets no shadow: it would be lighter than the plate and blur the letters
    public static final int CREAM = 0xFFF8ECCF;
    public static final int QUIET = 0xFFAAA4C4;
    public static final int GOLD = 0xFFECC758;
    public static final int WARNING = 0xFFE77A6E;
    public static final int ON_GOLD = 0xFF1A1208;

    private static final Identifier TOOLTIP = Identifier.fromNamespaceAndPath("coi-client", "controls");

    private static final int TOOLTIP_EDGE = 6;
    private static final int TOOLTIP_WIDTH = 170;
    private static final String CUT = "...";

    private ControlsArt() {
    }

    public static void sprite(GuiGraphicsExtractor graphics, String name, int x, int y, int width, int height) {
        sprite(graphics, name, x, y, width, height, 0xFFFFFFFF);
    }

    public static void sprite(GuiGraphicsExtractor graphics, String name, int x, int y, int width, int height, int tint) {
        graphics.blitSprite(GuiPipeline.TEXTURED, id(name), x, y, width, height, tint);
    }

    public static void sign(GuiGraphicsExtractor graphics, String name, int middleX, int middleY) {
        int width = width(name);
        int height = contents(name).height();
        sprite(graphics, name, middleX - width / 2, middleY - height / 2, width, height);
    }

    public static void choice(GuiGraphicsExtractor graphics, Font font, String text, ScreenRectangle place, boolean chosen, boolean hovered) {
        String sprite = (chosen ? "button_green" : "button") + (hovered ? "_hover" : "");
        sprite(graphics, sprite, place.left(), place.top(), place.width(), place.height());
        graphics.text(font, text, place.left() + (place.width() - font.width(text) + 1) / 2, place.top() + (place.height() - 7) / 2, CREAM, false);
    }

    public static int width(String name) {
        return contents(name).width();
    }

    private static SpriteContents contents(String name) {
        return Minecraft.getInstance().getAtlasManager().getAtlasOrThrow(AtlasIds.GUI).getSprite(id(name)).contents();
    }

    private static Identifier id(String name) {
        return Identifier.fromNamespaceAndPath("coi-client", "controls/" + name);
    }

    public static void tooltip(GuiGraphicsExtractor graphics, Font font, List<Component> lines, int mouseX, int mouseY) {
        tooltip(graphics, font, lines, mouseX, mouseY, graphics.guiHeight());
    }

    /** @param lowest where it ends at the latest, so that what is written below stays readable */
    public static void tooltip(GuiGraphicsExtractor graphics, Font font, List<Component> lines, int mouseX, int mouseY, int lowest) {
        List<FormattedCharSequence> wrapped = new ArrayList<>();
        for (Component line : lines) wrapped.addAll(font.split(line, Math.min(TOOLTIP_WIDTH, graphics.guiWidth() - 40)));
        graphics.setTooltipForNextFrame(font, wrapped, Optional.empty(),
                (screenWidth, _, x, y, width, height) -> beside(screenWidth, lowest, x, y, width, height), mouseX, mouseY, true, TOOLTIP);
    }

    private static Vector2ic beside(int screenWidth, int lowest, int mouseX, int mouseY, int width, int height) {
        int right = mouseX + 12;
        int x = right + width + TOOLTIP_EDGE <= screenWidth ? right : mouseX - 12 - width;
        return new Vector2i(Math.max(TOOLTIP_EDGE, x),
                Math.max(TOOLTIP_EDGE, Math.min(mouseY - 12, lowest - height - TOOLTIP_EDGE)));
    }

    public static String cut(Font font, String text, int width) {
        if (font.width(text) <= width) return text;
        return font.plainSubstrByWidth(text, Math.max(0, width - font.width(CUT))).stripTrailing() + CUT;
    }

    public static List<String> wrap(Font font, String text, int width, int mostLines) {
        List<String> lines = new ArrayList<>();
        String rest = text;
        while (lines.size() < mostLines - 1 && font.width(rest) > width) {
            int end = rest.indexOf(' ');
            for (int next = end; next >= 0 && font.width(rest.substring(0, next)) <= width; next = rest.indexOf(' ', next + 1)) {
                end = next;
            }
            if (end < 0) break;
            lines.add(cut(font, rest.substring(0, end), width));
            rest = rest.substring(end + 1);
        }
        lines.add(cut(font, rest, width));
        return lines;
    }
}
