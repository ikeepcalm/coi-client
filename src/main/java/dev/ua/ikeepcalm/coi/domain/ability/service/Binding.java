package dev.ua.ikeepcalm.coi.domain.ability.service;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories.Category;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.EqualsAndHashCode;
import lombok.Getter;
import lombok.experimental.Accessors;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

@Getter
@Accessors(fluent = true)
@AllArgsConstructor(access = AccessLevel.PRIVATE)
@EqualsAndHashCode(of = {"abilityId", "category", "leftClick"})
public class Binding {

    private static final String MODE_SEPARATOR = " · ";

    private final String stored;
    private final String abilityId;
    private final String category;
    private final boolean leftClick;

    public Binding(String stored) {
        this.stored = stored;
        abilityId = AbilityInfo.extractId(stored);
        category = AbilityInfo.extractCategory(stored);
        leftClick = AbilityInfo.ACTION_LEFT_CLICK.equals(AbilityInfo.extractAction(stored));
    }

    public static Binding of(String stored) {
        return stored == null ? null : new Binding(stored);
    }

    public static List<Binding> choices(AbilityInfo info) {
        String id = info.abilityId();
        String name = info.localizedName();
        List<Binding> choices = new ArrayList<>();
        choices.add(plain(info));
        for (Category mode : AbilityCategories.get(id)) {
            choices.add(new Binding(AbilityInfo.formatCategory(id, name + MODE_SEPARATOR + mode.name(), mode.id()),
                    id, mode.id(), false));
        }
        if (info.hasLeftClick()) {
            String action = Component.translatable("screen.coi.mode_left_click").getString();
            choices.add(new Binding(AbilityInfo.formatStored(id, name + MODE_SEPARATOR + action, AbilityInfo.ACTION_LEFT_CLICK),
                    id, "", true));
        }
        return choices;
    }

    public static Binding plain(AbilityInfo info) {
        String id = info.abilityId();
        return new Binding(AbilityInfo.formatStored(id, info.localizedName(), AbilityInfo.ACTION_EXECUTE), id, "", false);
    }

    public AbilityInfo info() {
        return AbilityRegistry.getAbilityInfo(abilityId);
    }

    public boolean isAvailable() {
        return info() != null && (category.isEmpty() || AbilityCategories.find(abilityId, category) != null);
    }

    /** Not available, or locked by the server. */
    public boolean isShut() {
        return !isAvailable() || info().isUnavailable();
    }

    /** Casts in whatever mode the server has selected. */
    public boolean isPlain() {
        return category.isEmpty() && !leftClick;
    }

    /** Whether there is more than one way to cast it now and none of them is fixed. */
    public boolean hasModes() {
        return isPlain() && !isShut() && (info().hasLeftClick() || !AbilityCategories.get(abilityId).isEmpty());
    }

    /** What it is called among its {@link #choices}. */
    public Component label() {
        return isPlain() ? Component.translatable("screen.coi.mode_current") : modeName();
    }

    private Component modeName() {
        return leftClick ? Component.translatable("screen.coi.mode_left_click") : Component.literal(mode().name());
    }

    public String name() {
        AbilityInfo info = info();
        if (info != null) return info.localizedName();
        String remembered = AbilityInfo.extractDisplayName(stored);
        int mode = isPlain() ? -1 : remembered.lastIndexOf(MODE_SEPARATOR);
        return mode < 0 ? remembered : remembered.substring(0, mode);
    }

    /** The line under its name: why it cannot be cast, else its mode. */
    public Component detail() {
        if (!isAvailable()) return Component.translatable("screen.coi.unavailable");
        if (isShut()) return info().lockReason();
        if (!isPlain()) return modeName();
        if (!AbilityCategories.get(abilityId).isEmpty()) return Component.translatable("screen.coi.mode_current");
        return AbilityInfo.KIND_ACTIVE.equals(info().kind()) ? Component.empty() : Component.translatable("screen.coi.on_off");
    }

    public Category mode() {
        return AbilityCategories.find(abilityId, category.isEmpty() ? AbilityCategories.selected(abilityId) : category);
    }

    public long cooldownMillis() {
        if (leftClick) return 0;
        Category mode = mode();
        return mode == null ? AbilityRegistry.cooldownRemainingMillis(abilityId) : mode.remainingTicks() * 50L;
    }

    public float cooldownShare() {
        Category mode = mode();
        int seconds = mode != null ? mode.cooldownSeconds() : info() != null ? info().cooldownSeconds() : 0;
        return seconds == 0 ? 1 : Math.min(1, cooldownMillis() / (seconds * 1000f));
    }
}
