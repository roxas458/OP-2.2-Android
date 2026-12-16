#!/usr/bin/env bash
# Local experimental packaging only, not for redistribution.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
ndk="$sdk/ndk/27.3.13750724"
if [[ ! -d "$ndk" ]]; then ndk="${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME}"; fi
readelf="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf"
build=build-engine/android-arm64
dest=build-engine/apk-libs/arm64-v8a
main="$build/xr_3da/libmain.so"
test -f "$main"
mapfile -t sdl < <(find "$build/SDL2" \( -type f -o -type l \) -name 'libSDL2.so')
[[ "${#sdl[@]}" == 1 ]] || { echo "Expected exactly one SDL2 shared library"; exit 2; }
cxx="$ndk/toolchains/llvm/prebuilt/linux-x86_64/sysroot/usr/lib/aarch64-linux-android/libc++_shared.so"
for so in "$main" "${sdl[0]}" "$cxx"; do
  "$readelf" -h "$so" | grep -q AArch64 || { echo "Invalid ABI: $so"; exit 3; }
done
mkdir -p "$dest"
install -m 644 "$main" "$dest/libmain.so"
install -m 644 "${sdl[0]}" "$dest/libSDL2.so"
install -m 644 "$cxx" "$dest/libc++_shared.so"
python3 tools/check_runtime.py "$readelf" "$dest"
python3 tools/stage_shaders.py .upstream/ogsr build-engine/apk-assets
echo "Local runtime staged. Inspect dependencies before running."
