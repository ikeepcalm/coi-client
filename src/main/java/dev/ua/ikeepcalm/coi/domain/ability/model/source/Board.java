package dev.ua.ikeepcalm.coi.domain.ability.model.source;

import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import lombok.experimental.Accessors;

import java.util.function.IntFunction;

@Getter
@Accessors(fluent = true)
@RequiredArgsConstructor
public enum Board {
    KEYS(1, 16, slot -> "ability" + (slot + 1)),
    WHEEL(2, 16, slot -> "wheel" + (slot + 1)),
    // by name, not index: inserting a shape would otherwise re-point every later binding
    DRAWING(GestureType.values().length, GestureType.values().length, slot -> "gesture_" + GestureType.values()[slot].id());

    private final int fewest;
    private final int most;
    private final IntFunction<String> slotKey;
}
