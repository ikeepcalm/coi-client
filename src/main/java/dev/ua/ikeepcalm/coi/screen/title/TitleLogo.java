package dev.ua.ikeepcalm.coi.screen.title;

import dev.ua.ikeepcalm.coi.ui.CoiStyle;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.screen.TitleScreenHaunt;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.GuiPipeline;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;

import java.util.Locale;

/**
 * The wordmark is laid out against <em>vanilla's own first button row</em>, {@code height / 4 + 48}
 * in {@code TitleScreen.init}, never against a fraction of the screen height: the mod's logo is far
 * larger than vanilla's, so a percentage that clears the buttons at 16:9 puts them through the
 * middle of it in a short window. The band runs from under the wheel's apex (so the wordmark sits
 * inside the ring) down to that row, and the logo is fitted by both its width cap and the band's
 * height. On a window too short for both, clearing the buttons wins.
 */
public class TitleLogo {

    private static final Identifier LOGO =
            Identifier.fromNamespaceAndPath("coi-client", "textures/gui/title/lom_logo.png");

    /**
     * The shipped art, trimmed to its content. Every size keeps this ratio.
     */
    private static final int LOGO_TEX_W = 512;
    private static final int LOGO_TEX_H = 339;

    private static final int MAX_LOGO_W = 280;
    private static final float WIDTH_FRACTION = 0.42f;

    private static final int TOP_MARGIN = 12;
    /** Half a lit emblem plus air, so the wheel's apex clears the wordmark. */
    private static final int EMBLEM_CLEARANCE = 26;
    /** Reserved whether or not a caption is drawn. */
    private static final int CAPTION_BAND = 16;
    private static final int BUTTON_CLEARANCE = 10;
    private static final int MIN_LOGO_W = 72;
    private static final int MIN_BAND = 48;

    /** Vanilla's splash tilt, kept so the line still reads as the splash. */
    private static final float SPLASH_TILT = -0.34906584f;
    private static final float BIGGEST_SPLASH = 1.8f;
    private static final int SPLASH_GAP = 6;

    private record Layout(int x, int y, int w, int h) {
    }

    private TitleLogo() {
    }

    private static Layout layout(int w, int h, TitleTakeover.Geometry geo) {
        // TitleScreen.init: the first button row.
        int buttonsTop = h / 4 + 48;
        // on a short window the apex is below where the band has to start, and clearing the
        // buttons wins over clearing an emblem
        int latest = Math.max(TOP_MARGIN, buttonsTop - MIN_BAND - CAPTION_BAND - BUTTON_CLEARANCE);
        int top = Math.min(Math.max(TOP_MARGIN, geo.cy() - geo.radius() + EMBLEM_CLEARANCE), latest);
        int band = Math.max(24, buttonsTop - top - CAPTION_BAND - BUTTON_CLEARANCE);
        int width = Math.min(Math.min(MAX_LOGO_W, Math.round(w * WIDTH_FRACTION)),
                band * LOGO_TEX_W / LOGO_TEX_H);
        width = Math.max(MIN_LOGO_W, Math.min(width, w - 16));
        int height = width * LOGO_TEX_H / LOGO_TEX_W;
        return new Layout((w - width) / 2, top + Math.max(0, (band - height) / 2), width, height);
    }

    static void draw(GuiGraphicsExtractor graphics, Font font, int w, int h,
                     TitleTakeover.Geometry geo, int accent) {
        Layout layout = layout(w, h, geo);
        graphics.blit(GuiPipeline.TEXTURED, LOGO,
                layout.x(), layout.y(), 0f, 0f, layout.w(), layout.h(),
                LOGO_TEX_W, LOGO_TEX_H, LOGO_TEX_W, LOGO_TEX_H,
                wordmarkTint(accent));
        caption(graphics, font, w, layout);
    }

    private static int wordmarkTint(int accent) {
        float corruption = TitleTakeover.corruption();
        return CoiStyle.withAlpha(CoiStyle.lerpArgb(0xFFFFFFFF, accent, corruption * 0.6f),
                1f - 0.25f * corruption);
    }

    /** Nothing persisted means nothing drawn — an empty line is a worse answer than none. */
    private static void caption(GuiGraphicsExtractor graphics, Font font, int w, Layout layout) {
        String pathway = Pathways.normalizePathway(TitleTakeover.litPathway());
        if (pathway.isEmpty()) return;
        String text = spaced(Pathways.formatPathwayName(pathway).toUpperCase(Locale.ROOT));
        int color = CoiStyle.withAlpha(0xFF000000 | Pathways.pathwayRgb(pathway), 0.85f);
        graphics.text(font, text, (w - font.width(text)) / 2, layout.y() + layout.h() + 4, color, true);
    }

    private static String spaced(String text) {
        StringBuilder out = new StringBuilder(text.length() * 2);
        for (int i = 0; i < text.length(); i++) {
            if (i > 0) out.append(' ');
            out.append(text.charAt(i));
        }
        return out.toString();
    }

    /**
     * Rises from beside the wordmark: hung on its left end, not on its middle as in vanilla, because
     * half of a long line is wider than the logo of a small window. The line comes from
     * {@link TitleScreenHaunt}, which decides it once per launch — re-rolling here would give a
     * different one every frame.
     */
    static void drawSplash(GuiGraphicsExtractor graphics, Font font, int w, int h,
                           TitleTakeover.Geometry geo, int accent) {
        Component splash = TitleScreenHaunt.splashText();
        if (splash == null) return;
        Layout layout = layout(w, h, geo);
        int textW = font.width(splash);

        int left = layout.x() + layout.w() + SPLASH_GAP;
        float scale = splashScale(textW, font.lineHeight, w - left - SPLASH_GAP);
        float top = layout.y() + layout.h() * 0.6f;
        float rise = (float) -Math.sin(SPLASH_TILT) * textW * scale;
        if (!TitleTakeover.steady()) {
            scale *= 1f - Math.abs((float) Math.sin(TitleTakeover.now() % 1000L / 1000f * Math.PI * 2) * 0.055f);
        }

        var pose = graphics.pose();
        pose.pushMatrix();
        pose.translate(left, Math.max(top, rise + SPLASH_GAP));
        pose.rotate(SPLASH_TILT);
        pose.scale(scale, scale);
        graphics.text(font, splash, 0, 0, accent, true);
        pose.popMatrix();
    }

    /** Vanilla's size, or less where the tilted line would leave the window. */
    static float splashScale(int textW, int textH, int room) {
        double tilted = textW * Math.cos(SPLASH_TILT) - textH * Math.sin(SPLASH_TILT);
        return (float) Math.min(BIGGEST_SPLASH * 100 / (textW + 32), room / tilted);
    }
}
