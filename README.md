# OP-2.2 Android

Experimental, unofficial native Android adaptation of S.T.A.L.K.E.R. OP-2.2.

**0.2.0 — Upstream Engine Integration & Native ARM64 Runtime (build attempt)**

The project now prepares the real OGSR 2 source tree and its dependencies in a local cache and invokes its Android CMake target. The OGSR revision is fixed; zstd's development branch is the one provisional dependency, and its resolved SHA is recorded. No third-party sources or original game assets are committed to this repository. No successful engine link, playable APK or OP-2.2 compatibility is claimed.

## Engine build (Linux)
Install Android NDK 27.3.13750724, CMake >= 3.24, Ninja, Git, Python 3 and a host C/C++ compiler. Set ANDROID_HOME (or ANDROID_NDK_HOME).
Run `bash tools/build_engine.sh` in a fresh checkout. The target is xr_3da (libmain.so), ARM64, API 29. The separate GitHub Actions native-engine workflow attempts the same build and records diagnostics. It does not publish engine binaries.

## Asset inspection
`python3 tools/inspect_assets.py /path/to/OP-2.2` lists likely archive files and root configuration markers without modifying them. This is not archive decoding.

## Diagnostic launcher (separate from engine)
Install JDK 17, Gradle 8.7, Android SDK 34, NDK 26.3.11579264 and CMake 3.22.1.
Run `gradle :app:assembleDebug` to build the diagnostic APK. The launcher remains version 0.1.0 and cannot launch the engine.

See [upstream audit](docs/UPSTREAM.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

Unofficial noncommercial fan project. Not affiliated with GSC Game World or the OP-2.2 developers. Supply legally obtained game assets separately. Upstream license notices and source headers must be preserved.
