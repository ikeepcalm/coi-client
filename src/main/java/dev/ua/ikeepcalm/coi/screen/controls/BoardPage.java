package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.Pathways;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.domain.ability.service.Binding;
import dev.ua.ikeepcalm.coi.domain.ability.service.HeldBinding;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.BindingRow;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Util;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

abstract class BoardPage extends Page {

    static final int TILE = BindingRow.TILE;
    private static final int TILE_STRIDE = 22;
    private static final int GROUP_HEAD = 10;
    private static final int GROUP_GAP = 2;
    private static final int STRIP = 46;
    private static final int WIDEST_BOARD = 249;
    private static final int NARROWEST_SHELF = 136;
    private static final int GAP = 2;
    private static final int PAD = 5;
    private static final int CHOICE_HEIGHT = 15;
    private static final int LONGEST_CHOICE = 90;
    static final int COUNTER_WIDTH = 20;
    static final int COUNTER_HEIGHT = 17;

    // a press this long that ends elsewhere is a drag; a shorter one is a click by a fast hand
    private static final long CLICK_MILLIS = 200;
    private static final int DRAG_DISTANCE = 4;

    final Board board;
    private final ScrollArea shelf = new ScrollArea();
    // filled while drawing, so a click always meets what is on the screen
    private final Map<ScreenRectangle, Binding> tiles = new LinkedHashMap<>();
    final Map<ScreenRectangle, Binding> choices = new LinkedHashMap<>();
    private final Map<String, Integer> boundAt = new HashMap<>();
    private ScreenRectangle moreChoices;
    private int firstChoice;
    private int nextChoice;
    private Binding subject;

    private boolean grabbed;
    private int grabbedSlot;
    private long grabbedAt;
    private double grabbedX;
    private double grabbedY;

    private int leftWidth;
    int boardX;
    int boardWidth;

    BoardPage(ControlsScreen screen, String name, Board board) {
        super(screen, name);
        this.board = board;
    }

    @Override
    void addWidgets() {
        leftWidth = Math.max(NARROWEST_SHELF, width - WIDEST_BOARD);
        boardX = x + leftWidth + 4;
        boardWidth = x + width - boardX;
        shelf.place(x + PAD, y + 23, leftWidth - 2 * PAD, height - STRIP - GAP - 23 - PAD);
        addSearch(x + PAD, y + 5, leftWidth - 2 * PAD, 16, "screen.coi.search_abilities");
    }

    void addCounter(int middleX, int top, int reach) {
        int slots = AbilityBindings.slots(board);
        addCounterButton(middleX - reach - COUNTER_WIDTH, top, "minus", "screen.coi.fewer_slots", slots - 1);
        addCounterButton(middleX + reach, top, "plus", "screen.coi.more_slots", slots + 1);
    }

    private void addCounterButton(int buttonX, int top, String sign, String label, int slots) {
        ControlsButton button = new ControlsButton(buttonX, top, COUNTER_WIDTH, COUNTER_HEIGHT, Component.translatable(label), () -> {
            AbilityBindings.resize(board, slots);
            screen.refresh();
        }).sign(sign).worded(false);
        button.active = slots >= board.fewest() && slots <= board.most();
        screen.add(button);
    }

    abstract int slotAt(double mouseX, double mouseY);

    abstract void drawBoard(GuiGraphicsExtractor graphics, int mouseX, int mouseY);

    void drawBoundMark(GuiGraphicsExtractor graphics, int slot, int x, int y) {
        ControlsArt.sign(graphics, "bound", x + 3, y + TILE - 3);
    }

    Binding bound(int slot) {
        String key = AbilityBindings.key(board, slot);
        return screen.held != null && screen.held.isFrom(key) ? null : Binding.of(AbilityBindings.get(key));
    }

    @Override
    void draw(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int slot = slotAt(mouseX, mouseY);
        Binding inSlot = slot < 0 ? null : bound(slot);
        Binding tile = tileAt(mouseX, mouseY);
        describe(screen.held != null ? screen.held.binding() : inSlot != null ? inSlot : tile);

        ControlsArt.sprite(graphics, "panel", x, y, leftWidth, height - STRIP - GAP);
        ControlsArt.sprite(graphics, "panel", x, y + height - STRIP, leftWidth, STRIP);
        ControlsArt.sprite(graphics, "panel", boardX, y, boardWidth, height);
        drawSearch(graphics);
        drawShelf(graphics, mouseX, mouseY);
        if (subject != null) drawStrip(graphics, mouseX, mouseY);
        drawBoard(graphics, mouseX, mouseY);

        if (screen.held != null || explainsItself(slot, mouseX, mouseY)) return;
        // the strip already tells about a slot, and a tooltip would hide its neighbours
        Binding pointed = inSlot != null && !inSlot.isAvailable() ? inSlot : tile;
        if (pointed != null) drawAbilityTip(graphics, pointed, mouseX, mouseY, y + height - STRIP);
    }

