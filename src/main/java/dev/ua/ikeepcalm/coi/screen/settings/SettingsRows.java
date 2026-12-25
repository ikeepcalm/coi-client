package dev.ua.ikeepcalm.coi.screen.settings;

import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.components.*;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.IntConsumer;

/**
 * Builds the rows of {@link HudSettingsScreen}'s scrollable card down a running cursor. Each row
 * is remembered with its Y offset from the viewport top, so the screen can reposition and hide
 * the lot on a scroll without knowing what any of them are.
 */
final class SettingsRows {

    static final int ROW_STRIDE = 26;
    private static final int FIELD_WIDTH = 52;
    private static final int INDENT = 10;

    /** A tighter stride than a real row, so a hint reads as a caption. */
    private static final int HINT_STRIDE = 18;

    record ContentWidget(AbstractWidget widget, int baseY) {
    }

    private final Font font;
    private final int contentX;
    private final int contentW;
    private final Consumer<AbstractWidget> register;

    private final List<ContentWidget> widgets = new ArrayList<>();
    private int cursor;

    SettingsRows(Font font, int contentX, int contentW,
                 Consumer<AbstractWidget> register) {
        this.font = font;
        this.contentX = contentX;
        this.contentW = contentW;
        this.register = register;
    }

    List<ContentWidget> widgets() {
        return widgets;
    }

    /** Total height of everything built so far. */
    int cursor() {
        return cursor;
    }

    void contentRow(AbstractWidget widget) {
        widgets.add(new ContentWidget(widget, cursor));
        register.accept(widget);
        cursor += ROW_STRIDE;
    }

    void headerRow(Component label) {
        contentRow(new StringWidget(contentX + INDENT, 0, contentW - INDENT * 2, 20, label, font));
    }

    void hintRow(Component label) {
        StringWidget hint = new StringWidget(contentX + INDENT, 0, contentW - INDENT * 2, 14,
                label.copy().withStyle(ChatFormatting.GRAY), font);
        widgets.add(new ContentWidget(hint, cursor));
        register.accept(hint);
        cursor += HINT_STRIDE;
    }

    void checkboxRow(Component label, boolean selected, Consumer<Boolean> setter) {
        Checkbox checkbox = Checkbox.builder(label, font)
                .pos(contentX + INDENT, 0)
                .maxWidth(contentW - INDENT * 2)
                .onValueChange((box, checked) -> setter.accept(checked))
                .selected(selected)
                .build();
        contentRow(checkbox);
    }

    void intRow(Component label, Component fieldLabel, int min, int max, int initialValue, IntConsumer setter) {
        final EditBox[] fieldRef = new EditBox[1];
        int clampedInitial = Math.clamp(initialValue, min, max);
        double sliderValue = (clampedInitial - min) / (double) (max - min);
        int sliderW = sliderWidth();

        AbstractSliderButton slider = new AbstractSliderButton(contentX + INDENT, 0, sliderW, 20,
                label.copy().append(": " + clampedInitial), sliderValue) {
            @Override
            protected void updateMessage() {
                int value = min + (int) Math.round(this.value * (max - min));
                setter.accept(value);
                this.setMessage(label.copy().append(": " + value));
                if (fieldRef[0] != null) {
                    fieldRef[0].setValue(String.valueOf(value));
                }
            }

            @Override
            protected void applyValue() {
                updateMessage();
            }
        };

        EditBox field = new EditBox(font, contentX + INDENT + sliderW + 6, 0, FIELD_WIDTH, 20, fieldLabel);
        field.setValue(String.valueOf(clampedInitial));
        field.setResponder(text -> {
            try {
                setter.accept(Math.clamp(Integer.parseInt(text), min, max));
            } catch (NumberFormatException ignored) {
            }
        });
        fieldRef[0] = field;

        widgets.add(new ContentWidget(slider, cursor));
        register.accept(slider);
        contentRow(field); // advances the cursor for the pair
    }

    /** A slider and its number field share a row; the field takes the right edge. */
    private int sliderWidth() {
        return contentW - INDENT * 2 - FIELD_WIDTH - 6;
    }
}
