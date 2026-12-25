package dev.ua.ikeepcalm.coi.screen.ability;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityCategories;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.ui.AbilityIcons;
import dev.ua.ikeepcalm.coi.ui.ArchivePaint;
import dev.ua.ikeepcalm.coi.ui.CoiStyle;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.input.CharacterEvent;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.function.Consumer;

/** The picker shared by all three local binding tabs. */
public class AbilityPickerOverlay {
    private record Hit(int x, int y, int w, int h, Runnable action) {
        boolean contains(double mx, double my) { return mx >= x && mx < x+w && my >= y && my < y+h; }
    }
    private final PickerModel model = new PickerModel();
    private final List<Hit> hits = new ArrayList<>();
    private boolean open;
    private Component contextTitle = Component.empty();
    private Consumer<String> onSelect;
    private EditBox search;
    private String selected;
    private int x, y, w, h, top, bottom, indexW, listScroll;
    private int keyboardHit = -1;

    public void open(Component title, String current, Consumer<String> onSelect) {
        this.open = true;
        this.contextTitle = title;
        this.onSelect = onSelect;
        this.selected = current;
        listScroll = 0;
        keyboardHit = -1;
        Font font = Minecraft.getInstance().font;
        search = new EditBox(font, 0, 0, 100, 18, Component.translatable("screen.coi.picker_search_hint"));
        search.setMaxLength(60);
        search.setHint(Component.translatable("screen.coi.picker_search_hint"));
        search.setResponder(value -> {
            model.refilter(value);
            listScroll = 0;
            select(model.filtered().isEmpty() ? null : model.filtered().getFirst());
        });
        search.setFocused(true);
        model.refilter("");
        if (selected == null && !model.filtered().isEmpty()) selected = model.filtered().getFirst();
    }

    public void close() { open = false; hits.clear(); }
    public boolean isOpen() { return open; }

    private void geometry(int screenW, int screenH) {
        w = Math.max(160, Math.min(620, screenW - 24));
        h = Math.max(120, screenH - 28);
        x = (screenW - w) / 2; y = (screenH - h) / 2;
        top = y + 77; bottom = y + h - 34;
        indexW = w - 24;
        search.setX(x + 12); search.setY(y + 37); search.setWidth(indexW);
        listScroll = Math.clamp(listScroll, 0, model.maxScroll(bottom - top));
    }

    public void render(GuiGraphicsExtractor g, Font font, int sw, int sh, int mx, int my, float delta) {
        if (!open) return;
        model.refilter(search.getValue()); // Catalogue pushes can arrive while the manual is open.
        if (selected != null && AbilityRegistry.getAbilityInfo(AbilityInfo.extractId(selected)) == null
                && !AbilityRegistry.getAvailableAbilities().contains(selected)) selected = null;
        if (selected == null && !model.filtered().isEmpty()) select(model.filtered().getFirst());
        geometry(sw, sh);
        hits.clear();
        g.fill(0, 0, sw, sh, CoiStyle.BACKDROP);
        ArchivePaint.folio(g, x, y, w, h);
        g.text(font, I18n.get("screen.coi.picker_choose"), x + 12, y + 11, ArchivePaint.LABEL, false);
        String context = font.plainSubstrByWidth(contextTitle.getString(), Math.max(20, w - 210));
        g.text(font, context, x + w - 12 - font.width(context), y + 11, CoiStyle.TEXT_MUTED, false);
        g.text(font, I18n.get("screen.coi.picker_pick_hint"), x+12, y+62, CoiStyle.TEXT_MUTED, false);
        search.extractRenderState(g);
        drawIndex(g, font, mx, my);
        int footY = y + h - 25;
        button(g, font, x + 12, footY, Math.min(150, (w - 30) / 2), 18, I18n.get("gui.cancel"), this::close, mx, my);
        button(g, font, x + w - 112, footY, 100, 18, I18n.get("screen.coi.manual_unbind"), () -> pick(null), mx, my);
        if (keyboardHit >= 0 && keyboardHit < hits.size()) {
            Hit hit = hits.get(keyboardHit);
            g.outline(hit.x(), hit.y(), hit.w(), hit.h(), ArchivePaint.LABEL);
        }
    }

