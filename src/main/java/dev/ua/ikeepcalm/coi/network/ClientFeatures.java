package dev.ua.ikeepcalm.coi.network;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import net.fabricmc.loader.api.FabricLoader;

import java.util.List;

/**
 * The string ids are the wire contract: the server maps them onto its own {@code ClientFeature} enum.
 */
public class ClientFeatures {

    public static final int PROTOCOL = 3;
    private static final int MOST_SKINS = 3;

    public static final List<String> SUPPORTED = List.of(
            "hotkeys",
            "ability_meta",
            "ability_state",
            "ability_categories",
            "appearance",
            "mythical",
            "conditions"
    );

    private ClientFeatures() {
    }

    public static String modVersion() {
        return FabricLoader.getInstance()
                .getModContainer("coi-client")
                .map(container -> container.getMetadata().getVersion().getFriendlyString())
                .orElse("unknown");
    }

    public static String helloJson() {
        JsonObject json = new JsonObject();
        json.addProperty("modVersion", modVersion());
        json.addProperty("protocol", PROTOCOL);
        JsonArray features = new JsonArray();
        SUPPORTED.forEach(features::add);
        json.add("features", features);
        json.addProperty("calm", ModConfig.getSettings().epilepsyMode);
        // by skin, for the player's skin may still be loading; the newest choices are the last
        JsonArray hair = new JsonArray();
        var choices = ModConfig.getSettings().hair.entrySet();
        choices.stream().skip(Math.max(0, choices.size() - MOST_SKINS)).forEach(choice -> hair.add(choice.getKey() + ":" + choice.getValue()));
        json.add("hair", hair);
        return json.toString();
    }
}
