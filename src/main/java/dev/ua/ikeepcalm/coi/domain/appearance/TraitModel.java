package dev.ua.ikeepcalm.coi.domain.appearance;

import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.ua.ikeepcalm.coi.domain.form.JsonModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;

import java.util.HashMap;
import java.util.Map;

/**
 * One bodily change, from {@code assets/coi-client/traits/<id>.json}, written by {@code tools/forms/traits.py}. Its root
 * bones are named after the player's limbs and follow them.
 */
public class TraitModel extends JsonModel {

    private final Map<ModelPart, ModelPart> limbs = new HashMap<>();
    private final PlayerModel body;

    TraitModel(String id, PlayerModel body) {
        this(id, read("traits", id), body);
    }

    private TraitModel(String id, JsonObject json, PlayerModel body) {
        super("traits", id, json);
        this.body = body;
        Map<String, ModelPart> parts = Map.of("head", body.head, "body", body.body, "right_arm", body.rightArm,
                "left_arm", body.leftArm, "right_leg", body.rightLeg, "left_leg", body.leftLeg);
        parts.forEach((name, limb) -> {
            if (root().hasChild(name)) limbs.put(root().getChild(name), limb);
        });
    }

    @Override
    public void setupAnim(AvatarRenderState state) {
        super.setupAnim(state);
        // drawn later than the player, whose model may by then have taken another one's pose
        body.setupAnim(state);
        limbs.forEach((own, limb) -> own.loadPose(limb.storePose()));
        play("idle", (long) (state.ageInTicks * 50), 1);
        play("walk", (long) (state.walkAnimationPos * 60), Math.min(1, state.walkAnimationSpeed));
    }

    void submit(AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        submitLayers(LivingEntityRenderer.getOverlayCoords(state, 0), state, poseStack, collector);
    }
}
