#include <jni.h>
#include <dlfcn.h>
#include <vulkan/vulkan.h>
#include <string>

extern "C" JNIEXPORT jstring JNICALL
Java_org_op22_android_MainActivity_nativeProbe(JNIEnv* env, jclass) {
    std::string result = "Native JNI loaded; ";
#if defined(__aarch64__)
    result += "ARM64; ";
#else
    result += "unexpected ABI; ";
#endif
    void* loader = dlopen("libvulkan.so", RTLD_NOW | RTLD_LOCAL);
    if (!loader) {
        result += "Vulkan loader unavailable";
    } else {
        auto enumerate = reinterpret_cast<PFN_vkEnumerateInstanceVersion>(
            dlsym(loader, "vkEnumerateInstanceVersion"));
        uint32_t version = VK_API_VERSION_1_0;
        if (enumerate && enumerate(&version) != VK_SUCCESS) {
            result += "Vulkan version query failed";
        } else if (!dlsym(loader, "vkCreateInstance")) {
            result += "Vulkan entry point unavailable";
        } else {
            result += "Vulkan loader API " + std::to_string(VK_VERSION_MAJOR(version))
                + "." + std::to_string(VK_VERSION_MINOR(version));
        }
        dlclose(loader);
    }
    result += "; renderer not initialized";
    return env->NewStringUTF(result.c_str());
}
