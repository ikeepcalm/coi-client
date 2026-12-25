package dev.ua.ikeepcalm.coi.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.ua.ikeepcalm.coi.screen.title.TitleTakeover;
import dev.ua.ikeepcalm.coi.ui.ControlsArt;
import dev.ua.ikeepcalm.coi.ui.EffectPaint;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.network.chat.MutableComponent;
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
    @Unique
    private static final int LIGHT_RED = 0xFF8080;

    @Shadow
    @Final
    private ServerData serverData;

    @Shadow
    @Final
    ServerSelectionList this$0;

    @Unique
    private boolean coi$isMysterria() {
        return serverData.ip.equalsIgnoreCase("mc.mysterria.net") || serverData.ip.equalsIgnoreCase("play.mysterria.net");
    }

    /** The card covers the frame vanilla puts around the chosen and the hovered entry, so it has a version of its own for each. */
    @Inject(method = "extractContent", at = @At("HEAD"))
    private void onExtractContent(GuiGraphicsExtractor graphics, boolean hovered, CallbackInfo ci) {
        if (coi$isMysterria()) {
            SelectionListEntryInvoker invoker = (SelectionListEntryInvoker) (Object) this;
            int x = invoker.callGetContentX() - 2;
            int y = invoker.callGetContentY() - 2;
            int width = invoker.callGetContentWidth() + 4;
            int height = 36;
            boolean chosen = this$0.getSelected() == (Object) this;
            ControlsArt.sprite(graphics, chosen ? "server_chosen" : hovered ? "server_hover" : "server", x, y, width, height);

            if (TitleTakeover.steady()) return;
            int way = (int) (System.currentTimeMillis() % GLINT_MS * (width + GLINT) / GLINT_MS);
            coi$glint(graphics, x + 1, y + 1, width - 2, way - GLINT);
            coi$glint(graphics, x + 1, y + height - 2, width - 2, width - way);
        }
    }

    /** Vanilla's grey and red are too dark for the violet band of the chosen card. */
    @ModifyExpressionValue(method = "extractContent", at = @At(value = "CONSTANT", args = "intValue=-8355712"))
    private int onQuietText(int grey) {
        return coi$isMysterria() ? ControlsArt.QUIET : grey;
    }

    @ModifyExpressionValue(method = "extractContent", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/network/chat/MutableComponent;withStyle(Lnet/minecraft/ChatFormatting;)Lnet/minecraft/network/chat/MutableComponent;"))
    private MutableComponent onRefusal(MutableComponent version) {
        return coi$isMysterria() ? version.withColor(LIGHT_RED) : version;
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
