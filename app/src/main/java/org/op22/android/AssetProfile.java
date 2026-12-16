package org.op22.android;

import java.nio.charset.StandardCharsets;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Byte-preserving conversion of just the app-data alias. */
final class AssetProfile {
    private static final Pattern ALIAS = Pattern.compile("(?im)^[\\t ]*\\$app_data_root\\$[\\t ]*=[^\\r\\n]*");
    static byte[] adapt(byte[] original) {
        for (byte b : original) if (b == 0) throw new IllegalArgumentException("Unsupported binary/UTF-16 config");
        String text = new String(original, StandardCharsets.ISO_8859_1);
        Matcher m = ALIAS.matcher(text);
        if (!m.find()) throw new IllegalArgumentException("Missing app_data_root");
        int start = m.start(), end = m.end();
        if (m.find()) throw new IllegalArgumentException("Duplicate app_data_root");
        return (text.substring(0, start) + "$app_data_root$ = true| false| $fs_root$| _appdata_" +
                text.substring(end)).getBytes(StandardCharsets.ISO_8859_1);
    }
}
