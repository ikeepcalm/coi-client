package dev.ua.ikeepcalm.coi.screen.hair;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.gametest.ScreenTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.network.chat.Component;

import java.util.List;
import java.util.function.BiConsumer;

public class HairScreenTest extends ScreenTest {

    public HairScreenTest(ClientGameTestContext context, BiConsumer<String, String> server, List<String> received) {
        super(context, server, received);
    }

    public void run() {
        size(1920, 1080, 4);
        String uuid = context.computeOnClient(client -> client.player.getUUID().toString());
        server.accept("appearance", "{\"owner\":\"" + uuid + "\",\"traits\":[\"blue_hair\"]}");
        context.waitTicks(4);
        context.setScreen(() -> new HairScreen(null));
        shot("hair_found");
        int found = marked();
        check(found > 60, "hair is found on a default skin: " + found);

        tryClick("screen.coi.hair_outer"); // the button names the layer shown
        press(11, 15, InputConstants.MOUSE_BUTTON_LEFT);
        check(marked() == found + 1, "a left click marks a pixel");
        press(11, 15, InputConstants.MOUSE_BUTTON_RIGHT);
        check(marked() == found, "a right click takes it away");
        press(11, 15, InputConstants.MOUSE_BUTTON_LEFT);
        shot("hair_marked");
        click("screen.coi.hair_head");
        shot("hair_body");
        size(960, 720, 3);
        shot("hair_small");
        size(1920, 1080, 4);

        context.setScreen(() -> null);
        check(last("hello").getAsJsonArray("hair").size() == 1, "the server is told");
        context.setScreen(() -> new HairScreen(null));
        context.waitTicks(2);
        check(marked() == found + 1, "and it is remembered");
        click("screen.coi.hair_clear");
        check(marked() == 0, "none at all");
        click("screen.coi.hair_find");
        check(marked() == found && context.computeOnClient(client -> ModConfig.getSettings().hair.isEmpty()), "back to what the mod finds");
        context.setScreen(() -> null);
        server.accept("appearance", "{\"owner\":\"" + uuid + "\",\"traits\":[]}");
        context.waitTicks(2);
    }

    private int marked() {
        return context.computeOnClient(client -> ((HairScreen) client.gui.screen()).marked().cardinality());
    }

    private void press(int x, int y, int button) {
        ScreenRectangle place = context.computeOnClient(client -> ((HairScreen) client.gui.screen()).place(x, y));
        point(new double[]{place.left() + place.width() / 2.0, place.top() + place.height() / 2.0});
        context.getInput().pressMouse(button);
        context.waitTicks(2);
    }

    private void click(String label) {
        if (!tryClick(label)) throw new AssertionError("no button " + label);
    }

    private boolean tryClick(String label) {
        double[] middle = context.computeOnClient(client -> client.gui.screen().children().stream()
                .filter(AbstractWidget.class::isInstance).map(AbstractWidget.class::cast)
                .filter(widget -> widget.getMessage().getString().equals(Component.translatable(label).getString())).findFirst()
                .map(widget -> new double[]{widget.getX() + widget.getWidth() / 2.0, widget.getY() + widget.getHeight() / 2.0}).orElse(null));
        if (middle == null) return false;
        point(middle);
        context.getInput().pressMouse(InputConstants.MOUSE_BUTTON_LEFT);
        context.waitTicks(2);
        return true;
    }
}
