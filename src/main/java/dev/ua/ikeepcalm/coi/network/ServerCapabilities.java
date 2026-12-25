package dev.ua.ikeepcalm.coi.network;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.JsonRead;

import java.util.HashSet;
import java.util.Set;

/**
 * The {@code coi-client:server} reply to our hello. A server that never replies leaves every
 * {@link #has(String)} false, which is how the client hides UI an old server has no data for.
 */
public class ServerCapabilities {

    private static Set<String> features = Set.of();

    private ServerCapabilities() {
    }

    public static void handle(JsonObject root) {
        features = readFeatures(root);
        CoiLog.LOG.info("Server capabilities: version {}, protocol {}, features {}",
                JsonRead.string(root, "pluginVersion", "unknown"), JsonRead.intOf(root, "protocol", 1), features);
    }

    private static Set<String> readFeatures(JsonObject root) {
        if (!root.has("features") || !root.get("features").isJsonArray()) return Set.of();
        Set<String> parsed = new HashSet<>();
        for (JsonElement element : root.getAsJsonArray("features")) {
            parsed.add(element.getAsString());
        }
        return Set.copyOf(parsed);
    }

    public static boolean has(String feature) {
        return features.contains(feature);
    }

    public static void reset() {
        features = Set.of();
    }
}
