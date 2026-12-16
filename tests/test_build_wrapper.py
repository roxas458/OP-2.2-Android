"""Exercise the build wrapper with fake tools; no engine compilation is implied."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools/build_engine.sh"

class BuildWrapperTests(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)

    def test_cmake_arguments_and_failed_probe(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tools = root / "tools"
            tools.mkdir()
            shutil.copyfile(SCRIPT, tools / SCRIPT.name)
            sdk = root / "sdk"
            ndk = sdk / "ndk/27.3.13750724"
            tc = ndk / "build/cmake/android.toolchain.cmake"
            tc.parent.mkdir(parents=True)
            tc.touch()
            (ndk / "source.properties").write_text("Pkg.Revision = 27.3.13750724\n")
            bin_dir = ndk / "toolchains/llvm/prebuilt/linux-x86_64/bin"
            bin_dir.mkdir(parents=True)
            mock_bin = root / "bin"
            mock_bin.mkdir()
            def executable(p, body):
                p.write_text("#!/bin/bash\nset -eu\n" + body + "\n")
                p.chmod(0o755)
            executable(mock_bin / "python3", "exit 0")
            executable(bin_dir / "aarch64-linux-android29-clang",
                       'cat > "$MOCK_ROOT/probe.c"\nexit "$PROBE_STATUS"')
            executable(bin_dir / "aarch64-linux-android29-clang++",
                       'cat > "$MOCK_ROOT/probe.cpp"\nexit "$CXX_PROBE_STATUS"')
            executable(bin_dir / "llvm-readelf", "exit 0")
            executable(mock_bin / "cmake", '''
printf '%s\\n' "$*" >> "$MOCK_ROOT/cmake.log"
if [[ "$1" == "--build" ]]; then
    mkdir -p "$MOCK_ROOT/build-engine/android-arm64/xr_3da"
    touch "$MOCK_ROOT/build-engine/android-arm64/xr_3da/libmain.so"
fi
''')
            env = dict(os.environ, ANDROID_HOME=str(sdk), MOCK_ROOT=str(root),
                       PATH=str(mock_bin) + os.pathsep + os.environ["PATH"], PROBE_STATUS="0", CXX_PROBE_STATUS="0")
            result = subprocess.run(["bash", str(tools / SCRIPT.name)], env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            calls = (root / "cmake.log").read_text().splitlines()
            self.assertEqual(len(calls), 2)
            self.assertIn("-DMI_BIG_ENDIAN:BOOL=OFF", calls[0])
            self.assertIn("-DANDROID_ABI=arm64-v8a", calls[0])
            self.assertIn("--target xr_3da", calls[1])
            self.assertIn("__ORDER_LITTLE_ENDIAN__", (root / "probe.c").read_text())
            self.assertIn("std::span<int>", (root / "probe.cpp").read_text())
            (root / "cmake.log").unlink()
            env["PROBE_STATUS"] = "1"
            failure = subprocess.run(["bash", str(tools / SCRIPT.name)], env=env,
                                     capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertFalse((root / "cmake.log").exists())
            env["PROBE_STATUS"] = "0"
            env["CXX_PROBE_STATUS"] = "1"
            failure = subprocess.run(["bash", str(tools / SCRIPT.name)], env=env,
                                     capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertFalse((root / "cmake.log").exists())
            env["CXX_PROBE_STATUS"] = "0"
            (ndk / "source.properties").write_text("Pkg.Revision = 26.0.0\n")
            failure = subprocess.run(["bash", str(tools / SCRIPT.name)], env=env,
                                     capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertFalse((root / "cmake.log").exists())
