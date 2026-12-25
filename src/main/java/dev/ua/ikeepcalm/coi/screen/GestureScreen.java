package dev.ua.ikeepcalm.coi.screen;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.platform.Window;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureRecognizer;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureRecognizer.StrokePoint;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.ArrayList;
import java.util.List;

/**
 * Held open while the gesture key is down: cursor movement is sampled into an ink trail and the
 * stroke is evaluated on release. Deliberately slower than a keybind.
 */
public class GestureScreen extends Screen {

    private static final long OPEN_MS = 150;
    private static final long SUCCESS_MS = 450;
    private static final long FAIL_MS = 650;

    /**
     * Above the crosshair, so shapes — mostly drawn downward — end up centred rather than
     * crammed into the bottom half.
     */
    private static final float START_Y_FRACTION = 0.30f;

    private enum Phase {DRAWING, SUCCESS, FAIL}

    private Phase phase = Phase.DRAWING;

    private final long openTime = System.currentTimeMillis();
    private final List<StrokePoint> points = new ArrayList<>();
    private long resultTime;
    private Component resultText;
    private int resultColor = 0xFFFFFF;
    private int ticksOpen = 0;
    private boolean cursorPositioned = false;

    public GestureScreen() {
        super(Component.translatable("screen.coi.gesture_draw_hint"));
    }

    @Override
    protected void init() {
        super.init();
        this.minecraft.mouseHandler.releaseMouse();
        if (!cursorPositioned) {
            cursorPositioned = true;
            positionCursorAboveCrosshair();
        }
    }

    /** releaseMouse() parks the cursor at screen centre; nudge it up for room to draw. */
    private void positionCursorAboveCrosshair() {
        Window window = this.minecraft.getWindow();
        InputConstants.releaseMouse(window, window.getScreenWidth() / 2.0, window.getScreenHeight() * START_Y_FRACTION);
    }

    @Override
    public void tick() {
        ticksOpen++;
        ScreenInput.keepMovementKeysAlive(this.minecraft);

        if (phase == Phase.DRAWING) {
            if (ticksOpen > 2 && !CoiKeyBindings.isKeyDown(CoiKeyBindings.gestureCast)) {
                evaluate();
            }
        } else if (System.currentTimeMillis() - resultTime >= (phase == Phase.SUCCESS ? SUCCESS_MS : FAIL_MS)) {
            this.onClose();
        }
    }

    private void evaluate() {
        if (!GestureRecognizer.isMeaningful(points)) {
            this.onClose();
            return;
        }

        GestureType type = GestureRecognizer.recognize(points);
        if (type == null) {
            fail(Component.translatable("screen.coi.gesture_failed"));
            return;
        }

        String ability = AbilityBindings.get(Board.DRAWING, type.ordinal());
        if (ability == null) {
            fail(Component.translatable("screen.coi.gesture_unbound", type.displayName()));
            return;
        }

        CoiKeyBindings.useAbility(ability);
        phase = Phase.SUCCESS;
        resultTime = System.currentTimeMillis();
        resultColor = AbilityInfo.pathwayColor(AbilityInfo.extractId(ability)) & 0xFFFFFF;
        resultText = Component.literal(AbilityInfo.extractDisplayName(ability));
    }

    private void fail(Component message) {
        phase = Phase.FAIL;
        resultTime = System.currentTimeMillis();
        resultColor = 0xFF4444;
        resultText = message;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        int mouseX = graphics.mouseX();
        int mouseY = graphics.mouseY();
        super.extractRenderState(graphics);

        long now = System.currentTimeMillis();
        float openP = EffectPaint.clamp((now - openTime) / (float) OPEN_MS, 0f, 1f);

        float fade = 1f;
        if (phase != Phase.DRAWING) {
            long resultLength = phase == Phase.SUCCESS ? SUCCESS_MS : FAIL_MS;
            fade = 1f - EffectPaint.clamp((now - resultTime) / (float) resultLength, 0f, 1f);
        }

        graphics.fill(0, 0, this.width, this.height, (int) (0x70 * openP * fade) << 24);

        if (phase == Phase.DRAWING) {
            capturePoint(mouseX, mouseY);
        }

        renderTrail(graphics, fade, now);
        renderTexts(graphics, openP, fade);

        if (phase == Phase.DRAWING) {
            renderLegend(graphics, openP);
            graphics.fill(mouseX - 2, mouseY - 2, mouseX + 2, mouseY + 2, 0xFFFFFFFF);
        }
    }

