package dev.ua.ikeepcalm.coi.ui;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import org.junit.jupiter.api.Test;

import java.util.function.ObjIntConsumer;

import static org.junit.jupiter.api.Assertions.*;

class WheelRingTest {

    @Test void platesStayInTheRoomAndNeverTouch() {
        everyRing((ring, room) -> {
            assertTrue(ring.reach() <= room);
            for (int slot = 0; slot < ring.slots(); slot++) {
                int next = (slot + 1) % ring.slots();
                double apart = Math.hypot(ring.x(slot) - ring.x(next), ring.y(slot) - ring.y(next));
                assertTrue(apart >= ring.plate(), ring.slots() + " slots in " + room + ": " + apart + " for " + ring.plate());
                assertEquals(slot, ring.plateAt(ring.x(slot), ring.y(slot)));
            }
            assertEquals(-1, ring.plateAt(0, 0));
        });
    }

    @Test void theUsualRoomKeepsPlatesFull() {
        for (int slots = Board.WHEEL.fewest(); slots <= Board.WHEEL.most(); slots++) {
            assertEquals(40, new WheelRing(slots, WheelRing.usualRoom(slots)).plate(), slots + " slots");
        }
    }

    @Test void everyDirectionBelongsToTheNearestSlot() {
        everyRing((ring, room) -> {
            double step = 2 * Math.PI / ring.slots();
            for (int slot = 0; slot < ring.slots(); slot++) {
                for (double aside : new double[]{-0.499, -0.25, 0, 0.25, 0.499}) {
                    double angle = (slot + aside) * step;
                    assertEquals(slot, ring.slotTowards(500 * Math.sin(angle), -500 * Math.cos(angle)), ring.slots() + " slots, " + aside);
                }
            }
        });
    }

    @Test void slotsGoClockwiseFromTheTop() {
        WheelRing ring = new WheelRing(8, 98);
        assertEquals(78, ring.radius());
        assertEquals(0, ring.slotTowards(0, -1));
        assertEquals(2, ring.slotTowards(1, 0));
        assertEquals(4, ring.slotTowards(0, 1));
        assertEquals(6, ring.slotTowards(-1, 0));
    }

    private static void everyRing(ObjIntConsumer<WheelRing> check) {
        for (int slots = Board.WHEEL.fewest(); slots <= Board.WHEEL.most(); slots++) {
            for (int room = 70; room <= 130; room++) check.accept(new WheelRing(slots, room), room);
        }
    }
}
