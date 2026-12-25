package dev.ua.ikeepcalm.coi.ui;

import net.minecraft.client.gui.GuiGraphicsExtractor;

/**
 * The palette of the title screen. The controls book has its own in {@link BookArt}.
 */
public class CoiStyle {

    public static final int ACCENT = 0xFFFFD870;
    public static final int SURFACE_HOVER = 0x30FFFFFF;
    public static final int BORDER_OFF = 0xFF2A2A32;

    private CoiStyle() {
    }

    public static int shade(int argb, float amount) {
        int target = amount >= 0 ? 0xFF : 0x00;
        float f = Math.abs(amount);
        int r = Math.round(((argb >> 16) & 0xFF) * (1 - f) + target * f);
        int g = Math.round(((argb >> 8) & 0xFF) * (1 - f) + target * f);
        int b = Math.round((argb & 0xFF) * (1 - f) + target * f);
        return (argb & 0xFF000000) | (r << 16) | (g << 8) | b;
    }

    public static int withAlpha(int argb, float alpha) {
        return EffectPaint.argb(argb & 0xFFFFFF, Math.round(Math.clamp(alpha, 0f, 1f) * 255));
    }

    public static int lerpArgb(int from, int to, float t) {
        float f = Math.clamp(t, 0f, 1f);
        int a = Math.round(((from >>> 24) & 0xFF) * (1 - f) + ((to >>> 24) & 0xFF) * f);
        int r = Math.round(((from >> 16) & 0xFF) * (1 - f) + ((to >> 16) & 0xFF) * f);
        int g = Math.round(((from >> 8) & 0xFF) * (1 - f) + ((to >> 8) & 0xFF) * f);
        int b = Math.round((from & 0xFF) * (1 - f) + (to & 0xFF) * f);
        return (a << 24) | (r << 16) | (g << 8) | b;
    }

    /** Four corner pixels knocked out — as much rounding as reads honestly at this scale. */
    public static void panel(GuiGraphicsExtractor g, int x, int y, int w, int h, int fill, int border) {
        if (w <= 0 || h <= 0) return;
        g.fill(x + 1, y, x + w - 1, y + h, fill);
        g.fill(x, y + 1, x + 1, y + h - 1, fill);
        g.fill(x + w - 1, y + 1, x + w, y + h - 1, fill);
        if (border != 0) {
            g.fill(x + 1, y, x + w - 1, y + 1, border);
            g.fill(x + 1, y + h - 1, x + w - 1, y + h, border);
            g.fill(x, y + 1, x + 1, y + h - 1, border);
            g.fill(x + w - 1, y + 1, x + w, y + h - 1, border);
        }
    }
}
