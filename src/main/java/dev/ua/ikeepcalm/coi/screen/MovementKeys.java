package dev.ua.ikeepcalm.coi.screen;

import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Options;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Keeps the player moving while a screen is held open. Screens swallow the keyboard, so the raw
 * key state is fed back into the movement keymappings.
 */
public class MovementKeys {

    private final Map<KeyMapping, Boolean> down = new HashMap<>();

    /** Opening the screen has just released every key, so only once it is open. */
    public MovementKeys(Options options) {
        KeyMapping.restoreToggleStatesOnScreenClosed();
        for (KeyMapping key : List.of(options.keyUp, options.keyDown, options.keyLeft, options.keyRight,
                options.keyJump, options.keyShift, options.keySprint)) {
            down.put(key, false);
        }
        if (options.toggleCrouch().get()) down.put(options.keyShift, CoiKeyBindings.isKeyDown(options.keyShift));
        if (options.toggleSprint().get()) down.put(options.keySprint, CoiKeyBindings.isKeyDown(options.keySprint));
    }

    public void tick() {
        down.replaceAll((key, wasDown) -> {
            boolean isDown = CoiKeyBindings.isKeyDown(key);
            // only a change: a key set to "Toggle" turns round on every setDown(true)
            if (isDown != wasDown) key.setDown(isDown);
            return isDown;
        });
    }
}
