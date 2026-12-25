package dev.ua.ikeepcalm.coi.hud;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.config.ModConfig.Settings;
import dev.ua.ikeepcalm.coi.screen.controls.ControlsButton;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.List;

/** Moves and resizes the keys of {@link KeyHud} where they stand. */
public class KeyHudScreen extends Screen {

    private static final int NONE = -1;
    private static final int WIDEST = 300;
    private static final int LINE = 12;
    private static final int PAD = 12;
    private static final int BUTTON_WIDTH = 80;
    private static final int BUTTON_HEIGHT = 20;
    private static final int BUTTON_GAP = 8;
    private static final float STEP = 0.25f;

    private final Screen parent;
    private List<String> lines = List.of();
    private ScreenRectangle panel;
    private int dragged = NONE;
    private boolean alone;
    private double grabX;
    private double grabY;

    public KeyHudScreen(Screen parent) {
        super(Component.translatable("screen.coi.move_keys"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        int panelWidth = Math.min(WIDEST, width - 20);
        lines = ControlsArt.wrap(font, Component.translatable("screen.coi.move_keys_hint").getString(), panelWidth - 2 * PAD, 5);
        int panelHeight = 2 * PAD + lines.size() * LINE + 6 + BUTTON_HEIGHT;
        panel = new ScreenRectangle((width - panelWidth) / 2, (height - panelHeight) / 2, panelWidth, panelHeight);
        int buttonY = panel.bottom() - PAD - BUTTON_HEIGHT;
        addRenderableWidget(new ControlsButton(width / 2 - BUTTON_GAP / 2 - BUTTON_WIDTH, buttonY, BUTTON_WIDTH, BUTTON_HEIGHT,
                Component.translatable("screen.coi.reset_defaults"), this::reset));
        addRenderableWidget(new ControlsButton(width / 2 + BUTTON_GAP / 2, buttonY, BUTTON_WIDTH, BUTTON_HEIGHT,
                Component.translatable("screen.coi.done"), this::onClose).green(true));
    }

    private void reset() {
        Settings settings = ModConfig.getSettings();
        Settings fresh = new Settings();
        settings.keysX = fresh.keysX;
        settings.keysY = fresh.keysY;
        settings.keysScale = fresh.keysScale;
        settings.keysAlone = fresh.keysAlone;
        ModConfig.save();
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        ControlsArt.sprite(graphics, "panel", panel.left(), panel.top(), panel.width(), panel.height());
        for (int i = 0; i < lines.size(); i++) {
            graphics.text(font, lines.get(i), (width - font.width(lines.get(i))) / 2, panel.top() + PAD + i * LINE, ControlsArt.CREAM, false);
        }
        super.extractRenderState(graphics);
        // over the panel, or a key dragged under it could not be found again
        graphics.nextStratum();
        KeyHud.draw(graphics, true);
    }

    @Override
    public boolean mouseClicked(@NonNull MouseButtonEvent event, boolean doubleClick) {
        int slot = KeyHud.slotAt(event.x(), event.y(), width, height);
        if (slot < 0) return super.mouseClicked(event, doubleClick);
        Settings settings = ModConfig.getSettings();
        if (event.isRightMouse()) {
            settings.keysAlone.remove(slot);
            ModConfig.save();
        } else if (event.isLeftMouse()) {
            dragged = slot;
            alone = Minecraft.getInstance().hasShiftDown() || settings.keysAlone.containsKey(slot);
            ScreenRectangle place = KeyHud.place(slot, width, height);
            grabX = event.x() - place.left();
            grabY = event.y() - place.top();
        }
        return true;
    }

    @Override
    public boolean mouseDragged(@NonNull MouseButtonEvent event, double dragX, double dragY) {
        if (dragged == NONE) return super.mouseDragged(event, dragX, dragY);
        KeyHud.move(dragged, alone, (int) Math.round(event.x() - grabX), (int) Math.round(event.y() - grabY), width, height);
        return true;
    }

    @Override
    public boolean mouseReleased(@NonNull MouseButtonEvent event) {
        if (dragged != NONE) ModConfig.save();
        dragged = NONE;
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        Settings settings = ModConfig.getSettings();
        settings.keysScale = Math.clamp(settings.keysScale + STEP * (float) Math.signum(verticalAmount), KeyHud.SMALLEST, KeyHud.LARGEST);
        ModConfig.save();
        return true;
    }

    @Override
    public void onClose() {
        minecraft.gui.setScreen(parent);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
