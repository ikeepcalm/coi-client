package dev.ua.ikeepcalm.coi.mixin;

import com.mojang.blaze3d.platform.NativeImage;
import dev.ua.ikeepcalm.coi.domain.hair.SkinPixels;
import net.minecraft.client.renderer.texture.SkinTextureDownloader;
import net.minecraft.core.ClientAsset;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.concurrent.CompletableFuture;

/** At HEAD: the image is closed as soon as it is uploaded. */
@Mixin(SkinTextureDownloader.class)
public class SkinTextureDownloaderMixin {

    @Inject(method = "registerTextureInManager", at = @At("HEAD"))
    private void coi$keepPixels(ClientAsset.Texture asset, NativeImage image, CallbackInfoReturnable<CompletableFuture<ClientAsset.Texture>> cir) {
        SkinPixels.remember(asset.texturePath(), image);
    }
}
