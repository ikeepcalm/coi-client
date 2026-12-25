package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.HeldBinding;
import dev.ua.ikeepcalm.coi.domain.ability.service.PassiveSwitches;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import org.jspecify.annotations.NonNull;

import java.util.List;

public class ControlsScreen extends Screen {

    private static final int WIDEST = 600;
    private static final int TALLEST = 340;
    private static final int EDGE = 8;
    private static final int HEAD = 38;
    private static final int FOOT = 24;

    private static final int BUTTON_Y = 6;
    private static final int BUTTON_HEIGHT = 24;
    private static final int SQUARE = 21;
    private static final int GAP = 6;
    private static final int WIDEST_TAB_GAP = 8;
    private static final int TIGHTEST_TAB_GAP = 2;
    private static final int WIDEST_PADDING = 10;
    private static final int TIGHTEST_PADDING = 3;

    private final List<Page> tabs = List.of(new KeysPage(this), new WheelPage(this), new DrawingPage(this), new PassivesPage(this));
    private final Page settings = new SettingsPage(this);
    final KeyCaps keyCaps = new KeyCaps(this);
    Page page = tabs.getFirst();

    HeldBinding held;
    private Component notice;

    private int windowX;
    private int windowY;
    private int windowWidth;
    private int windowHeight;

    public ControlsScreen() {
        super(Component.translatable("screen.coi.ability_binding"));
    }

    @Override
    public void added() {
        super.added();
        PassiveSwitches.forgetRefusal();
        CoiNetworking.requestAbilitiesFromServer();
    }

    @Override
    protected void init() {
        windowWidth = Math.min(WIDEST, width - EDGE);
        windowHeight = Math.min(TALLEST, height - EDGE);
        windowX = (width - windowWidth) / 2;
        windowY = (height - windowHeight) / 2;
        keyCaps.forget();
        addTabs(addCorner());
        page.place(windowX + EDGE, windowY + HEAD, windowWidth - 2 * EDGE, windowHeight - HEAD - FOOT);
    }

    private int addCorner() {
        int x = windowX + windowWidth - 6 - SQUARE;
        add(square(x, Component.translatable("screen.coi.close"), this::onClose).sign("close").worded(false));
        x -= SQUARE + GAP;
        add(square(x, Component.translatable("screen.coi.settings"), () -> open(settings))
                .sign(page == settings ? "gear_chosen" : "gear").worded(false).chosen(page == settings));
        x -= 2;
        for (int set = AbilityBindings.SETS.size() - 1; set >= 0; set--) {
            int chosen = set;
            x -= SQUARE + GAP;
            String name = AbilityBindings.SETS.get(set);
            add(square(x, Component.literal(name), () -> chooseSet(chosen))
                    .chosen(set == AbilityBindings.set()).tip(Component.translatable("screen.coi.set", name)));
        }
        return x;
    }

    private ControlsButton square(int x, Component label, Runnable onPress) {
        return new ControlsButton(x, windowY + BUTTON_Y, SQUARE, BUTTON_HEIGHT, label, onPress).tip(label);
    }

    private void addTabs(int end) {
        int x = windowX + 10;
        int gap = padding(end - x, WIDEST_TAB_GAP, true) < TIGHTEST_PADDING ? TIGHTEST_TAB_GAP : WIDEST_TAB_GAP;
        boolean allWorded = padding(end - x, gap, true) >= TIGHTEST_PADDING;
        int padding = padding(end - x, gap, allWorded);
        for (Page tab : tabs) {
            boolean worded = allWorded || tab == page;
            int tabWidth = contentWidth(tab, worded) + 2 * padding;
            add(new ControlsButton(x, windowY + BUTTON_Y, tabWidth, BUTTON_HEIGHT, tab.title(), () -> open(tab))
                    .sign("tab_" + tab.name).worded(worded).chosen(tab == page).tip(worded ? null : tab.title()));
            x += tabWidth + gap;
        }
    }

