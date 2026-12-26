package dev.ua.ikeepcalm.coi.gametest;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.network.payload.JsonPayload;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.client.CameraType;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Every mythical creature on a mannequin in the real client: all of them in one picture, and for the pathways named in the
 * environment variable {@code COI_FORMS} (comma separated, or {@code all}) two close ups by day and one at night.
 */
public class FormGallery implements FabricClientGameTest {

    private static final int GROUND = -60;

    private ClientGameTestContext context;
    private TestSingleplayerContext world;

    @Override
    public void runTest(ClientGameTestContext context) {
        this.context = context;
        List<String> forms = MythicalFormManager.getRegisteredPathwayNames().stream()
                .filter(id -> getClass().getResource("/assets/coi-client/forms/" + id + ".json") != null).toList();
        try (TestSingleplayerContext created = context.worldBuilder().create()) {
            world = created;
            context.waitTicks(60);
            command("gamemode spectator @a");
            command("time set 5000");
            context.runOnClient(client -> client.options.fov().set(50));
            context.getInput().pressKey(InputConstants.KEY_F1);
            traits();
            lineUp(forms);
            String asked = System.getenv().getOrDefault("COI_FORMS", "");
            for (String form : forms) {
                if (asked.equals("all") || List.of(asked.split(",")).contains(form)) closeUp(form);
            }
            context.getInput().pressKey(InputConstants.KEY_F1);
        }
        context.restoreDefaultGameOptions();
    }

    private void lineUp(List<String> forms) {
        for (int i = 0; i < forms.size(); i++) {
            int row = i / 8;
            stand(forms.get(i), (i % 8 - 3.5) * 6 + row % 2 * 3, row * 7, 180, "");
        }
        shoot("forms_all", 0, 7, -24, 0, 12);
        command("kill @e[type=mannequin]");
    }

    private void closeUp(String form) {
        stand(form, -4, 0, 172, "minecraft:diamond_sword");
        stand(form, 4, 0, 325, "");
        shoot("form_" + form, 0, 2.2, -9, 0, 0);
        command("time set 18000");
        shoot("form_" + form + "_night", -4, 2.5, -8, 0, 0);
        command("time set 5000");
        command("kill @e[type=mannequin]");
        walk(form);
    }

    /** The player themselves, walking and then in the air: the only body here that moves. */
    private void walk(String form) {
        command("gamemode creative @a");
        command("tp @p 0 " + GROUND + " 0 0 0");
        String self = context.computeOnClient(client -> client.player.getUUID().toString());
        send(self, form, true);
        context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        context.waitTicks(25);
        context.getInput().holdKeyFor(options -> options.keyUp, 12);
        picture("form_" + form + "_walk");
        command("tp @p 0 " + (GROUND + 12) + " 0 0 0");
        context.waitTicks(10);
        picture("form_" + form + "_air");
        context.waitTicks(10);
        send(self, form, false);
        context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
        command("gamemode spectator @a");
    }

    /** What each pathway wears at Sequence 4, from the front and from behind. */
    private void traits() {
        List<List<String>> worn = List.of(List.of("fool_tentacles"), List.of("time_worm"), List.of("door_stars"), List.of("dragon_scales"),
                List.of("sun_feathers"), List.of("blue_hair", "tyrant_tentacles"), List.of("book_eyes"), List.of("hanged_flesh"),
                List.of("long_black_hair", "wolf_traits"), List.of("death_feathers"), List.of("giant_eye"),
                List.of("female_traits", "demoness_ears", "gorgon_snakes"), List.of("red_hair", "calamity_flames"), List.of("hermit_eyes"),
                List.of("civilisation_scroll"), List.of("silver_hair", "fortune_wheel"), List.of("long_brown_hair", "mushroom", "mother_traits"),
                List.of("black_hair", "moon_traits", "corrosive_claws"), List.of("horns", "abyss_flames"), List.of("mummy_bandages"),
                List.of("emperor_crown"), List.of("brass_plates"));
        for (int first = 0; first < worn.size(); first += 6) {
            List<List<String>> group = worn.subList(first, Math.min(first + 6, worn.size()));
            for (int i = 0; i < group.size(); i++) {
                for (int row = 0; row < 2; row++) {
                    String id = summon((i - 2.5) * 2, row * 4, row == 0 ? 180 : 0, "");
                    JsonObject json = new JsonObject();
                    json.addProperty("owner", id);
                    JsonArray traits = new JsonArray();
                    group.get(i).forEach(traits::add);
                    json.add("traits", traits);
                    send("appearance", json);
                }
            }
            shoot("traits_" + first / 6 + "_front", 0, 1.6, -6.5, 0, 0);
            shoot("traits_" + first / 6 + "_back", 0, 1.6, -2.5, 0, 0);
            command("kill @e[type=mannequin]");
        }
    }

    private void stand(String form, double x, double z, int yaw, String held) {
        send(summon(x, z, yaw, held), form, true);
    }

    private String summon(double x, double z, int yaw, String held) {
        UUID id = UUID.randomUUID();
        List<String> ints = new ArrayList<>();
        for (long half : new long[]{id.getMostSignificantBits(), id.getLeastSignificantBits()}) {
            ints.add(String.valueOf((int) (half >> 32)));
            ints.add(String.valueOf((int) half));
        }
        command("summon minecraft:mannequin " + x + " " + GROUND + " " + z + " {UUID:[I;" + String.join(",", ints)
                + "],Rotation:[" + yaw + "f,0f],hide_description:1b"
                + (held.isEmpty() ? "" : ",equipment:{mainhand:{id:\"" + held + "\"}}") + "}");
        return id.toString();
    }

    private void shoot(String name, double x, double height, double z, int yaw, int pitch) {
        command("tp @p " + x + " " + (GROUND + height - 1.6) + " " + z + " " + yaw + " " + pitch);
        context.waitTicks(30);
        picture(name);
    }

    private void picture(String name) {
        context.takeScreenshot(TestScreenshotOptions.of(name).withSize(1600, 900));
    }

    private void send(String target, String pathway, boolean active) {
        JsonObject json = new JsonObject();
        json.addProperty("target", target);
        json.addProperty("pathway", pathway);
        json.addProperty("complete", true);
        json.addProperty("active", active);
        send("mythical", json);
    }

    private void send(String channel, JsonObject json) {
        world.getServer().runOnServer(server -> ServerPlayNetworking.send(server.getPlayerList().getPlayers().getFirst(),
                new JsonPayload(JsonPayload.channel(channel), json.toString())));
    }

    private void command(String line) {
        world.getServer().runCommand(line);
    }
}
