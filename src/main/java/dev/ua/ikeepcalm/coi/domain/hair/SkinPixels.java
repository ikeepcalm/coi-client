package dev.ua.ikeepcalm.coi.domain.hair;

import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

import java.io.IOException;
import java.io.InputStream;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** The pixels of the skins in use. Vanilla frees a downloaded one as soon as it is on the graphics card. */
public class SkinPixels {

    private static final int[] NONE = {};
    private static final Map<Identifier, int[]> skins = new ConcurrentHashMap<>();

    private SkinPixels() {
    }

    public static void remember(Identifier texture, NativeImage image) {
        if (image.getWidth() == HairMask.SIZE && image.getHeight() == HairMask.SIZE) skins.put(texture, image.getPixels());
    }

    /** @return null when the skin is not a 64x64 picture the client has */
    public static int[] of(Identifier texture) {
        int[] pixels = skins.computeIfAbsent(texture, SkinPixels::load);
        return pixels == NONE ? null : pixels;
    }

    private static int[] load(Identifier texture) {
        var resource = Minecraft.getInstance().getResourceManager().getResource(texture);
        if (resource.isEmpty()) return NONE;
        try (InputStream stream = resource.get().open(); NativeImage image = NativeImage.read(stream)) {
            return image.getWidth() == HairMask.SIZE && image.getHeight() == HairMask.SIZE ? image.getPixels() : NONE;
        } catch (IOException e) {
            return NONE;
        }
    }
}
