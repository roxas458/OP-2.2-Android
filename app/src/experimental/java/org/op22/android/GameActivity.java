package org.op22.android;

import org.libsdl.app.SDLActivity;

/** Experimental upstream SDL entry point; no claim of game compatibility. */
public final class GameActivity extends SDLActivity {
    @Override protected String[] getLibraries() {
        return new String[] { "SDL2", "main" };
    }
}
