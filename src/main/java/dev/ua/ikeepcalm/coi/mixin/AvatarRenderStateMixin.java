package dev.ua.ikeepcalm.coi.mixin;

import dev.ua.ikeepcalm.coi.domain.form.FormView;
import dev.ua.ikeepcalm.coi.util.duck.AvatarRenderStateAccessor;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(AvatarRenderState.class)
public class AvatarRenderStateMixin implements AvatarRenderStateAccessor {

    @Unique
    private String coi$playerUuid;

    @Unique
    private FormView coi$form;

    @Override
    public String coi$getPlayerUuid() {
        return coi$playerUuid;
    }

    @Override
    public void coi$setPlayerUuid(String uuid) {
        this.coi$playerUuid = uuid;
    }

    @Override
    public FormView coi$getForm() {
        return coi$form;
    }

    @Override
    public void coi$setForm(FormView form) {
        this.coi$form = form;
    }
}
