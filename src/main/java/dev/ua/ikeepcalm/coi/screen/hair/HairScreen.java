package dev.ua.ikeepcalm.coi.screen.hair;

import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.hair.Hair;
import dev.ua.ikeepcalm.coi.domain.hair.HairColour;
import dev.ua.ikeepcalm.coi.domain.hair.HairMask;
import dev.ua.ikeepcalm.coi.domain.hair.SkinPixels;
import dev.ua.ikeepcalm.coi.network.CoiNetworking;
import dev.ua.ikeepcalm.coi.screen.controls.ControlsButton;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.social.EntityPortraitWidget;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import org.jspecify.annotations.NonNull;

import java.util.BitSet;
import java.util.List;

/** The own skin unfolded: the player marks which of its pixels are hair and sees their pathway's colour. */
public class HairScreen extends Screen {

    /** A face of the body: its corner and size on the skin, and where it lies in the unfolded picture. */
    record Part(int u, int v, int width, int height, int x, int y) {
    }

    // right, front, left, back in a row, the top over the front; the second layer lies 32 to the right on the skin
    private static final List<Part> HEAD = List.of(new Part(8, 0, 8, 8, 8, 0), new Part(0, 8, 8, 8, 0, 8),
            new Part(8, 8, 8, 8, 8, 8), new Part(16, 8, 8, 8, 16, 8), new Part(24, 8, 8, 8, 24, 8));
    // front and back of the trunk, where long hair falls; its second layer lies 16 lower
    private static final List<Part> BODY = List.of(new Part(20, 20, 8, 12, 4, 2), new Part(32, 20, 8, 12, 20, 2));
    private static final int COLUMNS = 32;
    private static final int ROWS = 16;

    private static final int WIDEST = 460;
    private static final int TALLEST = 250;
    private static final int PAD = 10;
    private static final int LINE = 10;
    private static final int BUTTON_HEIGHT = 20;
    private static final int GAP = 4;
    private static final int EMPTY = 0xFF15131F;
    private static final int GRID = 0x30000000;

    private final Screen parent;
    private Identifier skin;
    private int[] pixels;
    private BitSet hair = new BitSet();
    private int[] painted = {};
    private HairColour colour;
    private boolean body;
    private boolean outer;
    private boolean changed;
    private List<String> lines = List.of();
    private ScreenRectangle panel;
    private ScreenRectangle portrait;
    private ScreenRectangle picture;
    private int cell;

