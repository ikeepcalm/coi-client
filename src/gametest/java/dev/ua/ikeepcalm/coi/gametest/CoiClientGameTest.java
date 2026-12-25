package dev.ua.ikeepcalm.coi.gametest;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.ua.ikeepcalm.coi.config.AbilityConfig;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.beyonder.model.BeyonderState;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.domain.gesture.GestureType;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.network.payload.JsonPayload;
import dev.ua.ikeepcalm.coi.screen.GestureScreen;
import dev.ua.ikeepcalm.coi.screen.ability.AbilityBindingScreen;
import dev.ua.ikeepcalm.coi.screen.ability.AbilityWheelScreen;
import dev.ua.ikeepcalm.coi.screen.debug.AppearanceDebugScreen;
import dev.ua.ikeepcalm.coi.screen.settings.HudSettingsScreen;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.CameraType;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.input.MouseButtonInfo;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

import org.spongepowered.asm.mixin.MixinEnvironment;

import java.nio.file.Files;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Plays the plugin's side of protocol 3 from the integrated server. */
public class CoiClientGameTest implements FabricClientGameTest {

    private static final String RADIANCE = "sun:radiance";
    private static final String FLARE = "sun:solar-flare";

    private final List<String> received = new CopyOnWriteArrayList<>();
    private ClientGameTestContext context;
    private TestSingleplayerContext world;

    @Override
    public void runTest(ClientGameTestContext context) {
        if (System.getenv("COI_FORMS") != null) return; // only the gallery was asked for
        this.context = context;
        record(CoiNetworking.HELLO, "hello");
        record(CoiNetworking.REQUEST, "request");
        record(CoiNetworking.USE, "use");

        context.waitForScreen(TitleScreen.class);
        context.waitTicks(60);
        context.takeScreenshot("title");
        // A mixin only applies when its target loads; this loads all of them
        context.runOnClient(client -> MixinEnvironment.getCurrentEnvironment().audit());
        context.setScreen(() -> new JoinMultiplayerScreen(new TitleScreen()));
        context.waitTicks(20);
        context.takeScreenshot("servers");
        context.setScreen(TitleScreen::new);

        try (TestSingleplayerContext created = context.worldBuilder().create()) {
            world = created;
            context.waitTicks(100);
            handshake();
            bindings();
            casting();
            screens();
            body();
            greet();
        }
    }

    private void record(CustomPacketPayload.Type<JsonPayload> channel, String name) {
        ServerPlayNetworking.registerGlobalReceiver(channel,
                (payload, server) -> received.add(name + " " + payload.getJson()));
    }

    private void handshake() {
        JsonObject hello = last("hello");
        check(hello.get("protocol").getAsInt() == 3 && !hello.get("calm").getAsBoolean(), "hello " + hello);

        received.clear();
        send("server", "{\"pluginVersion\":\"test\",\"protocol\":3,\"features\":[\"ability_meta\",\"ability_state\",\"ability_categories\"]}");
        last("request");

        send("abilities", abilities());
        send("conditions", "{\"madness\":30.5,\"permanentMadness\":5,\"pathway\":\"Sun\",\"sequence\":4}");
        send("state", "{\"key\":\"" + RADIANCE + "\",\"active\":true}");
        send("state", "{\"gcdTicks\":200}");
        send("cooldown", "{\"key\":\"" + FLARE + "\",\"ticks\":600}");
        context.runOnClient(client -> {
            check(AbilityRegistry.getAbilities().size() == 30, "abilities " + AbilityRegistry.getAbilities().size());
            AbilityInfo radiance = AbilityRegistry.getAbilityInfo(RADIANCE);
            check(radiance.active() && radiance.toggleable(), "passive state");
            check("sun".equals(radiance.pathway()) && radiance.sequence() == 9, "entry pathway and sequence");
            check(AbilityRegistry.cooldownRemainingMillis(FLARE) > 20_000, "cooldown");
            check(AbilityRegistry.gcdRemainingMillis() > 0, "gcd");
            check("noon".equals(AbilityCategories.selected("sun:sun-halo")), "selected mode");
            check("sun".equals(BeyonderState.getPathway()) && BeyonderState.getSequence() == 4, "conditions");
        });
        send("conditions", "{\"madness\":30.5}");
        context.runOnClient(client -> check(!BeyonderState.hasIdentity(), "missing pathway means none"));
        send("conditions", "{\"pathway\":\"sun\",\"sequence\":4}");
    }

