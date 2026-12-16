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
        installOptionalPreset(assets, root);
        Log.i("OP22", "Verified and installed " + count + " pinned SPIR-V files into " + dir);
        return count;
    }
    private static void installOptionalPreset(AssetManager assets, Path root) throws IOException {
        String[] available = assets.list("op22/config");
        if (available == null || !java.util.Arrays.asList(available).contains("rspec_vk_switch.ltx")) {
            Log.w("OP22", "Pinned Vulkan preset not bundled; engine defaults may be used");
            return;
        }
        Path dir = root.resolve("gamedata").resolve("config");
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
}
