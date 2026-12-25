package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.animation.AnimationChannel;
import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.animation.Keyframe;
import net.minecraft.client.animation.KeyframeAnimation;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import org.joml.Vector3f;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * One mythical creature, baked from {@code assets/coi-client/forms/<id>.json}. Those files and their textures are written
 * by {@code tools/forms}; never edit them by hand.
 *
 * <p>One instance serves every player in that form and submission is deferred, so {@link #setupAnim} may read nothing but
 * the render state it is given.
 */
public class FormModel extends Model<AvatarRenderState> {

    private static final float GROW_TICKS = 12;
    private static final float PLAYER_HEIGHT = 1.8F;

    /** Names as seen from outside the upright creature; Minecraft's model space has y pointing down. */
    private static final Map<String, Direction> SIDES = Map.of("top", Direction.DOWN, "bottom", Direction.UP, "front",
            Direction.NORTH, "back", Direction.SOUTH, "right", Direction.WEST, "left", Direction.EAST);

    private record Look(ModelPart part, float share) {
    }

    /** {@code joints}: from the root down to the bone the item sits in. */
    private record Hand(List<ModelPart> joints, float size) {
    }

    private record Move(KeyframeAnimation keys, float seconds) {
    }

    private final Map<String, RenderType> layers = new HashMap<>();
    private final Map<String, Move> moves = new HashMap<>();
    private final Map<HumanoidArm, Hand> hands = new EnumMap<>(HumanoidArm.class);
    private final List<Look> looks = new ArrayList<>();
    private final float scale;
    private final float walkTime;
    private final float nameTagHeight;

    private FormModel(String id, JsonObject json) {
        super(bake(json), RenderTypes::entityCutout);
        scale = json.get("scale").getAsFloat();
        nameTagHeight = json.get("tag").getAsFloat();
        for (JsonElement layer : json.getAsJsonArray("layers")) {
            String name = layer.getAsString();
            Identifier texture = Identifier.fromNamespaceAndPath("coi-client",
                    "textures/entity/forms/" + id + (name.equals("solid") ? "" : "_" + name) + ".png");
            layers.put(name, switch (name) {
                case "glow" -> RenderTypes.eyes(texture);
                case "veil" -> RenderTypes.entityTranslucent(texture);
                default -> RenderTypes.entityCutout(texture);
            });
        }
        json.getAsJsonObject("animations").asMap().forEach((name, animation) ->
                moves.put(name, move(animation.getAsJsonObject())));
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
        try (Reader reader = new InputStreamReader(
                FormModel.class.getResourceAsStream("/assets/coi-client/forms/" + id + ".json"), StandardCharsets.UTF_8)) {
            return new FormModel(id, JsonParser.parseReader(reader).getAsJsonObject());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static ModelPart bake(JsonObject json) {
        MeshDefinition mesh = new MeshDefinition();
        Map<String, PartDefinition> parts = new HashMap<>();
        for (JsonElement element : json.getAsJsonArray("bones")) {
            JsonObject bone = element.getAsJsonObject();
            CubeListBuilder cubes = CubeListBuilder.create();
            for (JsonElement cube : bone.getAsJsonArray("cubes")) addCube(cubes, cube.getAsJsonArray());
            JsonArray at = bone.getAsJsonArray("at");
            JsonArray turn = bone.getAsJsonArray("turn");
            PartDefinition parent = bone.has("parent") ? parts.get(bone.get("parent").getAsString()) : mesh.getRoot();
            String name = bone.get("name").getAsString();
            parts.put(name, parent.addOrReplaceChild(name, cubes, PartPose.offsetAndRotation(number(at, 0), number(at, 1),
                    number(at, 2), number(turn, 0), number(turn, 1), number(turn, 2))));
        }
        JsonArray size = json.getAsJsonArray("texture");
        return LayerDefinition.create(mesh, size.get(0).getAsInt(), size.get(1).getAsInt()).bakeRoot();
    }

    /** {@code [x, y, z, width, height, depth, u, v, grow]} and, when not all six sides are drawn, their names. */
    private static void addCube(CubeListBuilder cubes, JsonArray cube) {
        cubes.texOffs(cube.get(6).getAsInt(), cube.get(7).getAsInt());
        float x = number(cube, 0), y = number(cube, 1), z = number(cube, 2);
        float width = number(cube, 3), height = number(cube, 4), depth = number(cube, 5);
        if (cube.size() < 10) {
            cubes.addBox(x, y, z, width, height, depth, new CubeDeformation(number(cube, 8)));
            return;
        }
        Set<Direction> sides = EnumSet.noneOf(Direction.class);
        for (String side : cube.get(9).getAsString().split(" ")) sides.add(SIDES.get(side));
        cubes.addBox(x, y, z, width, height, depth, sides);
    }

    private Move move(JsonObject json) {
        float seconds = json.get("length").getAsFloat();
        AnimationDefinition.Builder animation = AnimationDefinition.Builder.withLength(seconds);
        if (json.get("loop").getAsBoolean()) animation.looping();
        json.getAsJsonObject("bones").asMap().forEach((bone, tracks) ->
                tracks.getAsJsonObject().asMap().forEach((kind, rows) -> animation.addAnimation(bone, new AnimationChannel(
                        switch (kind) {
                            case "move" -> AnimationChannel.Targets.POSITION;
                            case "size" -> AnimationChannel.Targets.SCALE;
                            default -> AnimationChannel.Targets.ROTATION;
                        }, keyframes(rows.getAsJsonArray())))));
        return new Move(animation.build().bake(root()), seconds);
    }

    private static Keyframe[] keyframes(JsonArray rows) {
        Keyframe[] frames = new Keyframe[rows.size()];
        for (int i = 0; i < frames.length; i++) {
            JsonArray row = rows.get(i).getAsJsonArray();
            frames[i] = new Keyframe(number(row, 0), new Vector3f(number(row, 1), number(row, 2), number(row, 3)),
                    AnimationChannel.Interpolations.CATMULLROM);
        }
        return frames;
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

    private static float number(JsonArray array, int index) {
        return array.get(index).getAsFloat();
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

    private void play(String move, long millis, float weight) {
        if (weight > 0 && moves.containsKey(move)) moves.get(move).keys().apply(millis, weight);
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
        submitLayer("solid", 0, state.lightCoords, overlay, state, poseStack, collector);
        submitLayer("glow", 1, state.lightCoords, OverlayTexture.NO_OVERLAY, state, poseStack, collector);
        submitLayer("veil", 2, state.lightCoords, overlay, state, poseStack, collector);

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

    private void submitLayer(String layer, int order, int light, int overlay, AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        RenderType type = layers.get(layer);
        if (type == null) return;
        collector.order(order).submitModel(this, state, poseStack, type, light, overlay, -1, null,
                layer.equals("glow") ? 0 : state.outlineColor);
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
