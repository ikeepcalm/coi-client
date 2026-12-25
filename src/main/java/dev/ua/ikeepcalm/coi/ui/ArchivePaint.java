package dev.ua.ikeepcalm.coi.ui;

import net.minecraft.client.gui.GuiGraphicsExtractor;

public class ArchivePaint {
    private static final int DESK = 0xFA191D1C;
    private static final int RULE = 0xFF494C43;
    public static final int LABEL = 0xFFE4D9BF;

    private ArchivePaint() {}

    public static void folio(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        g.fill(x + 4, y + 5, x + w + 4, y + h + 5, 0x60000000);
        g.fill(x, y, x + w, y + h, DESK);
        g.outline(x, y, w, h, RULE);
        g.fill(x + 4, y + 1, x + 6, y + h - 1, 0xFF32372E);
        g.fill(x + 8, y + 1, x + 9, y + h - 1, 0xFF101410);
    }
}
