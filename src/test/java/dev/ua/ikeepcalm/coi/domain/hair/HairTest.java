package dev.ua.ikeepcalm.coi.domain.hair;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.BitSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class HairTest {

    private static final int BROWN = 0xFF4A3018;
    private static final int SKIN = 0xFFC69070;

    private static int at(int x, int y) {
        return y * HairMask.SIZE + x;
    }

    /** Brown on top, on the back and in the first two rows of the face, with eyes of the same brown. */
    private static int[] skin() {
        int[] skin = new int[HairMask.SIZE * HairMask.SIZE];
        for (int y = 0; y < 16; y++) Arrays.fill(skin, at(0, y), at(32, y), y < 10 ? BROWN : SKIN);
        for (int y = 8; y < 16; y++) Arrays.fill(skin, at(24, y), at(32, y), BROWN);
        skin[at(10, 12)] = BROWN;
        return skin;
    }

    @Test
    void findsHairButNotTheEyes() {
        BitSet hair = HairMask.find(skin());
        assertTrue(hair.get(at(8, 0)) && hair.get(at(28, 15)) && hair.get(at(11, 9)), "top, back and fringe");
        assertFalse(hair.get(at(11, 11)), "forehead");
        assertFalse(hair.get(at(10, 12)), "eye");
        assertFalse(hair.get(at(42, 9)), "clear second layer");
    }

    @Test
    void followsLocksOntoTheBodyButNotACoat() {
        int[] skin = skin();
        for (int y = 20; y < 24; y++) skin[at(33, y)] = BROWN;
        skin[at(35, 26)] = BROWN;
        BitSet hair = HairMask.find(skin);
        assertTrue(hair.get(at(33, 23)), "a lock down the back");
        assertFalse(hair.get(at(35, 26)), "a button");
        for (int y = 20; y < 32; y++) Arrays.fill(skin, at(16, y), at(40, y), BROWN);
        assertFalse(HairMask.find(skin).get(at(33, 23)), "a brown coat");
    }

    @Test
    void paintsOnlyHairAndKeepsItsShadows() {
        int[] skin = skin();
        skin[at(8, 0)] = 0xFF2A1808;
        int[] red = HairColour.RED.paint(skin, HairMask.find(skin));
        assertEquals(0, red[at(11, 11)]);
        assertTrue((red[at(9, 0)] >> 16 & 255) > (red[at(8, 0)] >> 16 & 255), "the darker pixel stays darker");
    }

    @Test
    void aMaskSurvivesTheWire() {
        BitSet hair = HairMask.find(skin());
        assertEquals(hair, HairMask.read(HairMask.write(hair)));
        assertTrue(HairMask.read("").isEmpty());
        assertNull(HairMask.read("no mask!"));
        assertNull(HairMask.read("A".repeat(4000)));
    }

    @Test
    void aTraitNamesTheColour() {
        assertEquals(HairColour.BLUE, HairColour.of(Set.of("horns", "blue_hair")));
        assertNull(HairColour.of(Set.of("horns")));
    }
}
