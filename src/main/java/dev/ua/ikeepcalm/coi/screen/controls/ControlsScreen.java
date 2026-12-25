package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.HeldBinding;
import dev.ua.ikeepcalm.coi.domain.ability.service.PassiveSwitches;
import dev.ua.ikeepcalm.coi.input.CoiKeyBindings;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.BookArt;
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

    private static final int WIDEST = 460;
    private static final int TALLEST = 258;
    private static final int EDGE = 8;
    private static final int HEAD = 34;
    private static final int FOOT = 24;

    private static final int BUTTON_Y = 6;
    private static final int BUTTON_HEIGHT = 24;
    private static final int SQUARE = 21;
    private static final int GAP = 3;
    private static final int TAB_GAP = 4;
    private static final int WIDEST_PADDING = 10;
    private static final int TIGHTEST_PADDING = 4;

    private final List<Page> tabs = List.of(new KeysPage(this), new WheelPage(this), new DrawingPage(this), new PassivesPage(this));
    private final Page settings = new SettingsPage(this);
    Page page = tabs.getFirst();

    HeldBinding held;
    private Component notice;

    private int bookX;
    private int bookY;
    private int bookWidth;
    private int bookHeight;

    public ControlsScreen() {
        super(Component.translatable("screen.coi.ability_binding"));
    }

    @Override
    public void added() {
        super.added();
        CoiNetworking.requestAbilitiesFromServer();
    }

    @Override
    protected void init() {
        bookWidth = Math.min(WIDEST, width - EDGE);
        bookHeight = Math.min(TALLEST, height - EDGE);
        bookX = (width - bookWidth) / 2;
        bookY = (height - bookHeight) / 2;
        addTabs(addCorner());
        page.place(bookX + EDGE, bookY + HEAD, bookWidth - 2 * EDGE, bookHeight - HEAD - FOOT);
    }

    private int addCorner() {
        int x = bookX + bookWidth - 6 - SQUARE;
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

    private BookButton square(int x, Component label, Runnable onPress) {
        return new BookButton(x, bookY + BUTTON_Y, SQUARE, BUTTON_HEIGHT, label, onPress).tip(label);
    }

    private void addTabs(int end) {
        int start = bookX + 10;
        int room = end - start - 2 * TAB_GAP - tabs.size() * TAB_GAP;
        int padding = padding(room, true);
        boolean allWorded = padding >= TIGHTEST_PADDING;
        if (!allWorded) padding = padding(room, false);
        int x = start;
        for (Page tab : tabs) {
            boolean worded = allWorded || tab == page;
            int tabWidth = contentWidth(tab, worded) + 2 * padding;
            add(new BookButton(x, bookY + BUTTON_Y, tabWidth, BUTTON_HEIGHT, tab.title(), () -> open(tab))
                    .sign("tab_" + tab.name).worded(worded).chosen(tab == page).tip(worded ? null : tab.title()));
            x += tabWidth + TAB_GAP;
        }
    }

    private int padding(int room, boolean allWorded) {
        int content = tabs.stream().mapToInt(tab -> contentWidth(tab, allWorded || tab == page)).sum();
        return Math.min(WIDEST_PADDING, (room - content) / (2 * tabs.size()));
    }

    private int contentWidth(Page tab, boolean worded) {
        return BookArt.width("tab_" + tab.name) + (worded ? BookButton.GAP + font.width(tab.title()) : 0);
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
        BookArt.sprite(graphics, "book", bookX - 2, bookY - 2, bookWidth + 4, bookHeight + 4);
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
        Component hint = refused ? Component.literal(PassiveSwitches.refusal()) : notice != null ? notice : page.hint(mouseX, mouseY);
        List<String> lines = BookArt.wrap(font, hint.getString(), bookWidth - 24, 2);
        int y = bookY + bookHeight - FOOT / 2 - 5 * lines.size();
        for (String line : lines) {
            graphics.text(font, line, bookX + 12, y, refused || notice != null ? BookArt.WARNING : BookArt.CREAM, false);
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
    public void mouseMoved(double mouseX, double mouseY) {
        page.mouseMoved(mouseX, mouseY);
    }

    @Override
    public boolean mouseClicked(@NonNull MouseButtonEvent event, boolean doubleClick) {
        notice = null;
        if (page.takesClick(event) || super.mouseClicked(event, doubleClick)) return true;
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
        if (page.keyPressed(event)) return true;
        if (event.isEscape() && held != null) {
            held = null;
            sound(SoundEvents.BUNDLE_REMOVE_ONE);
            return true;
        }
        if (!isTyping() && !event.repeat() && CoiKeyBindings.abilityMenu.matches(event)) {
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
