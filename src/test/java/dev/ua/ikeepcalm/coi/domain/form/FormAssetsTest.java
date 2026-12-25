package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** A missing file or a renamed bone would only show in game, when somebody takes that form. */
class FormAssetsTest {

    @Test
    void everyPathwayHasACompleteModel() {
        for (String id : MythicalFormManager.getRegisteredPathwayNames()) {
            var file = getClass().getResourceAsStream("/assets/coi-client/forms/" + id + ".json");
            assertNotNull(file, id);
            JsonObject json = JsonParser.parseReader(new InputStreamReader(file)).getAsJsonObject();

            Set<String> bones = new HashSet<>();
            for (JsonElement bone : json.getAsJsonArray("bones")) bones.add(bone.getAsJsonObject().get("name").getAsString());
            assertTrue(bones.containsAll(json.getAsJsonObject("look").keySet()), id + " look");
            for (String side : new String[]{"right", "left"}) {
                assertTrue(bones.contains(json.getAsJsonObject("items").getAsJsonObject(side).get("bone").getAsString()), id + " " + side);
            }
            for (String move : new String[]{"idle", "walk", "air", "attack"}) {
                assertTrue(bones.containsAll(json.getAsJsonObject("animations").getAsJsonObject(move).getAsJsonObject("bones").keySet()), id + " " + move);
            }
            for (JsonElement layer : json.getAsJsonArray("layers")) {
                String name = layer.getAsString().equals("solid") ? id : id + "_" + layer.getAsString();
                assertNotNull(getClass().getResource("/assets/coi-client/textures/entity/forms/" + name + ".png"), name);
            }
        }
    }
}
