package dev.ua.ikeepcalm.coi.hud;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.gametest.ScreenTest;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.client.gui.navigation.ScreenRectangle;

import java.util.List;
import java.util.function.BiConsumer;

public class KeyHudTest extends ScreenTest {

    private static final int LEFT = InputConstants.MOUSE_BUTTON_LEFT;

    public KeyHudTest(ClientGameTestContext context, BiConsumer<String, String> server, List<String> received) {
        super(context, server, received);
    }

    public void run() {
        size(1920, 1080, 4);
        server.accept("abilities", abilities());
        context.runOnClient(client -> {
            String[] bound = {"holy-light", "circle-of-purification", "physical-enhancement", "holy-light-summoning", null, "sun-prayer"};
            for (int slot = 0; slot < Board.KEYS.most(); slot++) {
                String id = slot < bound.length ? bound[slot] : null;
                AbilityBindings.put(Board.KEYS, slot, id == null ? null : Binding.plain(AbilityRegistry.getAbilityInfo("sun:" + id)).stored());
            }
            AbilityBindings.resize(Board.KEYS, 6);
        });
        server.accept("cooldown", "{\"key\":\"sun:circle-of-purification\",\"ticks\":240}");
        context.getInput().holdKey(CoiKeyBindings.abilityKey(0));
        shot("key_hud");
        context.getInput().releaseKey(CoiKeyBindings.abilityKey(0));
        check(place(0).left() > 331 && place(5).right() <= 478, "beside the hotbar: " + place(0) + " " + place(5));

        server.accept("cooldown", "{\"key\":\"sun:circle-of-purification\",\"ticks\":1}");
        shot("key_hud_ready");

        context.setScreen(() -> new KeyHudScreen(null));
        shot("key_hud_moving");
        drag(0, 40, 60);
        check(near(place(0), 40, 60), "moved: " + place(0));
        check(place(1).left() - place(0).left() == 24 && place(1).top() == place(0).top(), "all moved together");
        context.getInput().holdShift();
        drag(2, 200, 20);
        context.getInput().releaseShift();
        check(near(place(2), 200, 20) && near(place(0), 40, 60), "one moved alone");
        drag(2, 300, 30);
        check(near(place(2), 300, 30) && near(place(0), 40, 60), "and stays alone");
        point(middle(0));
        context.getInput().scroll(2);
        context.waitTicks(2);
        check(place(0).width() > 20 && near(place(0), 40, 60) && place(2).width() == 20, "scrolling makes the block larger where it stands");
        point(middle(2));
        context.getInput().holdShift();
        context.getInput().scroll(2);
        context.waitTicks(1);
        context.getInput().scroll(2);
        context.waitTicks(1);
        context.getInput().releaseShift();
        context.waitTicks(2);
        check(place(2).width() > place(0).width(), "and one alone larger still");
        shot("key_hud_moved");
        drag(0, 2000, 2000);
        check(place(5).right() <= 480 && place(5).bottom() <= 270, "nothing leaves the screen: " + place(5));
        point(middle(2));
        context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_RIGHT);
        context.waitTicks(2);
        check(context.computeOnClient(client -> ModConfig.getSettings().keysAlone.isEmpty()), "a right click puts it back");

        int step = place(1).left() - place(0).left();
        click(middle(1));
        check(context.computeOnClient(client -> KeyHud.hidden().equals(List.of(1))), "a click hides a key");
        check(place(2).left() - place(0).left() == step && place(2).top() == place(0).top(), "the others close up");
        shot("key_hud_hidden");
        click(context.computeOnClient(client -> {
            ScreenRectangle tray = ((KeyHudScreen) client.gui.screen()).trayPlace(0);
            return new double[]{tray.left() + 10, tray.top() + 10};
        }));
        check(context.computeOnClient(client -> KeyHud.hidden().isEmpty()), "and a click in the tray shows it again");
        context.runOnClient(client -> {
            ModConfig.getSettings().showKeyName = true;
            ModConfig.getSettings().keysPerRow = 1;
            ModConfig.getSettings().keysScale = 1;
            client.gui.setScreen(new KeyHudScreen(null));
        });
        shot("key_hud_names");
        check(place(1).top() == place(0).top() + 24 && place(1).left() == place(0).left(), "one per row");
        context.runOnClient(client -> {
            ModConfig.getSettings().showKeyName = false;
            ModConfig.getSettings().showKeyTile = false;
            ModConfig.getSettings().showKeybinds = false;
            client.gui.setScreen(null);
        });
        shot("key_hud_bare");

        context.runOnClient(client -> {
            ModConfig.getSettings().keysPerRow = 0;
            ModConfig.getSettings().showKeyTile = true;
            ModConfig.getSettings().showKeybinds = true;
            AbilityBindings.resize(Board.KEYS, 16);
            ModConfig.getSettings().keysScale = 1;
        });
        context.setScreen(() -> null);
        shot("key_hud_sixteen");
        size(1280, 720, 2);
        shot("key_hud_1280x720_2");
        context.runOnClient(client -> {
            ModConfig.getSettings().showAbilityHud = false;
            AbilityBindings.resize(Board.KEYS, 6);
        });
        shot("key_hud_off");
        context.runOnClient(client -> ModConfig.getSettings().showAbilityHud = true);
    }

    private ScreenRectangle place(int slot) {
        return context.computeOnClient(client -> KeyHud.place(slot, client.getWindow().getGuiScaledWidth(), client.getWindow().getGuiScaledHeight()));
    }

    private double[] middle(int slot) {
        ScreenRectangle place = place(slot);
        return new double[]{place.left() + place.width() / 2, place.top() + place.height() / 2};
    }

    private void click(double[] place) {
        point(place);
        context.getInput().pressMouse(LEFT);
        context.waitTicks(2);
    }

    private void drag(int slot, int x, int y) {
        double[] middle = middle(slot);
        ScreenRectangle place = place(slot);
        point(middle);
        context.getInput().holdMouse(LEFT);
        context.waitTicks(2);
        point(new double[]{x + middle[0] - place.left(), y + middle[1] - place.top()});
        context.getInput().releaseMouse(LEFT);
        context.waitTicks(2);
    }

    private static boolean near(ScreenRectangle place, int x, int y) {
        return Math.abs(place.left() - x) <= 1 && Math.abs(place.top() - y) <= 1;
    }
}
