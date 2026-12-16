<p align="center">
  <img src="docs/assets/banner.svg" alt="OP-2.2 Android — native runtime" width="100%">
</p>

<p align="center">
  <a href="https://github.com/roxas458/OP-2.2-Android/actions/workflows/native-engine.yml"><img src="https://github.com/roxas458/OP-2.2-Android/actions/workflows/native-engine.yml/badge.svg" alt="Native ARM64 CI"></a>
  <img src="https://img.shields.io/badge/Android-ARM64-62754a?style=flat-square" alt="Android ARM64">
  <img src="https://img.shields.io/badge/Graphics-Vulkan-48554a?style=flat-square" alt="Vulkan">
  <img src="https://img.shields.io/badge/Status-experimental-8c764b?style=flat-square" alt="Experimental">
  <a href="LICENSE_SCOPE.md"><img src="https://img.shields.io/badge/Original_code-MIT-62754a?style=flat-square" alt="MIT for original code"></a>
</p>

# OP-2.2 Android

An unofficial, noncommercial native Android adaptation of S.T.A.L.K.E.R. OP-2.2, using the OGSR 2 engine baseline. The objective is to run original game data directly on ARM64 Android, without a Windows compatibility layer or CPU emulator.

[Русский](README_RU.md) · [Builds](https://github.com/roxas458/OP-2.2-Android/actions) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

## Development status

**0.2.3 — First Native Device Validation preparation.** CI #9 built and checked an experimental APK; device compatibility remains unverified.

| Milestone | Status |
| --- | --- |
| Pinned upstream source preparation | Verified |
| Native ARM64 C++ compilation and libmain.so link | Verified in [CI #8](https://github.com/roxas458/OP-2.2-Android/actions/runs/49721557729) |
| Regression tests | 19 passed in CI #8 |
| Android dependency validation | Verified in [CI #9](https://github.com/roxas458/OP-2.2-Android/actions/runs/49725865990) |
| Experimental engine APK | Packaged and native contents verified in CI #9 and #10; manual artifact upload option added |
| Main menu, rendering, scripts and OP-2.2 gameplay | Not verified |

The CI badge reflects the workflow, not gameplay readiness. Automatic builds upload diagnostics only. Manual artifact upload is available after the distribution gate is satisfied: Actions → Native ARM64 engine attempt → Run workflow → upload_experimental_apk. The artifact includes the APK and collected license notices.

## Architecture

| Layer | Implementation |
| --- | --- |
| Engine baseline | OGSR 2 / X-Ray |
| Platform | Android NDK, ARM64, SDL2 |
| Graphics | Vulkan renderer |
| Audio | OpenAL Soft |
| Scripting | LuaJIT / Luabind |
| Packaging | Gradle, native ELF validation |

Upstream code is prepared locally from fixed revisions in [the source manifest](upstream/sources.json). Other compatible projects may be evaluated; separate integration of OpenXRay, X-Ray Oxygen and GL4ES is not claimed.

## Build locally

Linux host: Android SDK 34, NDK 27.3.13750724, JDK 17, CMake 3.24+, Ninja, Git, Python 3, host C/C++ compiler and Gradle 8.7. Set ANDROID_HOME (or ANDROID_NDK_HOME for engine compilation).

```bash
git clone https://github.com/roxas458/OP-2.2-Android.git
cd OP-2.2-Android
python3 -m unittest discover -s tests -v
bash tools/build_engine.sh
bash tools/stage_runtime.sh
gradle :app:assembleExperimentalDebug
```

The target is xr_3da (libmain.so), ARM64, Android API 29. The separate diagnostic launcher can be built with `gradle :app:assembleDiagnosticDebug` (CMake 3.22.1); it does not contain the game engine.

## Original game data

Game assets are not included. For local testing, use a legally obtained OP-2.2 installation. The experimental runtime expects fsgame.ltx and archives in the app-specific external files directory (normally `Android/data/org.op22.android/files`). The 0.2.3 launcher offers separate read-only inspection and explicit import. Import copies root archives and gamedata/db/patches/mods directories, adapts only the app-data alias in fsgame.ltx, and refuses to overwrite installed files. Import compatibility is not yet device-tested.

```bash
python3 tools/inspect_assets.py /path/to/OP-2.2
python3 tools/archive_probe.py /path/to/OP-2.2
python3 tools/prepare_profile.py ORIGINAL.ltx NEW.ltx
adb logcat -s OP22 ogsr SDL AndroidRuntime linker
```

Asset tools are read-only except the profile generator, which writes a separate candidate configuration. Review the generated file before use. Archive decoding, mod ABI and real device startup are not yet established.

## Credits and licensing

<img src="docs/assets/logo.svg" align="right" width="84" alt="OP-2.2 Android monogram">

**Project owner & maintainer:** [roxas458](https://github.com/roxas458)

The Android adaptation is independently maintained. OGSR 2, OGSR Engine, X-Ray and all other upstream authors retain their original authorship and rights. Original maintainer-owned code is under [MIT](LICENSE), subject to the [license scope](LICENSE_SCOPE.md). The combined engine is **not** MIT-licensed; OGSR 2 has noncommercial terms and dependencies retain their own licenses.

[Third-party notices](THIRD_PARTY_NOTICES.md) · [Upstream audit](docs/UPSTREAM.md) · [Distribution gate](docs/LICENSE_RELEASE_GATE.md)

Unofficial fan project; not affiliated with GSC Game World or the OP-2.2 developers. No proprietary game assets are distributed here.
