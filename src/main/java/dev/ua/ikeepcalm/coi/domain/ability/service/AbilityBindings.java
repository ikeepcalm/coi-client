package dev.ua.ikeepcalm.coi.domain.ability.service;

import dev.ua.ikeepcalm.coi.config.AbilityConfig;
import dev.ua.ikeepcalm.coi.config.ClientStateStore;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;

import java.util.Arrays;
import java.util.List;
import java.util.Objects;

/**
 * Which ability sits in which key slot, wheel slot and gesture, and the persistence.
 */
public class AbilityBindings {

    private AbilityBindings() {
    }

    // Hard ceiling: keymappings can only be registered once at init, so all MAX_ABILITIES are
    // registered up front and the player-facing count is ModConfig's activeAbilitySlots
    public static final int MAX_ABILITIES = 10;
    public static final int MAX_WHEEL_SIZE = 16;

    private static String[] boundAbilities = new String[MAX_ABILITIES];
    private static String[] wheelAbilities = new String[MAX_WHEEL_SIZE];
    private static String[] gestureAbilities = new String[GestureType.values().length];

    /** Called once at init, before anything can ask which ability a slot holds. */
    public static void load() {
        boundAbilities = AbilityConfig.loadBindings();
        wheelAbilities = AbilityConfig.loadWheelBindings();
        gestureAbilities = AbilityConfig.loadGestureBindings();
        dropLegacyBindings();
    }

    // Once: the backup marks it done, and nothing is removed unless that copy was written
    private static void dropLegacyBindings() {
        List<String[]> sets = List.of(boundAbilities, wheelAbilities, gestureAbilities);
        if (sets.stream().flatMap(Arrays::stream).noneMatch(AbilityInfo::isLegacy)
                || !AbilityConfig.backUpLegacyBindings()) return;
        for (String[] set : sets) {
            for (int i = 0; i < set.length; i++) {
                if (AbilityInfo.isLegacy(set[i])) set[i] = null;
            }
        }
        AbilityConfig.saveBindings(boundAbilities, wheelAbilities, gestureAbilities);
        ClientStateStore.setBindingsNotice(true);
    }

    /** Waits for an ability list, so it is said in the game where the bindings are used. */
    static void tellAboutDroppedBindings() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || !ClientStateStore.isBindingsNotice()) return;
        player.sendSystemMessage(Component.translatable("screen.coi.old_bindings_reset", AbilityConfig.LEGACY_BACKUP));
        ClientStateStore.setBindingsNotice(false);
    }

    public static String getBoundAbility(int slot) {
        return boundAbilities[slot];
    }

    public static void setBoundAbility(int slot, String abilityId) {
        if (slot >= 0 && slot < MAX_ABILITIES) {
            boundAbilities[slot] = abilityId;
            AbilityConfig.saveBindings(boundAbilities, wheelAbilities, gestureAbilities);
        }
    }

    public static String getWheelAbility(int slot) {
        if (slot >= 0 && slot < MAX_WHEEL_SIZE) {
            return wheelAbilities[slot];
        }
        return null;
    }

    public static void setWheelAbility(int slot, String abilityId) {
        if (slot >= 0 && slot < MAX_WHEEL_SIZE) {
            wheelAbilities[slot] = abilityId;
            AbilityConfig.saveBindings(boundAbilities, wheelAbilities, gestureAbilities);
        }
    }

    public static String getGestureAbility(GestureType type) {
        return gestureAbilities[type.ordinal()];
    }

    public static String getGestureAbility(int slot) {
        if (slot >= 0 && slot < gestureAbilities.length) {
            return gestureAbilities[slot];
        }
        return null;
    }

    public static void setGestureAbility(int slot, String abilityId) {
        if (slot >= 0 && slot < gestureAbilities.length) {
            gestureAbilities[slot] = abilityId;
            AbilityConfig.saveBindings(boundAbilities, wheelAbilities, gestureAbilities);
        }
    }

    public static boolean hasAnyGestureBound() {
        for (String ability : gestureAbilities) {
            if (ability != null) return true;
        }
        return false;
    }

    public static int getWheelSize() {
        return ModConfig.getSettings().wheelSlots;
    }

    public static int getMaxAbilities() {
        return MAX_ABILITIES;
    }

    public static int getActiveAbilitySlots() {
        return Math.clamp(ModConfig.getSettings().activeAbilitySlots, 1, MAX_ABILITIES);
    }

    static void validateBoundAbilities() {
        for (int i = 0; i < getActiveAbilitySlots(); i++) {
            boundAbilities[i] = refreshAbilityEntry(boundAbilities[i]);
        }

        for (int i = 0; i < MAX_WHEEL_SIZE; i++) {
            wheelAbilities[i] = refreshAbilityEntry(wheelAbilities[i]);
        }

        for (int i = 0; i < gestureAbilities.length; i++) {
            gestureAbilities[i] = refreshAbilityEntry(gestureAbilities[i]);
        }
    }

    private static String refreshAbilityEntry(String stored) {
        if (stored == null) return null;
        String freshEntry = findFreshAbilityEntry(stored);
        return freshEntry != null ? freshEntry : stored;
    }

    private static String findFreshAbilityEntry(String storedAbility) {
        String boundId = AbilityInfo.extractId(storedAbility);
        String boundAction = AbilityInfo.extractAction(storedAbility);
        return AbilityRegistry.entries().stream()
                .filter(a -> Objects.equals(AbilityInfo.extractId(a), boundId))
                .filter(a -> Objects.equals(AbilityInfo.extractAction(a), boundAction))
                .filter(a -> Objects.equals(AbilityInfo.extractCategory(a), AbilityInfo.extractCategory(storedAbility)))
                .findFirst()
                .orElse(null);
    }
}
