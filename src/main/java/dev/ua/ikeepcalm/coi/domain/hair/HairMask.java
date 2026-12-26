package dev.ua.ikeepcalm.coi.domain.hair;

import java.util.Arrays;
import java.util.Base64;
import java.util.BitSet;

/** Which pixels of a 64x64 skin are hair. */
public class HairMask {

    public static final int SIZE = 64;

    private static final int HAT = 32;
    private static final int[] SIDES = {0, 16, 24};
    private static final int FACE = 8;
    /** Rows of the face hair may fall over; below it dark eyes and a beard look the same. */
    private static final int FRINGE = 4;
    private static final int NEAR = 42;
    /** The upper row of the body, and of the jacket over it. */
    private static final int[] SHOULDERS = {20, 36};
    /** More than this on the body is a coat of the same colour, not hair. */
    private static final int LOCKS = 72;

    private HairMask() {
    }

    /** A guess from the skin alone, so that every client finds the same: what has the colours of the top of the head. */
    public static BitSet find(int[] skin) {
        int[] crown = crown(skin);
        int cheek = middle(skin, FACE + 2, 13, 4, 3);
        BitSet hair = new BitSet(SIZE * SIZE);
        for (int layer = 0; layer <= HAT; layer += HAT) {
            for (int y = 0; y < 8; y++) for (int x = 8; x < 16; x++) mark(hair, skin, crown, cheek, layer + x, y);
            for (int side : SIDES) {
                for (int y = 8; y < 16; y++) for (int x = side; x < side + 8; x++) mark(hair, skin, crown, cheek, layer + x, y);
            }
            // in the face it hangs down from the top or in from the sides, eyes and mouth stand alone
            for (int y = 8; y < 16; y++) {
                for (int x = FACE; x < FACE + 8; x++) {
                    boolean edge = x == FACE || x == FACE + 7;
                    boolean hangs = y == 8 || hair.get((y - 1) * SIZE + layer + x);
                    if (hangs && (edge || y < 8 + FRINGE)) mark(hair, skin, crown, cheek, layer + x, y);
                }
            }
        }
        for (int top : SHOULDERS) {
            BitSet locks = new BitSet(SIZE * SIZE);
            for (int y = top; y < top + 12; y++) {
                for (int x = 16; x < 40; x++) {
                    if (y == top || locks.get((y - 1) * SIZE + x)) mark(locks, skin, crown, cheek, x, y);
                }
            }
            if (locks.cardinality() <= LOCKS) hair.or(locks);
        }
        return hair;
    }

    private static int[] crown(int[] skin) {
        int[] colours = new int[64];
        for (int y = 0; y < 8; y++) {
            for (int x = 0; x < 8; x++) {
                int over = skin[y * SIZE + HAT + 8 + x];
                colours[y * 8 + x] = over >>> 24 > 127 ? over : skin[y * SIZE + 8 + x];
            }
        }
        return Arrays.stream(colours).distinct().toArray();
    }

    private static void mark(BitSet hair, int[] skin, int[] crown, int cheek, int x, int y) {
        int colour = skin[y * SIZE + x];
        if (colour >>> 24 < 128) return;
        int nearest = Integer.MAX_VALUE;
        for (int other : crown) nearest = Math.min(nearest, distance(colour, other));
        if (nearest <= NEAR && nearest < distance(colour, cheek)) hair.set(y * SIZE + x);
    }

    private static int middle(int[] skin, int left, int top, int width, int height) {
        int[] parts = new int[3];
        for (int part = 0; part < 3; part++) {
            int[] values = new int[width * height];
            for (int i = 0; i < values.length; i++) values[i] = skin[(top + i / width) * SIZE + left + i % width] >> part * 8 & 255;
            Arrays.sort(values);
            parts[part] = values[values.length / 2];
        }
        return parts[2] << 16 | parts[1] << 8 | parts[0];
    }

    private static int distance(int a, int b) {
        int red = (a >> 16 & 255) - (b >> 16 & 255);
        int green = (a >> 8 & 255) - (b >> 8 & 255);
        int blue = (a & 255) - (b & 255);
        return (int) Math.sqrt(red * red + green * green + blue * blue);
    }

    public static String write(BitSet hair) {
        return Base64.getEncoder().withoutPadding().encodeToString(hair.toByteArray());
    }

    /** @return null for a text that is no mask */
    public static BitSet read(String text) {
        try {
            byte[] bytes = Base64.getDecoder().decode(text);
            return bytes.length > SIZE * SIZE / 8 ? null : BitSet.valueOf(bytes);
        } catch (IllegalArgumentException e) {
            return null;
        }
    }
}