    /** Whether the mouse is on a part of the slot that is not about its ability. */
    boolean explainsItself(int slot, double mouseX, double mouseY) {
        return slot >= 0 && onRemoveButton(slot, mouseX, mouseY);
    }

    abstract ScreenRectangle removeButton(int slot);

    private boolean onRemoveButton(int slot, double mouseX, double mouseY) {
        return removeButton(slot).containsPoint((int) mouseX, (int) mouseY);
    }

    void drawRemoveButton(GuiGraphicsExtractor graphics, int slot, int mouseX, int mouseY) {
        if (screen.held != null || bound(slot) == null) return;
        ScreenRectangle button = removeButton(slot);
        if (onRemoveButton(slot, mouseX, mouseY)) {
            ControlsArt.sprite(graphics, "row_hover", button.left(), button.top(), button.width(), button.height());
        }
        ControlsArt.sign(graphics, "remove", button.left() + button.width() / 2, button.top() + button.height() / 2);
    }

    private void describe(Binding next) {
        if (next == null) return;
        if (subject == null || !subject.abilityId().equals(next.abilityId())) firstChoice = 0;
        subject = next;
    }

    private void drawShelf(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        tiles.clear();
        boundAt.clear();
        for (int slot = AbilityBindings.slots(board) - 1; slot >= 0; slot--) {
            Binding bound = bound(slot);
            if (bound != null) boundAt.put(bound.abilityId(), slot);
        }
        List<AbilityInfo> abilities = AbilityRegistry.search(query).stream().filter(info -> !info.isAlwaysOn()).toList();
        if (abilities.isEmpty()) {
            shelf.setContentHeight(0);
            drawPageText(graphics, emptyText(), shelf.x, shelf.y + 4, shelf.width);
            return;
        }
        boolean onePathway = abilities.stream().map(AbilityInfo::pathway).distinct().count() == 1;
        int perRow = (shelf.width - ScrollArea.BAR) / TILE_STRIDE;
        int tileY = shelf.top() - TILE - GROUP_GAP;
        int column = 0;
        String group = "";
        shelf.clip(graphics);
        for (AbilityInfo info : abilities) {
            String head = groupHead(info, onePathway);
            if (!head.equals(group)) {
                tileY += TILE + GROUP_GAP;
                graphics.text(font, ControlsArt.cut(font, head, shelf.width - ScrollArea.BAR), shelf.x, tileY + 1, ControlsArt.CREAM, false);
                tileY += GROUP_HEAD;
                column = 0;
                group = head;
            } else if (column == perRow) {
                tileY += TILE_STRIDE;
                column = 0;
            }
            drawTile(graphics, info, shelf.x + column * TILE_STRIDE, tileY, mouseX, mouseY);
            column++;
        }
        graphics.disableScissor();
        shelf.setContentHeight(tileY + TILE + GROUP_GAP - shelf.top());
        shelf.drawBar(graphics);
    }

    private static String groupHead(AbilityInfo info, boolean onePathway) {
        if (info.sequence() < 0 || info.pathway().isEmpty()) return Component.translatable("screen.coi.group_other").getString();
        return onePathway ? Component.translatable("screen.coi.group_sequence", info.sequence()).getString()
                : Component.translatable("screen.coi.pathway_sequence", Pathways.formatPathwayName(info.pathway()), info.sequence()).getString();
    }

    private void drawTile(GuiGraphicsExtractor graphics, AbilityInfo info, int tileX, int tileY, int mouseX, int mouseY) {
        Binding tile = Binding.plain(info);
        tiles.put(new ScreenRectangle(tileX, tileY, TILE, TILE), tile);
        boolean held = screen.held != null && screen.held.binding().abilityId().equals(info.abilityId());
        boolean hovered = shelf.contains(mouseX, mouseY) && contains(tileX, tileY, TILE, TILE, mouseX, mouseY);
        ControlsArt.sprite(graphics, held ? "tile_held" : hovered ? "tile_hover" : "tile", tileX, tileY, TILE, TILE);
        AbilityIcons.draw(graphics, font, tile, tileX + 2, tileY + 2, 16);
        if (tile.hasModes()) ControlsArt.sign(graphics, "modes", tileX + TILE - 6, tileY + TILE - 2);
        Integer slot = boundAt.get(info.abilityId());
        if (slot != null) drawBoundMark(graphics, slot, tileX, tileY);
    }

