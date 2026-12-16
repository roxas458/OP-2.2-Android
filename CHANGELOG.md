# Changelog

## 0.2.4 — Native Localization & Vulkan Shader Compatibility
- First Android log: 28 archives discovered, 81,882 files indexed, Vulkan swapchain and LuaJIT initialized; fatal missing articles.xml with null language before menu.
- Add revision-checked localization and legacy graphics/audio configuration overlays; retain fatal errors for genuinely missing XML.
- Stage and verify pinned SPIR-V pack (45 required names from the log); install before launch, preserve conflicting files; optional original Vulkan preset.
- Accept underscore suffixes in real OP-2.2 archive names; add seven regression tests and APK shader hash verification.
- Manual-only native workflow; optional artifact upload remains subject to distribution obligations. No automatic build or device verification performed for 0.2.4.

## 0.2.3 — Device validation preparation
- CI #9 attempt 2 verified native runtime, experimental APK packaging and four ARM64 libraries.
- Add explicit SAF resource import with staged copying, no overwrite and byte-preserving app-data alias conversion.
- Add four host Java profile checks, SDL startup logs and optional Vulkan feature declaration.
- Advance pinned license inspection; release gate remains closed.
- Device startup, import on Android and main menu remain unverified; new build pending.

## Repository identity & licensing overhaul (documentation)
- Add original vector logo and atmospheric banner, bilingual README, and development roadmap.
- Add MIT license for maintainer-owned original material and explicit license scope; retain upstream terms.
- Document pinned source provenance and the outstanding distribution review.
- No runtime version change or engine source changes in this documentation update.

## 0.2.2.5 — runtime verification follow-up
- CI run 49721557729 linked ARM64 libmain.so and passed 19 tests; staging failed on the SDL2 system GLESv1_CM dependency.
- Commit 31f73e0 adds the missing Android system library to the verification allowlist; CI run 49725865990 rechecks the runtime.

## 0.2.2.5
- Guard the NVIDIA NGX header on ARM64, matching the existing upstream feature-query guard.
- Preserve full diagnostic artifact while reducing CI console output.
- Add two regression tests for the NGX include overlay.
- Run 49713059332 reached 2245/2248 Ninja operations; linking and APK packaging were not reached.

## 0.2.2.4
- Fix OGSR 2 cluster LOD compilation against pinned meshoptimizer v1.2 by enabling simplify_prune only when supported by the actual config type.
- Apply revision-checked renderer overlay at build time; keep original source notices.
- Add three overlay regression tests. Continue Ninja through up to ten failed commands to gather more diagnostics.
- Run 49711770770 passed 14 tests and completed CMake configuration; stopped around 1108/2248 build operations. Native link and APK remain unverified.

## 0.2.2.3
- Repair malformed shell lines introduced in 0.2.2.2; use a compile-only Android ARM64 endian probe and pass MI_BIG_ENDIAN=OFF exactly once.
- Add shell syntax and mocked build-wrapper regression tests covering CMake arguments and probe failure.
- Native build remains unverified.

## 0.2.2.2
- Fix mimalloc cross-compilation endian detection by verifying target Clang predefined macros and setting MI_BIG_ENDIAN=OFF for Android ARM64 only.
- CI run 49710987634 passed 12 tests and source preparation; CMake found Vulkan but did not complete configuration.
- Engine compilation and APK packaging remain unverified.

## 0.2.2.1
- Recognize the guarded-size fix already present in the pinned mimalloc source; retain fail-closed handling for unknown versions.
- Pin zstd to the SHA resolved by successful source preparation in run 49710452955.
- Add three regression tests for the patch recognition gate.
- Nine earlier tests passed; native compiler has not yet run.

## 0.2.2
- Avoid removed SDK tools package by requesting platform-tools explicitly.
- Align launcher NDK with engine NDK; add native ELF and SDL_main checks.
- Attempt experimental APK packaging after successful native build without publishing binaries.
- Add read-only archive format hints and tests.
- No confirmed native link, real archive compatibility or playable build yet.

## 0.2.1
- Fix missing sdkmanager on ubuntu-latest: pin ubuntu-24.04 and set up Android SDK/JDK explicitly.
- Prepare separate experimental SDLActivity flavor and local ARM64 library staging.
- Read-only original configuration conversion to a new file, with four unit tests.
- No confirmed engine link, APK packaging, archive decoding or Lua script compatibility.

## 0.2.0
- Pinned OGSR 2 baseline and external source manifest (zstd ref provisional).
- Real upstream Android ARM64 CMake build wrapper, target xr_3da.
- Native build attempt workflow with diagnostic logs; no engine binary publication.
- Read-only local asset inventory and two unit tests.
- No successful engine build or OP-2.2 runtime compatibility confirmed.

## 0.1.0
- Initial Android ARM64 diagnostic project.
- JNI Vulkan-loader capability check (no renderer yet).
- Read-only folder selection and root-level asset marker detection.
- Manual Android debug-build workflow.
- Upstream audit and attribution policy.
