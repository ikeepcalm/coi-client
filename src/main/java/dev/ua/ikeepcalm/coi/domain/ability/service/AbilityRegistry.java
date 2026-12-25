package dev.ua.ikeepcalm.coi.domain.ability.service;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.domain.beyonder.model.BeyonderState;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.JsonRead;

import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.stream.Stream;

/**
 * The server-provided ability catalogue and each ability's live state.
 */
public class AbilityRegistry {

    private AbilityRegistry() {
    }

    private static final Map<String, AbilityInfo> abilityInfoMap = new HashMap<>();

    private static final Map<String, Long> cooldownEnds = new HashMap<>();
    private static long gcdEnd;

    public static void reset() {
        abilityInfoMap.clear();
        AbilityCategories.clear();
        cooldownEnds.clear();
        gcdEnd = 0;
    }

    public static void handleAbilities(JsonObject root) {
        reset();
        for (JsonElement element : root.getAsJsonArray("abilities")) {
            JsonObject entry = element.getAsJsonObject();
            AbilityInfo info = parseAbility(entry);
            if (info == null) continue;
            AbilityCategories.read(info.abilityId(), entry);
            abilityInfoMap.put(info.abilityId(), info);
            int remaining = JsonRead.intOf(entry, "cooldownRemainingTicks");
            if (remaining > 0) startCooldown(info.abilityId(), remaining);
        }
        CoiLog.LOG.info("Total abilities loaded: {}", abilityInfoMap.size());
        AbilityBindings.refreshNames();
    }

    private static AbilityInfo parseAbility(JsonObject json) {
        String key = JsonRead.string(json, "key");
        if (key.isEmpty()) return null;
        String name = JsonRead.string(json, "name", key);
        return new AbilityInfo(key)
                .localizedName(name)
                .englishName(JsonRead.string(json, "englishName", name))
                .category(JsonRead.string(json, "category", "uncategorized"))
                .hasLeftClick(JsonRead.bool(json, "hasLeftClick"))
                .kind(JsonRead.string(json, "kind", AbilityInfo.KIND_ACTIVE))
                .description(JsonRead.string(json, "description"))
                .cost(JsonRead.intOf(json, "cost"))
                .drainPerSecond(JsonRead.dbl(json, "drainPerSecond"))
                .cooldownSeconds(JsonRead.intOf(json, "cooldownSeconds"))
                .pathway(Pathways.normalizePathway(JsonRead.string(json, "pathway")))
                .sequence(JsonRead.intOf(json, "sequence", -1))
                .active(JsonRead.bool(json, "active"))
                .toggleable(JsonRead.bool(json, "toggleable"))
                .temporary(JsonRead.bool(json, "temporary"))
                .locked(JsonRead.bool(json, "locked"))
                .lockedBy(JsonRead.string(json, "lockedBy"))
                .blocked(JsonRead.bool(json, "blocked"))
                .blockedBy(JsonRead.string(json, "blockedBy"))
                .icon(JsonRead.string(json, "icon"));
    }

    /** Carries either a global cooldown or one ability's changes. */
    public static void handleState(JsonObject json) {
        if (json.has("gcdTicks")) gcdEnd = System.currentTimeMillis() + JsonRead.intOf(json, "gcdTicks") * 50L;
        String key = JsonRead.string(json, "key");
        if (key.isEmpty()) return;
        AbilityCategories.read(key, json);
        AbilityInfo info = abilityInfoMap.get(key);
        if (info == null) return;
        if (json.has("selectedCost")) {
            info.cost(JsonRead.intOf(json, "selectedCost"))
                    .drainPerSecond(JsonRead.dbl(json, "selectedDrainPerSecond"))
                    .cooldownSeconds(JsonRead.intOf(json, "selectedCooldownSeconds"));
        }
        if (json.has("active")) {
            info.active(JsonRead.bool(json, "active")).refused(JsonRead.string(json, "refused"));
            PassiveSwitches.answered(info);
        }
    }

    public static void handleCooldown(JsonObject json) {
        startCooldown(JsonRead.string(json, "key"), JsonRead.intOf(json, "ticks"));
    }

    private static void startCooldown(String key, int ticks) {
        cooldownEnds.put(key, System.currentTimeMillis() + ticks * 50L);
    }

    /** Mode cooldowns live in {@link AbilityCategories}; this is the ability's own. */
    public static long cooldownRemainingMillis(String abilityId) {
        return Math.max(0, cooldownEnds.getOrDefault(abilityId, 0L) - System.currentTimeMillis());
    }

    public static long gcdRemainingMillis() {
        return Math.max(0, gcdEnd - System.currentTimeMillis());
    }

    public static Collection<AbilityInfo> getAbilities() {
        return abilityInfoMap.values();
    }

    /** The player's own pathway first, then by Sequence from 9 down, then by name. */
    public static List<AbilityInfo> search(String query) {
        String wanted = query.strip().toLowerCase(Locale.ROOT);
        String own = BeyonderState.getPathway();
        return abilityInfoMap.values().stream()
                .filter(info -> matches(info, wanted))
                .sorted(Comparator.comparing((AbilityInfo info) -> !info.pathway().equals(own))
                        .thenComparing(info -> info.pathway())
                        .thenComparing(info -> info.sequence(), Comparator.reverseOrder())
                        .thenComparing(info -> info.localizedName(), String.CASE_INSENSITIVE_ORDER))
                .toList();
    }

    private static boolean matches(AbilityInfo info, String wanted) {
        return Stream.concat(Stream.of(info.localizedName(), info.englishName(), info.pathway()),
                        AbilityCategories.get(info.abilityId()).stream().map(AbilityCategories.Category::name))
                .anyMatch(text -> text.toLowerCase(Locale.ROOT).contains(wanted));
    }

    public static AbilityInfo getAbilityInfo(String abilityId) {
        return abilityInfoMap.get(abilityId);
    }
}
