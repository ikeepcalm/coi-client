package dev.ua.ikeepcalm.coi.mixin;

import dev.ua.ikeepcalm.coi.screen.title.TitleTakeover;
import dev.ua.ikeepcalm.coi.ui.BookArt;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import net.minecraft.client.multiplayer.ServerData;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ServerSelectionList.OnlineServerEntry.class)
public abstract class OnlineServerEntryMixin {

    @Unique
    private static final int GLINT = 48;
    @Unique
    private static final long GLINT_MS = 6000;

    @Shadow
    @Final
    private ServerData serverData;

    @Shadow
    @Final
    ServerSelectionList this$0;

    /** The plate covers the frame vanilla puts around the chosen entry, so it has a lit version of its own. */
    @Inject(method = "extractContent", at = @At("HEAD"))
    private void onExtractContent(GuiGraphicsExtractor graphics, boolean hovered, CallbackInfo ci) {
        if (serverData.ip.equalsIgnoreCase("mc.mysterria.net") || serverData.ip.equalsIgnoreCase("play.mysterria.net")) {
            SelectionListEntryInvoker invoker = (SelectionListEntryInvoker) (Object) this;
            int x = invoker.callGetContentX() - 4;
            int y = invoker.callGetContentY() - 4;
            int width = invoker.callGetContentWidth() + 8;
            int height = 40;
            boolean chosen = this$0.getSelected() == (Object) this;
            BookArt.sprite(graphics, chosen ? "server_chosen" : "server", x, y, width, height);

            if (TitleTakeover.steady()) return;
            int way = (int) (System.currentTimeMillis() % GLINT_MS * (width + GLINT) / GLINT_MS);
            coi$glint(graphics, x + 1, y + 1, width - 2, way - GLINT);
            coi$glint(graphics, x + 1, y + height - 2, width - 2, width - way);
        }
    }

    /** A soft light on one line of the rim, {@code at} pixels along it. */
    @Unique
    private static void coi$glint(GuiGraphicsExtractor graphics, int x, int y, int width, int at) {
        int middle = x + at + GLINT / 2;
        graphics.enableScissor(x, y, x + width, y + 1);
        EffectPaint.hGradient(graphics, x + at, y, middle, y + 1, 0x00FFFFFF, 0xE0FFFFFF);
        EffectPaint.hGradient(graphics, middle, y, middle + GLINT / 2, y + 1, 0xE0FFFFFF, 0x00FFFFFF);
        graphics.disableScissor();
    }
}