    private void capturePoint(int mouseX, int mouseY) {
        StrokePoint p = new StrokePoint(mouseX, mouseY);
        if (points.isEmpty()) {
            if (Math.abs(mouseX - this.width / 2) <= 2 && Math.abs(mouseY - this.height / 2) <= 2) return;
            points.add(p);
            return;
        }
        StrokePoint last = points.getLast();
        float dx = p.x() - last.x();
        float dy = p.y() - last.y();
        float distSq = dx * dx + dy * dy;

        float teleport = Math.max(40f, this.height * 0.12f);
        if (points.size() == 1 && distSq > teleport * teleport) {
            points.set(0, p);
            return;
        }

        if (distSq >= GestureRecognizer.MIN_POINT_DISTANCE * GestureRecognizer.MIN_POINT_DISTANCE) {
            points.add(p);
        }
    }

    private void renderTrail(GuiGraphicsExtractor graphics, float fade, long now) {
        int n = points.size();
        if (n < 2) return;

        int rgb = phase == Phase.DRAWING ? 0xE8E8FF : resultColor;
        float shake = phase == Phase.FAIL ? 3f * fade : 0f;
        boolean glow = phase == Phase.SUCCESS;

        for (int i = 1; i < n; i++) {
            StrokePoint p1 = points.get(i - 1);
            StrokePoint p2 = points.get(i);
            float x1 = p1.x() + jitter(i - 1, now, shake);
            float y1 = p1.y() + jitter((i - 1) * 7 + 3, now, shake);
            float x2 = p2.x() + jitter(i, now, shake);
            float y2 = p2.y() + jitter(i * 7 + 3, now, shake);

            int alpha = (int) ((90 + 165f * i / n) * fade);
            if (glow) {
                EffectPaint.line(graphics, x1, y1, x2, y2, EffectPaint.argb(rgb, alpha / 4), 6);
            }
            EffectPaint.line(graphics, x1, y1, x2, y2, EffectPaint.argb(rgb, alpha), 2);
        }
    }

    private static float jitter(int index, long now, float amplitude) {
        if (amplitude <= 0f) return 0f;
        return (float) Math.sin(index * 12.9898 + now * 0.045) * amplitude;
    }

    private void renderTexts(GuiGraphicsExtractor graphics, float openP, float fade) {
        if (phase == Phase.DRAWING) {
            int alpha = (int) (200 * openP);
            if (alpha < 8) return;
            graphics.centeredText(this.font, Component.translatable("screen.coi.gesture_draw_hint"),
                    this.width / 2, 40, EffectPaint.argb(0xFFFFFF, alpha));
        } else if (resultText != null) {
            int alpha = (int) (255 * fade);
            if (alpha < 8) return;
            graphics.centeredText(this.font, resultText, this.width / 2, 40, EffectPaint.argb(resultColor, alpha));
        }
    }

    /**
     * Centred entries, wrapped into as many rows as the bound shapes need and stacked upwards.
     */
    private void renderLegend(GuiGraphicsExtractor graphics, float openP) {
        int previewSize = 12;
        int gap = 18;
        int rowStride = 16;
        int maxRowWidth = this.width - 40;

        List<GestureType> bound = new ArrayList<>();
        List<Integer> widths = new ArrayList<>();
        for (GestureType type : GestureType.values()) {
            String ability = AbilityBindings.get(Board.DRAWING, type.ordinal());
            if (ability == null) continue;
            bound.add(type);
            widths.add(previewSize + 5 + this.font.width(AbilityInfo.extractDisplayName(ability)));
        }
        if (bound.isEmpty()) return;

        int shapeAlpha = (int) (140 * openP);
        int textAlpha = (int) (170 * openP);
        if (textAlpha < 8) return;

        List<int[]> rows = new ArrayList<>();
        int start = 0;
        int rowWidth = 0;
        for (int i = 0; i < bound.size(); i++) {
            int entry = widths.get(i) + (i > start ? gap : 0);
            if (i > start && rowWidth + entry > maxRowWidth) {
                rows.add(new int[]{start, i, rowWidth});
                start = i;
                rowWidth = widths.get(i);
            } else {
                rowWidth += entry;
            }
        }
        rows.add(new int[]{start, bound.size(), rowWidth});

        int y = this.height - 36 - (rows.size() - 1) * rowStride;
        for (int[] row : rows) {
            int x = this.width / 2 - row[2] / 2;
            for (int i = row[0]; i < row[1]; i++) {
                GestureType type = bound.get(i);
                String name = AbilityInfo.extractDisplayName(AbilityBindings.get(Board.DRAWING, type.ordinal()));
                type.drawPreview(graphics, x, y, previewSize, EffectPaint.argb(0xFFFFFF, shapeAlpha));
                graphics.text(this.font, name, x + previewSize + 5, y + 2, EffectPaint.argb(0xAAAAAA, textAlpha));
                x += widths.get(i) + gap;
            }
            y += rowStride;
        }
    }
}
