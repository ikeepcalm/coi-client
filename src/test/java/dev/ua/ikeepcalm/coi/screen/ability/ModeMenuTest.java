package dev.ua.ikeepcalm.coi.screen.ability;

import dev.ua.ikeepcalm.coi.ui.WheelRing;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class ModeMenuTest {

    private static final int[][] WINDOWS = {{960, 540}, {640, 360}, {480, 270}, {427, 240}, {320, 240}};

    @Test void aFewModesStandPastTheRingInsideTheWindow() {
        for (int[] window : WINDOWS) {
            for (int slots = 2; slots <= 16; slots++) {
                WheelRing ring = new WheelRing(slots, Math.min(window[1] / 2 - ModeMenu.OUTSIDE, WheelRing.usualRoom(slots)));
                for (int slot = 0; slot < slots; slot++) {
                    for (int count = 2; count <= 8; count++) {
                        List<ScreenRectangle> places = ModeMenu.places(count, 80, ring, slot, window[0], window[1]);
                        assertEquals(count, places.size());
                        for (ScreenRectangle place : places) {
                            assertInside(place, window);
                            assertTrue(isPast(place, ring, window), window[0] + "x" + window[1] + ", slot " + slot + " of " + slots + ", " + count + " modes");
                            assertTrue(places.stream().allMatch(other -> other == place || !other.intersects(place)));
                        }
                    }
                }
            }
        }
    }

    @Test void neverMoreThanTheWindowHolds() {
        WheelRing ring = new WheelRing(16, 94);
        List<ScreenRectangle> places = ModeMenu.places(129, 200, ring, 5, 320, 240);
        assertTrue(places.size() >= 40);
        places.forEach(place -> assertInside(place, new int[]{320, 240}));
        assertFalse(ModeMenu.places(3, 80, new WheelRing(8, 10), 0, 30, 20).isEmpty());
    }

    private static void assertInside(ScreenRectangle place, int[] window) {
        assertTrue(place.left() >= 0 && place.top() >= 0 && place.right() <= window[0] && place.bottom() <= window[1], place.toString());
    }

    private static boolean isPast(ScreenRectangle place, WheelRing ring, int[] window) {
        double x = Math.clamp(window[0] / 2.0, place.left(), place.right()) - window[0] / 2.0;
        double y = Math.clamp(window[1] / 2.0, place.top(), place.bottom()) - window[1] / 2.0;
        return Math.hypot(x, y) >= ring.reach();
    }
}
