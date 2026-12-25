package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.config.ModConfig.Settings;
import dev.ua.ikeepcalm.coi.hud.KeyHudScreen;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import lombok.RequiredArgsConstructor;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

import java.util.List;
import java.util.function.BiConsumer;
import java.util.function.Predicate;

class SettingsPage extends Page {

    private static final int HEAD = 20;
    private static final int GAP = 5;
    private static final int TALLEST_STRIDE = 33;
    private static final int BUTTON_HEIGHT = 20;
    private static final int BUTTON_GAP = 8;

    private static final List<Option> OPTIONS = List.of(
            new Option("screen.coi.setting_key_hud", settings -> settings.showAbilityHud, (settings, on) -> settings.showAbilityHud = on),
            new Option("screen.coi.setting_title_screen", settings -> settings.coiTitleScreen, (settings, on) -> settings.coiTitleScreen = on),
            new Option("screen.coi.setting_whispers", settings -> settings.enableHallucinations, (settings, on) -> settings.enableHallucinations = on),
            new Option("screen.coi.setting_calm", settings -> settings.epilepsyMode, (settings, on) -> settings.epilepsyMode = on),
            new Option("screen.coi.setting_discord", settings -> settings.enableDiscordPresence, (settings, on) -> settings.enableDiscordPresence = on),
            new Option("screen.coi.setting_discord_madness", settings -> settings.presenceShowMadness, (settings, on) -> settings.presenceShowMadness = on));

    SettingsPage(ControlsScreen screen) {
        super(screen, "settings");
    }

    @Override
    void addWidgets() {
        Component move = Component.translatable("screen.coi.move_keys");
        Component reset = Component.translatable("screen.coi.reset_defaults");
        int moveWidth = font.width(move) + 20;
        int resetWidth = font.width(reset) + 20;
        int left = x + (width - moveWidth - BUTTON_GAP - resetWidth) / 2;
        int top = y + height - BUTTON_HEIGHT - 7;
        screen.add(new ControlsButton(left, top, moveWidth, BUTTON_HEIGHT, move, () -> Minecraft.getInstance().gui.setScreen(new KeyHudScreen(screen))));
        screen.add(new ControlsButton(left + moveWidth + BUTTON_GAP, top, resetWidth, BUTTON_HEIGHT, reset, this::reset));
    }

    ScreenRectangle row(int index) {
        int stride = Math.min(TALLEST_STRIDE, (height - HEAD - BUTTON_HEIGHT - 11) / OPTIONS.size());
        return new ScreenRectangle(x + 6, y + HEAD + index * stride, width - 12, stride - GAP);
    }

    private int optionAt(double mouseX, double mouseY) {
        for (int i = 0; i < OPTIONS.size(); i++) {
            if (row(i).containsPoint((int) mouseX, (int) mouseY)) return i;
        }
        return -1;
    }

    @Override
    void draw(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        ControlsArt.sprite(graphics, "panel", x, y, width, height);
        graphics.text(font, Component.translatable("screen.coi.settings"), x + 8, y + 7, ControlsArt.CREAM, false);
        for (int i = 0; i < OPTIONS.size(); i++) {
            Option option = OPTIONS.get(i);
            ScreenRectangle row = row(i);
            ControlsArt.sprite(graphics, i == optionAt(mouseX, mouseY) ? "row_hover" : "row", row.left(), row.top(), row.width(), row.height());
            int middle = row.top() + row.height() / 2;
            String label = Component.translatable(option.label).getString();
            graphics.text(font, ControlsArt.cut(font, label, row.width() - SWITCH_WIDTH - 22), row.left() + 8, middle - 4, ControlsArt.CREAM, false);
            ControlsArt.sign(graphics, option.isOn.test(ModConfig.getSettings()) ? "switch_on" : "switch_off",
                    row.right() - 6 - SWITCH_WIDTH / 2, middle);
        }
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        int index = optionAt(event.x(), event.y());
        if (!event.isLeftMouse() || index < 0) return false;
        Settings settings = ModConfig.getSettings();
        Option option = OPTIONS.get(index);
        boolean calm = settings.epilepsyMode;
        option.turn.accept(settings, !option.isOn.test(settings));
        save(calm);
        screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
        return true;
    }

    private void reset() {
        Settings settings = ModConfig.getSettings();
        Settings fresh = new Settings();
        boolean calm = settings.epilepsyMode;
        OPTIONS.forEach(option -> option.turn.accept(settings, option.isOn.test(fresh)));
        save(calm);
    }

    private void save(boolean calmBefore) {
        ModConfig.save();
        if (ModConfig.getSettings().epilepsyMode != calmBefore) CoiNetworking.sendHello();
    }

    @Override
    Component hint(int mouseX, int mouseY) {
        return Component.translatable("screen.coi.hint_switch");
    }

    @RequiredArgsConstructor
    private static class Option {
        private final String label;
        private final Predicate<Settings> isOn;
        private final BiConsumer<Settings, Boolean> turn;
    }
}
