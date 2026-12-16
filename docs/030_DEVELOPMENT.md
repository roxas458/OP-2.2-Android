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

## Phase 2 — XML/Lua/UI integration
- Legacy XML includes: virtual root and relative-directory resolution, normalized separators, wildcard enumeration from the VFS, bounded include recursion and explicit missing-file diagnostics. The original parser is retained for non-alias calls.
- Lua index: enumerate actual indexed .script files, preserve root-level namespace precedence, report duplicate modules, and fail explicitly if required _g.script initialization fails. Log class registration completion. No original scripts changed and no unverified game API shims added.
- Pinned OGSR tree audit: MainMenu.cpp now exclusively uses RmlUi. The exact upstream tree has touch.rml, touch_close.rml and touch.rcss but lacks main_menu.rml. Legacy UI XML and scripts exist in its SoC resources, but the removed menu widget (CUIMMShniaga) and Lua interface cannot be assumed compatible with OP-2.2. The original OP-2.2 menu still needs an actual compatibility implementation.
- Route RML/RCSS under $game_config$/ui_rml through VFS IReader, with bounded reads and seeks. If the requested main_menu.rml cannot be loaded, use a clearly labeled temporary compatibility document embedded in the engine. Its controls call existing RmlUi engine actions; it is NOT the original OP-2.2 menu and it does not replace game files. Original menu loading is preferred.
- Tests: host C++17 XML path helper compiled and passed 14 assertions with -Wall -Wextra -Werror -pedantic. Local source and test Git blob hashes match the committed files. Eleven overlay anchors checked against the exact upstream revision. Six additional Python test cases added, not yet executed. Full native compilation and device tests pending.
- No new APK or release, no push-triggered workflow, development remains in dev/0.3.0. Next work: full legacy gameplay API and menu/HUD compatibility, VFS patch precedence and resource audit, Android input and graphics memory profiling. A real OP-2.2 resource inventory or lawful local game data is needed to verify exact script and XML dependencies.
