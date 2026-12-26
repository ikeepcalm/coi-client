package dev.ua.ikeepcalm.coi.domain.appearance;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.hair.Hair;
import dev.ua.ikeepcalm.coi.domain.hair.HairColour;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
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
    public static final List<String> MODELS = List.of("horns", "mushroom", "mother_traits", "long_black_hair", "long_brown_hair");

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
        HairColour colour = Hair.colour(playerUuid, traits);
        Identifier hair = colour == null ? null : Hair.texture(playerUuid, state.skin.body().texturePath(), colour, traits);
        if (hair != null) {
            // the skin itself is translucent, and a cutout would be drawn before it and vanish under it
            collector.order(1).submitModel(getParentModel(), state, poseStack, RenderTypes.entityTranslucent(hair), state.lightCoords,
                    LivingEntityRenderer.getOverlayCoords(state, 0), -1, null, 0);
        }
        for (String trait : traits) {
            // who marked no hair gets no long hair either
            if (hair == null && HairColour.isTrait(trait)) continue;
            TraitModel model = models.get(trait);
            if (model != null) model.submit(state, poseStack, collector);
            else skinTraits.submit(trait, poseStack, collector, state, getParentModel());
        }
    }
}
