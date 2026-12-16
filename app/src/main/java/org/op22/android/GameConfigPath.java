package org.op22.android;

import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Resolve supported legacy configuration aliases without rewriting the game profile. */
final class GameConfigPath {
    private static final Pattern ALIAS = Pattern.compile("(?im)^[\\t ]*\\$game_config\\$[\\t ]*=([^\\r\\n]*)");
    static String directory(byte[] profile) {
        if (profile.length > 1024 * 1024) throw new IllegalArgumentException("Profile too large");
        for (byte b : profile) if (b == 0) throw new IllegalArgumentException("Unsupported binary profile");
        Matcher matcher = ALIAS.matcher(new String(profile, StandardCharsets.ISO_8859_1));
        if (!matcher.find()) throw new IllegalArgumentException("Missing $game_config$ alias");
        String value = matcher.group(1).split(";", 2)[0];
        if (matcher.find()) throw new IllegalArgumentException("Duplicate $game_config$ alias");
        String[] parts = value.split("\\|", -1);
        if (parts.length < 4) throw new IllegalArgumentException("Incomplete $game_config$ alias");
        String base = parts[2].trim().toLowerCase(Locale.ROOT);
        String relative = parts[3].trim().replace('\\', '/').toLowerCase(Locale.ROOT);
        if (relative.endsWith("/")) relative = relative.substring(0, relative.length() - 1);
        if (base.equals("$game_data$")) {
            if (relative.equals("config") || relative.equals("configs")) return relative;
        } else if (base.equals("$fs_root$")) {
            if (relative.equals("gamedata/config")) return "config";
            if (relative.equals("gamedata/configs")) return "configs";
        }
        throw new IllegalArgumentException("Unsupported $game_config$ mapping; expected gamedata/config or gamedata/configs");
    }
}
