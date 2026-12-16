# Upstream integration audit

## Candidate baseline
OGSR 2 (https://github.com/babasha/OGSR-2): Shadow of Chernobyl-derived engine with experimental Android and Vulkan support. The published LICENSE.md permits noncommercial redistribution subject to notice retention; component-level audit and revision pinning remain required.

OP-2.2 uses a custom X-Ray runtime. Public availability of the matching engine source and redistribution rights have not been verified. Do not assume compatibility with OGSR 2.

## Integration gates
1. Identify exact OP-2.2 patch and original engine source if licensed for reuse.
2. Pin upstream revisions and record original notices before importing.
3. Build the baseline ARM64 runtime without game assets.
4. Compare LTX filesystem layout, archive formats and Lua bindings against lawful user-supplied data.
5. Connect native rendering, audio and input; test on a real device.
6. Verify menu, save/load and campaign compatibility before claiming gameplay support.

Other candidates (not integrated): OpenXRay, SDL, LuaJIT, OpenAL Soft. Avoid mixing redundant engine implementations without ABI and license review.
