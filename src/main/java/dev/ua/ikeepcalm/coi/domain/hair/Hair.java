package dev.ua.ikeepcalm.coi.domain.hair;

import com.mojang.blaze3d.platform.NativeImage;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.ExternalTextureProvider;
import net.minecraft.client.renderer.texture.TextureResources;
import net.minecraft.resources.Identifier;

import java.util.BitSet;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Hair recoloured on the player's own skin. Which pixels are hair is what the wearer marked in the hair screen, or else
 * {@link HairMask#find}. The choice travels as one more trait, {@code hair:<skin>:<mask>}, and counts for that skin only.
 */
public class Hair {

    public static final String CHOICE = "hair:";

    private record Look(Identifier skin, HairColour colour, String mask) {
    }

    private static final Map<Look, Optional<Identifier>> textures = new HashMap<>();
    private static int made;

    /** Colour shown on the own player while the hair screen is open. */
    private static HairColour tried;

    private Hair() {
    }

    public static void tryOn(HairColour colour) {
        tried = colour;
    }

    public static HairColour colour(String playerUuid, Set<String> traits) {
        return tried != null && isOwn(playerUuid) ? tried : HairColour.of(traits);
    }

    /** @return the skin with nothing but recoloured hair, or null when there is none */
    public static Identifier texture(String playerUuid, Identifier skin, HairColour colour, Set<String> traits) {
        String mask = mask(playerUuid, skin, traits);
        if (mask != null && mask.isEmpty()) return null;
        return textures.computeIfAbsent(new Look(skin, colour, mask), look -> Optional.ofNullable(make(look))).orElse(null);
    }

    private static String mask(String playerUuid, Identifier skin, Set<String> traits) {
        if (isOwn(playerUuid)) return ModConfig.getSettings().hair.get(name(skin));
        String choice = CHOICE + name(skin) + ":";
        return traits.stream().filter(trait -> trait.startsWith(choice)).map(trait -> trait.substring(choice.length())).findFirst().orElse(null);
    }

    private static Identifier make(Look look) {
        int[] skin = SkinPixels.of(look.skin());
        if (skin == null) return null;
        BitSet hair = look.mask() == null ? HairMask.find(skin) : HairMask.read(look.mask());
        if (hair == null || hair.isEmpty()) return null;
        int[] painted = look.colour().paint(skin, hair);
        Identifier id = Identifier.fromNamespaceAndPath("coi-client", "hair/" + made++);
        try (NativeImage image = new NativeImage(HairMask.SIZE, HairMask.SIZE, true)) {
            for (int at = 0; at < painted.length; at++) image.setPixel(at % HairMask.SIZE, at / HairMask.SIZE, painted[at]);
            Minecraft.getInstance().getTextureManager().registerProvider(id,
                    new ExternalTextureProvider(TextureResources.from2dImage(id::toString, image)));
        }
        return id;
    }

    public static String name(Identifier skin) {
        return skin.getPath();
    }

    private static boolean isOwn(String playerUuid) {
        var player = Minecraft.getInstance().player;
        return player != null && player.getUUID().toString().equals(playerUuid);
    }

    /** Frees every texture; they are made again when somebody needs them. */
    public static void reset() {
        textures.values().stream().flatMap(Optional::stream).forEach(Minecraft.getInstance().getTextureManager()::release);
        textures.clear();
    }
}
