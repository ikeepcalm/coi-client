package dev.ua.ikeepcalm.coi.screen.settings;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.screen.ScrollbarPainter;
import dev.ua.ikeepcalm.coi.screen.settings.SettingsRows.ContentWidget;
import dev.ua.ikeepcalm.coi.ui.CoiStyle;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import org.jspecify.annotations.NonNull;

/**
 * This class owns the card, the scrolling and the bottom row; {@link SettingsRows} builds the
 * rows.
 */
public class HudSettingsScreen extends Screen {

    /** Fits the card between the title and the bottom buttons. */
    private static final int COMPACT_HEIGHT = 300;

    private final Screen parent;
    private ModConfig.Settings settings;
    private double scrollOffset = 0;

    private SettingsRows rows;
    private int contentX, contentW, viewportTop, viewportBottom, contentH, buttonY;
    private Button resetButton;

    public HudSettingsScreen(Screen parent) {
        super(Component.translatable("screen.coi.hud_settings"));
        this.parent = parent;
        this.settings = ModConfig.copyOf(ModConfig.getSettings());
    }

    private boolean compact() {
        return this.height < COMPACT_HEIGHT;
    }

    private int cardTop() {
        return compact() ? 18 : 30;
    }

    @Override
    protected void init() {
        this.clearWidgets();

        contentW = CoiStyle.formWidth(this.width);
        contentX = (this.width - contentW) / 2;
        viewportTop = cardTop() + 8;

        buildRows();

        contentH = Math.max(0, rows.cursor() - (SettingsRows.ROW_STRIDE - 20));

        viewportBottom = Math.min(this.height - (compact() ? 34 : 44), viewportTop + contentH);
        buttonY = Math.min(this.height - (compact() ? 24 : 30), viewportBottom + 14);

        addBottomRow();
        applyScroll();
    }

    private void buildRows() {
        rows = new SettingsRows(this.font, contentX, contentW, this::addRenderableWidget);

        rows.intRow(Component.translatable("screen.coi.key_slots"), Component.translatable("screen.coi.key_slots_field"),
                1, AbilityBindings.MAX_ABILITIES, settings.activeAbilitySlots, value -> settings.activeAbilitySlots = value);
        rows.intRow(Component.translatable("screen.coi.wheel_slots"), Component.translatable("screen.coi.wheel_slots_field"),
                ModConfig.MIN_WHEEL_SLOTS, AbilityBindings.MAX_WHEEL_SIZE, settings.wheelSlots, value -> settings.wheelSlots = value);

        rows.checkboxRow(Component.translatable("screen.coi.coi_title_screen"), settings.coiTitleScreen,
                checked -> settings.coiTitleScreen = checked);
        rows.hintRow(Component.translatable("screen.coi.coi_title_screen_hint"));

        rows.headerRow(Component.translatable("screen.coi.accessibility_section"));
        rows.checkboxRow(Component.translatable("screen.coi.epilepsy_mode"), settings.epilepsyMode,
                checked -> settings.epilepsyMode = checked);
        rows.checkboxRow(Component.translatable("screen.coi.enable_hallucinations"), settings.enableHallucinations,
                checked -> settings.enableHallucinations = checked);

        rows.headerRow(Component.translatable("screen.coi.integrations_section"));
        rows.checkboxRow(Component.translatable("screen.coi.enable_discord_presence"), settings.enableDiscordPresence,
                checked -> settings.enableDiscordPresence = checked);
        rows.checkboxRow(Component.translatable("screen.coi.presence_show_madness"), settings.presenceShowMadness,
                checked -> settings.presenceShowMadness = checked);
    }

    private void addBottomRow() {
        int buttonW = (contentW - 8) / 3;
        resetButton = Button.builder(Component.translatable("screen.coi.reset_defaults"),
                button -> {
                    settings = new ModConfig.Settings();
                    this.init();
                }).bounds(contentX, buttonY, buttonW, 20).build();
        this.addRenderableWidget(resetButton);

        this.addRenderableWidget(Button.builder(Component.translatable("gui.cancel"), button -> this.onClose())
                .bounds(contentX + buttonW + 4, buttonY, buttonW, 20).build());

        this.addRenderableWidget(Button.builder(Component.translatable("gui.done"),
                button -> {
                    boolean calmChanged = settings.epilepsyMode != ModConfig.getSettings().epilepsyMode;
                    ModConfig.setSettings(settings);
                    if (calmChanged) CoiNetworking.sendHello();
                    this.onClose();
                }).bounds(contentX + (buttonW + 4) * 2, buttonY, buttonW, 20).build());
    }

    private double maxScroll() {
        return Math.max(0, contentH - (viewportBottom - viewportTop));
    }

    private void applyScroll() {
        scrollOffset = Math.clamp(scrollOffset, 0, maxScroll());
        for (ContentWidget content : rows.widgets()) {
            int y = viewportTop + content.baseY() - (int) scrollOffset;
            content.widget().setY(y);
            content.widget().setVisible(y >= viewportTop - 2 && y + content.widget().getHeight() <= viewportBottom + 2);
        }
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        if (super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount)) {
            return true;
        }
        scrollOffset = Math.clamp(scrollOffset - verticalAmount * SettingsRows.ROW_STRIDE, 0, maxScroll());
        applyScroll();
        return true;
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        int mouseX = graphics.mouseX();
        int mouseY = graphics.mouseY();
        graphics.fill(0, 0, this.width, this.height, CoiStyle.SCRIM);
        graphics.centeredText(this.font, this.title, this.width / 2, compact() ? 5 : 12, CoiStyle.ACCENT);
        CoiStyle.drawCard(graphics, contentX, cardTop(), contentW, viewportBottom + 8 - cardTop());

        super.extractRenderState(graphics);

        ScrollbarPainter.draw(graphics, contentX + contentW + 4, viewportTop, viewportBottom,
                contentH, scrollOffset, maxScroll());

        if (resetButton.isHovered()) {
            graphics.setTooltipForNextFrame(this.font, Component.translatable("screen.coi.reset_defaults.tooltip"), mouseX, mouseY);
        }
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(this.parent);
    }
}
