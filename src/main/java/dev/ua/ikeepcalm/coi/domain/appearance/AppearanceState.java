package dev.ua.ikeepcalm.coi.domain.appearance;

import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.util.JsonRead;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Passive appearance traits per player, fed by {@code coi-client:appearance}. The last known
 * trait set is kept until an explicit clear (an empty list) or a fresh non-empty update, so
 * a missed periodic resync does not flicker the trait off.
 */
public class AppearanceState {

    private static final Map<String, Set<String>> traitsByUuid = new ConcurrentHashMap<>();
    private static final Map<String, Set<String>> debugTraitsByUuid = new ConcurrentHashMap<>();

    public static void update(JsonObject json) {
        String owner = JsonRead.string(json, "owner");
        Set<String> traits = new HashSet<>();
        json.getAsJsonArray("traits").forEach(trait -> traits.add(trait.getAsString()));
        if (traits.isEmpty()) {
            traitsByUuid.remove(owner);
        } else {
            traitsByUuid.put(owner, Set.copyOf(traits));
        }
    }

    public static boolean hasTrait(String playerUuid, String traitId) {
        if (playerUuid == null) return false;
        Set<String> traits = traitsByUuid.get(playerUuid);
        if (traits != null && traits.contains(traitId)) {
            return true;
        }
        Set<String> debugTraits = debugTraitsByUuid.get(playerUuid);
        return debugTraits != null && debugTraits.contains(traitId);
    }

    public static Set<String> traits(String playerUuid) {
        Set<String> traits = traitsByUuid.getOrDefault(playerUuid, Set.of());
        Set<String> debugTraits = debugTraitsByUuid.get(playerUuid);
        if (debugTraits == null) return traits;
        Set<String> both = new HashSet<>(traits);
        both.addAll(debugTraits);
        return both;
    }

    public static boolean hasDebugTrait(String playerUuid, String traitId) {
        if (playerUuid == null) return false;
        Set<String> traits = debugTraitsByUuid.get(playerUuid);
        return traits != null && traits.contains(traitId);
    }

    /**
     * Kept separate from server state, so a resync packet cannot interrupt visual testing.
     */
    public static boolean toggleDebugTrait(String playerUuid, String traitId) {
        if (playerUuid == null || traitId == null || traitId.isBlank()) {
            return false;
        }

        Set<String> updated = new HashSet<>(debugTraitsByUuid.getOrDefault(playerUuid, Set.of()));
        boolean enabled;
        if (updated.remove(traitId)) {
            enabled = false;
        } else {
            updated.add(traitId);
            enabled = true;
        }

        if (updated.isEmpty()) {
            debugTraitsByUuid.remove(playerUuid);
        } else {
            debugTraitsByUuid.put(playerUuid, Set.copyOf(updated));
        }
        return enabled;
    }

    public static void clearDebugTraits(String playerUuid) {
        if (playerUuid != null) {
            debugTraitsByUuid.remove(playerUuid);
        }
    }

    public static void reset() {
        traitsByUuid.clear();
        debugTraitsByUuid.clear();
    }

}
