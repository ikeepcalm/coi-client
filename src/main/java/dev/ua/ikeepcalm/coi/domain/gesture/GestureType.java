package dev.ua.ikeepcalm.coi.domain.gesture;

import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * The recognizable gesture shapes. Templates use 8-way codes '0'..'7' from east,
 * clockwise in screen space (y down): 0=E, 1=SE, 2=S, 3=SW, 4=W, 5=NW, 6=N, 7=NE.
 * <p>
 * Matching variants — reversed stroke order, and every starting corner for a closed shape —
 * are derived from the canonical template.
 */
public enum GestureType {

    CIRCLE("circle", "01234567", true, new float[][]{
            {0.5f, 0f}, {0.75f, 0.067f}, {0.933f, 0.25f}, {1f, 0.5f},
            {0.933f, 0.75f}, {0.75f, 0.933f}, {0.5f, 1f}, {0.25f, 0.933f},
            {0.067f, 0.75f}, {0f, 0.5f}, {0.067f, 0.25f}, {0.25f, 0.067f}, {0.5f, 0f}
    }),

    V("v", "17", false, new float[][]{{0f, 0f}, {0.5f, 1f}, {1f, 0f}}),

    Z("z", "030", false, new float[][]{{0f, 0f}, {1f, 0f}, {0f, 1f}, {1f, 1f}}),

    LINE_DOWN("line_down", "2", false, new float[][]{{0.5f, 0f}, {0.5f, 1f}}),

    CARET("caret", "71", false, new float[][]{{0f, 1f}, {0.5f, 0f}, {1f, 1f}}),

    TRIANGLE("triangle", "305", true, new float[][]{{0.5f, 0f}, {0f, 1f}, {1f, 1f}, {0.5f, 0f}}),

    SQUARE("square", "0246", true, new float[][]{
            {0f, 0f}, {1f, 0f}, {1f, 1f}, {0f, 1f}, {0f, 0f}
    }),

    HOOK("hook", "20", false, new float[][]{{0.2f, 0f}, {0.2f, 1f}, {1f, 1f}}),

    ARC("arc", "01234", false, new float[][]{
            {0f, 0f}, {0.5f, 0.067f}, {0.866f, 0.25f}, {1f, 0.5f},
            {0.866f, 0.75f}, {0.5f, 0.933f}, {0f, 1f}
    });

    public static final int PLATE = 22;
    private static final int SHAPE = 12;

    private final String id;
    private final float[][] preview;
    private final List<String> variants;

    GestureType(String id, String template, boolean cyclic, float[][] preview) {
        this.id = id;
        this.preview = preview;
        this.variants = buildVariants(template, cyclic);
    }

    private static List<String> buildVariants(String template, boolean cyclic) {
        Set<String> out = new LinkedHashSet<>();
        addRotations(out, template, cyclic);
        addRotations(out, reversed(template), cyclic);
        return List.copyOf(out);
    }

    private static void addRotations(Set<String> out, String template, boolean cyclic) {
        int rotations = cyclic ? template.length() : 1;
        for (int k = 0; k < rotations; k++) {
            out.add(template.substring(k) + template.substring(0, k));
        }
    }

    /**
     * Codes flipped 180° (+4 mod 8) and read in reverse order.
     */
    private static String reversed(String template) {
        StringBuilder sb = new StringBuilder(template.length());
        for (int i = template.length() - 1; i >= 0; i--) {
            sb.append((char) ('0' + ((template.charAt(i) - '0' + 4) % 8)));
        }
        return sb.toString();
    }

    public String id() {
        return id;
    }

    public Component displayName() {
        return Component.translatable("screen.coi.gesture." + id);
    }

    public List<String> templateVariants() {
        return variants;
    }

    /** On a small plate of {@link #PLATE} pixels. */
    public void drawOnPlate(GuiGraphicsExtractor graphics, int x, int y) {
        ControlsArt.sprite(graphics, "plate", x, y, PLATE, PLATE);
        int margin = (PLATE - SHAPE) / 2;
        for (int i = 1; i < preview.length; i++) {
            EffectPaint.line(graphics,
                    x + margin + preview[i - 1][0] * SHAPE, y + margin + preview[i - 1][1] * SHAPE,
                    x + margin + preview[i][0] * SHAPE, y + margin + preview[i][1] * SHAPE,
                    ControlsArt.CREAM, 2);
        }
    }
}
