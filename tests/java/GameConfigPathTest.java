package org.op22.android;

import java.nio.charset.StandardCharsets;

public final class GameConfigPathTest {
    private static byte[] bytes(String s) { return s.getBytes(StandardCharsets.ISO_8859_1); }
    private static String alias(String base, String dir) {
        return "$game_config$ = true| false| " + base + "| " + dir;
    }
    private static void expects(String value, String expected) {
        if (!GameConfigPath.directory(bytes(value)).equals(expected)) throw new AssertionError(value);
    }
    private static void rejects(String value) {
        try { GameConfigPath.directory(bytes(value)); } catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("Expected rejection");
    }
    public static void main(String[] args) {
        expects(alias("$game_data$", "config\\") + "\r\n", "config");
        expects(alias("$game_data$", "configs/") + "; comment\r\n", "configs");
        expects(alias("$fs_root$", "gamedata\\config\\"), "config");
        expects(alias("$fs_root$", "gamedata/configs"), "configs");
        expects(alias("$GAME_DATA$", "CONFIG"), "config");
        rejects("$fs_root$ = true| false| root");
        rejects(alias("$game_data$", "config") + "\n" + alias("$game_data$", "configs"));
        rejects(alias("$game_data$", "../config"));
        rejects(alias("$game_data$", "C:\\config"));
        rejects(alias("$game_data$", "config") + (char)0);
        rejects(alias("$unknown$", "config"));
        rejects(alias("$game_data$", "config/subdir"));
        System.out.println("GameConfigPath: 12 checks passed");
    }
}
