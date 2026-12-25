package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.domain.ability.service.PassiveSwitches;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

class PassivesPage extends Page {

    private static final int HEAD = 28;
    private static final int STRIDE = 31;
    private static final int GAP = 5;
    private static final int COLUMN_GAP = 7;
    private static final int WIDEST_SEARCH = 150;
    private static final int TILE = 20;

    private final ScrollArea rows = new ScrollArea();
    final Map<ScreenRectangle, AbilityInfo> places = new LinkedHashMap<>();
    private int countX;

    PassivesPage(ControlsScreen screen) {
        super(screen, "passives");
    }

    @Override
    void addWidgets() {
        int buttonX = x + width - 6;
        buttonX = addAllButton(buttonX, "screen.coi.all_off", false);
        buttonX = addAllButton(buttonX, "screen.coi.all_on", true);
        int searchWidth = Math.min(WIDEST_SEARCH, buttonX - x - 24 - font.width(count(99, 99)));
        addSearch(x + 5, y + 5, searchWidth, 18, "screen.coi.search");
        countX = x + 5 + searchWidth + 10;
        rows.place(x + 5, y + HEAD, width - 10, height - HEAD - 5);
    }

    private int addAllButton(int right, String label, boolean active) {
        Component text = Component.translatable(label);
        int buttonWidth = Math.max(width >= 400 ? 66 : 0, font.width(text) + 14);
        screen.add(new ControlsButton(right - buttonWidth, y + 4, buttonWidth, 20, text, () -> PassiveSwitches.requestAll(switchable(), active))
                .green(active));
        return right - buttonWidth - 4;
    }

    private static List<AbilityInfo> passives(String query) {
        return AbilityRegistry.search(query).stream().filter(AbilityInfo::isPassive)
                .sorted(Comparator.comparing(AbilityInfo::isAlwaysOn)).toList();
    }

    private static List<AbilityInfo> switchable() {
        return passives("").stream().filter(passive -> !passive.isAlwaysOn() && !passive.isUnavailable()).toList();
    }

    private static Component count(long on, int all) {
        return Component.translatable("screen.coi.passives_on", on, all);
    }

    @Override
    void draw(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        ControlsArt.sprite(graphics, "panel", x, y, width, height);
        drawSearch(graphics);
        List<AbilityInfo> all = passives("");
        long on = all.stream().filter(passive -> passive.active() || passive.isAlwaysOn()).count();
        graphics.text(font, count(on, all.size()), countX, y + 10, ControlsArt.CREAM, false);

        List<AbilityInfo> found = passives(query);
        placeRows(found);
        if (found.isEmpty()) drawPageText(graphics, emptyText(), rows.x + 1, rows.y + 4, rows.width);
        rows.clip(graphics);
        places.forEach((place, passive) -> drawRow(graphics, place, passive, passive == passiveAt(mouseX, mouseY)));
        graphics.disableScissor();
        rows.drawBar(graphics);

        // only over the picture: over the whole row it would hide the rows to click next
        places.forEach((place, passive) -> {
            if (passive == passiveAt(mouseX, mouseY) && mouseX < place.left() + TILE + 3) {
                drawAbilityTip(graphics, Binding.plain(passive), mouseX, mouseY, y + height);
            }
        });
    }

    private void placeRows(List<AbilityInfo> passives) {
        places.clear();
        int contentHeight = Math.ceilDiv(passives.size(), 2) * STRIDE - GAP;
        rows.setContentHeight(contentHeight);
        int room = rows.width - (contentHeight > rows.height ? ScrollArea.BAR + GAP : 0);
        int rowWidth = (room - COLUMN_GAP) / 2;
        for (int i = 0; i < passives.size(); i++) {
            places.put(new ScreenRectangle(rows.x + i % 2 * (rowWidth + COLUMN_GAP), rows.top() + i / 2 * STRIDE, rowWidth, STRIDE - GAP),
                    passives.get(i));
        }
    }

