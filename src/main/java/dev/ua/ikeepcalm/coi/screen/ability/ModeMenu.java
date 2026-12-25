package dev.ua.ikeepcalm.coi.screen.ability;

import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.WheelRing;
import lombok.Getter;
import lombok.experimental.Accessors;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;

import java.util.ArrayList;
import java.util.List;

/** The modes of one slot of the wheel, set out past the ring. */
class ModeMenu {

    /** What the ring leaves free above and below it, so that a row of modes fits there. */
    static final int OUTSIDE = 26;

    private static final int HEIGHT = 20;
    private static final int GAP = 2;
    private static final int MARGIN = 3;
    private static final int DISTANCE = 8;
    private static final int PADDING = 18;
    private static final int NARROWEST = 40;

    @Getter
    @Accessors(fluent = true)
    private final int slot;
    private final List<Binding> choices;
    final List<ScreenRectangle> places;
    private final ScreenRectangle hull;

    ModeMenu(Font font, Binding bound, WheelRing ring, int slot, int width, int height) {
        this.slot = slot;
        choices = Binding.choices(bound.info());
        int widest = choices.stream().mapToInt(choice -> font.width(choice.label())).max().orElse(0) + PADDING;
        places = places(choices.size(), widest, ring, slot, width, height);
        hull = hull(places, width / 2 + ring.x(slot), height / 2 + ring.y(slot));
    }

    /** A row past the top and the bottom of the ring, a column beside it, never outside the window. */
    static List<ScreenRectangle> places(int count, int widest, WheelRing ring, int slot, int width, int height) {
        int middleX = width / 2;
        int middleY = height / 2;
        int reach = ring.reach();
        int buttonWidth = Math.max(NARROWEST, Math.min(widest, middleX - reach - DISTANCE - MARGIN));
        int perRow = Math.max(1, (width - 2 * MARGIN + GAP) / (buttonWidth + GAP));
        int perColumn = Math.max(1, (height - 2 * MARGIN + GAP) / (HEIGHT + GAP));
        int shown = Math.min(count, perRow * perColumn);

        boolean inRow = Math.abs(ring.x(slot)) < 0.49 * ring.radius() && shown <= perRow;
        int columns = inRow ? shown : Math.ceilDiv(shown, perColumn);
        int rows = Math.ceilDiv(shown, columns);
        int wide = columns * (buttonWidth + GAP) - GAP;
        int tall = rows * (HEIGHT + GAP) - GAP;
        int left;
        int top;
        if (inRow) {
            int distance = Math.min(DISTANCE, middleY - reach - HEIGHT - MARGIN);
            left = middleX + ring.x(slot) - wide / 2;
            top = ring.y(slot) < 0 ? middleY - reach - distance - tall : middleY + reach + distance;
        } else {
            left = ring.x(slot) < 0 ? middleX - reach - DISTANCE - wide : middleX + reach + DISTANCE;
            top = middleY + ring.y(slot) - tall / 2;
        }
        left = Math.max(MARGIN, Math.min(left, width - MARGIN - wide));
        top = Math.max(MARGIN, Math.min(top, height - MARGIN - tall));

        List<ScreenRectangle> places = new ArrayList<>();
        for (int i = 0; i < shown; i++) {
            places.add(new ScreenRectangle(left + i / rows * (buttonWidth + GAP), top + i % rows * (HEIGHT + GAP), buttonWidth, HEIGHT));
        }
        return places;
    }

    private static ScreenRectangle hull(List<ScreenRectangle> places, int slotX, int slotY) {
        int left = Math.min(slotX, places.getFirst().left());
        int top = Math.min(slotY, places.getFirst().top());
        int right = Math.max(slotX, places.getLast().right());
        int bottom = Math.max(slotY, places.stream().mapToInt(ScreenRectangle::bottom).max().orElse(slotY));
        return new ScreenRectangle(left, top, right - left, bottom - top).expandInAllDirections(GAP);
    }

    Binding at(int x, int y) {
        for (int i = 0; i < places.size(); i++) {
            // the gap between two buttons belongs to them, so the way from one to the next never leaves the menu
            if (places.get(i).expandInAllDirections(GAP / 2).containsPoint(x, y)) return choices.get(i);
        }
        return null;
    }

    /** Whether the mouse is still on its way between the slot and its modes. */
    boolean isNear(int x, int y) {
        return hull.containsPoint(x, y);
    }

    void draw(GuiGraphicsExtractor graphics, Font font, Binding chosen) {
        for (int i = 0; i < places.size(); i++) {
            ScreenRectangle place = places.get(i);
            String label = ControlsArt.cut(font, choices.get(i).label().getString(), place.width() - PADDING / 2);
            ControlsArt.choice(graphics, font, label, place, choices.get(i).equals(chosen), false);
        }
    }
}
