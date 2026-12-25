package dev.ua.ikeepcalm.coi.util;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.function.Function;

public class ConfigFiles {

    private ConfigFiles() {
    }

    /**
     * Null when there is no usable file. An empty or unreadable one is copied to {@code .bak}
     * first, because the next save overwrites it.
     */
    public static <T> T read(Path path, Function<String, T> parser) {
        if (!Files.exists(path)) return null;
        try {
            T parsed = parser.apply(Files.readString(path));
            if (parsed != null) return parsed;
            CoiLog.LOG.warn("{} is empty, using defaults", path.getFileName());
        } catch (IOException | RuntimeException e) {
            CoiLog.LOG.warn("{} is unreadable, using defaults", path.getFileName(), e);
        }
        try {
            Files.copy(path, path.resolveSibling(path.getFileName() + ".bak"), StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            CoiLog.LOG.warn("Failed to back up {}", path.getFileName(), e);
        }
        return null;
    }
}
