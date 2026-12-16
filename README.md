# OP-2.2 Android

Experimental, unofficial native Android adaptation of S.T.A.L.K.E.R. OP-2.2.

**0.2.2.5 — ARM64 NGX Header Hotfix**

The project now prepares the real OGSR 2 source tree and its dependencies in a local cache and invokes its Android CMake target. All 13 source entries now use fixed commit revisions. No third-party sources or original game assets are committed to this repository. No successful engine link, playable APK or OP-2.2 compatibility is claimed.

## Engine build (Linux)
Install Android NDK 27.3.13750724, CMake >= 3.24, Ninja, Git, Python 3 and a host C/C++ compiler. Set ANDROID_HOME (or ANDROID_NDK_HOME).
Run `bash tools/build_engine.sh` in a fresh checkout. The target is xr_3da (libmain.so), ARM64, API 29. The separate GitHub Actions native-engine workflow attempts the same build and records diagnostics. It does not publish engine binaries.

## Asset inspection
`python3 tools/inspect_assets.py /path/to/OP-2.2` lists likely archive files and root configuration markers without modifying them. This is not archive decoding.

## Diagnostic launcher (separate from engine)
Install JDK 17, Gradle 8.7, Android SDK 34, NDK 27.3.13750724 and CMake 3.22.1.
Run `gradle :app:assembleDiagnosticDebug` to build the diagnostic APK. It does not contain the engine.

See [upstream audit](docs/UPSTREAM.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

Unofficial noncommercial fan project. Not affiliated with GSC Game World or the OP-2.2 developers. Supply legally obtained game assets separately. Upstream license notices and source headers must be preserved.

## Local experimental APK
After a successful engine build, run `bash tools/stage_runtime.sh`, then `gradle :app:assembleExperimentalDebug`. The launcher now uses the same NDK 27.3.13750724. The experimental flavor embeds the upstream SDL Java sources and real ARM64 shared objects. Do not redistribute until license compliance is complete. Packaging and launch have not been verified.

The upstream engine changes working directory to the application's external files directory. For a local test, place your legally obtained data there (normally Android/data/org.op22.android/files), with fsgame.ltx and archives at the root. The diagnostic folder picker does not copy files. A candidate config can be generated with `python3 tools/prepare_profile.py ORIGINAL.ltx NEW.ltx`; inspect it before copying into the test directory. It only changes the app-data alias, not other paths or archive compatibility. Use adb logcat -s ogsr for engine logs. No real device validation yet.

0.2.2 fixes the obsolete SDK tools package request, verifies staged ELF architecture, shared-library dependencies and SDL_main, and attempts experimental packaging in CI only after native build success. Experimental binaries are not uploaded pending license review. Use `python3 tools/archive_probe.py /path/to/OP-2.2` for bounded read-only format hints, not extraction. See [distribution gate](docs/LICENSE_RELEASE_GATE.md).

0.2.2.1: CI run 49710452955 installed the SDK and fetched all sources, but the mimalloc patch failed because the pinned upstream already subtracts the guard page in the no-padding implementation. The build now verifies that exact implementation and revision instead of applying an obsolete patch. All engine compilation and packaging remain unverified.

0.2.2.2 fixes the mimalloc try_run endian probe that stopped CMake in CI run 49710987634. The Android target compiler must report AArch64 and little-endian before the build presets MI_BIG_ENDIAN=OFF. Native linking is still unverified.

0.2.2.3 repairs shell corruption from the previous edit (CI run 49711504800). The target endian check now uses a compile-only preprocessor check. Mocked wrapper tests are not engine compilation.

0.2.2.4 makes the optional cluster LOD pruning field compatible with meshoptimizer v1.2 through a revision-checked source overlay. On versions lacking the field, shell pruning is not enabled; other LOD settings remain unchanged. No visual or gameplay validation has been completed.

0.2.2.5 excludes the unused NVIDIA NGX SDK include on ARM64. The previous run reached 2245/2248 Ninja operations but stopped before linking. Complete logs are kept in the diagnostics artifact; CI console output is bounded. No APK or successful link yet.
