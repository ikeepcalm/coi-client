package dev.ua.ikeepcalm.coi.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.ua.ikeepcalm.coi.domain.form.FormView;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Draws a mythical creature in place of its player. At HEAD, before the vanilla turns, armour and
 * layers, none of which fit a body that is not a player's.
 */
@Mixin(LivingEntityRenderer.class)
public abstract class LivingEntityRendererMixin {

    @Inject(method = "submit*", at = @At("HEAD"), cancellable = true)
    private void coi$submitMythicalForm(LivingEntityRenderState state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState cameraState, CallbackInfo ci) {
        if (!(state instanceof AvatarRenderState avatarState)) return;
        FormView form = ((AvatarRenderStateAccessor) avatarState).coi$getForm();
        // an invisible player is left to vanilla, which draws no body
        if (form == null || state.isInvisible) return;
        form.model().submit(avatarState, form, poseStack, collector);
        ((EntityRendererAccessor) this).callSubmitNameDisplay(avatarState, poseStack, collector, cameraState);
        ci.cancel();
    }

    /** Wings and tails reach far past the player's own box and would vanish at the edge of the screen with it. */
    @Inject(method = "getBoundingBoxForCulling(Lnet/minecraft/world/entity/LivingEntity;F)Lnet/minecraft/world/phys/AABB;",
            at = @At("RETURN"), cancellable = true)
    private void coi$cullWholeForm(LivingEntity entity, float partialTicks, CallbackInfoReturnable<AABB> cir) {
        if (entity instanceof Avatar && MythicalFormManager.getForm(entity.getUUID().toString()) != null) {
            cir.setReturnValue(cir.getReturnValue().inflate(3 * entity.getScale()));
        }
    }
}
