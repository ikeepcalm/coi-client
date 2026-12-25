package dev.ua.ikeepcalm.coi.input;

import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.network.ServerCapabilities;
import dev.ua.ikeepcalm.coi.network.payload.JsonPayload;
import dev.ua.ikeepcalm.coi.screen.GestureScreen;
import dev.ua.ikeepcalm.coi.screen.ability.AbilityWheelScreen;
import dev.ua.ikeepcalm.coi.screen.controls.ControlsScreen;
import dev.ua.ikeepcalm.coi.screen.debug.AppearanceDebugScreen;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import org.lwjgl.sdl.SDLMouse;

import java.nio.FloatBuffer;

/**
 * The mod's keymappings and what pressing one does.
 * <p>
 * As many ability keys as {@link Board#KEYS} can hold are registered up front even though
 * only {@code activeAbilitySlots} of them are read: a keymapping can only be registered at
 * init, so lowering the slot count hides a binding rather than removing it. Presses are
 * edge-triggered by hand rather than through {@code consumeClick}, because the wheel and the
 * gesture screen need to know the key is still <em>held</em>.
 */
public class CoiKeyBindings {

    // Indices into the edge-trigger array past the ability keys, not ability slots
    private static final int PRESS_CONTROLS = Board.KEYS.most();
    private static final int PRESS_DEBUG_SCREEN = PRESS_CONTROLS + 1;
    private static final int PRESS_NEXT_SET = PRESS_CONTROLS + 2;
    private static final int TRACKED_KEYS = PRESS_CONTROLS + 3;

    private static final int[] DEFAULT_ABILITY_KEYS = {
            InputConstants.KEY_Z,
            InputConstants.KEY_X,
            InputConstants.KEY_C,
            InputConstants.KEY_V,
            InputConstants.KEY_B,
            InputConstants.KEY_N
    };

    private static final boolean[] keyPressed = new boolean[TRACKED_KEYS];
    private static final KeyMapping[] abilityKeys = new KeyMapping[Board.KEYS.most()];

    public static KeyMapping abilityMenu;
    public static KeyMapping abilityWheel;
    public static KeyMapping gestureCast;
    public static KeyMapping nextSet;
    /** Null outside the development environment. */
    public static KeyMapping debugMenu;

    private CoiKeyBindings() {
    }

    public static void registerKeybindings() {
        KeyMapping.Category category = KeyMapping.Category.register(Identifier.parse("category.coi.abilities"));

        for (int i = 0; i < abilityKeys.length; i++) {
            int defaultKey = i < DEFAULT_ABILITY_KEYS.length
                    ? DEFAULT_ABILITY_KEYS[i] : InputConstants.UNKNOWN.getValue();
            abilityKeys[i] = register("key.coi.ability" + (i + 1), defaultKey, category);
        }

        abilityMenu = register("screen.coi.ability_binding", InputConstants.KEY_K, category);
        abilityWheel = register("key.coi.ability_wheel", InputConstants.KEY_G, category);
        gestureCast = register("key.coi.gesture", InputConstants.KEY_LALT, category);
        nextSet = register("key.coi.next_set", InputConstants.UNKNOWN.getValue(), category);

        if (FabricLoader.getInstance().isDevelopmentEnvironment()) {
            debugMenu = register("screen.coi.effect_debug", InputConstants.KEY_F8, category);
        }
    }

    private static KeyMapping register(String translationKey, int defaultKey, KeyMapping.Category category) {
        return KeyMappingHelper.registerKeyMapping(
                new KeyMapping(translationKey, InputConstants.Type.KEYBOARD, defaultKey, category));
    }

    public static void tickKeys(Minecraft client) {
        for (int i = 0; i < AbilityBindings.slots(Board.KEYS); i++) {
            int slot = i;
            onPress(i, abilityKeys[i], () -> useAbility(AbilityBindings.get(Board.KEYS, slot)));
        }

        onPress(PRESS_CONTROLS, abilityMenu, () -> client.gui.setScreen(new ControlsScreen()));
        onPress(PRESS_NEXT_SET, nextSet, () -> chooseNextSet(client.player));

        if (debugMenu != null) {
            onPress(PRESS_DEBUG_SCREEN, debugMenu, () -> client.gui.setScreen(new AppearanceDebugScreen(null)));
        }

        if (abilityWheel.isDown() && client.gui.screen() == null) {
            client.gui.setScreen(new AbilityWheelScreen());
        }

        if (gestureCast.isDown() && client.gui.screen() == null && !AbilityBindings.isEmpty(Board.DRAWING)) {
            client.gui.setScreen(new GestureScreen());
        }
    }

    private static void chooseNextSet(LocalPlayer player) {
        AbilityBindings.chooseSet((AbilityBindings.set() + 1) % AbilityBindings.SETS.size());
        player.sendOverlayMessage(Component.translatable("screen.coi.set_chosen", AbilityBindings.SETS.get(AbilityBindings.set())));
    }

    /** Runs {@code action} on the frame the key goes down, not again until it is released. */
    private static void onPress(int index, KeyMapping key, Runnable action) {
        if (!key.isDown()) {
            keyPressed[index] = false;
            return;
        }
        if (keyPressed[index]) return;
        keyPressed[index] = true;
        action.run();
    }

    public static void useAbility(String stored) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (stored == null || player == null || player.isDeadOrDying()
                || !ClientPlayNetworking.canSend(CoiNetworking.USE)) return;

        String key = AbilityInfo.extractId(stored);
        String category = AbilityInfo.extractCategory(stored);
        JsonObject use = new JsonObject();
        use.addProperty("key", key);
        if (!category.isEmpty()) {
            if (!ServerCapabilities.has("ability_categories") || AbilityCategories.find(key, category) == null) {
                player.sendOverlayMessage(Component.translatable("screen.coi.category_unavailable"));
                return;
            }
            use.addProperty("category", category);
        } else if (AbilityInfo.ACTION_LEFT_CLICK.equals(AbilityInfo.extractAction(stored))) {
            use.addProperty("action", "left");
        } else {
            // A passive is asked for the state wanted, so a repeated packet cannot flip it back
            AbilityInfo info = AbilityRegistry.getAbilityInfo(key);
            if (info != null && info.isPassive()) use.addProperty("active", !info.active());
        }
        ClientPlayNetworking.send(new JsonPayload(CoiNetworking.USE, use.toString()));
    }

    public static KeyMapping abilityKey(int index) {
        return abilityKeys[index];
    }

    /**
     * Asked of SDL rather than of the keymapping: the wheel and the gesture screen stay open
     * <em>while</em> a key is held, and a screen's own input handling swallows the mapping.
     */
    public static boolean isKeyDown(KeyMapping keyBinding) {
        if (keyBinding == null || keyBinding.isUnbound()) return false;

        InputConstants.Key key = KeyMappingHelper.getBoundKeyOf(keyBinding);

        return switch (key.getType()) {
            case KEYBOARD -> InputConstants.isKeyDown(key.getValue());
            case MOUSE -> (SDLMouse.SDL_GetMouseState((FloatBuffer) null, null) & (1 << (key.getValue() - 1))) != 0;
        };
    }
}