    private int padding(int room, int gap, boolean allWorded) {
        int content = tabs.stream().mapToInt(tab -> contentWidth(tab, allWorded || tab == page) + gap).sum();
        return Math.min(WIDEST_PADDING, (room - content) / (2 * tabs.size()));
    }

    private int contentWidth(Page tab, boolean worded) {
        return ControlsArt.width("tab_" + tab.name) + (worded ? ControlsButton.GAP + font.width(tab.title()) : 0);
    }

    void add(AbstractWidget widget) {
        addRenderableWidget(widget);
    }

    private void open(Page next) {
        if (!(next instanceof BoardPage)) held = null;
        PassiveSwitches.forgetRefusal();
        page = next;
        rebuildWidgets();
    }

    private void chooseSet(int set) {
        // what was picked up here stays here: into the other set goes a copy
        if (held != null && set != AbilityBindings.set()) held = new HeldBinding(held.binding(), null);
        AbilityBindings.chooseSet(set);
        rebuildWidgets();
    }

    void refresh() {
        rebuildWidgets();
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        int mouseX = graphics.mouseX();
        int mouseY = graphics.mouseY();
        // the brass stands two pixels outside, or it would touch the tabs
        ControlsArt.sprite(graphics, "window", windowX - 2, windowY - 2, windowWidth + 4, windowHeight + 4);
        page.draw(graphics, mouseX, mouseY);
        super.extractRenderState(graphics);
        drawHint(graphics, mouseX, mouseY);
        if (held != null) {
            graphics.nextStratum();
            AbilityIcons.draw(graphics, font, held.binding(), mouseX - 8, mouseY - 8, 16);
        }
    }

    private void drawHint(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        boolean refused = !PassiveSwitches.refusal().isEmpty();
        Component hint = refused ? Component.literal(PassiveSwitches.refusal()) : notice != null ? notice
                : keyCaps.isWaiting() ? Component.translatable("screen.coi.hint_press_a_key") : page.hint(mouseX, mouseY);
        List<String> lines = ControlsArt.wrap(font, hint.getString(), windowWidth - 24, 2);
        int y = windowY + windowHeight - FOOT / 2 - 5 * lines.size();
        for (String line : lines) {
            graphics.text(font, line, windowX + 12, y, refused || notice != null ? ControlsArt.WARNING : ControlsArt.CREAM, false);
            y += 10;
        }
    }

    void refuse(Component reason) {
        notice = reason;
        sound(SoundEvents.BUNDLE_INSERT_FAIL);
    }

    void sound(SoundEvent event) {
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(Holder.direct(event), 1f, 0.6f));
    }

    boolean isTyping() {
        return getFocused() instanceof EditBox;
    }

    @Override
    public boolean mouseClicked(@NonNull MouseButtonEvent event, boolean doubleClick) {
        notice = null;
        PassiveSwitches.forgetRefusal();
        if (keyCaps.mouseClicked(event) || super.mouseClicked(event, doubleClick)) return true;
        clearFocus();
        return page.mouseClicked(event);
    }

    @Override
    public boolean mouseDragged(@NonNull MouseButtonEvent event, double dragX, double dragY) {
        page.mouseDragged(event);
        return super.mouseDragged(event, dragX, dragY);
    }

    @Override
    public boolean mouseReleased(@NonNull MouseButtonEvent event) {
        page.mouseReleased(event);
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        page.mouseScrolled(mouseX, verticalAmount);
        return true;
    }

    @Override
    public boolean keyPressed(@NonNull KeyEvent event) {
        // a key still held down must not bind, swap or close a second time
        if (event.repeat() && !isTyping()) return true;
        if (keyCaps.keyPressed(event) || page.keyPressed(event)) return true;
        if (isTyping() && (event.isEscape() || event.isConfirmation())) {
            clearFocus();
            return true;
        }
        if (event.isEscape() && held != null) {
            held = null;
            sound(SoundEvents.BUNDLE_REMOVE_ONE);
            return true;
        }
        if (!isTyping() && CoiKeyBindings.abilityMenu.matches(event)) {
            onClose();
            return true;
        }
        return super.keyPressed(event);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
