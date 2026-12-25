package dev.ua.ikeepcalm.coi.screen.controls;

import dev.ua.ikeepcalm.coi.ui.BookArt;
import lombok.Setter;
import lombok.experimental.Accessors;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.input.InputWithModifiers;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.List;

@Setter
@Accessors(fluent = true)
class BookButton extends AbstractButton {

    static final int GAP = 4;
    private static final int DULL = 0xA014111C;

    private final Runnable onPress;
    private String sign;
    private boolean worded = true;
    private boolean chosen;
    private boolean green;
    private Component tip;

    BookButton(int x, int y, int width, int height, Component label, Runnable onPress) {
        super(x, y, width, height, label);
        this.onPress = onPress;
    }

    @Override
    public void onPress(@NonNull InputWithModifiers input) {
        onPress.run();
    }

    @Override
    protected void extractContents(@NonNull GuiGraphicsExtractor graphics) {
        Font font = Minecraft.getInstance().font;
        boolean lit = isHovered() || isFocused() && Minecraft.getInstance().getLastInputType().isKeyboard();
        BookArt.sprite(graphics, sprite(lit), getX(), getY(), getWidth(), getHeight());

        int signWidth = sign == null ? 0 : BookArt.width(sign);
        int textWidth = worded ? font.width(getMessage()) : 0;
        int gap = signWidth > 0 && textWidth > 0 ? GAP : 0;
        int left = getX() + (getWidth() - signWidth - gap - textWidth) / 2;
        int middle = getY() + getHeight() / 2;
        if (sign != null) BookArt.sign(graphics, sign, left + signWidth / 2, middle);
        if (worded) {
            graphics.text(font, getMessage(), left + signWidth + gap, middle - 4, active && chosen ? BookArt.GOLD : BookArt.CREAM, false);
        }
        if (!active) graphics.fill(getX() + 3, getY() + 3, getRight() - 3, getBottom() - 4, DULL);
        if (isHovered() && tip != null) {
            BookArt.tooltip(graphics, font, List.of(tip.getVisualOrderText()), graphics.mouseX(), graphics.mouseY());
        }
    }

    private String sprite(boolean lit) {
        if (!active) return "button_shut";
        if (chosen) return "button_down";
        return (green ? "button_green" : "button") + (lit ? "_hover" : "");
    }

    // a clicked button would keep the focus, and with it the space bar, which may be an ability key
    @Override
    public boolean shouldTakeFocusAfterInteraction() {
        return false;
    }

    @Override
    protected void updateWidgetNarration(@NonNull NarrationElementOutput output) {
        defaultButtonNarrationText(output);
    }
}
