package dev.ua.ikeepcalm.coi.domain.ability.service;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;

import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.BiConsumer;

public class PassiveSwitches {

    private static final long ANSWER_MILLIS = 2000;
    // the server allows 20 uses a second and drops the rest without a word
    private static final int TICKS_APART = 2;

    private static final LinkedHashMap<String, Boolean> queued = new LinkedHashMap<>();
    private static final Map<String, Long> waiting = new HashMap<>();
    private static String refusal = "";
    private static int pause;

    private PassiveSwitches() {
    }

    public static void request(AbilityInfo passive, boolean active) {
        refusal = "";
        queued.put(passive.abilityId(), active);
    }

    public static void requestAll(Collection<AbilityInfo> passives, boolean active) {
        queued.clear();
        for (AbilityInfo passive : passives) {
            // one still waiting may be about to turn the other way
            if (passive.active() != active || waiting.containsKey(passive.abilityId())) request(passive, active);
        }
    }

    public static boolean isWaiting(AbilityInfo passive) {
        return queued.containsKey(passive.abilityId()) || waiting.containsKey(passive.abilityId());
    }

    static void answered(AbilityInfo passive) {
        if (waiting.remove(passive.abilityId()) != null && !passive.refused().isEmpty()) {
            refusal = passive.localizedName() + ": " + passive.refused();
        }
    }

    public static String refusal() {
        return refusal;
    }

    public static void forgetRefusal() {
        refusal = "";
    }

    public static void tick(long now, BiConsumer<String, Boolean> send) {
        waiting.values().removeIf(deadline -> deadline <= now);
        if (pause > 0) pause--;
        if (pause > 0 || queued.isEmpty()) return;
        var next = queued.pollFirstEntry();
        waiting.put(next.getKey(), now + ANSWER_MILLIS);
        pause = TICKS_APART;
        send.accept(next.getKey(), next.getValue());
    }

    public static void reset() {
        queued.clear();
        waiting.clear();
        refusal = "";
        pause = 0;
    }
}
