package org.op22.android;

import org.libsdl.app.SDLActivity;
import android.os.Bundle;
import android.util.Log;
import android.content.pm.PackageManager;

/** Experimental upstream SDL entry point; no claim of game compatibility. */
public final class GameActivity extends SDLActivity {
    @Override protected void onCreate(Bundle state) {
        Log.i("OP22", "SDL startup: SDK=" + android.os.Build.VERSION.SDK_INT
                + ", ABI=" + java.util.Arrays.toString(android.os.Build.SUPPORTED_ABIS)
                + ", Vulkan feature=" + getPackageManager().hasSystemFeature(PackageManager.FEATURE_VULKAN_HARDWARE_VERSION)
                + ", game root=" + getExternalFilesDir(null));
        try { super.onCreate(state); }
        catch (RuntimeException | LinkageError e) { Log.e("OP22", "SDL startup failed", e); throw e; }
    }
    @Override protected String[] getLibraries() {
        Log.i("OP22", "Loading SDL2 and main");
        return new String[] { "SDL2", "main" };
    }
}
