# Third-party notices

The project downloads upstream source checkouts locally for development. It does not yet redistribute third-party source files or engine binaries.

- OGSR 2: Egor Babushkin and upstream contributors; X-Ray code from GSC Game World. Original license: https://github.com/babasha/OGSR-2/blob/fe9205c557dcb36eac284a7c60b340b434dfd0b9/LICENSE.md . Noncommercial redistribution only, subject to all original conditions. Original README, license and headers stay in the checkout.
- OGSR Engine and other upstream contributors: see the OGSR 2 README acknowledgements.
- SDL2, OpenAL Soft, LuaJIT, Luabind, concurrentqueue, squashfs-tools-ng, lz4, zstd, mimalloc, cpputils, Vulkan Memory Allocator, meshoptimizer, RmlUi and FreeType: retain all original notices and applicable licenses in their source trees.
- The complete external source manifest is upstream/sources.json; resolved revisions are recorded at build time.

No blanket license is assigned to third-party code. Before publishing any engine binary or source snapshot, audit all linked and bundled components, assemble a complete license/notice bundle and satisfy applicable source distribution obligations. Original OP-2.2 authorship and assets remain with their respective rights holders.

## Pinned upstream inventory (2026-12-16)

The following inventory is generated from the source manifest. A fixed revision identifies provenance, not permission to redistribute. Original license files and notices must be retained. Additional bundled components inside OGSR 2, including LuaJIT and Luabind, require a separate inventory.

| Source | Revision | License review |
| --- | --- | --- |
| [OGSR-2](https://github.com/babasha/OGSR-2/tree/fe9205c557dcb36eac284a7c60b340b434dfd0b9) | `fe9205c557dcb36eac284a7c60b340b434dfd0b9` | Pinned license checked: noncommercial X-Ray terms |
| [SDL](https://github.com/libsdl-org/SDL/tree/fa24d868ac2f8fd558e4e914c9863411245db8fd) | `fa24d868ac2f8fd558e4e914c9863411245db8fd` | SDL2 generally zlib; pinned file review pending |
| [openal-soft](https://github.com/kcat/openal-soft/tree/dc7d7054a5b4f3bec1dc23a42fd616a0847af948) | `dc7d7054a5b4f3bec1dc23a42fd616a0847af948` | Pinned COPYING checked: GNU Library GPL v2 text; per-file terms and linking obligations pending |
| [concurrentqueue](https://github.com/cameron314/concurrentqueue/tree/f8ea55c7e889fe9ba009eee166283ea24a531001) | `f8ea55c7e889fe9ba009eee166283ea24a531001` | Exact revision license review pending |
| [squashfs-tools-ng](https://github.com/AgentD/squashfs-tools-ng/tree/e3dcf1770fd77a0babcca422dcbe7b2cc7b8ab90) | `e3dcf1770fd77a0babcca422dcbe7b2cc7b8ab90` | Exact revision license review pending |
| [lz4](https://github.com/lz4/lz4/tree/4f844f694797fda23360170271fbbf39d3f1594c) | `4f844f694797fda23360170271fbbf39d3f1594c` | Exact revision license review pending |
| [zstd](https://github.com/facebook/zstd/tree/3df9f4d4bea252034dc9058def12fdcbe098c7ad) | `3df9f4d4bea252034dc9058def12fdcbe098c7ad` | Exact revision license review pending |
| [mimalloc](https://github.com/microsoft/mimalloc/tree/e84d276f0c867b7411002caac103343591dc974f) | `e84d276f0c867b7411002caac103343591dc974f` | Exact revision license review pending |
| [cpputils](https://github.com/tzcnt/cpputils/tree/1627271be1fc3a75b9398a17c2ef36c4f21d4eb3) | `1627271be1fc3a75b9398a17c2ef36c4f21d4eb3` | Exact revision license review pending |
| [VulkanMemoryAllocator](https://github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator/tree/0f1a757da579831283413295cc7f3b47eb521c77) | `0f1a757da579831283413295cc7f3b47eb521c77` | Exact revision license review pending |
| [meshoptimizer](https://github.com/zeux/meshoptimizer/tree/9d9890c73011d75920af614485296d1e03e95448) | `9d9890c73011d75920af614485296d1e03e95448` | Exact revision license review pending |
| [RmlUi](https://github.com/mikke89/RmlUi/tree/2230d1a6e8e0848ed87a5761e2a5160b2a175ba4) | `2230d1a6e8e0848ed87a5761e2a5160b2a175ba4` | Exact revision license review pending |
| [freetype](https://github.com/freetype/freetype/tree/42608f77f20749dd6ddc9e0536788eaad70ea4b5) | `42608f77f20749dd6ddc9e0536788eaad70ea4b5` | Exact revision license review pending |

The MIT license for original maintainer-owned material does not override any upstream terms. See [license scope](LICENSE_SCOPE.md). The distribution gate remains closed for the combined engine and experimental APK.

## 0.2.3 preliminary pinned license inspection

Root license files inspected at the pinned revisions: OGSR 2 (noncommercial), SDL2 (zlib), OpenAL Soft (GNU Library GPL v2 text), concurrentqueue (BSD with separately licensed portions), LZ4 (BSD-2-Clause library and GPL elsewhere), mimalloc (MIT), cpputils (Boost 1.0), Vulkan Memory Allocator (MIT-style), meshoptimizer (MIT), RmlUi (MIT), FreeType (dual-license choice). The exact license files for squashfs-tools-ng and zstd were not retrieved; their status remains open. Root notices alone do not establish which files and licenses apply to the binary.

OpenAL Soft linkage mode, source/relinking obligations, embedded OGSR components and the complete notice bundle still need verification. Do not upload the engine APK until these are resolved.

## 0.2.4 engine shader assets

SPIR-V files staged from ogsr_engine/Layers/xrRenderVulkan/shaders at the same pinned OGSR 2 revision are third-party engine material, not MIT-licensed adaptation artwork. Preserve upstream license and notices, and include the corresponding shader sources/provenance when applicable. The optional original Vulkan configuration has the same provenance. No original OP-2.2 game archives are bundled. The distribution review remains incomplete.

## 0.3.0 development: upstream touch UI
The three files touch.rml, touch_close.rml and touch.rcss are staged directly from the pinned OGSR 2 revision under Game/Resources_SoC_1.0006/gamedata/config/ui_rml. They are upstream material subject to the applicable OGSR license and attribution requirements, not newly authored MIT assets. Preserve author credit (including in-game credit where required), provenance and source availability. Distribution review is still incomplete.
