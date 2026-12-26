package dev.ua.ikeepcalm.coi.domain.hair;

import lombok.RequiredArgsConstructor;

import java.util.Arrays;
import java.util.BitSet;
import java.util.Set;

/** The colours a pathway gives to hair, by the trait id the server sends. */
@RequiredArgsConstructor
public enum HairColour {
    RED("red_hair", 0x3A0808, 0x7A1210, 0xB4261A, 0xDE4A28, 0xF58A50),
    BLUE("blue_hair", 0x071630, 0x0F3160, 0x1C5490, 0x3580BE, 0x74B8E0),
    WHITE("silver_hair", 0x687088, 0x969EB4, 0xBEC5D4, 0xDFE4EE, 0xFAFCFF),
    BLACK("black_hair", 0x050509, 0x0D0D14, 0x181822, 0x272834, 0x424456),
    LONG_BLACK("long_black_hair", 0x050509, 0x0D0D14, 0x181822, 0x272834, 0x424456),
    BROWN("long_brown_hair", 0x201008, 0x43240F, 0x673C1C, 0x8C5A2C, 0xB98A50);

    /** How far the shades of the skin's own hair spread over the ramp. */
    private static final double SPREAD = 0.011;

    private final String trait;
    private final int dark;
    private final int deep;
    private final int middle;
    private final int light;
    private final int shine;

    /** @return null when none of the traits colours hair */
    public static HairColour of(Set<String> traits) {
        return Arrays.stream(values()).filter(colour -> traits.contains(colour.trait)).findFirst().orElse(null);
    }

    public static boolean isTrait(String trait) {
        return Arrays.stream(values()).anyMatch(colour -> colour.trait.equals(trait));
    }

    /** The marked pixels in the new colour, everything else clear. The skin's own light and shadow stay. */
    public int[] paint(int[] skin, BitSet hair) {
        int[] painted = new int[skin.length];
        double mean = hair.stream().mapToDouble(at -> brightness(skin[at])).average().orElse(0);
        hair.stream().forEach(at -> painted[at] = skin[at] & 0xFF000000 | shade(0.5 + (brightness(skin[at]) - mean) * SPREAD));
        return painted;
    }

    private int shade(double at) {
        int[] ramp = {dark, deep, middle, light, shine};
        double place = Math.clamp(at, 0, 1) * (ramp.length - 1);
        int first = Math.min(ramp.length - 2, (int) place);
        int mixed = 0;
        for (int shift = 0; shift <= 16; shift += 8) {
            int from = ramp[first] >> shift & 255;
            int to = ramp[first + 1] >> shift & 255;
            mixed |= (int) Math.round(from + (to - from) * (place - first)) << shift;
        }
        return mixed;
    }

    private static double brightness(int colour) {
        return 0.3 * (colour >> 16 & 255) + 0.59 * (colour >> 8 & 255) + 0.11 * (colour & 255);
    }
}
