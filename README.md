# OP-2.2 Android

Experimental, unofficial native Android adaptation of S.T.A.L.K.E.R. OP-2.2.

**Version 0.1.0 — Native Android Foundation.** This is a diagnostic prototype, not a playable port. No original game assets or third-party engine sources are bundled yet.

## Build
Install JDK 17, Gradle 8.7, Android SDK 34, NDK 26.3.11579264 and CMake 3.22.1.
Run `gradle :app:assembleDebug` from the repository root.
The target ABI is arm64-v8a; minimum Android API is 26. APK: app/build/outputs/apk/debug/app-debug.apk.

## Test
Install the diagnostic APK, select an existing OP-2.2 folder using Android's system picker and review the reported folder markers and native Vulkan-loader status. Detection is heuristic and does not guarantee asset compatibility. The app does not execute game code or modify the selected folder.

## Architecture
- Android activity and Storage Access Framework folder diagnostics.
- C++17 JNI native platform probe.
- Planned: audited engine import, filesystem adapter, script compatibility, renderer and input integration.

See [upstream audit](docs/UPSTREAM.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

Unofficial fan project; not affiliated with GSC Game World or the OP-2.2 developers. Original game and mod files must be supplied separately by the user. Source attribution and original license notices must be retained for all future imports.
