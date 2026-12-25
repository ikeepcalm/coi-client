package dev.ua.ikeepcalm.coi.util;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

class ConfigFilesTest {
    @TempDir Path directory;

    @Test void emptyAndCorruptFilesAreBackedUpInsteadOfThrowing() throws IOException {
        for (String broken : new String[]{"", "{\"wheelSlots\":", "[1]", "null"}) {
            Path file = Files.writeString(directory.resolve("config.json"), broken);
            assertNull(ConfigFiles.read(file, ConfigFilesTest::parse), broken);
            assertEquals(broken, Files.readString(directory.resolve("config.json.bak")));
        }
    }

    @Test void readableAndMissingFilesLeaveNoBackup() throws IOException {
        Path file = directory.resolve("config.json");
        assertNull(ConfigFiles.read(file, ConfigFilesTest::parse));
        Files.writeString(file, "{}");
        assertNotNull(ConfigFiles.read(file, ConfigFilesTest::parse));
        assertFalse(Files.exists(directory.resolve("config.json.bak")));
    }

    private static JsonObject parse(String text) {
        return new Gson().fromJson(text, JsonObject.class);
    }
}
