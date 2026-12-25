package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.ui.BookArt;
import lombok.Setter;
import net.minecraft.client.gui.GuiGraphicsExtractor;

class ScrollArea {

    static final int BAR = 6;
    private static final int SHORTEST_THUMB = 16;
    private static final int STEP = 24;

    int x;
    int y;
    int width;
    int height;
    @Setter
    private int contentHeight;
    private int offset;
    private boolean dragged;

    void place(int x, int y, int width, int height) {
        this.x = x;
        this.y = y;
        this.width = width;
        this.height = height;
    }

    int top() {
        offset = Math.clamp(offset, 0, hidden());
        return y - offset;
    }

    void reset() {
        offset = 0;
    }

    private int hidden() {
        return Math.max(0, contentHeight - height);
    }

    boolean contains(double mouseX, double mouseY) {
        return mouseX >= x && mouseX < x + width && mouseY >= y && mouseY < y + height;
    }

    void clip(GuiGraphicsExtractor graphics) {
        graphics.enableScissor(x, y, x + width, y + height);
    }

    void drawBar(GuiGraphicsExtractor graphics) {
        if (hidden() == 0) return;
        BookArt.sprite(graphics, "scroll_track", x + width - BAR, y, BAR, height);
        BookArt.sprite(graphics, "scroll_thumb", x + width - BAR, y + (height - thumb()) * offset / hidden(), BAR, thumb());
    }

    private int thumb() {
        return Math.max(SHORTEST_THUMB, height * height / contentHeight);
    }

    void scroll(double notches) {
        offset -= (int) Math.round(notches * STEP);
    }

    boolean grab(double mouseX, double mouseY) {
        dragged = hidden() > 0 && contains(mouseX, mouseY) && mouseX >= x + width - BAR;
        drag(mouseY);
        return dragged;
    }

    void drag(double mouseY) {
        if (dragged) offset = (int) Math.round((mouseY - y - thumb() / 2.0) / (height - thumb()) * hidden());
    }

    void release() {
        dragged = false;
    }
}