    private void bindings() {
        context.runOnClient(client -> {
            AbilityBindings.setBoundAbility(0, "sun-9-0 - Old Ability");
            AbilityBindings.load();
            check(AbilityBindings.getBoundAbility(0) == null, "old id dropped");
            check(Files.exists(FabricLoader.getInstance().getConfigDir().resolve(AbilityConfig.LEGACY_BACKUP)), "backup");

            bind(0, RADIANCE, "Radiance", AbilityInfo.ACTION_EXECUTE);
            bind(1, FLARE, "Solar Flare", AbilityInfo.ACTION_LEFT_CLICK);
            AbilityBindings.setBoundAbility(2, AbilityInfo.formatCategory("sun:sun-halo", "Sun Halo · Dawn", "dawn"));
            for (int i = 0; i < 6; i++) {
                AbilityInfo info = AbilityRegistry.getAbilityInfo(KEYS.get(i * 3));
                AbilityBindings.setWheelAbility(i, AbilityInfo.formatStored(info.abilityId(), info.englishName(), AbilityInfo.ACTION_EXECUTE));
            }
            AbilityBindings.setGestureAbility(GestureType.CIRCLE.ordinal(), AbilityInfo.formatStored(FLARE, "Solar Flare", AbilityInfo.ACTION_EXECUTE));
            AbilityBindings.setGestureAbility(GestureType.V.ordinal(), AbilityInfo.formatStored(RADIANCE, "Radiance", AbilityInfo.ACTION_EXECUTE));
        });

        send("abilities", "{\"abilities\":[]}");
        context.runOnClient(client -> check(AbilityBindings.getBoundAbility(0).startsWith(RADIANCE)
                && AbilityBindings.getWheelAbility(0) != null, "bindings survive an empty list"));
        send("abilities", abilities());
    }

    private static void bind(int slot, String key, String name, String action) {
        AbilityBindings.setBoundAbility(slot, AbilityInfo.formatStored(key, name, action));
    }

    private void casting() {
        send("state", "{\"key\":\"" + RADIANCE + "\",\"active\":true}");
        JsonObject passive = press(0);
        check(RADIANCE.equals(passive.get("key").getAsString()) && !passive.get("active").getAsBoolean(), "passive use " + passive);
        JsonObject left = press(1);
        check("left".equals(left.get("action").getAsString()), "left use " + left);
        JsonObject mode = press(2);
        check("dawn".equals(mode.get("category").getAsString()), "mode use " + mode);
    }

    private JsonObject press(int slot) {
        received.clear();
        context.getInput().holdKey(CoiKeyBindings.abilityKey(slot));
        context.waitTicks(3);
        context.getInput().releaseKey(CoiKeyBindings.abilityKey(slot));
        context.waitTicks(3);
        return last("use");
    }

    private void screens() {
        context.setScreen(() -> new AbilityBindingScreen(null));
        context.waitTicks(10);
        context.takeScreenshot("binding");
        // The first slot row, under the tabs and the banner
        context.runOnClient(client -> client.gui.screen().mouseClicked(
                new MouseButtonEvent(client.gui.screen().width / 2.0, 92, new MouseButtonInfo(1, 0)), false));
        context.waitTicks(5);
        context.takeScreenshot("picker");
        context.setScreen(() -> new HudSettingsScreen(null));
        context.waitTicks(5);
        context.takeScreenshot("settings");
        context.setScreen(() -> new AppearanceDebugScreen(null));
        context.waitTicks(5);
        context.takeScreenshot("preview");
        context.setScreen(() -> null);

        received.clear();
        context.getInput().holdKey(CoiKeyBindings.abilityWheel);
        context.waitForScreen(AbilityWheelScreen.class);
        double width = context.computeOnClient(client -> client.getWindow().getScreenWidth());
        double height = context.computeOnClient(client -> client.getWindow().getScreenHeight());
        // the top slot, one wheel radius above the centre
        context.getInput().setCursorPos(width / 2, height / 4);
        context.waitTicks(10);
        context.takeScreenshot("wheel");
        context.getInput().releaseKey(CoiKeyBindings.abilityWheel);
        context.waitTicks(5);
        check(RADIANCE.equals(last("use").get("key").getAsString()), "wheel cast");

        context.getInput().holdKey(CoiKeyBindings.gestureCast);
        context.waitForScreen(GestureScreen.class);
        context.waitTicks(3);
        for (int i = 0; i <= 24; i++) {
            double angle = i * Math.PI / 12 - Math.PI / 2;
            context.getInput().setCursorPos(width / 2 + Math.cos(angle) * 100, height / 2 + Math.sin(angle) * 100);
            context.waitTick();
        }
        context.runOnClient(client -> CoiLog.LOG.info("gesture cursor {} {} window {} {}", client.mouseHandler.getScaledXPos(client.getWindow()),
                client.mouseHandler.getScaledYPos(client.getWindow()), client.getWindow().getScreenWidth(), client.getWindow().getScreenHeight()));
        context.takeScreenshot("gesture");
        context.getInput().releaseKey(CoiKeyBindings.gestureCast);
        context.waitTicks(30);
    }

