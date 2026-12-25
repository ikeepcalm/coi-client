package dev.ua.ikeepcalm.coi.domain.ability.service;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.JsonRead;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The server-provided ability catalogue and each ability's live state.
 */
public class AbilityRegistry {

    private AbilityRegistry() {
    }

    private static final List<String> availableAbilities = new ArrayList<>();
    private static final Map<String, AbilityInfo> abilityInfoMap = new HashMap<>();

    private static final Map<String, Long> cooldownEnds = new HashMap<>();
    private static long gcdEnd;

    public static void reset() {
        availableAbilities.clear();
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
            storeAbility(info);
            int remaining = JsonRead.intOf(entry, "cooldownRemainingTicks");
            if (remaining > 0) startCooldown(info.abilityId(), remaining);
        }
        CoiLog.LOG.info("Total abilities loaded: {}", abilityInfoMap.size());
        AbilityBindings.validateBoundAbilities();
        AbilityBindings.tellAboutDroppedBindings();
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
                .locked(JsonRead.bool(json, "locked"))
                .lockedBy(JsonRead.string(json, "lockedBy"))
                .blocked(JsonRead.bool(json, "blocked"))
                .blockedBy(JsonRead.string(json, "blockedBy"))
                .icon(JsonRead.string(json, "icon"));
    }

    private static void storeAbility(AbilityInfo info) {
        availableAbilities.add(AbilityInfo.formatStored(info.abilityId(), info.englishName(), AbilityInfo.ACTION_EXECUTE));
        if (info.hasLeftClick()) {
            availableAbilities.add(AbilityInfo.formatStored(info.abilityId(),
                    info.englishName() + " (Left Click)", AbilityInfo.ACTION_LEFT_CLICK));
        }
        abilityInfoMap.put(info.abilityId(), info);
        for (var category : AbilityCategories.get(info.abilityId())) {
            availableAbilities.add(AbilityInfo.formatCategory(info.abilityId(),
                    info.englishName() + " · " + category.name(), category.id()));
        }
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
        if (json.has("castCategories")) {
            availableAbilities.removeIf(option -> key.equals(AbilityInfo.extractId(option)));
            storeAbility(info);
        }
        if (json.has("active")) {
            info.active(JsonRead.bool(json, "active")).refused(JsonRead.string(json, "refused"));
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

    public static List<String> getAvailableAbilities() {
        return new ArrayList<>(availableAbilities);
    }

    /** The live list, not the copy {@link #getAvailableAbilities()} hands out. */
    static List<String> entries() {
        return availableAbilities;
    }

    public static AbilityInfo getAbilityInfo(String abilityId) {
        return abilityInfoMap.get(abilityId);
    }

    public static boolean hasLeftClick(String abilityIdWithName) {
        AbilityInfo info = getAbilityInfo(AbilityInfo.extractId(abilityIdWithName));
        return info != null && info.hasLeftClick();
    }
}
