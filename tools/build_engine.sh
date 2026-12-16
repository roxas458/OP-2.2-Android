#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
if [[ -z "$sdk" && -z "${ANDROID_NDK_HOME:-}" ]]; then echo "Set ANDROID_HOME or ANDROID_NDK_HOME"; exit 2; fi
ndk="$sdk/ndk/27.3.13750724"
if [[ ! -f "$ndk/build/cmake/android.toolchain.cmake" ]]; then ndk="${ANDROID_NDK_HOME:-$ndk}"; fi
test -f "$ndk/build/cmake/android.toolchain.cmake" || { echo "Install NDK 27.3.13750724"; exit 2; }
python3 tools/fetch_upstream.py
src="$root/.upstream/ogsr"
deps="$root/.upstream/deps"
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
# The mimalloc CMake endian probe uses try_run(), which cannot run an Android
# target executable on the Linux host. Check the actual target compiler first.
cc="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang"
macros="$("$cc" -dM -E -x c /dev/null)"
grep -Eq '^#define __aarch64__ 1 -B "$root/build-engine/android-arm64" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-29 -DANDROID_STL=c++_shared -DMI_BIG_ENDIAN:BOOL=OFF \
  -DCMAKE_BUILD_TYPE=Release -DOGSR_WITH_GNS=OFF \
  -DOGSR_SDL2_DIR="$deps/SDL2" -DOGSR_OPENAL_DIR="$deps/openal-soft"
cmake --build "$root/build-engine/android-arm64" --target xr_3da --parallel "${OP22_JOBS:-2}"
so="$root/build-engine/android-arm64/xr_3da/libmain.so"
test -f "$so"
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf" -h "$so"
echo "Engine linked; gameplay and OP-2.2 compatibility remain unverified."
 <<< "$macros" || { echo "Expected ARM64 target"; exit 4; }
grep -Eq '^#define __BYTE_ORDER__ __ORDER_LITTLE_ENDIAN__ -B "$root/build-engine/android-arm64" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-29 -DANDROID_STL=c++_shared \
  -DCMAKE_BUILD_TYPE=Release -DOGSR_WITH_GNS=OFF \
  -DOGSR_SDL2_DIR="$deps/SDL2" -DOGSR_OPENAL_DIR="$deps/openal-soft"
cmake --build "$root/build-engine/android-arm64" --target xr_3da --parallel "${OP22_JOBS:-2}"
so="$root/build-engine/android-arm64/xr_3da/libmain.so"
test -f "$so"
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf" -h "$so"
echo "Engine linked; gameplay and OP-2.2 compatibility remain unverified."
 <<< "$macros" || { echo "Expected little-endian Android ABI"; exit 4; }
echo "Verified ARM64 little-endian target; preseed mimalloc MI_BIG_ENDIAN=OFF"
cmake -S "$src/ogsr_engine" -B "$root/build-engine/android-arm64" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-29 -DANDROID_STL=c++_shared \
  -DCMAKE_BUILD_TYPE=Release -DOGSR_WITH_GNS=OFF \
  -DOGSR_SDL2_DIR="$deps/SDL2" -DOGSR_OPENAL_DIR="$deps/openal-soft"
cmake --build "$root/build-engine/android-arm64" --target xr_3da --parallel "${OP22_JOBS:-2}"
so="$root/build-engine/android-arm64/xr_3da/libmain.so"
test -f "$so"
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf" -h "$so"
echo "Engine linked; gameplay and OP-2.2 compatibility remain unverified."
