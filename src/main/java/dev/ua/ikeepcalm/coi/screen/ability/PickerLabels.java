package dev.ua.ikeepcalm.coi.screen.ability;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import net.minecraft.network.chat.Component;

final class PickerLabels {

    private PickerLabels() {
    }

    static Component kindTag(AbilityInfo info) {
        if (info == null) return Component.empty();
        if (info.locked()) return Component.translatable("screen.coi.picker_kind_locked");
        if (info.blocked()) return Component.translatable("screen.coi.picker_kind_blocked");
        // whitelisted, so a kind the server invents never leaks a raw lang key
        String kind = switch (info.kind()) {
            case AbilityInfo.KIND_ACTIVATED -> AbilityInfo.KIND_ACTIVATED;
            case AbilityInfo.KIND_PASSIVE -> AbilityInfo.KIND_PASSIVE;
            default -> AbilityInfo.KIND_ACTIVE;
        };
        return Component.translatable("screen.coi.picker_kind_" + kind);
    }
}
