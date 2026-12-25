package dev.ua.ikeepcalm.coi.screen.ability;

/**
 * These unequal row heights are why every scroll calculation in the picker is in pixels.
 */
final class PickerMetrics {

    /** Rows are not uniform: only ability rows carry two text lines. */
    static final int ROW_H = 26;
    static final int HEADER_H = 13;
    static final int MESSAGE_H = 18;

    static final int PAD = 8;

    private PickerMetrics() {
    }
}
