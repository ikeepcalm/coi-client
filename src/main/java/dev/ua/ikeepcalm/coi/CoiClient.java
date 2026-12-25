package dev.ua.ikeepcalm.coi;

import dev.ua.ikeepcalm.coi.config.ClientStateStore;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.PassiveSwitches;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.beyonder.model.BeyonderState;
import dev.ua.ikeepcalm.coi.domain.form.FormModelLayers;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.network.ServerCapabilities;
import dev.ua.ikeepcalm.coi.ui.IconModels;
import dev.ua.ikeepcalm.coi.util.hooks.DiscordPresenceManager;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.resource.v1.ResourceLoader;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;

/**
 * The mod's client entry point: load what is on disk, register what draws and what listens,
 * wire the two connection events. It holds no state of its own.
 */
public class CoiClient implements ClientModInitializer {

    private static void registerConnectionEvents() {
        ClientPlayConnectionEvents.JOIN.register((handler, sender, client) -> {
            CoiNetworking.sendHello();
            CoiNetworking.requestAbilitiesFromServer();
            var server = client.getCurrentServer();
            DiscordPresenceManager.onServerJoin(
                    server != null ? server.name : "Singleplayer",
                    server != null ? server.ip : null
            );
        });

        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            resetServerState();
            DiscordPresenceManager.onDisconnect();
        });
    }

    /**
     * Deliberately exhaustive rather than clever: a holder missing from this list is the bug
     * that shows the previous server's state on the next one.
     */
    public static void resetServerState() {
        // The title screen holds a grudge; a server that sent no identity must not wipe it
        if (BeyonderState.hasIdentity()) {
            ClientStateStore.setLastMadness(BeyonderState.getMadness());
            ClientStateStore.setLastPathway(BeyonderState.getPathway());
        }
        BeyonderState.reset();
        AppearanceState.reset();
        ServerCapabilities.reset();
        AbilityRegistry.reset();
        PassiveSwitches.reset();
        IconModels.clearCache();
        MythicalFormManager.clearAll();
    }

    /**
     * The mod's one client-tick subscription, so the order is readable in one place.
     */
    private static void registerTickHandler() {
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            DiscordPresenceManager.tick();

            if (client.player == null) return;

            CoiKeyBindings.tickKeys(client);
            PassiveSwitches.tick(System.currentTimeMillis(), CoiNetworking::switchPassive);
        });
    }

    @Override
    public void onInitializeClient() {
        ModConfig.load();
        ClientStateStore.load();
        AbilityBindings.load(FabricLoader.getInstance().getConfigDir().resolve("coi_abilities.json"));
        CoiNetworking.registerPayloads();
        CoiKeyBindings.registerKeybindings();
        registerTickHandler();
        FormModelLayers.register();
        registerConnectionEvents();

        ClientLifecycleEvents.CLIENT_STOPPING.register(client -> DiscordPresenceManager.shutdown());

        ResourceLoader.get(PackType.CLIENT_RESOURCES).registerReloadListener(
                Identifier.fromNamespaceAndPath("coi-client", "icon_models"),
                (ResourceManagerReloadListener) _ -> IconModels.clearCache());
    }
}
