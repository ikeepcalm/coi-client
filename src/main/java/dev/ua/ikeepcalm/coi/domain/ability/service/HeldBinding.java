package dev.ua.ikeepcalm.coi.domain.ability.service;

import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import lombok.experimental.Accessors;

@Getter
@Accessors(fluent = true)
@RequiredArgsConstructor
public class HeldBinding {

    private final Binding binding;
    // still stored there until it is placed or removed, so closing the screen or a crash loses nothing
    private final String home;

    public boolean isFrom(String slot) {
        return slot.equals(home);
    }

    public HeldBinding placeAt(Board board, String slot) {
        Binding displaced = isFrom(slot) ? null : Binding.of(AbilityBindings.get(slot));
        AbilityBindings.put(slot, binding.stored());
        if (isFrom(slot)) return null;
        if (displaced == null || displaced.equals(binding)) {
            remove();
            return null;
        }
        String next = home != null ? home : freeSlot(board);
        if (next != null) AbilityBindings.put(next, displaced.stored());
        return new HeldBinding(displaced, next);
    }

    private static String freeSlot(Board board) {
        int free = AbilityBindings.firstFree(board, board.most());
        return free < 0 ? null : AbilityBindings.key(board, free);
    }

    public void remove() {
        if (home != null) AbilityBindings.put(home, null);
    }
}
