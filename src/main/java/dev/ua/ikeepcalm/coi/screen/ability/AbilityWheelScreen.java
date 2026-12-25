package dev.ua.ikeepcalm.coi.screen.ability;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.screen.MovementKeys;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import dev.ua.ikeepcalm.coi.ui.WheelRing;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.List;
import java.util.stream.Stream;

/**
 * Held open while the wheel key is down: the mouse aims a slot, releasing casts it. Movement
 * stays enabled, so the wheel can be used mid-fight.
 */
public class AbilityWheelScreen extends Screen {

    private static final long OPEN_MS = 200;
    private static final long SLOT_STAGGER_MS = 22;
    private static final double DEAD_ZONE = 0.375;
    private static final int NONE = -1;
    private static final int LINE = 10;
    private static final int PLATE_EDGE = 5;

    private final long openTime = System.currentTimeMillis();
    private MovementKeys movement;
    private int ticksOpen;
    private int middleX;
    private int middleY;
    WheelRing ring;
    private int aimed = NONE;
    ModeMenu modes;
    private Binding mode;

    public AbilityWheelScreen() {
        super(Component.translatable("screen.coi.select_ability"));
    }

    private static float easeOutBack(float t) {
        float c1 = 1.70158f;
        float c3 = c1 + 1f;
        float u = t - 1f;
        return 1f + c3 * u * u * u + c1 * u * u;
    }

    @Override
    protected void init() {
        this.minecraft.mouseHandler.releaseMouse();
        if (movement == null) movement = new MovementKeys(this.minecraft.options);
        middleX = width / 2;
        middleY = height / 2;
        int slots = AbilityBindings.slots(Board.WHEEL);
        ring = new WheelRing(slots, Math.min(middleY - ModeMenu.OUTSIDE, WheelRing.usualRoom(slots)));
        modes = null;
        mode = null;
    }

    @Override
    public void tick() {
        ticksOpen++;
        movement.tick();

        if (ticksOpen > 2 && !CoiKeyBindings.isKeyDown(CoiKeyBindings.abilityWheel)) {
            Binding chosen = chosen();
            if (chosen != null) CoiKeyBindings.useAbility(chosen.stored());
            this.onClose();
        }
    }

    private Binding chosen() {
        return mode != null ? mode : aimed == NONE ? null : bound(aimed);
    }

    private static Binding bound(int slot) {
        return Binding.of(AbilityBindings.get(Board.WHEEL, slot));
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        super.extractRenderState(graphics);
        aim(graphics.mouseX(), graphics.mouseY());

        long elapsed = System.currentTimeMillis() - openTime;
        for (int slot = 0; slot < ring.slots(); slot++) {
            float grown = easeOutBack(EffectPaint.clamp((elapsed - slot * SLOT_STAGGER_MS) / (float) OPEN_MS, 0f, 1f));
            if (grown > 0) drawSlot(graphics, slot, grown);
        }
        if (modes != null) modes.draw(graphics, font, chosen());
        drawName(graphics, EffectPaint.clamp(elapsed / (float) OPEN_MS, 0f, 1f));
    }

    private void aim(int mouseX, int mouseY) {
        mode = modes == null ? null : modes.at(mouseX, mouseY);
        if (mode != null) return;
        int x = mouseX - middleX;
        int y = mouseY - middleY;
        double distance = Math.hypot(x, y);
        // open modes hold on a little longer, or they would flicker while the mouse rests on the plate
        boolean past = distance > ring.radius() - (modes == null ? 0 : ring.plate() / 4);
        int plate = ring.plateAt(x, y);
        if (plate != NONE) aimed = plate;
        else if (distance <= ring.radius() * DEAD_ZONE) aimed = NONE;
        else if (!past || modes == null || !modes.isNear(mouseX, mouseY)) aimed = ring.slotTowards(x, y);

        if (!past) modes = null;
        else if (modes == null || modes.slot() != aimed) modes = modesOf(aimed);
    }

    private ModeMenu modesOf(int slot) {
        Binding bound = bound(slot);
        return bound != null && bound.hasModes() ? new ModeMenu(font, bound, ring, slot, width, height) : null;
    }

    private void drawSlot(GuiGraphicsExtractor graphics, int slot, float grown) {
        Binding bound = slot == aimed ? chosen() : bound(slot);
        var pose = graphics.pose();
        pose.pushMatrix();
        pose.translate(middleX + ring.x(slot) * grown, middleY + ring.y(slot) * grown);
        pose.scale(grown);
        AbilityIcons.drawPlate(graphics, font, bound, slot == aimed, 0, 0, ring.plate());
        if (bound != null && bound.hasModes() && (modes == null || slot != aimed)) {
            ControlsArt.sign(graphics, "modes", 0, ring.plate() / 2 - 6);
        }
        pose.popMatrix();
    }

    private void drawName(GuiGraphicsExtractor graphics, float opened) {
        int alpha = (int) (255 * opened);
        if (alpha < 8) return;
        Binding chosen = chosen();
        Component name = aimed == NONE ? title
                : chosen == null ? Component.translatable("screen.coi.empty_slot") : Component.literal(chosen.name());
        int foot = middleY + 7;
        int room = 2 * ring.radius() - ring.plate() - 20;
        List<String> names = ControlsArt.wrap(font, name.getString(), room, 2);
        boolean locked = chosen != null && chosen.isAvailable() && chosen.isShut();
        String detail = chosen == null ? "" : chosen.detail().getString();
        List<String> details = detail.isEmpty() ? List.of() : ControlsArt.wrap(font, detail, room, 2);

        // on the bare sky neither gold nor cream can be read
        int wide = Stream.concat(names.stream(), details.stream()).mapToInt(font::width).max().orElse(0) + 2 * PLATE_EDGE;
        int top = foot - names.size() * LINE - PLATE_EDGE;
        int bottom = foot + (details.isEmpty() ? 0 : details.size() * LINE + 2) + PLATE_EDGE - 2;
        ControlsArt.sprite(graphics, "row_shut", middleX - wide / 2, top, wide, bottom - top, EffectPaint.argb(0xFFFFFF, alpha));
        drawLines(graphics, names, foot - names.size() * LINE, EffectPaint.argb(chosen == null ? ControlsArt.CREAM : ControlsArt.GOLD, alpha));
        drawLines(graphics, details, foot + 2, EffectPaint.argb(locked ? ControlsArt.WARNING : ControlsArt.CREAM, alpha));
    }

    private void drawLines(GuiGraphicsExtractor graphics, List<String> lines, int y, int color) {
        for (int i = 0; i < lines.size(); i++) {
            graphics.text(font, lines.get(i), middleX - font.width(lines.get(i)) / 2, y + i * LINE, color, false);
        }
    }
}