    private void body() {
        String uuid = context.computeOnClient(client -> client.player.getUUID().toString());
        context.runOnClient(client -> client.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        send("appearance", "{\"owner\":\"" + uuid + "\",\"traits\":[\"horns\",\"mushroom\",\"female_traits\",\"horns\"]}");
        context.runOnClient(client -> check(AppearanceState.hasTrait(uuid, "horns"), "traits with a duplicate"));
        context.waitTicks(10);
        context.takeScreenshot("traits");
        send("appearance", "{\"owner\":\"" + uuid + "\",\"traits\":[]}");
        send("mythical", "{\"target\":\"" + uuid + "\",\"pathway\":\"Sun\",\"complete\":true,\"active\":true}");
        context.runOnClient(client -> check("sun".equals(MythicalFormManager.getForm(uuid)), "mythical form"));
        context.waitTicks(10);
        context.takeScreenshot("mythical");
        send("mythical", "{\"target\":\"" + uuid + "\",\"pathway\":\"visionary\",\"complete\":true,\"active\":true}");
        context.waitTicks(10);
        context.takeScreenshot("mythical_partial");
        context.runOnClient(client -> client.options.setCameraType(CameraType.FIRST_PERSON));
    }

    private void greet() {
        received.clear();
        send("server", "{\"pluginVersion\":\"test\",\"protocol\":3,\"features\":[],\"greet\":true}");
        last("hello");
        context.runOnClient(client -> {
            check(AbilityRegistry.getAbilities().isEmpty() && !BeyonderState.hasIdentity(), "per-server state reset");
            check(client.player != null && MythicalFormManager.getForm(client.player.getUUID().toString()) == null, "forms reset");
            check(AbilityBindings.getBoundAbility(0) != null, "bindings survive a server switch");
        });
    }

    private void send(String channel, String json) {
        world.getServer().runOnServer(server -> ServerPlayNetworking.send(server.getPlayerList().getPlayers().getFirst(),
                new JsonPayload(JsonPayload.channel(channel), json)));
        context.waitTicks(3);
    }

    private JsonObject last(String channel) {
        context.waitTicks(3);
        String frame = received.stream().filter(line -> line.startsWith(channel + " ")).reduce((a, b) -> b)
                .orElseThrow(() -> new AssertionError("nothing on " + channel + ", got " + received));
        return JsonParser.parseString(frame.substring(channel.length() + 1)).getAsJsonObject();
    }

    private static void check(boolean condition, String what) {
        if (!condition) throw new AssertionError(what);
    }

    private static final List<String> KEYS = List.of(
            "sun:radiance", "sun:solar-flare", "sun:sun-halo", "sun:bard-song", "sun:light-of-courage",
            "sun:light-of-holiness", "sun:holy-water", "sun:sunlight", "sun:flaming-strike", "sun:purification",
            "sun:oath-of-holiness", "sun:notary", "sun:contract", "sun:warmth", "sun:priest-of-light",
            "sun:holy-light", "sun:summon-light", "sun:cleansing-flame", "sun:aura-of-light", "sun:unshadowed-spear",
            "sun:unshadowed-domain", "sun:judgement", "sun:sun-herald", "sun:light-wings", "sun:solar-barrier",
            "sun:dawn-blade", "sun:justice-mentor", "sun:sea-of-light", "sun:eclipse", "sun:second-sun");

    private static String abilities() {
        String[] categories = {"attack", "buffs", "control", "defence", "support", "mobility"};
        JsonArray entries = new JsonArray();
        for (int i = 0; i < KEYS.size(); i++) {
            String key = KEYS.get(i);
            String name = key.substring(4, 5).toUpperCase() + key.substring(5).replace('-', ' ');
            JsonObject entry = new JsonObject();
            entry.addProperty("key", key);
            entry.addProperty("name", name);
            entry.addProperty("englishName", name);
            entry.addProperty("category", categories[i % categories.length]);
            entry.addProperty("kind", i % 7 == 0 ? "passive" : i % 5 == 0 ? "activated" : "active");
            entry.addProperty("description", "Calls down " + name + " on the enemies of the Sun.");
            entry.addProperty("cost", 10 + i);
            entry.addProperty("cooldownSeconds", 5 + i);
            entry.addProperty("cooldownRemainingTicks", i == 4 ? 400 : 0);
            entry.addProperty("pathway", "Sun");
            entry.addProperty("sequence", 9 - i / 4);
            entry.addProperty("hasLeftClick", key.equals(FLARE));
            // radiance can be switched off, the other passives cannot
            entry.addProperty("toggleable", i == 0);
            entry.addProperty("active", i == 7);
            entry.addProperty("locked", i == 3);
            if (i == 3) entry.addProperty("lockedBy", "Sealed by a contract");
            entry.addProperty("blocked", i == 6);
            if (key.equals("sun:sun-halo")) {
                entry.add("castCategories", JsonParser.parseString(
                        "[{\"id\":\"dawn\",\"name\":\"Dawn\",\"cooldownSeconds\":8},{\"id\":\"noon\",\"name\":\"Noon\",\"cooldownSeconds\":20}]"));
                entry.addProperty("selectedCategory", "noon");
            }
            entries.add(entry);
        }
        JsonObject root = new JsonObject();
        root.add("abilities", entries);
        return root.toString();
    }
}
