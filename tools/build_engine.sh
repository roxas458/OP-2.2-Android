#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
if [[ -z "$sdk" && -z "${ANDROID_NDK_HOME:-}" ]]; then echo "Set ANDROID_HOME or ANDROID_NDK_HOME"; exit 2; fi
ndk="$sdk/ndk/27.3.13750724"
if [[ ! -f "$ndk/build/cmake/android.toolchain.cmake" ]]; then ndk="${ANDROID_NDK_HOME:-$ndk}"; fi
test -f "$ndk/build/cmake/android.toolchain.cmake" || { echo "Install NDK 27.3.13750724"; exit 2; }
if ! grep -Eq '^Pkg\.Revision[[:space:]]*=[[:space:]]*27\.3\.13750724[[:space:]]*$' "$ndk/source.properties"; then
  echo "NDK revision mismatch: expected 27.3.13750724 (r27d)"
  exit 2
fi
# Verify the target at compile time, not by executing an Android binary.
cc="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang"
"$cc" -x c -fsyntax-only - <<'ENDIAN_CHECK'
#if !defined(__aarch64__) || !defined(__ANDROID__)
#error Expected Android ARM64 target
#endif
#if !defined(__BYTE_ORDER__) || !defined(__ORDER_LITTLE_ENDIAN__) || (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__)
#error Expected little-endian Android ABI
#endif
ENDIAN_CHECK
echo "Verified ARM64 little-endian target; preseed mimalloc MI_BIG_ENDIAN=OFF"
cxx="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang++"
"$cxx" -std=c++20 -x c++ -fsyntax-only - <<'CXX20_CHECK'
#include <concepts>
#include <span>
#if !defined(__aarch64__) || !defined(__ANDROID__) || __cplusplus < 202002L
#error Expected Android ARM64 C++20
#endif
static_assert(std::integral<int>);
static_assert(requires(std::span<int> s) { s.size(); });
CXX20_CHECK
echo "Verified Android C++20 compiler and standard library headers"
python3 tools/fetch_upstream.py
src="$root/.upstream/ogsr"
deps="$root/.upstream/deps"
python3 tools/preflight_overlays.py "$src" --report overlay-audit.json
python3 tools/patch_renderer.py "$src"
python3 tools/patch_localization.py "$src"
python3 tools/patch_legacy_tables.py "$src"
python3 tools/patch_legacy_xml.py "$src"
python3 tools/patch_legacy_lua.py "$src"
python3 tools/patch_legacy_menu.py "$src"
python3 tools/patch_rml_vfs.py "$src"
python3 tools/patch_legacy_input.py "$src"
python3 tools/patch_config.py "$src"
python3 tools/patch_legacy_resources.py "$src"
python3 tools/patch_mobile_runtime.py "$src"
python3 tools/patch_inventory_ui.py "$src"
python3 tools/patch_game_lifecycle.py "$src"
python3 tools/preflight_overlays.py "$src" --report overlay-audit.json --verify-applied
patch="$src/3rd_party/Src/mimalloc/patches/0001-guarded-usable-size-without-padding.patch"
if [ -f "$patch" ]; then
  m="$src/3rd_party/Src/mimalloc/mimalloc"
  if git -C "$m" apply --check "$patch"; then
    git -C "$m" apply "$patch"
  elif git -C "$m" apply --reverse --check "$patch"; then
    echo "mimalloc patch already applied"
  elif python3 tools/check_mimalloc.py "$m"; then
    echo "Pinned mimalloc already implements the guarded-size correction upstream"
  else
    echo "Upstream mimalloc patch cannot be applied; inspect before proceeding."
    exit 3
  fi
fi
cmake -S "$src/ogsr_engine" -B "$root/build-engine/android-arm64" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-29 -DANDROID_STL=c++_shared \
  -DMI_BIG_ENDIAN:BOOL=OFF -DCMAKE_BUILD_TYPE=Release -DOGSR_WITH_GNS=OFF \
  -DOGSR_SDL2_DIR="$deps/SDL2" -DOGSR_OPENAL_DIR="$deps/openal-soft"
cmake --build "$root/build-engine/android-arm64" --target xr_3da --parallel "${OP22_JOBS:-2}" -- -k 10
so="$root/build-engine/android-arm64/xr_3da/libmain.so"
test -f "$so"
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf" -h "$so"
echo "Engine linked; gameplay and OP-2.2 compatibility remain unverified."
