package dev.ua.ikeepcalm.coi.ui;

import lombok.Getter;
import lombok.experimental.Accessors;

/** Where the wheel's round plates stand around its middle: slot 0 on top, the others clockwise. */
@Getter
@Accessors(fluent = true)
public class WheelRing {

    private static final int WIDEST_PLATE = 40;
    private static final int USUAL_ROOM = 98;

    private final int slots;
    private final int plate;
    private final int radius;

    /** The largest ring that stays within {@code room} of its middle. */
    public WheelRing(int slots, int room) {
        this.slots = slots;
        // the widest plate whose neighbour on the ring still leaves a pixel between them
        double chord = chord(slots);
        plate = (int) Math.min(Math.min(WIDEST_PLATE, room / 2.0), (room * chord - 1) / (1 + chord / 2)) & ~1;
        radius = room - plate / 2;
    }

    /** As much as a wheel takes where there is enough: more only for plates that would not fit in full size. */
    public static int usualRoom(int slots) {
        return Math.max(USUAL_ROOM, (int) Math.ceil((WIDEST_PLATE + 1) / chord(slots) + WIDEST_PLATE / 2.0));
    }

    // between two neighbours, on a ring of radius 1
    private static double chord(int slots) {
        return 2 * Math.sin(Math.PI / slots);
    }

    public int x(int slot) {
        return (int) Math.round(Math.sin(angle(slot)) * radius);
    }

    public int y(int slot) {
        return -(int) Math.round(Math.cos(angle(slot)) * radius);
    }

    private double angle(int slot) {
        return 2 * Math.PI * slot / slots;
    }

    public int reach() {
        return radius + plate / 2;
    }

    /** The slot whose plate covers this point, or -1. */
    public int plateAt(double x, double y) {
        for (int slot = 0; slot < slots; slot++) {
            if (Math.hypot(x - x(slot), y - y(slot)) <= plate / 2.0) return slot;
        }
        return -1;
    }

    /** The slot in the direction of this point, however far away it is. */
    public int slotTowards(double x, double y) {
        return (int) Math.floorMod(Math.round(Math.atan2(x, -y) * slots / (2 * Math.PI)), (long) slots);
    }
}
