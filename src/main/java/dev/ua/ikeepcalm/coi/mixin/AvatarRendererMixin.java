package dev.ua.ikeepcalm.coi.mixin;

import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceTraitLayer;
import dev.ua.ikeepcalm.coi.domain.form.FormView;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Stamps each render state with its player's UUID and mythical form. At TAIL, because the name tag's
 * place, which a form moves above its own head, is written by the superclass call before it.
 */
@Mixin(AvatarRenderer.class)
public class AvatarRendererMixin {

    @Inject(method = "<init>", at = @At("TAIL"))
    @SuppressWarnings("unchecked")
    private void coi$addAppearanceTraitLayer(EntityRendererProvider.Context context, boolean slim, CallbackInfo ci) {
        RenderLayerParent<AvatarRenderState, PlayerModel> parent =
                (RenderLayerParent<AvatarRenderState, PlayerModel>) this;
        ((LivingEntityRendererAccessor) this).coi$addLayer(new AppearanceTraitLayer(parent));
    }

    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void coi$extractIdentity(Avatar entity, AvatarRenderState state, float partialTicks, CallbackInfo ci) {
        AvatarRenderStateAccessor identity = (AvatarRenderStateAccessor) state;
        identity.coi$setPlayerUuid(entity.getUUID().toString());
        FormView form = MythicalFormManager.view(entity, state.ageInTicks);
        identity.coi$setForm(form);
        if (form != null && state.nameTagAttachment != null) {
            state.nameTagAttachment = new Vec3(0, form.model().nameTagHeight() * state.scale, 0);
        }
    }

}
