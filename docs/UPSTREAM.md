# Upstream integration audit (0.2.0)

Baseline: https://github.com/babasha/OGSR-2/tree/fe9205c557dcb36eac284a7c60b340b434dfd0b9

The upstream Android CMake configuration targets ARM64 with SDL2, OpenAL Soft and C++20. xr_3da produces libmain.so; it links xrCore, xrGame, xrRenderVulkan, LuaJIT/Luabind and other modules. Android-specific platform code is reused unchanged. The repository's WSL-only build helper is not used; our Linux wrapper supplies SDK/NDK paths. Online GNS is disabled for this attempt.

Source checkouts retain their own Git histories locally, excluded from this project's Git history. Most dependencies are commit-pinned. zstd dev is provisional and must be pinned using the recorded resolved SHA after verifying its source layout. Missing upstream dependencies, CMake errors or compiler errors are expected possible blockers. No original mod source, archives, shaders or game data have been imported here. Upstream source checkout intentionally excludes the Game directory.

OP-2.2-specific engine ABI, Lua bindings, filesystem and archive compatibility remain unknown. The asset inventory is read-only and heuristic. SDLActivity/APK integration, device rendering and campaign tests remain later work.

Before distributing any engine builds, complete dependency license audit and collect all required notices. No engine binaries are uploaded by CI in this stage.
