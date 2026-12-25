package dev.ua.ikeepcalm.coi.domain.form;

/**
 * What one frame needs to know about a transformed player, carried by the render state.
 *
 * @param shown ticks since this client first drew the form
 * @param air   0 on the ground, 1 in the air or under water, moving between them over a few ticks
 */
public record FormView(FormModel model, float shown, float air) {
}
