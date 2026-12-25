package dev.ua.ikeepcalm.coi.mixin;

import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.renderer.texture.MipmapStrategy;
import net.minecraft.client.gui.screens.LoadingOverlay;
import net.minecraft.client.renderer.texture.TextureContents;
import net.minecraft.client.renderer.texture.VanillaTextureProvider2d;
import net.minecraft.client.resources.metadata.texture.TextureMetadataSection;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.ResourceManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.io.IOException;
import java.io.InputStream;

/**
 * Loaded straight off the classpath, not through the resource manager: the startup overlay runs
 * before resource packs are available. A missing file falls through to the vanilla logo.
 */
@Mixin(VanillaTextureProvider2d.class)
public class LoadingOverlayMixin {

    @Unique
    private static final String CUSTOM_LOGO_PATH = "/assets/coi-client/textures/gui/title/mojangstudios.png";

    @Inject(method = "prepareState(Lnet/minecraft/server/packs/resources/ResourceManager;Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/texture/TextureContents;",
            at = @At("HEAD"), cancellable = true)
    private void coi$loadCustomLogo(ResourceManager resourceManager, Identifier location,
                                    CallbackInfoReturnable<TextureContents> cir) {
        if (!LoadingOverlay.MOJANG_STUDIOS_LOGO_LOCATION.equals(location)) return;
        try (InputStream stream = LoadingOverlayMixin.class.getResourceAsStream(CUSTOM_LOGO_PATH)) {
            if (stream == null) return;
            cir.setReturnValue(new TextureContents(
                    NativeImage.read(stream),
                    new TextureMetadataSection(true, true, MipmapStrategy.MEAN, 0.0F)
            ));
        } catch (IOException ignored) {
        }
    }
}
