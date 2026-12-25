package dev.ua.ikeepcalm.coi.domain.ability.service;

import com.google.gson.JsonParser;
import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class AbilityRegistryTest {
    @TempDir Path directory;
    private final List<String> sent = new ArrayList<>();

    @BeforeEach void list() {
        AbilityBindings.load(directory.resolve("coi_abilities.json"));
        AbilityRegistry.handleAbilities(JsonParser.parseString("""
                {"abilities":[
                 {"key":"sun:b","name":"Бард","englishName":"Bard","pathway":"Sun","sequence":7,"kind":"passive","toggleable":true},
                 {"key":"sun:a","name":"Апостол","englishName":"Apostle","pathway":"Sun","sequence":9,"kind":"passive","toggleable":true,"active":true},
                 {"key":"door:c","name":"Подорож","englishName":"Travel","pathway":"Door","sequence":5,
                  "castCategories":[{"id":"home","name":"Дім","cooldownSeconds":20,"cooldownRemainingTicks":200},{"id":"far","name":"Далечінь"}],
                  "selectedCategory":"far"}]}""").getAsJsonObject());
    }

    @AfterEach void forget() {
        AbilityRegistry.reset();
        PassiveSwitches.reset();
    }

    @Test void searchReadsBothLanguagesPathwaysAndModesAndSortsByPathwayThenSequence() {
        assertEquals(List.of("door:c", "sun:a", "sun:b"), found(""));
        assertEquals(List.of("sun:b"), found(" bard "));
        assertEquals(List.of("sun:b"), found("бар"));
        assertEquals(List.of("sun:a", "sun:b"), found("sun"));
        assertEquals(List.of("door:c"), found("дім"));
        assertEquals(List.of(), found("moon"));
    }

    @Test void aModeHasItsOwnCooldownAndTheCurrentOneFollowsTheServer() {
        List<Binding> choices = Binding.choices(AbilityRegistry.getAbilityInfo("door:c"));
        assertEquals(0, choices.get(0).cooldownMillis());
        assertEquals(0.5f, choices.get(1).cooldownShare(), 0.02f);
        AbilityRegistry.handleState(JsonParser.parseString("{\"key\":\"door:c\",\"selectedCategory\":\"home\"}").getAsJsonObject());
        assertTrue(choices.get(0).cooldownMillis() > 9000);
    }

    @Test void aBindingOutsideTheListKeepsItsRememberedName() {
        Binding gone = new Binding("moon:x#category=ZGF3bg - Full Moon · Dawn");
        assertFalse(gone.isAvailable());
        assertEquals("Full Moon", gone.name());
        assertFalse(new Binding("door:c#category=ZGF3bg - Travel · Dawn").isAvailable());
        assertEquals("Подорож", new Binding("door:c#category=ZGF3bg - Travel · Dawn").name());
    }

    @Test void aLockedOneSaysWhyAndItsModesKeepTheirNames() {
        AbilityInfo travel = AbilityRegistry.getAbilityInfo("door:c");
        Binding home = Binding.choices(travel).get(1);
        assertEquals("Дім", home.detail().getString());
        travel.locked(true).lockedBy("Печатка");
        assertEquals("Печатка", home.detail().getString());
        assertEquals("Дім", home.label().getString());
    }

    @Test void switchesAreSentApartAndWaitForTheAnswer() {
        AbilityInfo off = AbilityRegistry.getAbilityInfo("sun:b");
        AbilityInfo on = AbilityRegistry.getAbilityInfo("sun:a");
        PassiveSwitches.requestAll(List.of(on, off), true);
        assertFalse(PassiveSwitches.isWaiting(on));
        PassiveSwitches.request(on, false);
        tick(0);
        tick(50);
        assertEquals(List.of("sun:b true"), sent);
        tick(100);
        assertEquals(List.of("sun:b true", "sun:a false"), sent);

        AbilityRegistry.handleState(JsonParser.parseString("{\"key\":\"sun:b\",\"active\":true}").getAsJsonObject());
        assertFalse(PassiveSwitches.isWaiting(off));
        assertEquals("", PassiveSwitches.refusal());
        AbilityRegistry.handleState(JsonParser.parseString("{\"key\":\"sun:a\",\"active\":true,\"refused\":\"Ні\"}").getAsJsonObject());
        assertFalse(PassiveSwitches.isWaiting(on));
        assertEquals("Апостол: Ні", PassiveSwitches.refusal());
    }

    @Test void aSwitchWithoutAnAnswerIsGivenUp() {
        AbilityInfo off = AbilityRegistry.getAbilityInfo("sun:b");
        PassiveSwitches.request(off, true);
        tick(0);
        tick(1999);
        assertTrue(PassiveSwitches.isWaiting(off));
        tick(2000);
        assertFalse(PassiveSwitches.isWaiting(off));
    }

    private void tick(long now) {
        PassiveSwitches.tick(now, (key, active) -> sent.add(key + " " + active));
    }

    private static List<String> found(String query) {
        return AbilityRegistry.search(query).stream().map(AbilityInfo::abilityId).toList();
    }
}