    private void drawIndex(GuiGraphicsExtractor g, Font font, int mx, int my) {
        int ry = top;
        List<PickerModel.Row> rows = model.rows();
        g.enableScissor(x + 12, top, x + 12 + indexW, bottom);
        for (int i = listScroll; i < rows.size() && ry < bottom; i++) {
            var row = rows.get(i);
            int rh = PickerModel.rowHeight(row);
            if (row.kind() == PickerModel.RowKind.ABILITY) {
                String option = row.option();
                String id = AbilityInfo.extractId(option);
                boolean chosen = sameBinding(option, selected);
                boolean hover = mx >= x+12 && mx < x+12+indexW && my >= ry && my < Math.min(bottom, ry+rh);
                int accent = AbilityInfo.pathwayColor(id);
                g.fill(x + 12, ry, x + 12 + indexW, ry + rh - 2, chosen ? 0xFF363B35 : hover ? 0xFF2C302C : 0xFF202521);
                if (chosen) g.fill(x+12, ry, x+14, ry+rh-2, accent);
                AbilityIcons.draw(g, option, x + 18, ry + 5, 18, 255);
                AbilityInfo info = PickerModel.infoFor(option);
                g.text(font, font.plainSubstrByWidth(PickerModel.entryLabel(option), indexW - 36),
                        x+42, ry+4, info != null && info.isUnavailable() ? 0xFFB48B85 : ArchivePaint.LABEL, false);
                g.text(font, font.plainSubstrByWidth(entryMeta(option, info), indexW - 36),
                        x+42, ry+16, CoiStyle.TEXT_MUTED, false);
                int hitY = Math.max(top, ry), hitH = Math.min(bottom, ry+rh)-hitY;
                hits.add(new Hit(x+12, hitY, indexW, hitH, () -> pick(option)));
                if (hover) {
                    String description = info == null ? "" : info.description();
                    var lines = new ArrayList<>(font.split(Component.literal(PickerModel.displayNameOf(option)
                            + (description.isBlank() ? "" : "\n" + description)), Math.min(250, w-32)));
                    int limit = Math.max(3, Math.min(12, (h-32)/11));
                    if (lines.size() > limit) {
                        lines.subList(limit-1, lines.size()).clear();
                        lines.add(Component.literal("…").getVisualOrderText());
                    }
                    g.setTooltipForNextFrame(font, lines, mx, my);
                }
            } else if (row.kind() == PickerModel.RowKind.SPELL) {
                g.fill(x+12, ry+3, x+12+indexW, ry+rh-2, 0xFF363B35);
                g.text(font, font.plainSubstrByWidth(PickerModel.baseName(row.option()), indexW-12),
                        x+18, ry+9, ArchivePaint.LABEL, false);
            } else if (row.kind() == PickerModel.RowKind.HEADER) {
                PickerPainter.headerRow(g, font, x+11, indexW+2, row, ry);
            } else if (row.kind() == PickerModel.RowKind.MESSAGE) {
                g.text(font, I18n.get("screen.coi.manual_no_results"), x+18, ry+4, CoiStyle.TEXT_MUTED, false);
            } else { // The global Unbind command lives in the footer.
                rh = 0;
            }
            ry += rh;
        }
        g.disableScissor();
        if (model.contentHeight() > bottom-top)
            PickerPainter.scrollbar(g, x+11, indexW+2, top, bottom, bottom-top, model.heightAbove(listScroll), model.contentHeight());
    }

    private void select(String option) {
        selected = option;
        keyboardHit = -1;
    }

    private String chosenOption() {
        if (selected == null) return null;
        return AbilityRegistry.getAvailableAbilities().stream()
                .filter(option -> sameBinding(option, selected)).findFirst().orElse(null);
    }

