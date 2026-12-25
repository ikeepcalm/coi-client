package dev.ua.ikeepcalm.coi.network;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.ua.ikeepcalm.coi.CoiClient;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.beyonder.model.BeyonderState;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.network.payload.JsonPayload;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.JsonRead;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

import java.util.List;
import java.util.function.Consumer;

public class CoiNetworking {

    public static final CustomPacketPayload.Type<JsonPayload> USE = JsonPayload.channel("use");
    public static final CustomPacketPayload.Type<JsonPayload> REQUEST = JsonPayload.channel("request");
    public static final CustomPacketPayload.Type<JsonPayload> HELLO = JsonPayload.channel("hello");

    private CoiNetworking() {
    }

    public static void registerPayloads() {
        for (var channel : List.of(USE, REQUEST, HELLO)) {
            PayloadTypeRegistry.serverboundPlay().register(channel, JsonPayload.codec(channel));
        }
        receive("abilities", json -> {
            AbilityRegistry.handleAbilities(json);
            AbilityBindings.tellAboutDroppedBindings();
        });
        receive("cooldown", AbilityRegistry::handleCooldown);
        receive("state", AbilityRegistry::handleState);
        receive("conditions", BeyonderState::update);
        receive("appearance", AppearanceState::update);
        receive("mythical", MythicalFormManager::update);
        receive("server", CoiNetworking::handleServer);
    }

    private static void receive(String path, Consumer<JsonObject> handler) {
        var channel = JsonPayload.channel(path);
        PayloadTypeRegistry.clientboundPlay().register(channel, JsonPayload.codec(channel));
        // Payloads arrive on netty; the state they change is read by the renderer
        ClientPlayNetworking.registerGlobalReceiver(channel, (payload, context) -> context.client().execute(() -> {
            try {
                handler.accept(JsonParser.parseString(payload.getJson()).getAsJsonObject());
            } catch (RuntimeException e) {
                CoiLog.LOG.warn("Malformed {} payload: {}", path, payload.getJson(), e);
            }
        }));
    }

    // A proxy switch that keeps the world fires no JOIN, so the new server asks for a hello instead
    private static void handleServer(JsonObject json) {
        if (JsonRead.bool(json, "greet")) {
            CoiClient.resetServerState();
            sendHello();
        } else {
            ServerCapabilities.handle(json);
            requestAbilitiesFromServer();
        }
    }

    /** Always sent before the first ability request, so the server knows what to feed. */
    public static void sendHello() {
        if (Minecraft.getInstance().player == null) return;
        ClientPlayNetworking.send(new JsonPayload(HELLO, ClientFeatures.helloJson()));
    }

    public static void switchPassive(String key, boolean active) {
        if (!ClientPlayNetworking.canSend(USE)) return;
        JsonObject use = new JsonObject();
        use.addProperty("key", key);
        use.addProperty("active", active);
        ClientPlayNetworking.send(new JsonPayload(USE, use.toString()));
    }

    public static void requestAbilitiesFromServer() {
        if (Minecraft.getInstance().player != null && ClientPlayNetworking.canSend(REQUEST)) {
            ClientPlayNetworking.send(new JsonPayload(REQUEST, "{}"));
        }
    }
}
