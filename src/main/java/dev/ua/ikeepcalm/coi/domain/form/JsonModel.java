package dev.ua.ikeepcalm.coi.domain.form;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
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
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import org.joml.Vector3f;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/** A model of {@code tools/forms}: up to three texture layers and named animations. Only Minecraft's own player pose is added to it. */
public abstract class JsonModel extends Model<AvatarRenderState> {

    /** Names as seen from outside the upright creature; Minecraft's model space has y pointing down. */
    private static final Map<String, Direction> SIDES = Map.of("top", Direction.DOWN, "bottom", Direction.UP, "front",
            Direction.NORTH, "back", Direction.SOUTH, "right", Direction.WEST, "left", Direction.EAST);

    protected record Move(KeyframeAnimation keys, float seconds) {
    }

    protected final Map<String, RenderType> layers = new HashMap<>();
    protected final Map<String, Move> moves = new HashMap<>();
    protected JsonModel(String folder, String id, JsonObject json) {
        super(bake(json), RenderTypes::entityCutout);
        for (JsonElement layer : json.getAsJsonArray("layers")) {
            String name = layer.getAsString();
            Identifier texture = Identifier.fromNamespaceAndPath("coi-client",
                    "textures/entity/" + folder + "/" + id + (name.equals("solid") ? "" : "_" + name) + ".png");
            layers.put(name, switch (name) {
                case "glow" -> RenderTypes.eyes(texture);
                case "veil" -> RenderTypes.entityTranslucent(texture);
                default -> RenderTypes.entityCutout(texture);
            });
        }
        json.getAsJsonObject("animations").asMap().forEach((name, animation) ->
                moves.put(name, move(animation.getAsJsonObject())));
    }

    protected static JsonObject read(String folder, String id) {
        try (Reader reader = new InputStreamReader(
                JsonModel.class.getResourceAsStream("/assets/coi-client/" + folder + "/" + id + ".json"), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(reader).getAsJsonObject();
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

    protected static float number(JsonArray array, int index) {
        return array.get(index).getAsFloat();
    }

    protected void play(String move, long millis, float weight) {
        if (weight > 0 && moves.containsKey(move)) moves.get(move).keys().apply(millis, weight);
    }

    protected void submitLayers(int overlay, AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        submitLayer("solid", 0, state.lightCoords, overlay, state, poseStack, collector);
        submitLayer("glow", 1, state.lightCoords, OverlayTexture.NO_OVERLAY, state, poseStack, collector);
        submitLayer("veil", 2, state.lightCoords, overlay, state, poseStack, collector);
    }

    private void submitLayer(String layer, int order, int light, int overlay, AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        RenderType type = layers.get(layer);
        if (type == null) return;
        collector.order(order).submitModel(this, state, poseStack, type, light, overlay, -1, null,
                layer.equals("glow") ? 0 : state.outlineColor);
    }
}