    private String entryMeta(String option, AbilityInfo info) {
        var category = AbilityCategories.find(AbilityInfo.extractId(option), AbilityInfo.extractCategory(option));
        if (category != null) return I18n.get("screen.coi.picker_meta_cooldown", category.cooldownSeconds());
        if (PickerModel.hasModes(option) && AbilityInfo.extractCategory(option).isEmpty()
                && AbilityInfo.ACTION_EXECUTE.equals(AbilityInfo.extractAction(option))) {
            var current = AbilityCategories.find(AbilityInfo.extractId(option), AbilityCategories.selected(AbilityInfo.extractId(option)));
            if (current != null) return current.name();
        }
        return PickerLabels.kindTag(info).getString();
    }
    private static boolean sameBinding(String a, String b) {
        return a != null && b != null && Objects.equals(AbilityInfo.extractId(a), AbilityInfo.extractId(b))
                && AbilityInfo.extractCategory(a).equals(AbilityInfo.extractCategory(b))
                && AbilityInfo.extractAction(a).equals(AbilityInfo.extractAction(b));
    }

    private void button(GuiGraphicsExtractor g, Font font, int bx, int by, int bw, int bh, String label,
                        Runnable action, int mx, int my) {
        boolean hover = mx >= bx && mx < bx+bw && my >= by && my < by+bh;
        g.fill(bx, by, bx+bw, by+bh, hover ? 0xFF41473E : 0xFF2D332D);
        g.fill(bx, by+bh-1, bx+bw, by+bh, 0xFF777967);
        g.text(font, font.plainSubstrByWidth(label, Math.max(1,bw-12)), bx+6, by+(bh-8)/2, ArchivePaint.LABEL, false);
        if (hover && font.width(label) > bw-12) g.setTooltipForNextFrame(font, Component.literal(label), mx, my);
        hits.add(new Hit(bx, by, bw, bh, action));
    }

    public boolean mouseClicked(MouseButtonEvent event) {
        if (!open) return false;
        if (!event.isLeftMouse()) return true;
        if (search.isMouseOver(event.x(),event.y())) {
            search.setFocused(true); search.mouseClicked(event,false); return true;
        }
        search.setFocused(false);
        keyboardHit = -1;
        for (Hit hit : List.copyOf(hits)) if (hit.contains(event.x(),event.y())) { hit.action().run(); break; }
        return true;
    }
    public boolean mouseScrolled(double mx, double my, double horizontal, double vertical) {
        if (!open) return false;
        listScroll = Math.clamp(listScroll + (vertical>0?-1:1), 0, model.maxScroll(bottom-top));
        return true;
    }
    public boolean keyPressed(KeyEvent event) {
        if (!open) return false;
        if (event.isEscape()) {
            close();
        } else if (event.isUp() || event.isDown()) {
            var list = model.filtered();
            if (!list.isEmpty()) {
                int index = -1;
                for (int i=0;i<list.size();i++) if (sameBinding(list.get(i), selected)) index=i;
                select(list.get(Math.floorMod(index+(event.isDown()?1:-1),list.size())));
                for (int i=0;i<model.rows().size();i++) if (Objects.equals(model.rows().get(i).option(), selected)) { listScroll=i; break; }
            }
        } else if (event.isConfirmation()) {
            if (keyboardHit >= 0 && keyboardHit < hits.size()) { hits.get(keyboardHit).action().run(); keyboardHit = -1; }
            else if (chosenOption() != null) pick(chosenOption());
        } else if (event.key() == InputConstants.KEY_TAB) {
            search.setFocused(false);
            keyboardHit++;
            if (keyboardHit >= hits.size()) { keyboardHit = -1; search.setFocused(true); }
        }
        else search.keyPressed(event);
        return true;
    }
    public boolean charTyped(CharacterEvent event) { if (open && search.isFocused()) search.charTyped(event); return open; }
    private void pick(String option) { if (onSelect != null) onSelect.accept(option); close(); }
}
