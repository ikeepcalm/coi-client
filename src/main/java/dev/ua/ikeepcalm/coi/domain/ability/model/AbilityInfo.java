package dev.ua.ikeepcalm.coi.domain.ability.model;

import lombok.Getter;
import lombok.RequiredArgsConstructor;
import lombok.Setter;
import lombok.experimental.Accessors;
import net.minecraft.network.chat.Component;

/** One entry of the server's ability list. */
@Getter
@Setter
@Accessors(fluent = true)
@RequiredArgsConstructor
public class AbilityInfo {

    private final String abilityId;
    private String localizedName = "";
    private String englishName = "";
    private String category = "uncategorized";
    private boolean hasLeftClick;
    private String kind = "active";
    private String description = "";
    private int cost;
    private double drainPerSecond;
    private int cooldownSeconds;
    private String pathway = "";
    private int sequence = -1;
    private boolean active;
    private boolean toggleable;
    private boolean temporary;
    private boolean locked;
    private String lockedBy = "";
    private boolean blocked;
    private String blockedBy = "";
    private String refused = "";
    private String icon = "";

    public static final String ACTION_EXECUTE = "execute";
    public static final String ACTION_LEFT_CLICK = "left_click";
    private static final String LEFT_CLICK_MARKER = "#left_click";
    private static final String CATEGORY_MARKER = "#category=";

    /**
     * Wire values of the {@code kind} field.
     */
    public static final String KIND_ACTIVE = "active";
    public static final String KIND_ACTIVATED = "activated";
    public static final String KIND_PASSIVE = "passive";

    public boolean isUnavailable() {
        return locked || blocked;
    }

    public boolean isPassive() {
        return KIND_PASSIVE.equals(kind);
    }

    /** A passive without a switch: it can neither be turned off nor usefully bound. */
    public boolean isAlwaysOn() {
        return isPassive() && !toggleable;
    }

    public Component lockReason() {
        if (locked && !lockedBy.isEmpty()) return Component.literal(lockedBy);
        // an id of the server's, so only the ones with a text here are named
        return switch (blockedBy) {
            case "hanged", "devouring", "contract" -> Component.translatable("screen.coi.blocked_" + blockedBy);
            default -> Component.translatable("screen.coi.locked");
        };
    }

    public static String formatStored(String abilityId, String displayName, String action) {
        String storedId = ACTION_LEFT_CLICK.equals(action) ? abilityId + LEFT_CLICK_MARKER : abilityId;
        return storedId + " - " + displayName;
    }

    public static String formatCategory(String abilityId, String displayName, String category) {
        String encoded = java.util.Base64.getUrlEncoder().withoutPadding()
                .encodeToString(category.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        return abilityId + CATEGORY_MARKER + encoded + " - " + displayName;
    }

    public static String extractCategory(String stored) {
        if (stored == null) return "";
        String id = stored.split(" - ", 2)[0];
        int marker = id.indexOf(CATEGORY_MARKER);
        if (marker < 0) return "";
        try {
            return new String(java.util.Base64.getUrlDecoder().decode(id.substring(marker + CATEGORY_MARKER.length())),
                    java.nio.charset.StandardCharsets.UTF_8);
        } catch (IllegalArgumentException ignored) {
            return "";
        }
    }

    public static String extractId(String stored) {
        if (stored == null) return null;
        String id = stored.contains(" - ") ? stored.split(" - ")[0] : stored;
        if (id.contains(CATEGORY_MARKER)) return id.substring(0, id.indexOf(CATEGORY_MARKER));
        return id.endsWith(LEFT_CLICK_MARKER) ? id.substring(0, id.length() - LEFT_CLICK_MARKER.length()) : id;
    }

    public static String extractAction(String stored) {
        if (stored == null) return ACTION_EXECUTE;
        String id = stored.contains(" - ") ? stored.split(" - ")[0] : stored;
        return id.endsWith(LEFT_CLICK_MARKER) ? ACTION_LEFT_CLICK : ACTION_EXECUTE;
    }

    public static String extractDisplayName(String stored) {
        if (stored == null) return null;
        if (stored.contains(" - ")) {
            String[] parts = stored.split(" - ", 2);
            return parts.length > 1 ? parts[1] : stored;
        }
        return stored;
    }

    /** Ids before protocol 3 were {@code pathway-sequence-name} and can match nothing now. */
    public static boolean isLegacy(String stored) {
        return stored != null && extractId(stored).matches("[^:]+-\\d+-.+");
    }

    /** The {@code pathway} half of a {@code pathway:name} key, for a bound ability not in the list. */
    public static String pathwayOf(String abilityId) {
        if (abilityId == null) return "";
        int colon = abilityId.indexOf(':');
        return colon < 0 ? "" : Pathways.normalizePathway(abilityId.substring(0, colon));
    }

    /** ARGB. */
    public static int pathwayColor(String abilityId) {
        return pathwayColorByName(pathwayOf(abilityId));
    }

    /** ARGB. */
    public static int pathwayColorByName(String pathway) {
        return 0xFF000000 | Pathways.pathwayRgb(pathway);
    }

    /** The {@code textures/icons/<category>/<tier>.png} folder name. */
    public static String tierOf(int sequence) {
        return switch (sequence) {
            case 0 -> "divine";
            case 1, 2 -> "fair";
            case 3, 4 -> "high";
            case 5, 6, 7 -> "mid";
            default -> "low";
        };
    }
}
