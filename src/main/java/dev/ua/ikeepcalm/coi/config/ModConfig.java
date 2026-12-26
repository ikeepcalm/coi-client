package dev.ua.ikeepcalm.coi.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import dev.ua.ikeepcalm.coi.hud.KeyHud;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.ConfigFiles;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/**
 * The mod's preferences. The file is still {@code coi_hud.json} and the {@link Settings} field
 * names are its keys, so renaming either silently resets players' settings.
 */
public class ModConfig {

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final Path CONFIG_PATH = FabricLoader.getInstance()
            .getConfigDir()
            .resolve("coi_hud.json");

    private static Settings settings = new Settings();

    public static void load() {
        if (!Files.exists(CONFIG_PATH)) {
            save();
            return;
        }
        Settings loaded = ConfigFiles.read(CONFIG_PATH, text -> GSON.fromJson(text, Settings.class));
        if (loaded == null) return;
        loaded.wheelSlots = Math.clamp(loaded.wheelSlots, Board.WHEEL.fewest(), Board.WHEEL.most());
        loaded.activeAbilitySlots = Math.clamp(loaded.activeAbilitySlots, Board.KEYS.fewest(), Board.KEYS.most());
        loaded.keysScale = Math.clamp(loaded.keysScale, KeyHud.SMALLEST, KeyHud.LARGEST);
        if (loaded.keysAlone == null) loaded.keysAlone = new HashMap<>();
        loaded.keysAlone.values().removeIf(place -> place == null || place.length < 2);
        if (loaded.hair == null) loaded.hair = new LinkedHashMap<>();
        if (loaded.keysHidden == null) loaded.keysHidden = new HashSet<>();
        loaded.keysHidden.remove(null);
        loaded.keysPerRow = Math.clamp(loaded.keysPerRow, 0, Board.KEYS.most());
        loaded.keysGap = Math.clamp(loaded.keysGap, 0, KeyHud.WIDEST_GAP);
        settings = loaded;
    }

    public static void save() {
        try {
            Files.writeString(CONFIG_PATH, GSON.toJson(settings));
        } catch (IOException e) {
            CoiLog.LOG.warn("Failed to write settings", e);
        }
    }

    public static Settings getSettings() {
        return settings;
    }

    public static class Settings {
        public int wheelSlots = 8;
        public int activeAbilitySlots = 6;
        public boolean showAbilityHud = true;
        /** Where the ability keys stand, 0 to 1 across the free room of the screen. */
        public double keysX = 1;
        public double keysY = 1;
        public float keysScale = 1;
        /** Slots the player took out of the block, each with its own x, y and, once resized, scale. */
        public Map<Integer, double[]> keysAlone = new HashMap<>();
        public Set<Integer> keysHidden = new HashSet<>();
        /** 0 takes as many as fit beside the hotbar. */
        public int keysPerRow = 0;
        public int keysGap = 4;
        public boolean showKeyTile = true;
        public boolean showKeybinds = true;
        public boolean showKeyTime = true;
        public boolean showKeyName = false;
        /** What the player marked as hair, by skin; a skin that is not here is searched for it. */
        public Map<String, String> hair = new LinkedHashMap<>();
        public boolean epilepsyMode = false;
        /** The title screen haunting. */
        public boolean enableHallucinations = true;
        public boolean enableDiscordPresence = true;
        public boolean presenceShowMadness = true;
        /** Off falls the whole takeover through to vanilla, leaving only the title haunting. */
        public boolean coiTitleScreen = true;
    }
}
