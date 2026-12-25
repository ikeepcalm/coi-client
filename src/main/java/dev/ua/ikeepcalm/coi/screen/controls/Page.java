package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import java.text.DecimalFormat;
import java.util.ArrayList;
import java.util.List;

abstract class Page {

    static final int SWITCH_WIDTH = 24;

    final ControlsScreen screen;
    final Font font;
    final String name;
    int x;
    int y;
    int width;
    int height;

    String query = "";
    private EditBox search;
    private int searchX;
    private int searchY;
    private int searchWidth;
    private int searchHeight;

    Page(ControlsScreen screen, String name) {
        this.screen = screen;
        this.font = Minecraft.getInstance().font;
        this.name = name;
    }

    Component title() {
        return Component.translatable("screen.coi.tab_" + name);
    }

    void place(int x, int y, int width, int height) {
        this.x = x;
        this.y = y;
        this.width = width;
        this.height = height;
        addWidgets();
    }

    abstract void addWidgets();

    abstract void draw(GuiGraphicsExtractor graphics, int mouseX, int mouseY);

    abstract Component hint(int mouseX, int mouseY);

    abstract boolean mouseClicked(MouseButtonEvent event);

    void mouseDragged(MouseButtonEvent event) {
    }

    void mouseReleased(MouseButtonEvent event) {
    }

    void mouseScrolled(double mouseX, double notches) {
    }

    boolean keyPressed(KeyEvent event) {
        return false;
    }

    void addSearch(int x, int y, int width, int height, String hintKey) {
        searchX = x;
        searchY = y;
        searchWidth = width;
        searchHeight = height;
        Component label = Component.translatable(hintKey);
        search = new EditBox(font, x + 20, y + (height - 8) / 2, width - 25, 9, label);
        search.setBordered(false);
        search.setMaxLength(60);
        search.setTextColor(ControlsArt.CREAM);
        search.setTextShadow(false);
        search.setValue(query);
        search.setResponder(value -> query = value);
        screen.add(search);
    }

    void drawSearch(GuiGraphicsExtractor graphics) {
        ControlsArt.sprite(graphics, "field", searchX, searchY, searchWidth, searchHeight);
        ControlsArt.sign(graphics, "glass", searchX + 10, searchY + searchHeight / 2 + 1);
        // the box would draw its own hint with a shadow
        if (query.isEmpty() && !search.isFocused()) {
            graphics.text(font, search.getMessage(), search.getX(), search.getY(), ControlsArt.QUIET, false);
        }
    }

    boolean clickSearch(MouseButtonEvent event) {
        if (!contains(searchX, searchY, searchWidth, searchHeight, event.x(), event.y())) return false;
        screen.setFocused(search);
        return true;
    }

    static boolean contains(int x, int y, int width, int height, double mouseX, double mouseY) {
        return mouseX >= x && mouseX < x + width && mouseY >= y && mouseY < y + height;
    }

    void drawPageText(GuiGraphicsExtractor graphics, Component text, int x, int y, int width) {
        for (String line : ControlsArt.wrap(font, text.getString(), width, 6)) {
            graphics.text(font, line, x, y, ControlsArt.QUIET, false);
            y += 10;
        }
    }

    Component emptyText() {
        return Component.translatable(AbilityRegistry.getAbilities().isEmpty() ? "screen.coi.no_abilities" : "screen.coi.nothing_found");
    }

    void drawAbilityTip(GuiGraphicsExtractor graphics, Binding binding, int mouseX, int mouseY, int lowest) {
        List<Component> lines = new ArrayList<>();
        AbilityInfo info = binding.info();
        lines.add(Component.literal(binding.name()).withColor(ControlsArt.GOLD));
        if (!binding.isAvailable()) lines.add(Component.translatable("screen.coi.unavailable_long").withColor(ControlsArt.WARNING));
        if (info == null) {
            ControlsArt.tooltip(graphics, font, lines, mouseX, mouseY, lowest);
            return;
        }
        if (info.sequence() >= 0 && !info.pathway().isEmpty()) {
            lines.add(Component.translatable("screen.coi.pathway_sequence",
                    Pathways.formatPathwayName(info.pathway()), info.sequence()).withColor(ControlsArt.QUIET));
        }
        cost(info).forEach(fact -> lines.add(fact.copy().withColor(ControlsArt.QUIET)));
        if (cooldownSeconds(binding) > 0) {
            lines.add(Component.translatable("screen.coi.cooldown", cooldownSeconds(binding)).withColor(ControlsArt.QUIET));
        }
        if (info.isUnavailable()) lines.add(info.lockReason().copy().withColor(ControlsArt.WARNING));
        if (!info.description().isBlank()) lines.add(Component.literal(info.description()).withColor(ControlsArt.CREAM));
        ControlsArt.tooltip(graphics, font, lines, mouseX, mouseY, lowest);
    }

    static List<Component> cost(AbilityInfo info) {
        List<Component> facts = new ArrayList<>();
        if (info.cost() > 0) facts.add(Component.translatable("screen.coi.cost", info.cost()));
        if (info.drainPerSecond() > 0) {
            facts.add(Component.translatable("screen.coi.drain", new DecimalFormat("0.#").format(info.drainPerSecond())));
        }
        return facts;
    }

    static int cooldownSeconds(Binding binding) {
        return binding.mode() != null ? binding.mode().cooldownSeconds() : binding.info().cooldownSeconds();
    }
}
