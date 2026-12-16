# 0.3.0 — Full Legacy Engine Compatibility (development, not a release)

The two device logs establish the following baseline. 0.2.3: 28 archives, 81,882 indexed files, null language. 0.2.4: 28 archives, 82,150 indexed files, 100 successful shader loads, language rus. Both stop before the menu in CStringTable::Load on articles.xml, during the startup _g.script translation of the version ID. These observations do not prove that the missing table exists in the archives.

## Development work
- Revision-checked VFS discovery of real legacy localization directories and tables, including rus/ru/russian and legacy config/configs layouts. Report configured matches and missing files, preserve configured precedence, reject empty localization and require a real version entry in discovery mode. No generated translation placeholders.
- Input bounds guards and bounded token parsing. Existing gameplay actions still need semantic compatibility review; no fake mappings.
- Log analysis tool and read-only archive probe accepting the real underscore-containing archive names.
- Five new regression tests. Native compilation and device validation pending.

## Before sending another APK
1. Audit XML includes and archive indexing/patch precedence against legitimate OP-2.2 resources; confirm actual location and contents of string-table files.
2. Audit Lua exports and startup dependencies, menu XML, input actions, configuration commands and resource formats.
3. Run regression tests, compile a manual ARM64 build and verify APK native/shader integrity. Keep push-triggered builds disabled.
4. Where possible exercise startup with local or emulator data; reserve a new tester APK for a consolidated milestone. Adreno performance and first real menu/new game remain device validation targets.
5. Do not distribute engine binaries without fulfilling third-party distribution obligations.

Do not uninstall an existing test installation just for an update; keep the original game data and saves. The development branch is not yet a new playable release.
