package dev.ua.ikeepcalm.coi.domain.ability.service;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import dev.ua.ikeepcalm.coi.config.ClientStateStore;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.ConfigFiles;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;

import java.io.IOException;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

public class AbilityBindings {

    public static final List<String> SETS = List.of("I", "II", "III");
    public static final String LEGACY_BACKUP = "coi_abilities.json.pre-2.0.bak";

    private static final String CHOSEN_SET = "set";
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final TypeToken<Map<String, String>> STORED = new TypeToken<>() {
    };

    private static Path file;
    // kept whole, so a key this version does not know survives a save
    private static Map<String, String> bindings = new LinkedHashMap<>();
    private static int set;

    private AbilityBindings() {
    }

    public static void load(Path path) {
        file = path;
        Map<String, String> stored = ConfigFiles.read(path, text -> GSON.fromJson(text, STORED));
        bindings = stored == null ? new LinkedHashMap<>() : stored;
        set = Math.max(0, SETS.indexOf(String.valueOf(bindings.get(CHOSEN_SET))));
        dropLegacyBindings();
    }

    private static void save() {
        try {
            Files.writeString(file, GSON.toJson(bindings));
        } catch (IOException e) {
            CoiLog.LOG.warn("Failed to write ability bindings", e);
        }
    }

    // Once: the backup marks it done, and nothing is removed unless that copy was written
    private static void dropLegacyBindings() {
        if (bindings.values().stream().noneMatch(AbilityInfo::isLegacy) || !backUpLegacyBindings()) return;
        bindings.values().removeIf(AbilityInfo::isLegacy);
        save();
        ClientStateStore.setBindingsNotice(true);
    }

    private static boolean backUpLegacyBindings() {
        try {
            Files.copy(file, file.resolveSibling(LEGACY_BACKUP));
            return true;
        } catch (FileAlreadyExistsException e) {
            return false;
        } catch (IOException e) {
            CoiLog.LOG.warn("Failed to back up the old bindings", e);
            return false;
        }
    }

    public static void tellAboutDroppedBindings() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || !ClientStateStore.isBindingsNotice()) return;
        player.sendSystemMessage(Component.translatable("screen.coi.old_bindings_reset", LEGACY_BACKUP));
        ClientStateStore.setBindingsNotice(false);
    }

    public static int set() {
        return set;
    }

    public static void chooseSet(int index) {
        set = index;
        bindings.put(CHOSEN_SET, SETS.get(index));
        save();
    }

    // the first set keeps the names from before there were sets, so old files stay valid
    public static String key(Board board, int slot) {
        return (set == 0 ? "" : "set" + (set + 1) + "_") + board.slotKey().apply(slot);
    }

    public static String get(String key) {
        return bindings.get(key);
    }

    public static String get(Board board, int slot) {
        return get(key(board, slot));
    }

    public static void put(String key, String stored) {
        if (stored == null) bindings.remove(key);
        else bindings.put(key, stored);
        save();
    }

    public static void put(Board board, int slot, String stored) {
        put(key(board, slot), stored);
    }

    public static int firstFree(Board board, int slots) {
        return IntStream.range(0, slots).filter(slot -> get(board, slot) == null).findFirst().orElse(-1);
    }

    public static boolean isEmpty(Board board) {
        return IntStream.range(0, board.most()).allMatch(slot -> get(board, slot) == null);
    }

    public static int slots(Board board) {
        return switch (board) {
            case KEYS -> ModConfig.getSettings().activeAbilitySlots;
            case WHEEL -> ModConfig.getSettings().wheelSlots;
            case DRAWING -> board.most();
        };
    }

    public static void resize(Board board, int slots) {
        if (board == Board.KEYS) ModConfig.getSettings().activeAbilitySlots = slots;
        else ModConfig.getSettings().wheelSlots = slots;
        ModConfig.save();
    }

    static void refreshNames() {
        bindings.replaceAll((key, stored) -> stored == null || key.equals(CHOSEN_SET) ? stored : renamed(new Binding(stored)));
    }

    private static String renamed(Binding binding) {
        AbilityInfo info = binding.info();
        if (info == null) return binding.stored();
        return Binding.choices(info).stream().filter(binding::equals).findFirst().orElse(binding).stored();
    }
}