    private void drawStrip(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int stripX = x + PAD + 1;
        int stripY = y + height - STRIP;
        int textWidth = leftWidth - 2 * PAD - 22;
        AbilityInfo info = subject.info();
        AbilityIcons.draw(graphics, font, subject, stripX, stripY + 6, 16);
        graphics.text(font, ControlsArt.cut(font, subject.name(), textWidth), stripX + 20, stripY + 5, ControlsArt.CREAM, false);
        graphics.text(font, ControlsArt.cut(font, facts(info), textWidth), stripX + 20, stripY + 15, ControlsArt.QUIET, false);

        choices.clear();
        moreChoices = null;
        if (info == null) return;
        List<Binding> all = Binding.choices(info);
        if (all.size() > 1) drawChoices(graphics, all, stripY + STRIP - CHOICE_HEIGHT - 5, mouseX, mouseY);
    }

    private String facts(AbilityInfo info) {
        if (info == null) return Component.translatable("screen.coi.unavailable").getString();
        if (info.isUnavailable()) return info.lockReason().getString();
        if (info.isPassive()) return Component.translatable("screen.coi.passive").getString();
        List<Component> facts = cost(info);
        if (cooldownSeconds(subject) > 0) facts.add(Component.translatable("screen.coi.seconds", cooldownSeconds(subject)));
        return facts.stream().map(Component::getString).collect(Collectors.joining(", "));
    }

    private void drawChoices(GuiGraphicsExtractor graphics, List<Binding> all, int choiceY, int mouseX, int mouseY) {
        int right = x + leftWidth - PAD;
        int moreWidth = 14;
        int next = Math.min(firstChoice, all.size() - 1);
        int choiceX = x + PAD;
        for (; next < all.size(); next++) {
            Binding choice = all.get(next);
            String text = ControlsArt.cut(font, choice.label().getString(), LONGEST_CHOICE);
            int choiceWidth = font.width(text) + 12;
            boolean last = next == all.size() - 1 && firstChoice == 0;
            if (choiceX + choiceWidth > right - (last ? 0 : moreWidth) && choiceX > x + PAD) break;
            ScreenRectangle place = new ScreenRectangle(choiceX, choiceY, choiceWidth, CHOICE_HEIGHT);
            ControlsArt.choice(graphics, font, text, place, choice.equals(subject), place.containsPoint(mouseX, mouseY));
            choices.put(place, choice);
            choiceX += choiceWidth + 3;
        }
        nextChoice = next == all.size() ? 0 : next;
        if (nextChoice == firstChoice) return;
        moreChoices = new ScreenRectangle(right - moreWidth, choiceY, moreWidth, CHOICE_HEIGHT);
        ControlsArt.choice(graphics, font, ">", moreChoices, false, moreChoices.containsPoint(mouseX, mouseY));
    }

    private Binding tileAt(double mouseX, double mouseY) {
        return shelf.contains(mouseX, mouseY) ? at(tiles, mouseX, mouseY) : null;
    }

    private static Binding at(Map<ScreenRectangle, Binding> places, double mouseX, double mouseY) {
        for (var place : places.entrySet()) {
            if (place.getKey().containsPoint((int) mouseX, (int) mouseY)) return place.getValue();
        }
        return null;
    }

    @Override
    boolean mouseClicked(MouseButtonEvent event) {
        int slot = slotAt(event.x(), event.y());
        if (event.isRightMouse()) {
            if (slot >= 0) empty(slot);
            return true;
        }
        if (!event.isLeftMouse()) return false;
        if (clickSearch(event) || shelf.grab(event.x(), event.y())) return true;
        if (slot >= 0) {
            clickSlot(slot, event);
            return true;
        }
        if (moreChoices != null && moreChoices.containsPoint((int) event.x(), (int) event.y())) {
            firstChoice = nextChoice;
            screen.sound(SoundEvents.UI_BUTTON_CLICK.value());
            return true;
        }
        Binding choice = at(choices, event.x(), event.y());
        if (choice != null) {
            take(new HeldBinding(choice, screen.held == null ? null : screen.held.home()), -1, event);
            return true;
        }
        Binding tile = tileAt(event.x(), event.y());
        if (tile != null && Minecraft.getInstance().hasShiftDown()) {
            putInFreeSlot(tile);
            return true;
        }
        boolean putBack = screen.held != null && (tile == null || tile.abilityId().equals(screen.held.binding().abilityId()));
        if (screen.held != null) drop();
        if (tile != null && !putBack) take(new HeldBinding(tile, null), -1, event);
        return true;
    }

