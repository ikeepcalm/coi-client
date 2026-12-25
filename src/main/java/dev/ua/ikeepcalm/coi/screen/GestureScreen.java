package dev.ua.ikeepcalm.coi.screen;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.platform.Window;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.BindingRow;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureRecognizer;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureRecognizer.StrokePoint;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.ArrayList;
import java.util.Arrays;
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

    private static final int SHADE = 0x050408;
    private static final int INK_TRAIL = 0xFBE99A;

    private static final int WIDEST_ROW = 170;
    private static final int ROW_STRIDE = 32;
    private static final int ROW_MARGIN = 6;

    private enum Phase {DRAWING, SUCCESS, FAIL}

    private Phase phase = Phase.DRAWING;

    private final long openTime = System.currentTimeMillis();
    private final List<StrokePoint> points = new ArrayList<>();
    private long resultTime;
    private Component resultText;
    private int resultColor = ControlsArt.CREAM;
    private int ticksOpen = 0;
    private MovementKeys movement;

    public GestureScreen() {
        super(Component.translatable("screen.coi.gesture_draw_hint"));
    }

    @Override
    protected void init() {
        super.init();
        this.minecraft.mouseHandler.releaseMouse();
        if (movement == null) {
            movement = new MovementKeys(this.minecraft.options);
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
        movement.tick();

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

        Binding ability = bound(type);
        if (ability == null) {
            fail(Component.translatable("screen.coi.gesture_unbound", type.displayName()));
            return;
        }
        if (!ability.isAvailable()) {
            fail(Component.translatable("screen.coi.unavailable_long"));
            return;
        }

        // a locked one is asked for all the same: the server says why it refuses
        CoiKeyBindings.useAbility(ability.stored());
        if (ability.isShut()) {
            fail(ability.info().lockReason());
            return;
        }
        phase = Phase.SUCCESS;
        resultTime = System.currentTimeMillis();
        resultColor = AbilityInfo.pathwayColor(ability.abilityId()) & 0xFFFFFF;
        resultText = Component.literal(AbilityInfo.extractDisplayName(ability.stored()));
    }

    private void fail(Component message) {
        phase = Phase.FAIL;
        resultTime = System.currentTimeMillis();
        resultColor = ControlsArt.WARNING;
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

        graphics.fill(0, 0, this.width, this.height, EffectPaint.argb(SHADE, (int) (0x80 * openP * fade)));

        if (phase == Phase.DRAWING) {
            capturePoint(mouseX, mouseY);
            renderBoundShapes(graphics, openP);
        }

        renderTrail(graphics, fade, now);
        renderTexts(graphics, openP, fade);

        if (phase == Phase.DRAWING) {
            graphics.fill(mouseX - 2, mouseY - 2, mouseX + 2, mouseY + 2, ControlsArt.CREAM);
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

        int rgb = phase == Phase.DRAWING ? INK_TRAIL : resultColor;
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
                    this.width / 2, 40, EffectPaint.argb(ControlsArt.CREAM, alpha));
        } else if (resultText != null) {
            int alpha = (int) (255 * fade);
            if (alpha < 8) return;
            graphics.centeredText(this.font, resultText, this.width / 2, 40, EffectPaint.argb(resultColor, alpha));
        }
    }

    /** The bound shapes down the left side; they slide in, and the ink is drawn over them. */
    private void renderBoundShapes(GuiGraphicsExtractor graphics, float openP) {
        List<GestureType> bound = Arrays.stream(GestureType.values()).filter(type -> bound(type) != null).toList();
        if (bound.isEmpty()) return;
        int widest = bound.stream().mapToInt(type -> BindingRow.width(this.font, bound(type), GestureType.PLATE)).max().orElse(0);
        int beforeHint = this.width / 2 - this.font.width(this.title) / 2 - 2 * ROW_MARGIN;
        int rowWidth = Math.min(widest, Math.min(WIDEST_ROW, beforeHint));
        int stride = Math.min(ROW_STRIDE, (this.height - 2 * ROW_MARGIN) / bound.size());
        int x = Math.round(ROW_MARGIN - (1 - openP) * (ROW_MARGIN + rowWidth));
        int y = (this.height - bound.size() * stride) / 2;
        for (GestureType type : bound) {
            ScreenRectangle row = new ScreenRectangle(x, y, rowWidth, stride - 2);
            BindingRow.draw(graphics, this.font, bound(type), row, GestureType.PLATE, false, "tile_empty", 0);
            type.drawOnPlate(graphics, x + 3, y + (row.height() - GestureType.PLATE) / 2);
            y += stride;
        }
    }

    private static Binding bound(GestureType type) {
        return Binding.of(AbilityBindings.get(Board.DRAWING, type.ordinal()));
    }
}
