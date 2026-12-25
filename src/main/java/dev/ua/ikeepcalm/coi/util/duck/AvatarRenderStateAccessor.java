package dev.ua.ikeepcalm.coi.util.duck;

import dev.ua.ikeepcalm.coi.domain.form.FormView;

/**
 * Duck interface for the fields {@code AvatarRenderStateMixin} adds to the vanilla render state,
 * which carries no identity of its own.
 */
public interface AvatarRenderStateAccessor {

    String coi$getPlayerUuid();

    void coi$setPlayerUuid(String uuid);

    /** Null when the player is in no mythical form. */
    FormView coi$getForm();

    void coi$setForm(FormView form);

}
