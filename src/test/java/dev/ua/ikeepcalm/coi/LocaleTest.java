package dev.ua.ikeepcalm.coi;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.regex.MatchResult;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.*;

class LocaleTest {
    private static final Pattern ARGUMENT = Pattern.compile("%(?:\\d+\\$)?[sd]");

    @Test void englishAndUkrainianHaveTheSameKeysAndArguments() throws IOException {
        JsonObject english = read("en_us.json");
        JsonObject ukrainian = read("uk_ua.json");
        assertEquals(english.keySet(), ukrainian.keySet());
        for (String key : english.keySet()) {
            String translation = ukrainian.get(key).getAsString();
            assertFalse(translation.isBlank(), key);
            assertEquals(arguments(english.get(key).getAsString()), arguments(translation), key);
        }
    }

    private static JsonObject read(String file) throws IOException {
        Path path = Path.of("src/main/resources/assets/coi-client/lang", file);
        return JsonParser.parseString(Files.readString(path)).getAsJsonObject();
    }

    private static List<String> arguments(String text) {
        return ARGUMENT.matcher(text).results().map(MatchResult::group).sorted().toList();
    }
}