    public HairScreen(Screen parent) {
        super(Component.translatable("screen.coi.hair"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        if (minecraft.player == null) return;
        if (pixels == null) load();
        int panelWidth = Math.min(WIDEST, width - 12);
        int panelHeight = Math.min(TALLEST, height - 12);
        panel = new ScreenRectangle((width - panelWidth) / 2, (height - panelHeight) / 2, panelWidth, panelHeight);
        String hint = Component.translatable(pixels == null ? "screen.coi.hair_no_skin" : "screen.coi.hair_hint").getString();
        lines = ControlsArt.wrap(font, hint, panelWidth - 2 * PAD, 3);
        int top = panel.top() + PAD + lines.size() * LINE + 2;
        int bottom = panel.bottom() - PAD - BUTTON_HEIGHT - 6;
        int portraitWidth = panelWidth / 4;
        portrait = new ScreenRectangle(panel.left() + PAD, top, portraitWidth, bottom - top);
        int room = panel.right() - PAD - portrait.right() - 8;
        cell = Math.max(3, Math.min(room / COLUMNS, (bottom - top) / ROWS));
        picture = new ScreenRectangle(portrait.right() + 8 + (room - cell * COLUMNS) / 2, top + (bottom - top - cell * ROWS) / 2, cell * COLUMNS, cell * ROWS);

        button(0, body ? "hair_body" : "hair_head", () -> body = !body);
        button(1, outer ? "hair_outer" : "hair_inner", () -> outer = !outer);
        button(2, "hair_find", () -> choose(null));
        button(3, "hair_clear", () -> choose(new BitSet()));
        button(4, "done", this::onClose).green(true);
        Hair.tryOn(colour);
    }

    private void load() {
        skin = minecraft.player.getSkin().body().texturePath();
        pixels = SkinPixels.of(skin);
        HairColour own = HairColour.of(AppearanceState.traits(minecraft.player.getUUID().toString()));
        colour = own == null ? HairColour.RED : own;
        if (pixels == null) return;
        outer = HEAD.stream().anyMatch(part -> pixels[part.v * HairMask.SIZE + 32 + part.u + part.width / 2] >>> 24 > 127);
        String mask = ModConfig.getSettings().hair.get(Hair.name(skin));
        BitSet marked = mask == null ? null : HairMask.read(mask);
        hair = marked == null ? HairMask.find(pixels) : marked;
        painted = colour.paint(pixels, hair);
    }

    private ControlsButton button(int column, String label, Runnable action) {
        int wide = (panel.width() - 2 * PAD - 4 * GAP) / 5;
        ControlsButton button = new ControlsButton(panel.left() + PAD + column * (wide + GAP), panel.bottom() - PAD - BUTTON_HEIGHT, wide, BUTTON_HEIGHT,
                Component.translatable("screen.coi." + label), () -> {
            action.run();
            if (minecraft.gui.screen() == this) rebuildWidgets();
        });
        button.active = pixels != null || column == 4;
        return addRenderableWidget(button);
    }

    /** @param marked null lets the mod find it again */
    private void choose(BitSet marked) {
        String name = Hair.name(skin);
        hair = marked == null ? HairMask.find(pixels) : marked;
        painted = colour.paint(pixels, hair);
        // the last changed one goes to the end: the server is told the newest
        ModConfig.getSettings().hair.remove(name);
        if (marked != null) ModConfig.getSettings().hair.put(name, HairMask.write(marked));
        changed = true;
    }

    private int at(double mouseX, double mouseY) {
        if (pixels == null || !picture.containsPoint((int) mouseX, (int) mouseY)) return -1;
        int x = ((int) mouseX - picture.left()) / cell;
        int y = ((int) mouseY - picture.top()) / cell;
        for (Part part : body ? BODY : HEAD) {
            if (x >= part.x && x < part.x + part.width && y >= part.y && y < part.y + part.height) {
                int at = index(part, x - part.x, y - part.y);
                return pixels[at] >>> 24 < 128 ? -1 : at;
            }
        }
        return -1;
    }

    private int index(Part part, int x, int y) {
        int u = part.u + x + (outer && !body ? 32 : 0);
        int v = part.v + y + (outer && body ? 16 : 0);
        return v * HairMask.SIZE + u;
    }

    private boolean mark(MouseButtonEvent event) {
        int at = at(event.x(), event.y());
        if (at < 0 || !event.isLeftMouse() && !event.isRightMouse()) return false;
        if (hair.get(at) != event.isLeftMouse()) {
            BitSet marked = (BitSet) hair.clone();
            marked.set(at, event.isLeftMouse());
            choose(marked);
        }
        return true;
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        if (panel == null) return;
        ControlsArt.sprite(graphics, "panel", panel.left(), panel.top(), panel.width(), panel.height());
        for (int i = 0; i < lines.size(); i++) {
            graphics.text(font, lines.get(i), panel.left() + PAD, panel.top() + PAD + i * LINE, ControlsArt.CREAM, false);
        }
        if (minecraft.player != null) {
            graphics.fill(portrait.left(), portrait.top(), portrait.right(), portrait.bottom(), EMPTY);
            EntityPortraitWidget.extractEntityInInventoryFollowsMouse(graphics, portrait.left(), portrait.top(), portrait.right(), portrait.bottom(),
                    Math.min(portrait.width(), portrait.height() / 2) * 3 / 4, 0.0625f, minecraft.player);
        }
        if (pixels != null) drawSkin(graphics);
        super.extractRenderState(graphics);
    }

    private void drawSkin(GuiGraphicsExtractor graphics) {
        int hovered = at(graphics.mouseX(), graphics.mouseY());
        for (Part part : body ? BODY : HEAD) {
            for (int y = 0; y < part.height; y++) {
                for (int x = 0; x < part.width; x++) {
                    int at = index(part, x, y);
                    int left = picture.left() + (part.x + x) * cell;
                    int top = picture.top() + (part.y + y) * cell;
                    boolean clear = pixels[at] >>> 24 < 128;
                    graphics.fill(left, top, left + cell, top + cell, clear ? EMPTY : 0xFF000000 | (hair.get(at) ? painted : pixels)[at]);
                    if (hair.get(at) && !clear) graphics.fill(left, top, left + 1 + cell / 5, top + 1 + cell / 5, ControlsArt.GOLD);
                    if (at == hovered) graphics.outline(left, top, cell, cell, ControlsArt.CREAM);
                }
            }
            for (int x = 1; x < part.width; x++) {
                int left = picture.left() + (part.x + x) * cell;
                graphics.fill(left, picture.top() + part.y * cell, left + 1, picture.top() + (part.y + part.height) * cell, GRID);
            }
            graphics.outline(picture.left() + part.x * cell - 1, picture.top() + part.y * cell - 1, part.width * cell + 1, part.height * cell + 1, ControlsArt.QUIET);
        }
    }

    ScreenRectangle place(int x, int y) {
        return new ScreenRectangle(picture.left() + x * cell, picture.top() + y * cell, cell, cell);
    }

    BitSet marked() {
        return hair;
    }

    @Override
    public boolean mouseClicked(@NonNull MouseButtonEvent event, boolean doubleClick) {
        return mark(event) || super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(@NonNull MouseButtonEvent event, double dragX, double dragY) {
        return mark(event) || super.mouseDragged(event, dragX, dragY);
    }

    @Override
    public void removed() {
        Hair.tryOn(null);
        Hair.reset();
        if (!changed) return;
        changed = false;
        ModConfig.save();
        CoiNetworking.sendHello();
    }

    @Override
    public void onClose() {
        minecraft.gui.setScreen(parent);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
