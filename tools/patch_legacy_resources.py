"""Guard malformed DDS and OGF resources before reading or GPU upload."""
import subprocess
import sys
from pathlib import Path
from patch_localization import replace_once, REVISION

ROOT = Path(__file__).resolve().parents[1]
TEXTURE = "ogsr_engine/Layers/xrRenderVulkan/vk_texture.cpp"
MODEL = "ogsr_engine/Layers/xrRenderVulkan/vk_ModelPool.cpp"

DDS_PATCHES = [
    (b'#include "vk_texture.h"', b'#include "vk_texture.h"\n#include "op22_asset_bounds.hpp"'),
    (b'    if (mipLevels == 0) mipLevels = 1;',
     br'''    if (mipLevels == 0) mipLevels = 1;
#ifdef __ANDROID__
    const VkPhysicalDeviceProperties* op22_properties = nullptr;
    if (VulkanHW.m_Allocator)
        vmaGetPhysicalDeviceProperties(VulkanHW.m_Allocator, &op22_properties);
    const u32 op22_limit = op22_properties ? op22_properties->limits.maxImageDimension2D : 8192u;
    if (!op22_assets::dimensions(width, height, mipLevels, op22_limit))
    {
        Msg("[OP22] Invalid DDS dimensions/mips: %s (%u x %u, %u)", filename, width, height, mipLevels);
        return {};
    }
#endif'''),
    (b'    if (expand24to32) {\n        u32 dstSize = 0;',
     br'''    if (expand24to32) {
#ifdef __ANDROID__
        uint64_t op22_src_bytes{}, op22_dst_bytes{};
        if (!op22_assets::mip_bytes(width, height, mipLevels, 1, 3, 1, op22_src_bytes) ||
            !op22_assets::mip_bytes(width, height, mipLevels, 1, 4, 1, op22_dst_bytes) ||
            op22_src_bytes > dataSize || op22_dst_bytes > UINT32_MAX)
        {
            Msg("[OP22] Truncated or oversized RGB24 DDS: %s", filename);
            return {};
        }
#endif
        u32 dstSize = 0;'''),
    (b'    // Check magic\n    u32 magic = 0;\n    F->r(&magic, 4);',
     br'''#ifdef __ANDROID__
    if (F->elapsed() < 4 + sizeof(DDS_HEADER))
    {
        Msg("[OP22] Truncated cubemap header: %s", filename);
        FS.r_close(F);
        return false;
    }
#endif
    // Check magic
    u32 magic = 0;
    F->r(&magic, 4);'''),
    (b'    if (srcMips == 0) srcMips = 1;',
     br'''    if (srcMips == 0) srcMips = 1;
#ifdef __ANDROID__
    const VkPhysicalDeviceProperties* op22_cube_props = nullptr;
    if (VulkanHW.m_Allocator)
        vmaGetPhysicalDeviceProperties(VulkanHW.m_Allocator, &op22_cube_props);
    const u32 op22_limit = op22_cube_props ? op22_cube_props->limits.maxImageDimensionCube : 4096u;
    const bool op22_compressed = IsCompressedFormat(format);
    uint64_t op22_cube_bytes{};
    if (width != height || !op22_assets::dimensions(width, height, srcMips, op22_limit) ||
        !op22_assets::mip_bytes(width, height, srcMips, op22_compressed ? 4u : 1u,
             op22_compressed ? GetBlockSize(format) : 4u, 6u, op22_cube_bytes) ||
        op22_cube_bytes > F->elapsed())
    {
        Msg("[OP22] Invalid or truncated DDS cubemap: %s", filename);
        FS.r_close(F);
        return false;
    }
#endif'''),
    (b'    VkDeviceSize dataSize = F->length() - F->tell();\n    void* data = xr_malloc(dataSize);',
     br'''#ifdef __ANDROID__
    // Only upload the validated six faces; trailing padding is not face data.
    VkDeviceSize dataSize = op22_cube_bytes;
#else
    VkDeviceSize dataSize = F->length() - F->tell();
#endif
    void* data = xr_malloc(dataSize);'''),
    (b'    // Create texture at the resident dimensions.',
     br'''#ifdef __ANDROID__
    VkImageFormatProperties op22_format_props{};
    const auto op22_format_result = vkGetPhysicalDeviceImageFormatProperties(
        VulkanHW.m_PhysicalDevice, format, VK_IMAGE_TYPE_2D, VK_IMAGE_TILING_OPTIMAL,
        VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_SAMPLED_BIT, 0, &op22_format_props);
    if (op22_format_result != VK_SUCCESS || width > op22_format_props.maxExtent.width ||
        height > op22_format_props.maxExtent.height || mipLevels > op22_format_props.maxMipLevels)
    {
        Msg("[OP22] GPU does not support DDS format %d: %s", (int)format, filename);
        if (ownsData) { void* p = const_cast<void*>(data); xr_free(p); }
        return {};
    }
#endif
    // Create texture at the resident dimensions.'''),
    (b'    Create(width, height, format, totalMips, usage);',
     br'''#ifdef __ANDROID__
    VkImageFormatProperties op22_cube_format{};
    const auto op22_cube_result = vkGetPhysicalDeviceImageFormatProperties(
        VulkanHW.m_PhysicalDevice, format, VK_IMAGE_TYPE_2D, VK_IMAGE_TILING_OPTIMAL,
        usage, VK_IMAGE_CREATE_CUBE_COMPATIBLE_BIT, &op22_cube_format);
    if (op22_cube_result != VK_SUCCESS || width > op22_cube_format.maxExtent.width ||
        height > op22_cube_format.maxExtent.height || totalMips > op22_cube_format.maxMipLevels ||
        op22_cube_format.maxArrayLayers < 6)
    {
        Msg("[OP22] GPU does not support cubemap DDS format %d: %s", (int)format, filename);
        m_bCubemap = false;
        m_ArrayLayers = 1;
        FS.r_close(F);
        return false;
    }
#endif
    Create(width, height, format, totalMips, usage);'''),
]

MODEL_PATCHES = [
    (b'        if (FS.exist(fn, "$level$", name))',
     b'        if (FS.path_exist("$level$") && FS.exist(fn, "$level$", name))'),
    (b'    // Read header to determine type\n    ogf_header H;\n    if (!file_data->find_chunk(OGF_HEADER))',
     br'''    if (!file_data)
    {
        Msg("[OP22] Indexed model could not be opened: %s", name);
        return nullptr;
    }
    // Read header to determine type
    ogf_header H;
    if (file_data->find_chunk(OGF_HEADER) < sizeof(H) || file_data->elapsed() < sizeof(H))'''),
    (b'    if (!data->find_chunk(OGF_HEADER))',
     b'    if (data->find_chunk(OGF_HEADER) < sizeof(H) || data->elapsed() < sizeof(H))'),
    (b'    return FS.exist(fn, "$level$", name) || FS.exist(fn, "$game_meshes$", name);',
     b'    return (FS.path_exist("$level$") && FS.exist(fn, "$level$", name)) || FS.exist(fn, "$game_meshes$", name);'),
]
def adapt(data, patches):
    for old, new in patches:
        data = replace_once(data, old, new)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    for relative, patches in ((TEXTURE, DDS_PATCHES), (MODEL, MODEL_PATCHES)):
        p = root / relative
        p.write_bytes(adapt(p.read_bytes(), patches))
    (root / TEXTURE).parent.joinpath("op22_asset_bounds.hpp").write_bytes(
        (ROOT / "native/compat/asset_bounds.hpp").read_bytes())
    print("OP-2.2 DDS/OGF resource validation enabled")

if __name__ == "__main__":
    main()
