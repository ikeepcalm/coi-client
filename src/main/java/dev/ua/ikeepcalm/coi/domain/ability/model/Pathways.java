package dev.ua.ikeepcalm.coi.domain.ability.model;

import net.minecraft.resources.Identifier;

import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * The key a pathway is normalised to, the colour it is drawn in, its emblem and its spelling —
 * in one class, so a pathway can never be gold in one place and grey in another.
 */
public class Pathways {

    private Pathways() {
    }

    private static final Set<String> EMBLEMS = Set.of(
            "abyss", "aeon", "chained", "darkness", "death", "demoness", "door",
            "emperor", "error", "fool", "fortune", "giant", "hanged", "hermit",
            "justiciar", "moon", "mother", "paragon", "patriarch", "priest", "sublunary",
            "sun", "tower", "tyrant", "visionary");

    /**
     * The emblem keys minus {@code error}, which is the unknown-pathway fallback. Sorted so the
     * ring's order is the same on every launch — {@link #EMBLEMS} is a
     * {@code Set.of}, whose iteration order is not.
     */
    public static final List<String> RING = EMBLEMS.stream()
            .filter(key -> !"error".equals(key))
            .sorted()
            .toList();

    /**
     * The 64x64 emblem artwork. {@link #normalizePathway} folds {@code eternalaeon} onto {@code aeon} but the file
     * on disk is still {@code eternalaeon.png}; the fold is undone here, and here only.
     */
    public static Identifier emblemTexture(String pathway) {
        String key = normalizePathway(pathway);
        if (!EMBLEMS.contains(key)) return null;
        return Identifier.fromNamespaceAndPath("coi-client",
                "textures/pathways/" + ("aeon".equals(key) ? "eternalaeon" : key) + ".png");
    }

    public static String formatPathwayName(String pathway) {
        return Character.toUpperCase(pathway.charAt(0)) + pathway.substring(1);
    }

    /** Lower-cased, {@code eternalaeon} folded onto {@code aeon} — the plugin sends both. */
    public static String normalizePathway(String pathway) {
        if (pathway == null) return "";
        String key = pathway.toLowerCase(Locale.ROOT).replace("_", "").replace(" ", "").trim();
        return "eternalaeon".equals(key) ? "aeon" : key;
    }

    public static int pathwayRgb(String pathway) {
        return switch (normalizePathway(pathway)) {
            case "fool" -> 0xB347CC;
            case "door" -> 0x5B7FE6;
            case "sun" -> 0xFFE55C;
            case "tyrant" -> 0x4AA3FF;
            case "demoness" -> 0xB22222;
            case "priest" -> 0xFF6B35;
            case "error" -> 0x999999;
            case "tower" -> 0x7788AA;
            case "visionary" -> 0x44CCBB;
            case "hanged" -> 0x3A6E4F;
            case "darkness" -> 0x4A1A6E;
            case "death" -> 0xC8D0E8;
            case "giant" -> 0xC08840;
            case "paragon" -> 0xE8E8FF;
            case "hermit" -> 0x8855CC;
            case "fortune" -> 0xFFD700;
            case "chained" -> 0x666677;
            case "abyss" -> 0x551133;
            case "justiciar" -> 0xEEDD88;
            case "emperor" -> 0xDD9922;
            case "moon" -> 0xC7B8E8;
            case "mother" -> 0x7FBF6B;
            case "patriarch" -> 0x3FA9C9;
            case "sublunary" -> 0x9AA7C4;
            case "aeon" -> 0xFFF1C0;
            default -> 0xCCCCFF;
        };
    }
}
