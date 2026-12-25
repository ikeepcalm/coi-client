package dev.ua.ikeepcalm.coi.domain.beyonder.model;

import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.config.ClientStateStore;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.util.JsonRead;

/**
 * The local player's Beyonder condition, fed by {@code coi-client:conditions}. Unknown until a server says so (empty pathway, sequence -1).
 */
public class BeyonderState {

    private static double madness = 0.0;
    private static double permanentMadness = 0.0;
    // Lowercased, eternalaeon folded onto aeon
    private static String pathway = "";
    private static int sequence = -1;

    public static double getMadness() {
        return madness;
    }

    public static String getPathway() {
        return pathway;
    }

    public static int getSequence() {
        return sequence;
    }

    public static boolean hasIdentity() {
        return !pathway.isEmpty();
    }

    /** A server omits {@code pathway} once the powers are gone, so absent means none. */
    public static void update(JsonObject json) {
        madness = JsonRead.dbl(json, "madness", madness);
        permanentMadness = JsonRead.dbl(json, "permanentMadness", permanentMadness);
        ClientStateStore.setPermanentMadness(permanentMadness);
        pathway = Pathways.normalizePathway(JsonRead.string(json, "pathway"));
        sequence = JsonRead.intOf(json, "sequence", -1);
    }

    public static void reset() {
        madness = 0.0;
        permanentMadness = 0.0;
        pathway = "";
        sequence = -1;
    }
}
