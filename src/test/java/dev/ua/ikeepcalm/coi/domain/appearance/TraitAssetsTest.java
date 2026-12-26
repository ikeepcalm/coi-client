package dev.ua.ikeepcalm.coi.domain.appearance;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Every player model loads all of them, so one missing file would stop the game. */
class TraitAssetsTest {

    private static final Set<String> LIMBS = Set.of("head", "body", "right_arm", "left_arm", "right_leg", "left_leg");

    @Test
    void everyTraitHasItsModelOnALimb() {
        for (String id : AppearanceTraitLayer.MODELS) {
            var file = getClass().getResourceAsStream("/assets/coi-client/traits/" + id + ".json");
            assertNotNull(file, id);
            JsonObject json = JsonParser.parseReader(new InputStreamReader(file)).getAsJsonObject();
            for (JsonElement element : json.getAsJsonArray("bones")) {
                JsonObject bone = element.getAsJsonObject();
                assertTrue(bone.has("parent") || LIMBS.contains(bone.get("name").getAsString()), id + " " + bone.get("name"));
            }
            for (JsonElement layer : json.getAsJsonArray("layers")) {
                String name = layer.getAsString().equals("solid") ? id : id + "_" + layer.getAsString();
                assertNotNull(getClass().getResource("/assets/coi-client/textures/entity/traits/" + name + ".png"), name);
            }
        }
    }
}
