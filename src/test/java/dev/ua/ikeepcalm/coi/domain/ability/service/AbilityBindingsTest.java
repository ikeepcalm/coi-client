package dev.ua.ikeepcalm.coi.domain.ability.service;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.ua.ikeepcalm.coi.domain.ability.model.source.Board;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

class AbilityBindingsTest {
    private static final String LIGHT = "sun:holy-light - Holy Light";
    private static final String OATH = "sun:oath - Holy Oath";
    private static final String HALO = "sun:halo - Sun Halo";
    private static final String OLD_FILE = """
            {"ability1": "sun:holy-light - Holy Light",
             "ability10": "sun:halo#left_click - Sun Halo (Left Click)",
             "ability12": null,
             "wheel3": "sun:halo#category=ZGF3bg - Sun Halo · Dawn",
             "gesture_circle": "sun:oath - Holy Oath",
             "gesture_star": "sun:halo - Sun Halo"}""";

    @TempDir Path directory;
    private Path file;

    @BeforeEach void start() {
        file = directory.resolve("coi_abilities.json");
        AbilityBindings.load(file);
    }

    @AfterEach void forget() { AbilityRegistry.reset(); }

    @Test void anOldFileIsTheFirstSetAndTheOthersStartEmpty() throws IOException {
        load(OLD_FILE);
        assertEquals(0, AbilityBindings.set());
        assertEquals(LIGHT, AbilityBindings.get(Board.KEYS, 0));
        assertTrue(new Binding(AbilityBindings.get(Board.KEYS, 9)).leftClick());
        assertEquals("dawn", new Binding(AbilityBindings.get(Board.WHEEL, 2)).category());
        assertEquals(OATH, AbilityBindings.get(Board.DRAWING, 0));
        AbilityBindings.chooseSet(1);
        for (Board board : Board.values()) assertTrue(AbilityBindings.isEmpty(board), board.name());
    }

    @Test void savingTheOtherSetsKeepsEverythingAnOldFileHad() throws IOException {
        load(OLD_FILE);
        AbilityBindings.chooseSet(2);
        AbilityBindings.put(Board.KEYS, 0, OATH);
        AbilityBindings.put(Board.WHEEL, 2, OATH);
        JsonObject saved = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
        JsonObject before = JsonParser.parseString(OLD_FILE).getAsJsonObject();
        before.remove("ability12");
        before.entrySet().forEach(entry -> assertEquals(entry.getValue(), saved.get(entry.getKey()), entry.getKey()));
        assertEquals(OATH, saved.get("set3_ability1").getAsString());

        AbilityBindings.load(file);
        assertEquals(2, AbilityBindings.set());
        assertEquals(OATH, AbilityBindings.get(Board.WHEEL, 2));
        AbilityBindings.chooseSet(0);
        assertEquals(LIGHT, AbilityBindings.get(Board.KEYS, 0));
    }

    @Test void aNewListRenamesWhatItKnowsInEverySetAndKeepsTheRest() throws IOException {
        load(OLD_FILE);
        AbilityBindings.chooseSet(1);
        AbilityBindings.put(Board.KEYS, 4, LIGHT);
        AbilityRegistry.handleAbilities(JsonParser.parseString("""
                {"abilities":[{"key":"sun:holy-light","name":"Святе світло"},
                 {"key":"sun:halo","name":"Гало","castCategories":[{"id":"dawn","name":"Світанок"}]}]}""").getAsJsonObject());
        assertEquals("sun:holy-light - Святе світло", AbilityBindings.get(Board.KEYS, 4));
        AbilityBindings.chooseSet(0);
        assertEquals("sun:holy-light - Святе світло", AbilityBindings.get(Board.KEYS, 0));
        assertEquals("sun:halo#category=ZGF3bg - Гало · Світанок", AbilityBindings.get(Board.WHEEL, 2));
        assertEquals(OATH, AbilityBindings.get(Board.DRAWING, 0));
    }

    @Test void placingOnAFullSlotSwapsWithTheSlotItCameFrom() {
        AbilityBindings.put(Board.KEYS, 0, LIGHT);
        AbilityBindings.put(Board.KEYS, 1, OATH);
        HeldBinding displaced = pickUp(0).placeAt(Board.KEYS, "ability2");
        assertEquals(OATH, displaced.binding().stored());
        assertEquals(LIGHT, AbilityBindings.get(Board.KEYS, 1));
        assertEquals(OATH, AbilityBindings.get(Board.KEYS, 0));
        displaced.remove();
        assertNull(AbilityBindings.get(Board.KEYS, 0));
    }

    @Test void whatANewAbilityDisplacesGoesToAFreeSlot() {
        AbilityBindings.put(Board.KEYS, 0, LIGHT);
        HeldBinding displaced = new HeldBinding(new Binding(OATH), null).placeAt(Board.KEYS, "ability1");
        assertEquals(OATH, AbilityBindings.get(Board.KEYS, 0));
        assertTrue(displaced.isFrom("ability2"));
        assertEquals(LIGHT, AbilityBindings.get(Board.KEYS, 1));
    }

    @Test void placingMovesReplacesAModeAndNeverDoubles() {
        AbilityBindings.put(Board.KEYS, 0, HALO);
        AbilityBindings.put(Board.KEYS, 1, HALO);
        assertNull(pickUp(0).placeAt(Board.KEYS, "ability2"));
        assertNull(AbilityBindings.get(Board.KEYS, 0));

        Binding dawn = new Binding("sun:halo#category=ZGF3bg - Sun Halo · Dawn");
        assertNull(new HeldBinding(dawn, "ability2").placeAt(Board.KEYS, "ability2"));
        assertEquals(dawn, new Binding(AbilityBindings.get(Board.KEYS, 1)));

        AbilityBindings.chooseSet(1);
        assertNull(new HeldBinding(dawn, "ability2").placeAt(Board.WHEEL, AbilityBindings.key(Board.WHEEL, 0)));
        assertEquals(dawn, new Binding(AbilityBindings.get(Board.WHEEL, 0)));
        assertNull(AbilityBindings.get("ability2"));
    }

    private static HeldBinding pickUp(int slot) {
        return new HeldBinding(new Binding(AbilityBindings.get(Board.KEYS, slot)), AbilityBindings.key(Board.KEYS, slot));
    }

    private void load(String json) throws IOException {
        AbilityBindings.load(Files.writeString(file, json));
    }
}
