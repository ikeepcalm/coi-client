package dev.ua.ikeepcalm.coi.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityBindings;
import dev.ua.ikeepcalm.coi.util.CoiLog;
import dev.ua.ikeepcalm.coi.util.ConfigFiles;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * The mod's preferences. The file is still {@code coi_hud.json} and the {@link Settings} field
 * names are its keys, so renaming either silently resets players' settings.
 */
public class ModConfig {

    public static final int MIN_WHEEL_SLOTS = 2;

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
        loaded.wheelSlots = Math.clamp(loaded.wheelSlots, MIN_WHEEL_SLOTS, AbilityBindings.MAX_WHEEL_SIZE);
        loaded.activeAbilitySlots = Math.clamp(loaded.activeAbilitySlots, 1, AbilityBindings.MAX_ABILITIES);
        settings = loaded;
    }

    public static void save() {
        try {
            Files.writeString(CONFIG_PATH, GSON.toJson(settings));
        } catch (IOException e) {
            CoiLog.LOG.warn("Failed to write settings", e);
        }
    }

    public static Settings copyOf(Settings source) {
        return GSON.fromJson(GSON.toJson(source), Settings.class);
    }

    public static Settings getSettings() {
        return settings;
    }

    public static void setSettings(Settings newSettings) {
        settings = newSettings;
        save();
    }

    public static class Settings {
        public int wheelSlots = 8;
        public int activeAbilitySlots = 6;
        public boolean epilepsyMode = false;
        /** The title screen haunting. */
        public boolean enableHallucinations = true;
        public boolean enableDiscordPresence = true;
        public boolean presenceShowMadness = true;
        /** Off falls the whole takeover through to vanilla, leaving only the title haunting. */
        public boolean coiTitleScreen = true;
    }
}
