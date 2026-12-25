package dev.ua.ikeepcalm.coi.mixin;

import dev.ua.ikeepcalm.coi.domain.form.FormView;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.gui.screens.social.EntityPortraitWidget;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Draws a mythical creature at a player's size in the inventory, whose frame cuts off anything larger. */
@Mixin(EntityPortraitWidget.class)
public class EntityPortraitWidgetMixin {

    // at RETURN: vanilla sets the scale to 1 on its last line
    @Inject(method = "extractRenderState", at = @At("RETURN"))
    private static void coi$fitForm(Entity entity, CallbackInfoReturnable<EntityRenderState> cir) {
        if (!(cir.getReturnValue() instanceof AvatarRenderState state)) return;
        FormView form = ((AvatarRenderStateAccessor) state).coi$getForm();
        if (form != null) state.scale = form.model().playerSize();
    }
}
