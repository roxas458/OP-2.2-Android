package org.op22.android;

import android.content.res.AssetManager;
import android.util.Log;
import org.json.JSONObject;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.Iterator;

/** Installs the pinned engine shader pack before SDL starts, without replacing user files. */
final class ShaderInstaller {
    private static String hash(Path path) throws IOException {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            try (InputStream in = Files.newInputStream(path)) {
                byte[] buffer = new byte[65536]; int n;
                while ((n = in.read(buffer)) != -1) digest.update(buffer, 0, n);
            }
            StringBuilder out = new StringBuilder();
            for (byte b : digest.digest()) out.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
            return out.toString();
        } catch (NoSuchAlgorithmException e) { throw new IOException(e); }
    }

    static int install(AssetManager assets, File rootFile) throws IOException {
        if (rootFile == null) throw new IOException("App storage unavailable");
        JSONObject hashes;
        try (InputStream in = assets.open("op22/shaders/manifest.json");
             ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buf = new byte[8192]; int n;
            while ((n = in.read(buf)) != -1) {
                if (out.size() + n > 1024*1024) throw new IOException("Shader manifest too large");
                out.write(buf, 0, n);
            }
            JSONObject manifest = new JSONObject(out.toString("UTF-8"));
            if (!"fe9205c557dcb36eac284a7c60b340b434dfd0b9".equals(manifest.getString("revision")))
                throw new IOException("Shader revision mismatch");
            hashes = manifest.getJSONObject("sha256");
        } catch (org.json.JSONException e) { throw new IOException("Invalid shader manifest", e); }

        if (hashes.length() < 45) throw new IOException("Incomplete shader pack");
        Path root = rootFile.toPath().toRealPath();
        Path profile = root.resolve("fsgame.ltx");
        if (!Files.isRegularFile(profile, LinkOption.NOFOLLOW_LINKS) || Files.size(profile) > 1024 * 1024)
            throw new IOException("Missing or oversized fsgame.ltx");
        final String configName;
        try { configName = GameConfigPath.directory(Files.readAllBytes(profile)); }
        catch (IllegalArgumentException e) { throw new IOException(e.getMessage(), e); }
        Path config = root.resolve("gamedata").resolve(configName);
        Log.i("OP22", "Resolved game_config directory: " + config);
        Path dir = root.resolve("gamedata").resolve("shaders");
        Files.createDirectories(dir);
        if (!dir.toRealPath().equals(dir)) throw new IOException("Unexpected shader directory alias");
        // Preflight every existing file. Preserve unrelated and conflicting files.
        for (Iterator<String> it = hashes.keys(); it.hasNext();) {
            String name = it.next();
            if (!name.matches("[A-Za-z0-9_.-]+\\.spv")) throw new IOException("Invalid shader name");
            String expected = hashes.optString(name);
            if (!expected.matches("[a-f0-9]{64}")) throw new IOException("Invalid shader hash");
            Path target = dir.resolve(name);
            if (Files.exists(target, LinkOption.NOFOLLOW_LINKS) &&
                    (!Files.isRegularFile(target, LinkOption.NOFOLLOW_LINKS) || !hash(target).equals(expected)))
                throw new IOException("Shader conflict (not overwritten): " + name);
        }
        int count = 0;
        for (Iterator<String> it = hashes.keys(); it.hasNext();) {
            if (Thread.currentThread().isInterrupted()) throw new IOException("Shader installation cancelled");
            String name = it.next();
            Path target = dir.resolve(name);
            if (!Files.exists(target, LinkOption.NOFOLLOW_LINKS)) {
                Path temp = Files.createTempFile(dir, ".op22-", ".tmp");
                try (InputStream in = assets.open("op22/shaders/" + name)) {
                    Files.copy(in, temp, StandardCopyOption.REPLACE_EXISTING);
                    if (!hash(temp).equals(hashes.optString(name))) throw new IOException("Shader hash mismatch: " + name);
                    Files.move(temp, target);
                } finally { Files.deleteIfExists(temp); }
            }
            count++;
        }
        installOptionalPreset(assets, config);
        installTouchUi(assets, config);
        Log.i("OP22", "Verified and installed " + count + " pinned SPIR-V files into " + dir);
        return count;
    }
    private static void installOptionalPreset(AssetManager assets, Path config) throws IOException {
        String[] available = assets.list("op22/config");
        if (available == null || !java.util.Arrays.asList(available).contains("rspec_vk_switch.ltx")) {
            Log.w("OP22", "Pinned Vulkan preset not bundled; engine defaults may be used");
            return;
        }
        Path dir = config;
        Files.createDirectories(dir);
        if (!dir.toRealPath().equals(dir)) throw new IOException("Unexpected config directory alias");
        Path target = dir.resolve("rspec_vk_switch.ltx");
        if (Files.exists(target, LinkOption.NOFOLLOW_LINKS)) {
            Log.i("OP22", "Existing Vulkan preset preserved");
            return;
        }
        Path temp = Files.createTempFile(dir, ".op22-", ".tmp");
        try (InputStream in = assets.open("op22/config/rspec_vk_switch.ltx")) {
            Files.copy(in, temp, StandardCopyOption.REPLACE_EXISTING);
            Files.move(temp, target);
            Log.i("OP22", "Installed original Vulkan preset");
        } finally { Files.deleteIfExists(temp); }
    }
    private static void installTouchUi(AssetManager assets, Path config) throws IOException {
        final String[] names = {"touch.rml", "touch_close.rml", "touch.rcss"};
        final JSONObject hashes;
        try (InputStream in = assets.open("op22/touch/manifest.json");
             ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buf = new byte[4096]; int n;
            while ((n = in.read(buf)) != -1) {
                if (out.size() + n > 65536) throw new IOException("Touch manifest too large");
                out.write(buf, 0, n);
            }
            JSONObject manifest = new JSONObject(out.toString("UTF-8"));
            if (!"fe9205c557dcb36eac284a7c60b340b434dfd0b9".equals(manifest.getString("revision")))
                throw new IOException("Touch UI revision mismatch");
            hashes = manifest.getJSONObject("sha256");
            if (hashes.length() != names.length) throw new IOException("Unexpected touch manifest");
        } catch (org.json.JSONException e) { throw new IOException("Invalid touch manifest", e); }

        // Use the supported alias resolved from the original profile.
        Path dir = config.resolve("ui_rml");
        Files.createDirectories(dir);
        if (!dir.toRealPath().equals(dir)) throw new IOException("Unexpected touch UI directory alias");
        for (String name : names) {
            String expected = hashes.optString(name);
            if (!expected.matches("[a-f0-9]{64}")) throw new IOException("Invalid touch UI hash");
            Path target = dir.resolve(name);
            if (Files.exists(target, LinkOption.NOFOLLOW_LINKS) &&
                    (!Files.isRegularFile(target, LinkOption.NOFOLLOW_LINKS) || !hash(target).equals(expected))) {
                Log.w("OP22", "Existing touch UI pack preserved; conflicting document: " + name);
                return;
            }
        }
        for (String name : names) {
            Path target = dir.resolve(name);
            if (Files.exists(target, LinkOption.NOFOLLOW_LINKS)) continue;
            Path temp = Files.createTempFile(dir, ".op22-touch-", ".tmp");
            try (InputStream in = assets.open("op22/touch/" + name)) {
                Files.copy(in, temp, StandardCopyOption.REPLACE_EXISTING);
                if (!hash(temp).equals(hashes.optString(name))) throw new IOException("Touch UI hash mismatch: " + name);
                Files.move(temp, target);
            } finally { Files.deleteIfExists(temp); }
        }
        Log.i("OP22", "Pinned OGSR touch UI verified and installed");
    }

}
