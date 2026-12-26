package dev.ua.ikeepcalm.coi.domain.appearance;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.jspecify.annotations.NonNull;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Attached to every player renderer by {@code AvatarRendererMixin}.
 */
public class AppearanceTraitLayer extends RenderLayer<AvatarRenderState, PlayerModel> {

    /** The models of {@code tools/forms/traits.py}. */
    public static final List<String> MODELS = List.of("red_hair", "blue_hair", "silver_hair", "black_hair", "long_black_hair", "long_brown_hair",
            "horns", "mushroom", "moon_traits", "corrosive_claws", "mother_traits", "abyss_flames", "gorgon_snakes", "wolf_traits",
            "death_feathers", "door_stars", "emperor_crown", "time_worm", "fool_tentacles", "fortune_wheel", "giant_eye", "hanged_flesh",
            "hermit_eyes", "brass_plates", "civilisation_scroll", "calamity_flames", "sun_feathers", "book_eyes", "tyrant_tentacles",
            "dragon_scales", "mummy_bandages");

    /** Snakes grow where the ears and the hair were. */
    private static final String SNAKES = "gorgon_snakes";
    private static final Set<String> UNDER_SNAKES = Set.of("demoness_ears", "black_hair", "long_black_hair", "long_brown_hair",
            "red_hair", "blue_hair", "silver_hair");

    private final Map<String, TraitModel> models = new HashMap<>();
    private final SkinTraits skinTraits = new SkinTraits();

    public AppearanceTraitLayer(RenderLayerParent<AvatarRenderState, PlayerModel> renderer) {
        super(renderer);
        MODELS.forEach(id -> models.put(id, new TraitModel(id, renderer.getModel())));
    }

    @Override
    public void submit(@NonNull PoseStack poseStack, @NonNull SubmitNodeCollector collector, int light, @NonNull AvatarRenderState state, float yRot, float xRot) {
        String playerUuid = ((AvatarRenderStateAccessor) state).coi$getPlayerUuid();
        if (playerUuid == null || state.isInvisible) return;

        Set<String> traits = AppearanceState.traits(playerUuid);
        for (String trait : traits) {
            if (traits.contains(SNAKES) && UNDER_SNAKES.contains(trait)) continue;
            TraitModel model = models.get(trait);
            if (model != null) model.submit(state, poseStack, collector);
            else skinTraits.submit(trait, poseStack, collector, state, getParentModel());
        }
    }
}
