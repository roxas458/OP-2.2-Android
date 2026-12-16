// SPDX-License-Identifier: MIT
#pragma once
#include <cstdint>
#include <limits>
#include <algorithm>
namespace op22_assets {
inline bool dimensions(uint32_t w, uint32_t h, uint32_t mips, uint32_t limit) {
    if (!w || !h || !mips || w > limit || h > limit) return false;
    uint32_t maxMips = 1;
    for (uint32_t n = std::max(w, h); n > 1; n >>= 1) ++maxMips;
    return mips <= maxMips;
}
inline bool mip_bytes(uint32_t w, uint32_t h, uint32_t mips, uint32_t block,
                      uint32_t bytes, uint32_t faces, uint64_t& out) {
    out = 0;
    if (!dimensions(w, h, mips, 32768) || !bytes || !faces || faces > 6 ||
        (block != 1 && block != 4) || bytes > 16) return false;
    for (uint32_t i = 0; i < mips; ++i) {
        const uint64_t bw = (uint64_t(w) + block - 1) / block;
        const uint64_t bh = (uint64_t(h) + block - 1) / block;
        const uint64_t size = bw * bh * bytes * faces;
        if (size > std::numeric_limits<uint64_t>::max() - out) return false;
        out += size;
        w = std::max(1u, w >> 1);
        h = std::max(1u, h >> 1);
    }
    return true;
}
}
