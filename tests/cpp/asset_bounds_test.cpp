#include "../../native/compat/asset_bounds.hpp"
#include <cassert>
#include <iostream>
using namespace op22_assets;
int main() {
    uint64_t n = 0;
    assert(dimensions(1, 1, 1, 4096));
    assert(dimensions(1024, 512, 11, 4096));
    assert(!dimensions(0, 512, 1, 4096));
    assert(!dimensions(8192, 1, 1, 4096));
    assert(!dimensions(32, 32, 7, 4096));
    assert(!dimensions(32, 32, 0, 4096));
    assert(mip_bytes(4, 4, 3, 1, 3, 1, n) && n == 63);
    assert(mip_bytes(4, 4, 3, 1, 4, 1, n) && n == 84);
    assert(mip_bytes(5, 5, 3, 4, 8, 1, n) && n == 48);
    assert(mip_bytes(4, 4, 1, 1, 4, 6, n) && n == 384);
    assert(mip_bytes(32768, 32768, 1, 1, 4, 6, n) && n == 25769803776ULL);
    assert(!mip_bytes(65536, 65536, 1, 1, 4, 1, n));
    assert(!mip_bytes(16, 16, 1, 2, 4, 1, n));
    assert(!mip_bytes(16, 16, 1, 1, 0, 1, n));
    assert(!mip_bytes(16, 16, 1, 1, 4, 7, n));
    assert(!mip_bytes(16, 16, 1, 1, 17, 1, n));
    std::cout << "16 DDS bounds assertions passed\n";
}
