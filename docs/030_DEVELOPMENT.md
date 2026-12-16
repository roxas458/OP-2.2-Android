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

## Phase 3 — gameplay and native runtime compatibility
- Added revision-checked DDS dimensions/mip checks against Vulkan physical-device limits, RGB24 input/output byte bounds before conversion, complete cubemap payload validation, and OGF header/read guards. Required resources remain real files; rejected models are not replaced with fictional geometry.
- Added conservative Android texture residency/repack worker defaults (2 each), a 256 MiB prefetch budget and 1024-pixel initial load cap. These are experimental defaults, not measured performance improvements; original/user presets may override them.
- Added inventory lifecycle guards for missing level/owner and startup milestones for level load, HUD loading, deferred textures and synchronisation.
- The legacy HUD code remains available upstream. The original XML inventory implementation was removed upstream; the temporary RML inventory layout uses the existing engine list IDs and event machinery, not fake item data. It is not a reconstruction of OP-2.2's original interface. Trade, search, PDA and complete mod-specific UI remain outstanding.
- Stage the three actual pinned OGSR touch files from Game/Resources_SoC_1.0006/gamedata/config/ui_rml, with SHA-256 integrity verification in the APK and on installation. Install into the standard gamedata/config/ui_rml path without replacing existing conflicting documents. Alternative game_config mappings and actual Android gestures still need validation.
- Added a read-only heuristic Lua call-site auditor (tools/audit_legacy_lua.py) for legitimately extracted loose OP-2.2 scripts. It compares binding names only; namespace/signature compatibility and packed scripts require real resources and further audit.
- Verification: the exact committed asset_bounds.hpp and asset_bounds_test.cpp were compiled locally as C++17 with warnings-as-errors and address/undefined-behavior sanitizers; all 16 assertions passed. Ten DDS/OGF overlay anchors checked against upstream. Five Python regression cases added, not run; other phase-3 overlay anchors were observed in fetched sources but full recheck was interrupted by intermittent GitHub 404 responses for the pinned OGSR revision. Keep the revision unchanged; verify accessibility and compile before any merge/release. No full Android build, no device tests, no APK published.
- The UI files from OGSR are third-party material, not covered by the project's MIT license. Keep upstream author notices and complete the distribution review before artifact upload.

## Phase 4 — Full Legacy Game Integration & Pre-Build Audit
- Added revision-checked lifecycle guards: a failed talk document ends the conversation cleanly, absent trade-partner state is rejected before use, PDA clock refreshes on reopen, Android touch count/coordinates are bounded and stale gestures are cancelled rather than clicked. This does not create missing OP-2.2 PDA, talk or trade documents.
- Validate required A-Life start callback settings, log original callback and spawn/save load milestones. No original spawn, AI logic, quest or dialog data replaced.
- Guard DDS image creation using actual Vulkan format support and limits; unsupported formats fail the resource load rather than being submitted blindly to the driver. BC format CPU transcoding is not implemented. Device performance and GPU memory leaks remain unmeasured.
- Fixed null localization IDs before duplicate lookup. Added four regression test cases. Retested the exact committed C++ path and texture-bound helpers: 14 + 16 assertions passed, with ASan/UBSan on the latter.
- Checked all 14 new lifecycle anchor occurrences and 15 additional resource/localization/runtime/UI anchor occurrences against the exact upstream SHA. The raw GitHub endpoint served the pinned sources even when the contents API intermittently returned 404. The lock is unchanged.
- Added tools/preflight_overlays.py, which simulates all 13 overlay modules in build order against pristine pinned Git blobs, checks isolated idempotence, verifies the required 45 shaders and three touch assets, and parses the two authored RML layouts. Its order matches the wrapper. It is called before the actual source mutations and native compilation; the report is retained with manual CI diagnostics. Full preflight and Python suite are not executed in this session because the complete checkout is not available locally and the shell cannot reach GitHub.
- Prepared versionCode 12/versionName 0.3.0 in the development branch. Both APK workflows remain manual-only. No APK, merge or release created.

### Manual acceptance gate
Run the workflow with dev/0.3.0 selected and artifact upload disabled for initial compilation/diagnostics. Require all unit tests, overlay preflight, ARM64 link and APK content checks to pass. Address remaining failures before merging or distributing a single consolidated tester APK. A successful build alone does not demonstrate original game compatibility. Original OP-2.2 archive contents, exact localization, full script API, PDA/dialog/trade UI, touch interaction, memory profiling and first new-game load still require validation. Fulfil upstream distribution obligations before uploading the final test artifact.
