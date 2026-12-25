package dev.ua.ikeepcalm.coi.network.payload;

import lombok.Data;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;
import org.jspecify.annotations.NonNull;

/** Every {@code coi-client} channel carries one JSON document. */
@Data
public class JsonPayload implements CustomPacketPayload {

    // The ability list; the plugin states the same cap
    private static final int MAX_LENGTH = 1_048_576;

    private final CustomPacketPayload.Type<JsonPayload> channel;
    private final String json;

    public static CustomPacketPayload.Type<JsonPayload> channel(String path) {
        return new CustomPacketPayload.Type<>(Identifier.fromNamespaceAndPath("coi-client", path));
    }

    public static StreamCodec<RegistryFriendlyByteBuf, JsonPayload> codec(CustomPacketPayload.Type<JsonPayload> channel) {
        return StreamCodec.ofMember(
                (payload, buf) -> buf.writeUtf(payload.getJson(), MAX_LENGTH),
                buf -> new JsonPayload(channel, buf.readUtf(MAX_LENGTH)));
    }

    @Override
    public CustomPacketPayload.@NonNull Type<JsonPayload> type() {
        return channel;
    }
}
