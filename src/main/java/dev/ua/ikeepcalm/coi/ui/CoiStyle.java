package dev.ua.ikeepcalm.coi.ui;

import net.minecraft.client.gui.GuiGraphicsExtractor;

/**
 * Shared palette and card chrome, so every custom screen reads as one interface.
 */
public class CoiStyle {

    public static final int CARD_BG = 0xF0121216;
    public static final int TAB_BG_UNSELECTED = 0xC0121216;
    public static final int BORDER = 0xFF3A3A46;
    public static final int ACCENT = 0xFFFFD870;
    public static final int TEXT_BODY = 0xFFE0E0E0;
    public static final int TEXT_MUTED = 0xFF808088;
    public static final int ROW_HOVER = 0x28FFFFFF;
    public static final int SURFACE_HOVER = 0x30FFFFFF;
    public static final int BORDER_OFF = 0xFF2A2A32;
    /**
     * Named rather than typed as hex at the call site, because the choice is a judgement about
     * the screen behind: {@code BACKDROP} for a modal that owns the screen, {@code SCRIM} for
     * one the player glances past.
     */
    public static final int BACKDROP = 0xA8000000;
    public static final int SCRIM = 0x90000000;
    public static final int INACTIVE = 0xFF55555C;
    public static final int SCROLL_TRACK = 0x30FFFFFF;

    public static final int FORM_MAX_W = 440;
    public static final int FORM_MIN_W = 300;
    public static final int FORM_SIDE_MARGIN = 80;

    private CoiStyle() {
    }

    /**
     * A settings-style column of labelled rows. A form stops being readable
     * long before the window does, so it caps low.
     */
    public static int formWidth(int screenW) {
        return Math.clamp(screenW - FORM_SIDE_MARGIN, FORM_MIN_W, FORM_MAX_W);
    }

    public static void drawCard(GuiGraphicsExtractor graphics, int x, int y, int w, int h) {
        graphics.fill(x, y, x + w, y + h, CARD_BG);
        graphics.outline(x, y, w, h, BORDER);
        graphics.fill(x, y, x + w, y + 1, ACCENT);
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
