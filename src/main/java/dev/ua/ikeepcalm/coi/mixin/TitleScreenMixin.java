package dev.ua.ikeepcalm.coi.mixin;

import dev.ua.ikeepcalm.coi.screen.TitleScreenHaunt;
import dev.ua.ikeepcalm.coi.screen.title.TitleTakeover;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.SplashRenderer;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * The order is the point: {@code extractBackground} runs before the screen's widgets, so the void,
 * the wheel and the wordmark land under the buttons; the haunt's vignette and eyes go in at
 * {@code extractRenderState} TAIL, after everything. The haunt runs with the takeover off too.
 */
@Mixin(TitleScreen.class)
public abstract class TitleScreenMixin extends Screen {

    @Shadow
    private SplashRenderer splash;

    protected TitleScreenMixin(Component title) {
        super(title);
    }

    @Inject(method = "init", at = @At("TAIL"))
    private void coi$hauntSplash(CallbackInfo ci) {
        SplashRenderer haunted = TitleScreenHaunt.hauntedSplash();
        if (haunted != null) {
            this.splash = haunted;
        }
    }

    @Inject(method = "extractBackground", at = @At("HEAD"), cancellable = true)
    private void coi$titleScene(GuiGraphicsExtractor ctx, CallbackInfo ci) {
        if (!TitleTakeover.active()) return;
        TitleTakeover.drawScene(ctx, this.width, this.height, ctx.mouseX(), ctx.mouseY());
        ci.cancel();
    }

    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void coi$renderHaunt(GuiGraphicsExtractor ctx, CallbackInfo ci) {
        TitleScreenHaunt.render(ctx, this.width, this.height);
    }
}
