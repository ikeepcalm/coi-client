package dev.ua.ikeepcalm.coi.gametest;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;

import java.util.List;
import java.util.function.BiConsumer;

/** Real input, pictures and a Sun Beyonder's abilities, for the tests of single screens. */
public abstract class ScreenTest {

    protected final ClientGameTestContext context;
    protected final BiConsumer<String, String> server;
    protected final List<String> received;

    protected ScreenTest(ClientGameTestContext context, BiConsumer<String, String> server, List<String> received) {
        this.context = context;
        this.server = server;
        this.received = received;
    }

    protected void size(int width, int height, int scale) {
        context.getInput().resizeWindow(width, height);
        context.runOnClient(client -> client.options.guiScale().set(scale));
        context.waitTicks(3);
    }

    protected void shot(String name) {
        context.waitTicks(2);
        context.takeScreenshot(name);
    }

    protected void point(double[] place) {
        move(place[0], place[1]);
        context.waitTicks(2);
    }

    protected void move(double x, double y) {
        double pixels = context.computeOnClient(client -> client.getWindow().getScreenWidth() / (double) client.getWindow().getGuiScaledWidth());
        context.getInput().setCursorPos((x + 0.5) * pixels, (y + 0.5) * pixels);
    }

    protected JsonObject last(String channel) {
        context.waitTicks(4);
        String frame = received.stream().filter(line -> line.startsWith(channel + " ")).reduce((a, b) -> b)
                .orElseThrow(() -> new AssertionError("nothing on " + channel + ", got " + received));
        return JsonParser.parseString(frame.substring(channel.length() + 1)).getAsJsonObject();
    }

    protected static void check(boolean condition, String what) {
        if (!condition) throw new AssertionError(what);
    }

    private static final String[] ABILITIES = {
            "Bard Song|9|active|attack", "Healing Song|9|passive+|support", "Physical Enhancement|9|passive+|defence", "Horror Resistance|9|passive+|support",
            "Holy Light|8|active|attack", "Holy Oath|8|activated|buffs", "Light and Fire|8|activated+|attack", "Sunlight|8|active|multitype",
            "Danger Intuition|8|passive+|exploratory", "Light Authority|7|passive+|support", "Holy Light Summoning|7|active|summon", "Holy Water|7|active|craft",
            "Circle of Purification|7|active|control", "Burning Weapons|7|passive+|attack", "Evil Detection|7|passive+|exploratory",
            "Cleave of Purification|6|active|attack", "Notary|6|active|analytical", "Flaring Sun|6|active|debuffs", "Justice Halo|6|passive|buffs",
            "Spirit Vision|6|passive|defence", "Swift Step|6|passive|buffs", "Calm Mind|5|passive|control", "Unshadowed Spear|5|active|attack",
            "Borrowed Spark|5|active|theft", "Sun Prayer|5|passive|support", "Order Authority|5|always|uncategorized"};

    protected static String abilities() {
        JsonArray entries = new JsonArray();
        for (String line : ABILITIES) {
            String[] parts = line.split("\\|");
            String kind = parts[2].replace("+", "");
            JsonObject entry = new JsonObject();
            entry.addProperty("key", "sun:" + parts[0].toLowerCase().replace(' ', '-'));
            entry.addProperty("name", parts[0]);
            entry.addProperty("category", parts[3]);
            entry.addProperty("kind", kind.equals("always") ? "passive" : kind);
            entry.addProperty("toggleable", kind.equals("passive"));
            entry.addProperty("active", parts[2].endsWith("+") || kind.equals("always"));
            entry.addProperty("description", "Calls down the light of the Sun on everything around you and burns whatever hides in the dark.");
            entry.addProperty("cost", kind.equals("active") ? 120 : 0);
            entry.addProperty("drainPerSecond", kind.equals("activated") ? 2.5 : 0);
            entry.addProperty("cooldownSeconds", kind.equals("active") ? 14 : 0);
            entry.addProperty("pathway", "Sun");
            entry.addProperty("sequence", Integer.parseInt(parts[1]));
            entry.addProperty("temporary", parts[0].equals("Borrowed Spark"));
            boolean locked = parts[0].equals("Sun Prayer") || parts[0].equals("Notary");
            entry.addProperty("locked", locked);
            if (locked) entry.addProperty("lockedBy", "Locked by Curse of Silence");
            if (parts[0].equals("Holy Light Summoning")) {
                entry.add("castCategories", JsonParser.parseString("[{\"id\":\"pillar\",\"name\":\"Pillar\",\"cooldownSeconds\":14},{\"id\":\"rain\",\"name\":\"Rain\",\"cooldownSeconds\":20}]"));
                entry.addProperty("selectedCategory", "rain");
            }
            if (parts[0].equals("Unshadowed Spear")) {
                JsonArray modes = new JsonArray();
                for (String mode : new String[]{"Compelled Confrontation", "Throw", "Rain of Spears", "Wall", "Pierce the Heavens", "Return"}) {
                    JsonObject category = new JsonObject();
                    category.addProperty("id", mode);
                    category.addProperty("name", mode);
                    modes.add(category);
                }
                entry.add("castCategories", modes);
            }
            if (parts[0].equals("Holy Water")) entry.addProperty("hasLeftClick", true);
            entries.add(entry);
        }
        JsonObject root = new JsonObject();
        root.add("abilities", entries);
        return root.toString();
    }
}
