package dev.ua.ikeepcalm.coi.screen.title;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class TitleLogoTest {

    @Test void theTiltedSplashStaysInItsRoom() {
        double tilt = Math.toRadians(20);
        for (int textW = 20; textW <= 300; textW += 7) {
            for (int room = 60; room <= 700; room += 40) {
                float scale = TitleLogo.splashScale(textW, 9, room);
                double right = scale * (textW * Math.cos(tilt) + 9 * Math.sin(tilt));
                assertTrue(scale > 0 && right <= room + 0.01, textW + " wide in " + room + " reaches " + right);
            }
        }
        assertEquals(180f / (140 + 32), TitleLogo.splashScale(140, 9, 400), 1e-4, "vanilla's size where there is room");
    }
}
