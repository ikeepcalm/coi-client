package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.ua.ikeepcalm.coi.domain.form.pathway.*;
import dev.ua.ikeepcalm.coi.util.JsonRead;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Which players the server has transformed, and the registry of the twenty pathway forms.
 * {@code REGISTERED_FORMS} is fixed at class-init; {@code TRANSFORMED} follows the
 * {@code coi-client:mythical} packets and is cleared on disconnect.
 */
public class MythicalFormManager {

    /** Player UUID to the pathway they are currently transformed into. */
    private static final Map<String, String> TRANSFORMED = new ConcurrentHashMap<>();
    private static final Map<String, MythicalCreatureForm> REGISTERED_FORMS = new ConcurrentHashMap<>();

    static {
        register(new FoolForm());
        register(new DoorForm());
        register(new ErrorForm());
        register(new TowerForm());
        register(new VisionaryForm());
        register(new SunForm());
        register(new TyrantForm());
        register(new HangedForm());
        register(new DarknessForm());
        register(new DeathForm());
        register(new GiantForm());
        register(new PriestForm());
        register(new DemonessForm());
        register(new ParagonForm());
        register(new HermitForm());
        register(new FortuneForm());
        register(new ChainedForm());
        register(new AbyssForm());
        register(new JusticiarForm());
        register(new EmperorForm());
    }

    /**
     * Every spacing variant, so {@code "sea god"}, {@code "sea_god"} and {@code "seagod"} all hit.
     */
    public static void register(MythicalCreatureForm form) {
        String name = form.getPathwayName().toLowerCase();
        REGISTERED_FORMS.put(name, form);
        REGISTERED_FORMS.put(name.replace(" ", ""), form);
        REGISTERED_FORMS.put(name.replace("_", ""), form);
        REGISTERED_FORMS.put(name.replace(" ", "_"), form);
        REGISTERED_FORMS.put(name.replace("_", " "), form);
    }

    public static void update(JsonObject json) {
        setForm(JsonRead.string(json, "target"), JsonRead.string(json, "pathway"), JsonRead.bool(json, "active"));
    }

    public static void setForm(String playerUuid, String pathway, boolean active) {
        if (active && !pathway.isEmpty()) {
            TRANSFORMED.put(playerUuid, pathway.toLowerCase(Locale.ROOT));
        } else {
            TRANSFORMED.remove(playerUuid);
        }
    }

    public static String getForm(String playerUuid) {
        return TRANSFORMED.get(playerUuid);
    }

    public static MythicalCreatureForm getRegisteredForm(String pathway) {
        return pathway == null ? null : REGISTERED_FORMS.get(pathway.toLowerCase());
    }

    /**
     * Deduped by {@link PartialFormSpec#layer()} identity: {@link #register(MythicalCreatureForm)}
     * stores each form under several normalized key variants.
     */
    public static Map<ModelLayerLocation, PartialFormSpec> getPartialForms() {
        Map<ModelLayerLocation, PartialFormSpec> result = new HashMap<>();
        for (MythicalCreatureForm form : new HashSet<>(REGISTERED_FORMS.values())) {
            PartialFormSpec spec = form.partialForm();
            if (spec != null) {
                result.put(spec.layer(), spec);
            }
        }
        return result;
    }

    public static List<String> getRegisteredPathwayNames() {
        return REGISTERED_FORMS.values().stream()
                .map(MythicalCreatureForm::getPathwayName)
                .distinct()
                .sorted()
                .toList();
    }

    /** Drops every tracked transformation; called on disconnect. */
    public static void clearAll() {
        TRANSFORMED.clear();
    }

    private MythicalFormManager() {
    }

    public static void renderFormSubmit(String pathway, AvatarRenderState state, PoseStack.Pose pose, VertexConsumer consumer) {
        MythicalCreatureForm form = REGISTERED_FORMS.get(pathway.toLowerCase());
        if (form != null) {
            form.render(state, pose, consumer);
        }
    }
}
