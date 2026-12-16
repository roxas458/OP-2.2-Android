# OP-2.2 compatibility notes

0.2.0 CI run 49709896274: both asset tests passed; the job stopped at sdkmanager not found, before downloading or compiling OGSR 2. 0.2.1 explicitly sets up the SDK and JDK.

Reviewed upstream xrCore/LocatorAPI.cpp: OGSR recognizes .db* and .sq* archive candidates and has a separate external .xdb path. This does not establish that OP-2.2 archive headers, compression, registration order or file encodings are identical. Need real user-provided samples, then read-only archive parsing tests.

Reviewed upstream xr_3da/x_ray.cpp: Android SDL_main changes cwd to SDL_AndroidGetExternalStoragePath; fsgame.ltx and args.txt are expected there. Use the original config as a basis; adjust app_data_root to a writable relative alias while preserving other mappings and original encoding. Inspect any remaining absolute paths. No original config is bundled.

LuaJIT/Luabind are in the upstream target. Actual OP-2.2 script API compatibility requires a mod-specific binding inventory and runtime tests. No Lua bindings have been added or patched in 0.2.1.

SDLActivity experimental flavor is not tested yet. Native dependencies and Vulkan capabilities must be validated on hardware. No engine binary is distributed before completing license audit.

## 0.2.2
Run 49710139190 stopped in setup-android: failed to find package 'tools'. The action's default packages string includes obsolete 'tools'; explicitly select platform-tools. The six existing tests passed before this failure. No compiler error has yet been observed. New archive probe only checks magic and plausible first-chunk bounds, not decoding or mod compatibility. Runtime checks and packaging remain to be validated.

## 0.2.2.1
CI run 49710452955: SDK and 13 source checkouts succeeded; 9 tests passed. The build halted before CMake at the obsolete mimalloc patch. Pinned mimalloc e84d276f0c867b7411002caac103343591dc974f already implements the guarded-block size subtraction in the no-padding branch of src/free.c. The new checker matches that exact code and revision. zstd is pinned to 3df9f4d4bea252034dc9058def12fdcbe098c7ad from the same run.

## 0.2.2.2
Run 49710987634 passed 12 unit tests and the mimalloc guarded-size verification. CMake failed at mimalloc check_big_endian (MI_BIG_ENDIAN_EXITCODE): its check_c_source_runs cannot execute Android binaries on the host. The pinned source test returns 1 for little-endian and 0 for big-endian. The build now verifies the actual Android Clang target's predefined architecture and byte-order macros before setting MI_BIG_ENDIAN:BOOL=OFF to bypass only this run-time probe. Vulkan 1.3.275 was found by CMake; native linking and APK packaging did not run.

## 0.2.2.3
Run 49711504800 failed before CMake because malformed grep lines contained duplicated build commands. This was an integration-script regression, not a C++ error. Replace the entire malformed block with a compiler-only check and one CMake configure command. Add a mocked shell test to verify arguments and failure behavior.

## 0.2.2.4
Run 49711770770 passed 14 tests, CMake configuration and generation, and reached 1108/2248 Ninja operations. vk_world_gpu.cpp:1226 failed because clodConfig in meshoptimizer v1.2 has no simplify_prune field. The pinned header has no equivalent config option; the overlay enables it only when available via a dependent C++20 requires expression. Without it, normal simplification remains in use, but disconnected shells may remain at higher detail and performance/appearance require validation. Original upstream notices are unchanged. The renderer source in particular requires in-game author credit before distributing a binary. Ninja now collects up to ten failed commands per attempt; no engine link has been verified.

## 0.2.2.5
Run 49713059332 produced a 174 MB engine-build.log. Only one new compilation error was found: HW_Vulkan.cpp:10 cannot find nvsdk_ngx_vk.h. All NVSDK_NGX feature-query code in that file is already guarded by !defined(__aarch64__). Guard the header in the same way, without adding desktop NVIDIA dependencies or modifying non-ARM64 behavior. Ninja reached 2245/2248 operations before stopping. Runtime linking and packaging are unverified.
