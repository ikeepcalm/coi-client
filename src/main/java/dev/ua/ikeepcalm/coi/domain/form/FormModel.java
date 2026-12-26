package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * One mythical creature, baked from {@code assets/coi-client/forms/<id>.json}. Those files and their textures are written
 * by {@code tools/forms}; never edit them by hand.
 *
 * <p>One instance serves every player in that form and submission is deferred, so {@link #setupAnim} may read nothing but
 * the render state it is given.
 */
public class FormModel extends JsonModel {

    private static final float GROW_TICKS = 12;
    private static final float PLAYER_HEIGHT = 1.8F;

    private record Look(ModelPart part, float share) {
    }

    /** {@code joints}: from the root down to the bone the item sits in. */
    private record Hand(List<ModelPart> joints, float size) {
    }

    private final Map<HumanoidArm, Hand> hands = new EnumMap<>(HumanoidArm.class);
    private final List<Look> looks = new ArrayList<>();
    private final float scale;
    private final float walkTime;
    private final float nameTagHeight;

    private FormModel(String id, JsonObject json) {
        super("forms", id, json);
        scale = json.get("scale").getAsFloat();
        nameTagHeight = json.get("tag").getAsFloat();
        // walkAnimationPos grows by 4 for every block walked
        walkTime = moves.containsKey("walk") ? 5 * moves.get("walk").seconds() / json.get("stride").getAsFloat() : 0;

        Map<String, List<ModelPart>> joints = joints(json);
        json.getAsJsonObject("look").asMap().forEach((bone, share) ->
                looks.add(new Look(joints.get(bone).getLast(), share.getAsFloat())));
        json.getAsJsonObject("items").asMap().forEach((side, item) -> hands.put(
                side.equals("left") ? HumanoidArm.LEFT : HumanoidArm.RIGHT,
                new Hand(joints.get(item.getAsJsonObject().get("bone").getAsString()),
                        item.getAsJsonObject().get("size").getAsFloat())));
    }

    static FormModel load(String id) {
        return new FormModel(id, read("forms", id));
    }

    private Map<String, List<ModelPart>> joints(JsonObject json) {
        Map<String, List<ModelPart>> joints = new HashMap<>();
        for (JsonElement element : json.getAsJsonArray("bones")) {
            JsonObject bone = element.getAsJsonObject();
            String name = bone.get("name").getAsString();
            List<ModelPart> chain = new ArrayList<>(bone.has("parent")
                    ? joints.get(bone.get("parent").getAsString()) : List.of(root()));
            chain.add(chain.getLast().getChild(name));
            joints.put(name, chain);
        }
        return joints;
    }

    public float nameTagHeight() {
        return nameTagHeight;
    }

    /** The scale at which it is as high as a player. */
    public float playerSize() {
        return PLAYER_HEIGHT / nameTagHeight;
    }

    @Override
    public void setupAnim(AvatarRenderState state) {
        super.setupAnim(state);
        FormView view = ((AvatarRenderStateAccessor) state).coi$getForm();
        if (view == null) return;
        long now = (long) (state.ageInTicks * 50);
        play("idle", now, 1);
        play("air", now, view.air());
        if (moves.containsKey("walk")) {
            moves.get("walk").keys().applyWalk(state.walkAnimationPos, state.walkAnimationSpeed * (1 - view.air()), walkTime, 1);
        }
        if (state.swingAnimation > 0) play("attack", at("attack", state.swingAnimation), 1);
        if (moves.containsKey("appear") && view.shown() < moves.get("appear").seconds() * 20) {
            play("appear", (long) (view.shown() * 50), 1);
        }
        for (Look look : looks) {
            look.part().xRot += state.xRot * Mth.DEG_TO_RAD * look.share();
            look.part().yRot += state.yRot * Mth.DEG_TO_RAD * look.share();
        }
    }

    private long at(String move, float share) {
        return moves.containsKey(move) ? (long) (share * moves.get(move).seconds() * 1000) : 0;
    }

    /** Draws the creature where the pose stack has its player's feet. */
    public void submit(AvatarRenderState state, FormView view, PoseStack poseStack, SubmitNodeCollector collector) {
        poseStack.pushPose();
        // the renderer sinks a sneaking player by two pixels, which vanilla's own pose makes up for
        if (state.isCrouching) poseStack.translate(0, state.scale / 8, 0);
        poseStack.rotate(Axis.YP.rotationDegrees(180 - state.bodyRot));
        if (state.deathTime > 0) {
            poseStack.rotate(Axis.ZP.rotationDegrees(90 * Math.min(1, Mth.sqrt((state.deathTime - 1) / 20 * 1.6F))));
        }
        float size = scale * state.scale * grown(view.shown());
        poseStack.scale(-size, -size, size);
        poseStack.translate(0, -1.501F, 0);

        int overlay = LivingEntityRenderer.getOverlayCoords(state, 0);
        submitLayers(overlay, state, poseStack, collector);

        setupAnim(state);
        submitItem(HumanoidArm.RIGHT, state.rightHandItemState, state, poseStack, collector);
        submitItem(HumanoidArm.LEFT, state.leftHandItemState, state, poseStack, collector);
        poseStack.popPose();
    }

    private static float grown(float ticks) {
        if (ticks >= GROW_TICKS) return 1;
        float left = 1 - Math.max(0, ticks) / GROW_TICKS;
        return 1 - .7F * left * left * left;
    }

    private void submitItem(HumanoidArm arm, ItemStackRenderState item, AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        Hand hand = hands.get(arm);
        if (hand == null || item.isEmpty()) return;
        poseStack.pushPose();
        for (ModelPart joint : hand.joints()) joint.translateAndRotate(poseStack);
        poseStack.rotate(Axis.XP.rotationDegrees(-90));
        poseStack.rotate(Axis.YP.rotationDegrees(180));
        poseStack.scale(hand.size(), hand.size(), hand.size());
        item.submit(poseStack, collector, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
        poseStack.popPose();
    }
}
