package org.op22.android;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
public final class AssetProfileTest {
    private static byte[] bytes(String s) { return s.getBytes(StandardCharsets.ISO_8859_1); }
    private static void rejects(String s) {
        try { AssetProfile.adapt(bytes(s)); } catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("Expected invalid config rejection");
    }
    public static void main(String[] args) {
        String input = "$fs_root$ = false| false| data\r\n$app_data_root$ = true| false| C:\\game\r\n; \u00ff\r\n";
        String output = "$fs_root$ = false| false| data\r\n$app_data_root$ = true| false| $fs_root$| _appdata_\r\n; \u00ff\r\n";
        if (!Arrays.equals(AssetProfile.adapt(bytes(input)), bytes(output))) throw new AssertionError("Byte preservation");
        rejects("$fs_root$ = x");
        rejects("$app_data_root$ = a\n$app_data_root$ = b");
        rejects("$app_data_root$ = a" + (char)0);
        System.out.println("AssetProfile: 4 checks passed");
    }
}