    private void drawRow(GuiGraphicsExtractor graphics, ScreenRectangle row, AbilityInfo passive, boolean hovered) {
        boolean shut = passive.isAlwaysOn() || passive.isUnavailable();
        ControlsArt.sprite(graphics, shut ? "row_shut" : hovered ? "row_hover" : "row", row.left(), row.top(), row.width(), row.height());
        ControlsArt.sprite(graphics, "tile", row.left() + 3, row.top() + 3, TILE, TILE);
        AbilityIcons.draw(graphics, Binding.plain(passive), row.left() + 5, row.top() + 5, 16);

        int end = row.right() - 6;
        int middle = row.top() + row.height() / 2;
        if (passive.isUnavailable()) {
            ControlsArt.sign(graphics, "lock", end - SWITCH_WIDTH / 2, middle);
            end -= SWITCH_WIDTH;
        } else if (passive.isAlwaysOn()) {
            Component always = Component.translatable("screen.coi.always_on");
            end -= font.width(always);
            graphics.text(font, always, end, middle - 4, ControlsArt.QUIET, false);
        } else {
            ControlsArt.sign(graphics, PassiveSwitches.isWaiting(passive) ? "switch_wait" : passive.active() ? "switch_on" : "switch_off",
                    end - SWITCH_WIDTH / 2, middle);
            end -= SWITCH_WIDTH;
        }
        drawName(graphics, passive, row.left() + TILE + 7, end - 3, middle);
    }

    private void drawName(GuiGraphicsExtractor graphics, AbilityInfo passive, int textX, int textEnd, int middle) {
        List<String> lines = ControlsArt.wrap(font, passive.localizedName(), textEnd - textX, passive.isUnavailable() ? 1 : 2);
        int textY = middle - 4 - (lines.size() - 1) * 5;
        if (passive.isUnavailable()) {
            textY -= 5;
            graphics.text(font, ControlsArt.cut(font, passive.lockReason().getString(), textEnd - textX), textX, textY + 10, ControlsArt.QUIET, false);
        }
        for (String line : lines) {
            graphics.text(font, line, textX, textY, passive.isUnavailable() ? ControlsArt.QUIET : ControlsArt.CREAM, false);
            textY += 10;
        }
    }

    private AbilityInfo passiveAt(double mouseX, double mouseY) {
        if (!rows.contains(mouseX, mouseY)) return null;
        for (var place : places.entrySet()) {
            if (place.getKey().containsPoint((int) mouseX, (int) mouseY)) return place.getValue();
        }
        return null;
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        if (!event.isLeftMouse()) return false;
        if (clickSearch(event) || rows.grab(event.x(), event.y())) return true;
        AbilityInfo passive = passiveAt(event.x(), event.y());
        if (passive == null || PassiveSwitches.isWaiting(passive)) return false;
        Component refusal = refusal(passive);
        if (refusal != null) {
            screen.refuse(refusal);
            return true;
        }
        PassiveSwitches.request(passive, !passive.active());
        screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
        return true;
    }

    /** Why this one has no switch, or null when it has one. */
    private static Component refusal(AbilityInfo passive) {
        if (passive.isUnavailable()) return passive.lockReason();
        return passive.isAlwaysOn() ? Component.translatable("screen.coi.hint_always_on") : null;
    }

    @Override
    void mouseDragged(MouseButtonEvent event) {
        rows.drag(event.y());
    }

    @Override
    void mouseReleased(MouseButtonEvent event) {
        rows.release();
    }

    @Override
    void mouseScrolled(double mouseX, double notches) {
        rows.scroll(notches);
    }

    @Override
    Component hint(int mouseX, int mouseY) {
        AbilityInfo passive = passiveAt(mouseX, mouseY);
        Component refusal = passive == null ? null : refusal(passive);
        return refusal != null ? refusal : Component.translatable("screen.coi.hint_switch");
    }
}