    private void clickSlot(int slot, MouseButtonEvent event) {
        if (screen.held != null) {
            place(slot);
        } else if (onRemoveButton(slot, event.x(), event.y())) {
            empty(slot);
        } else if (bound(slot) != null) {
            take(new HeldBinding(bound(slot), AbilityBindings.key(board, slot)), slot, event);
        }
    }

    private void take(HeldBinding held, int slot, MouseButtonEvent event) {
        screen.held = held;
        grabbed = true;
        grabbedSlot = slot;
        grabbedAt = Util.getMillis();
        grabbedX = event.x();
        grabbedY = event.y();
        screen.sound(SoundEvents.BUNDLE_REMOVE_ONE);
    }

    void place(int slot) {
        if (refusesTemporary(screen.held.binding())) return;
        screen.held = screen.held.placeAt(board, AbilityBindings.key(board, slot));
        screen.sound(SoundEvents.BUNDLE_INSERT);
    }

    void bind(int slot, Binding binding) {
        if (refusesTemporary(binding)) return;
        AbilityBindings.put(board, slot, binding.stored());
        screen.sound(SoundEvents.BUNDLE_INSERT);
    }

    private boolean refusesTemporary(Binding binding) {
        AbilityInfo info = binding.info();
        if (info == null || !info.temporary()) return false;
        screen.refuse(Component.translatable("screen.coi.hint_temporary"));
        return true;
    }

    private void putInFreeSlot(Binding binding) {
        int free = AbilityBindings.firstFree(board, AbilityBindings.slots(board));
        if (free < 0) screen.refuse(Component.translatable("screen.coi.hint_no_free_slot"));
        else bind(free, binding);
    }

    private void empty(int slot) {
        if (bound(slot) == null) return;
        AbilityBindings.put(board, slot, null);
        screen.sound(SoundEvents.BUNDLE_DROP_CONTENTS);
    }

    private void drop() {
        screen.held.remove();
        screen.held = null;
        screen.sound(SoundEvents.BUNDLE_DROP_CONTENTS);
    }

    Binding hoveredTile(double mouseX, double mouseY) {
        return tileAt(mouseX, mouseY);
    }

    @Override
    void mouseDragged(MouseButtonEvent event) {
        shelf.drag(event.y());
    }

    @Override
    void mouseReleased(MouseButtonEvent event) {
        shelf.release();
        if (!grabbed || screen.held == null) return;
        grabbed = false;
        int slot = slotAt(event.x(), event.y());
        if (slot >= 0) {
            if (slot != grabbedSlot) place(slot);
            return;
        }
        boolean moved = Math.hypot(event.x() - grabbedX, event.y() - grabbedY) > DRAG_DISTANCE;
        if (moved && Util.getMillis() - grabbedAt > CLICK_MILLIS) drop();
    }

    @Override
    void mouseScrolled(double mouseX, double notches) {
        if (mouseX < boardX) shelf.scroll(notches);
    }

    @Override
    Component hint(int mouseX, int mouseY) {
        if (screen.held != null) {
            AbilityInfo info = screen.held.binding().info();
            if (info != null && info.temporary()) return Component.translatable("screen.coi.hint_temporary");
            if (screen.held.home() != null) return Component.translatable("screen.coi.hint_moving");
            boolean choosable = info != null && Binding.choices(info).size() > 1;
            return Component.translatable(choosable ? "screen.coi.hint_held_modes" : "screen.coi.hint_held");
        }
        int slot = slotAt(mouseX, mouseY);
        if (slot >= 0 && bound(slot) != null) {
            return Component.translatable(onRemoveButton(slot, mouseX, mouseY) ? "screen.coi.hint_remove" : "screen.coi.hint_slot");
        }
        if (at(choices, mouseX, mouseY) != null) return Component.translatable("screen.coi.hint_mode");
        Binding tile = tileAt(mouseX, mouseY);
        if (tile != null) return Component.translatable(tile.hasModes() ? "screen.coi.hint_tile_modes" : "screen.coi.hint_tile");
        return Component.translatable("screen.coi.hint_" + name);
    }
}
