package dev.ua.ikeepcalm.coi.screen.debug;

import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceState;
import dev.ua.ikeepcalm.coi.domain.appearance.AppearanceTraitLayer;
import dev.ua.ikeepcalm.coi.domain.form.MythicalFormManager;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.social.EntityPortraitWidget;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.NonNull;

import java.util.List;
import java.util.stream.Stream;

public class AppearanceDebugScreen extends Screen {

    private static final int PANEL_W = 560;
    private static final int PANEL_H = 330;
    private static final int BUTTON_W = 140;
    private static final int BUTTON_H = 22;

    private static final int COLUMNS = 3;
    private static final int ROW = 17;
    private static final List<String> TRAITS = Stream.concat(Stream.of("female_traits", "demoness_ears", "red_hair", "blue_hair", "silver_hair", "black_hair"), AppearanceTraitLayer.MODELS.stream()).toList();

    private final Screen parent;
    private int panelX;
    private int panelY;

    public AppearanceDebugScreen(Screen parent) {
        super(Component.literal("Appearance Traits — Debug"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        panelX = (width - PANEL_W) / 2;
        panelY = Math.max(16, (height - PANEL_H) / 2);

        String playerUuid = localPlayerUuid();
        int controlsX = panelX + 246;
        int controlsY = panelY + 54;

        for (int index = 0; index < TRAITS.size(); index++) {
            String trait = TRAITS.get(index);
            addRenderableWidget(Button.builder(buttonLabel(trait, AppearanceState.hasDebugTrait(playerUuid, trait)),
                    clicked -> clicked.setMessage(buttonLabel(trait, AppearanceState.toggleDebugTrait(localPlayerUuid(), trait)))
            ).bounds(controlsX + index % COLUMNS * 100, controlsY + index / COLUMNS * ROW, 98, ROW - 1).build());
        }

        int actionY = controlsY + Math.ceilDiv(TRAITS.size(), COLUMNS) * ROW + 8;
        addRenderableWidget(Button.builder(
                Component.literal("Clear All Traits").withStyle(ChatFormatting.RED),
                clicked -> {
                    AppearanceState.clearDebugTraits(localPlayerUuid());
                    rebuildWidgets();
                }
        ).bounds(controlsX, actionY, BUTTON_W, BUTTON_H).build());

        addRenderableWidget(Button.builder(
                Component.translatable("gui.back"),
                clicked -> onClose()
        ).bounds(controlsX + BUTTON_W + 12, actionY, BUTTON_W, BUTTON_H).build());

        addFormRow(controlsX, actionY + 26);
    }

    private void addFormRow(int x, int y) {
        List<String> forms = MythicalFormManager.getRegisteredPathwayNames();
        String current = minecraft.player != null ? MythicalFormManager.getForm(localPlayerUuid()) : null;
        final int[] active = {-1};
        for (int i = 0; current != null && i < forms.size(); i++) {
            if (forms.get(i).equalsIgnoreCase(current)) active[0] = i;
        }

        String label = active[0] == -1 ? "Form: none" : "Form: " + forms.get(active[0]);
        Button cycle = Button.builder(Component.literal(label), clicked -> {
            if (minecraft.player == null) return;
            active[0] = (active[0] + 1) % forms.size();
            MythicalFormManager.setForm(localPlayerUuid(), forms.get(active[0]), true);
            clicked.setMessage(Component.literal("Form: " + forms.get(active[0])));
        }).bounds(x, y, BUTTON_W, BUTTON_H).build();
        addRenderableWidget(cycle);

        addRenderableWidget(Button.builder(Component.literal("Clear Form").withStyle(ChatFormatting.YELLOW), clicked -> {
            if (minecraft.player == null) return;
            MythicalFormManager.setForm(localPlayerUuid(), "", false);
            active[0] = -1;
            cycle.setMessage(Component.literal("Form: none"));
        }).bounds(x + BUTTON_W + 12, y, BUTTON_W, BUTTON_H).build());
    }

    @Override
    public void extractRenderState(@NonNull GuiGraphicsExtractor graphics) {
        graphics.fill(panelX, panelY, panelX + PANEL_W, panelY + PANEL_H, 0xE6101014);
        graphics.fill(panelX + 12, panelY + 42, panelX + 226, panelY + PANEL_H - 18, 0xAA050507);

        if (minecraft.player != null) {
            EntityPortraitWidget.extractEntityInInventoryFollowsMouse(
                    graphics,
                    panelX + 20,
                    panelY + 48,
                    panelX + 218,
                    panelY + PANEL_H - 26,
                    72,
                    0.0625f,
                    minecraft.player
            );
        }

        super.extractRenderState(graphics);

        graphics.centeredText(
                font,
                Component.literal("Appearance Traits — Local Preview")
                        .withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD),
                panelX + PANEL_W / 2,
                panelY + 16,
                0xFFFFFFFF
        );
        graphics.text(
                font,
                Component.literal("Toggle traits independently; drag your mouse around the preview.")
                        .withStyle(ChatFormatting.GRAY),
                panelX + 246,
                panelY + 36,
                0xFFFFFFFF
        );
    }

    @Override
    public void onClose() {
        minecraft.gui.setScreen(parent);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    private String localPlayerUuid() {
        return minecraft.player != null
                ? minecraft.player.getUUID().toString()
                : null;
    }

    private static Component buttonLabel(String trait, boolean enabled) {
        return Component.literal(trait).withStyle(enabled ? ChatFormatting.GREEN : ChatFormatting.GRAY);
    }
}
