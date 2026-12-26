package dev.ua.ikeepcalm.coi.hud;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.config.ModConfig.Settings;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.screen.controls.ControlsButton;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.List;
import java.util.function.IntConsumer;

/** Moves, resizes, hides and shapes the keys of {@link KeyHud} where they stand. */
public class KeyHudScreen extends Screen {

    private static final int NONE = -1;
    private static final int WIDEST = 304;
    private static final int LINE = 10;
    private static final int PAD = 8;
    private static final int ROW = 20;
    private static final int GAP = 4;
    private static final int GAP_STEP = 2;
    private static final int DRAG = 2;
    private static final float STEP = 0.25f;

    private final Screen parent;
    private List<String> lines = List.of();
    private ScreenRectangle panel;
    private int rowsTop;
    private int trayTop;
    private int pressed = NONE;
    private boolean moving;
    private double pressX;
    private double pressY;
    private double grabX;
    private double grabY;

    public KeyHudScreen(Screen parent) {
        super(Component.translatable("screen.coi.move_keys"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        int panelWidth = Math.min(WIDEST, width - 16);
        lines = ControlsArt.wrap(font, Component.translatable("screen.coi.move_keys_hint").getString(), panelWidth - 2 * PAD, 6);
        boolean tray = !KeyHud.hidden().isEmpty();
        int panelHeight = 2 * PAD + lines.size() * LINE + 4 + (tray ? trayHeight(panelWidth) + GAP : 0) + 4 * (ROW + GAP) - GAP;
        // above the middle: the keys start at the bottom
        panel = new ScreenRectangle((width - panelWidth) / 2, Math.max(4, (height - panelHeight) / 3), panelWidth, panelHeight);
        trayTop = panel.top() + PAD + lines.size() * LINE + 4;
        rowsTop = panel.bottom() - PAD - 4 * (ROW + GAP) + GAP;

        Settings settings = ModConfig.getSettings();
        part(0, 0, "tile", settings.showKeyTile, () -> settings.showKeyTile = !settings.showKeyTile);
        part(1, 0, "letter", settings.showKeybinds, () -> settings.showKeybinds = !settings.showKeybinds);
        part(0, 1, "time", settings.showKeyTime, () -> settings.showKeyTime = !settings.showKeyTime);
        part(1, 1, "name", settings.showKeyName, () -> settings.showKeyName = !settings.showKeyName);
        int columns = KeyHud.columns(width);
        counter(0, columns, 1, AbilityBindings.slots(Board.KEYS), 1, value -> settings.keysPerRow = value);
        counter(1, settings.keysGap, 0, KeyHud.WIDEST_GAP, GAP_STEP, value -> settings.keysGap = value);
        button(0, 3, Component.translatable("screen.coi.reset_defaults"), this::reset);
        button(1, 3, Component.translatable("screen.coi.done"), this::onClose).green(true);
    }

    private int half() {
        return (panel.width() - 2 * PAD - GAP) / 2;
    }

    private int columnLeft(int column) {
        return panel.left() + PAD + column * (half() + GAP);
    }

    private ControlsButton button(int column, int row, Component label, Runnable onPress) {
        return addRenderableWidget(new ControlsButton(columnLeft(column), rowsTop + row * (ROW + GAP), half(), ROW, label, onPress));
    }

    private void part(int column, int row, String part, boolean on, Runnable turn) {
        button(column, row, Component.translatable("screen.coi.keys_" + part), () -> change(turn)).sign(on ? "switch_on" : "switch_off");
    }

    private void counter(int column, int value, int fewest, int most, int step, IntConsumer choose) {
        int top = rowsTop + 2 * (ROW + GAP);
        ControlsButton less = new ControlsButton(columnLeft(column), top, ROW, ROW, Component.literal("-"), () -> change(() -> choose.accept(value - step)));
        ControlsButton more = new ControlsButton(columnLeft(column) + half() - ROW, top, ROW, ROW, Component.literal("+"), () -> change(() -> choose.accept(value + step)));
        less.sign("minus").worded(false).active = value - step >= fewest;
        more.sign("plus").worded(false).active = value + step <= most;
        addRenderableWidget(less);
        addRenderableWidget(more);
    }

    private void change(Runnable change) {
        KeyHud.change(width, height, change);
        ModConfig.save();
        rebuildWidgets();
    }

    private void reset() {
        Settings settings = ModConfig.getSettings();
        Settings fresh = new Settings();
        settings.keysX = fresh.keysX;
        settings.keysY = fresh.keysY;
        settings.keysScale = fresh.keysScale;
        settings.keysAlone = fresh.keysAlone;
        settings.keysHidden = fresh.keysHidden;
        settings.keysPerRow = fresh.keysPerRow;
        settings.keysGap = fresh.keysGap;
        settings.showKeyTile = fresh.showKeyTile;
        settings.showKeybinds = fresh.showKeybinds;
        settings.showKeyTime = fresh.showKeyTime;
        settings.showKeyName = fresh.showKeyName;
        ModConfig.save();
        rebuildWidgets();
    }

    private static int perTrayRow(int panelWidth) {
        return (panelWidth - 2 * PAD + GAP) / (KeyHud.SLOT + GAP);
    }

    private static int trayHeight(int panelWidth) {
        return LINE + Math.ceilDiv(KeyHud.hidden().size(), perTrayRow(panelWidth)) * (KeyHud.SLOT + GAP) - GAP;
    }

    ScreenRectangle trayPlace(int index) {
        int perRow = perTrayRow(panel.width());
        return new ScreenRectangle(panel.left() + PAD + index % perRow * (KeyHud.SLOT + GAP),
                trayTop + LINE + index / perRow * (KeyHud.SLOT + GAP), KeyHud.SLOT, KeyHud.SLOT);
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        ControlsArt.sprite(graphics, "panel", panel.left(), panel.top(), panel.width(), panel.height());
        for (int i = 0; i < lines.size(); i++) {
            graphics.text(font, lines.get(i), panel.left() + PAD, panel.top() + PAD + i * LINE, ControlsArt.CREAM, false);
        }
        centered(graphics, 0, Component.translatable("screen.coi.keys_per_row", KeyHud.columns(width)));
        centered(graphics, 1, Component.translatable("screen.coi.keys_gap", ModConfig.getSettings().keysGap));
        super.extractRenderState(graphics);
        drawTray(graphics);
        // over the panel, or a key dragged under it could not be found again
        graphics.nextStratum();
        KeyHud.draw(graphics, true);
        int slot = pressed != NONE ? pressed : KeyHud.slotAt(graphics.mouseX(), graphics.mouseY(), width, height);
        if (slot != NONE) {
            ScreenRectangle place = KeyHud.place(slot, width, height);
            graphics.outline(place.left() - 1, place.top() - 1, place.width() + 2, place.height() + 2, ControlsArt.GOLD);
        }
    }

    private void centered(GuiGraphicsExtractor graphics, int column, Component text) {
        String cut = ControlsArt.cut(font, text.getString(), half() - 2 * ROW - 4);
        graphics.text(font, cut, columnLeft(column) + (half() - font.width(cut)) / 2, rowsTop + 2 * (ROW + GAP) + 6, ControlsArt.CREAM, false);
    }

    private void drawTray(GuiGraphicsExtractor graphics) {
        List<Integer> hidden = KeyHud.hidden();
        if (hidden.isEmpty()) return;
        graphics.text(font, Component.translatable("screen.coi.keys_hidden"), panel.left() + PAD, trayTop, ControlsArt.QUIET, false);
        for (int i = 0; i < hidden.size(); i++) {
            ScreenRectangle place = trayPlace(i);
            graphics.enableScissor(place.left(), place.top(), place.right(), place.bottom());
            KeyHud.draw(graphics, hidden.get(i), place.left(), place.top(), 1);
            graphics.disableScissor();
        }
    }

    @Override
    public boolean mouseClicked(@NonNull MouseButtonEvent event, boolean doubleClick) {
        Settings settings = ModConfig.getSettings();
        int slot = KeyHud.slotAt(event.x(), event.y(), width, height);
        if (slot == NONE) {
            List<Integer> hidden = KeyHud.hidden();
            for (int i = 0; i < hidden.size(); i++) {
                if (!trayPlace(i).containsPoint((int) event.x(), (int) event.y())) continue;
                Integer back = hidden.get(i);
                change(() -> settings.keysHidden.remove(back));
                return true;
            }
            return super.mouseClicked(event, doubleClick);
        }
        if (event.isRightMouse()) {
            change(() -> settings.keysAlone.remove(slot));
        } else if (event.isLeftMouse()) {
            pressed = slot;
            moving = false;
            pressX = event.x();
            pressY = event.y();
        }
        return true;
    }

    @Override
    public boolean mouseDragged(@NonNull MouseButtonEvent event, double dragX, double dragY) {
        if (pressed == NONE) return super.mouseDragged(event, dragX, dragY);
        if (!moving) {
            if (Math.abs(event.x() - pressX) < DRAG && Math.abs(event.y() - pressY) < DRAG) return true;
            moving = true;
            if (minecraft.hasShiftDown()) KeyHud.separate(pressed, width, height);
            ScreenRectangle place = KeyHud.place(pressed, width, height);
            grabX = pressX - place.left();
            grabY = pressY - place.top();
        }
        KeyHud.move(pressed, (int) Math.round(event.x() - grabX), (int) Math.round(event.y() - grabY), width, height);
        return true;
    }

    @Override
    public boolean mouseReleased(@NonNull MouseButtonEvent event) {
        int slot = pressed;
        pressed = NONE;
        if (slot == NONE) return super.mouseReleased(event);
        if (moving) ModConfig.save();
        else change(() -> ModConfig.getSettings().keysHidden.add(slot));
        return true;
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        int slot = KeyHud.slotAt(mouseX, mouseY, width, height);
        if (verticalAmount == 0 && horizontalAmount == 0) return false;
        // with Shift down macOS turns the wheel sideways
        float step = STEP * (float) Math.signum(verticalAmount == 0 ? horizontalAmount : verticalAmount);
        if (slot != NONE && minecraft.hasShiftDown()) KeyHud.separate(slot, width, height);
        change(() -> KeyHud.resize(slot, step));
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
