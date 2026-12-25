package dev.ua.ikeepcalm.coi.util.hooks;

import dev.ua.ikeepcalm.coi.domain.ability.model.AbilityInfo;
import dev.ua.ikeepcalm.coi.domain.ability.service.AbilityRegistry;
import dev.ua.ikeepcalm.coi.config.ModConfig;
import dev.ua.ikeepcalm.coi.domain.beyonder.model.BeyonderState;

import de.jcm.discordgamesdk.Core;
import de.jcm.discordgamesdk.CreateParams;
import de.jcm.discordgamesdk.activity.Activity;
import de.jcm.discordgamesdk.activity.ActivityButton;
import de.jcm.discordgamesdk.activity.ActivityButtonsMode;
import java.time.Instant;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Discord Rich Presence. Connects lazily on the first join, no-ops silently when Discord is not
 * running (retrying at most once a minute), and re-sends only on a real content change and at
 * most once per 15s, which is where Discord throttles anyway. Client tick thread throughout.
 */
public class DiscordPresenceManager {

    private static final long APP_ID = 1525950133848506419L;

    private static final long RECONNECT_INTERVAL_MS = 60_000;
    private static final long MIN_UPDATE_INTERVAL_MS = 15_000;
    private static final String FALLBACK_SERVER_NAME = "Mysterria";
    private static final String WEBSITE_URL = "https://mysterria.net";

    private static final String MOD_NAME = "Circle of Imagination";
    private static final String IDLE_DETAILS = "In the menus";
    private static final String FALLBACK_IMAGE_KEY = "logo";

    private static final Set<String> PATHWAY_ASSET_KEYS = Set.of(
            "abyss", "aeon", "eternalaeon", "chained", "darkness", "death",
            "demoness", "door", "emperor", "error", "fool", "fortune",
            "giant", "hanged", "hermit", "justiciar", "moon", "mother",
            "paragon", "patriarch", "priest", "sublunary", "sun", "tower",
            "tyrant", "visionary"
    );

    /**
     * Pathways whose Discord art key differs from the name the plugin uses.
     */
    private static final Map<String, String> ASSET_ALIASES = Map.of("aeon", "eternalaeon");

    private static Core core;
    private static boolean everJoined = false;
    private static boolean inWorld = false;
    private static String serverName = FALLBACK_SERVER_NAME;
    private static String serverAddress;
    private static Instant sessionStart;
    private static long lastConnectAttempt = 0;
    private static long lastUpdateAt = 0;
    private static String lastSignature = null;

    private DiscordPresenceManager() {
    }

    public static void onServerJoin(String name, String address) {
        everJoined = true;
        inWorld = true;
        serverName = (name == null || name.isBlank()) ? FALLBACK_SERVER_NAME : name;
        serverAddress = (address == null || address.isBlank()) ? null : address;
        if (sessionStart == null) {
            sessionStart = Instant.now();
        }
        lastSignature = null;
    }

    public static void onDisconnect() {
        inWorld = false;
        lastSignature = null;
    }

    /** Called every client tick (menus included). */
    public static void tick() {
        if (APP_ID == 0) return;

        if (!ModConfig.getSettings().enableDiscordPresence) {
            shutdown();
            return;
        }
        if (!everJoined) return; // lazy: don't touch Discord until the mod matters

        long now = System.currentTimeMillis();
        if (!pumpCallbacks(now)) return;

        String pathway = inWorld ? dominantPathway() : null;
        String details = inWorld ? serverDetails() : IDLE_DETAILS;
        String state = inWorld ? buildStateLine(pathway) : MOD_NAME;
        String imageKey = pathway != null ? assetKey(pathway) : FALLBACK_IMAGE_KEY;
        String imageText = pathway != null ? pathwayLabel(pathway) : MOD_NAME;

        // Re-sending an identical activity just burns the rate limit
        String signature = details + "\n" + state + "\n" + imageKey;
        if (signature.equals(lastSignature) || now - lastUpdateAt < MIN_UPDATE_INTERVAL_MS) {
            return;
        }

        if (updateActivity(details, state, imageKey, imageText)) {
            lastSignature = signature;
            lastUpdateAt = now;
        }
    }

    /** @return false when Discord is not running or the pipe just broke */
    private static boolean pumpCallbacks(long now) {
        if (core == null) {
            if (now - lastConnectAttempt < RECONNECT_INTERVAL_MS) return false;
            lastConnectAttempt = now;
            connect();
            if (core == null) return false;
        }
        try {
            core.runCallbacks();
            return true;
        } catch (Throwable t) {
            // Drop the core, retry in 60s
            shutdown();
            return false;
        }
    }

    /** @return false drops the core, so the next tick reconnects rather than republishing */
    private static boolean updateActivity(String details, String state, String imageKey, String imageText) {
        try {
            // Not try-with-resources: close() is deprecated in the pure-Java SDK, nothing to free
            Activity activity = new Activity();
            activity.setDetails(details);
            activity.setState(state);
            if (sessionStart != null) {
                activity.timestamps().setStart(sessionStart);
            }
            activity.assets().setLargeImage(imageKey);
            activity.assets().setLargeText(imageText);
            activity.setActivityButtonsMode(ActivityButtonsMode.BUTTONS);
            activity.addButton(new ActivityButton("Visit Website", WEBSITE_URL));
            core.activityManager().updateActivity(activity);
            return true;
        } catch (Throwable t) {
            shutdown();
            return false;
        }
    }

    private static void connect() {
        try {
            CreateParams params = new CreateParams();
            params.setClientID(APP_ID);
            params.setFlags(CreateParams.getDefaultFlags());
            core = new Core(params);
            lastSignature = null;
        } catch (Throwable t) {
            // Not running, or refused us: stay silent, retry in 60s
            core = null;
        }
    }

    public static void shutdown() {
        if (core != null) {
            try {
                core.close();
            } catch (Throwable ignored) {
            }
            core = null;
        }
    }

    private static String assetKey(String pathway) {
        return ASSET_ALIASES.getOrDefault(pathway, pathway);
    }

    private static String buildStateLine(String pathway) {
        if (pathway == null) {
            return "Ordinary Human";
        }
        String label = pathwayLabel(pathway);
        int sequence = BeyonderState.getSequence();
        if (sequence >= 0) {
            label = "Seq " + sequence + " · " + label;
        }
        if (inWorld && ModConfig.getSettings().presenceShowMadness) {
            return label + " — " + madnessFlavor(BeyonderState.getMadness());
        }
        return label;
    }

    private static String serverDetails() {
        return serverAddress == null ? serverName : serverName + " (" + serverAddress + ")";
    }

    private static String pathwayLabel(String pathway) {
        return Character.toUpperCase(pathway.charAt(0)) + pathway.substring(1) + " Pathway";
    }

    /** The same 25/50/75/100 brackets as the server's madness stages. */
    private static String madnessFlavor(double madness) {
        if (madness < 25) return "Sane";
        if (madness < 50) return "Uneasy";
        if (madness < 75) return "Slipping";
        if (madness < 100) return "Fraying";
        return "Rampaging";
    }

    /** The server's word, else the most frequent pathway in the ability list, else null. */
    private static String dominantPathway() {
        if (BeyonderState.hasIdentity()) {
            return BeyonderState.getPathway();
        }
        return AbilityRegistry.getAbilities().stream()
                .map(AbilityInfo::pathway)
                .filter(PATHWAY_ASSET_KEYS::contains)
                .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()))
                .entrySet().stream()
                .max(Map.Entry.comparingByValue())
                .map(Map.Entry::getKey)
                .orElse(null);
    }
}
