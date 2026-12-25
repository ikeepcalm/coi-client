package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonObject;
import dev.ua.ikeepcalm.coi.util.JsonRead;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Which players the server has transformed. Follows the {@code coi-client:mythical} packets, cleared on disconnect.
 */
public class MythicalFormManager {

    /** The pathways that have a model; a player of any other one keeps their own body. */
    private static final List<String> PATHWAYS = List.of("abyss", "chained", "darkness", "death", "demoness", "door",
            "emperor", "error", "fool", "fortune", "giant", "hanged", "hermit", "justiciar", "moon", "mother", "paragon",
            "priest", "sun", "tower", "tyrant", "visionary");

    private static final float AIR_TICKS = 6;
    private static final float PLAYER_HEIGHT = 1.8F;
    private static final Identifier CAMERA = Identifier.fromNamespaceAndPath("coi-client", "mythical_form");

    private static final Map<String, Worn> TRANSFORMED = new ConcurrentHashMap<>();
    private static final Map<String, FormModel> MODELS = new HashMap<>();

    private static class Worn {
        private final String pathway;
        private float since = -1;
        private float last;
        private float air;

        private Worn(String pathway) {
            this.pathway = pathway;
        }
    }

    private MythicalFormManager() {
    }

    public static void update(JsonObject json) {
        setForm(JsonRead.string(json, "target"), JsonRead.string(json, "pathway"), JsonRead.bool(json, "active"));
    }

    public static void setForm(String playerUuid, String pathway, boolean active) {
        String id = pathway.toLowerCase(Locale.ROOT);
        if (!active || !PATHWAYS.contains(id)) {
            TRANSFORMED.remove(playerUuid);
        } else if (!id.equals(getForm(playerUuid))) {
            TRANSFORMED.put(playerUuid, new Worn(id));
        }
        frameSelf();
    }

    /** Steps the player's own third person camera back until their creature fits in the picture. */
    private static void frameSelf() {
        LocalPlayer self = Minecraft.getInstance().player;
        AttributeInstance distance = self == null ? null : self.getAttribute(Attributes.CAMERA_DISTANCE);
        if (distance == null) return;
        distance.removeModifier(CAMERA);
        String form = getForm(self.getUUID().toString());
        if (form == null) return;
        distance.addTransientModifier(new AttributeModifier(CAMERA, model(form).nameTagHeight() / PLAYER_HEIGHT - 1,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
    }

    private static FormModel model(String id) {
        return MODELS.computeIfAbsent(id, FormModel::load);
    }

    public static String getForm(String playerUuid) {
        Worn worn = TRANSFORMED.get(playerUuid);
        return worn == null ? null : worn.pathway;
    }

    public static List<String> getRegisteredPathwayNames() {
        return PATHWAYS;
    }

    public static void clearAll() {
        TRANSFORMED.clear();
        frameSelf();
    }

    /** Null when the player is in no form. */
    public static FormView view(Avatar player, float age) {
        Worn worn = TRANSFORMED.get(player.getUUID().toString());
        if (worn == null) return null;
        // the entity counts its age from zero again after a respawn or a world change
        if (worn.since < 0 || age < worn.last) {
            worn.since = worn.since < 0 ? age : age - 1000;
            worn.last = age;
        }
        boolean up = player.isUnderWater() || !player.onGround() && !player.isPassenger();
        worn.air = Math.clamp(worn.air + (up ? 1 : -1) * (age - worn.last) / AIR_TICKS, 0, 1);
        worn.last = age;
        return new FormView(model(worn.pathway), age - worn.since, worn.air);
    }
}
