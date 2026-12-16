// SPDX-License-Identifier: MIT
#pragma once
#include <algorithm>
#include <string>
#include <string_view>
#include <vector>
#include <utility>

namespace op22_xml
{
inline std::string normalize(std::string_view raw)
{
    if (raw.empty() || raw.front() == '/' || raw.front() == '\\' ||
        raw.find(':') != std::string_view::npos ||
        raw.find('\0') != std::string_view::npos)
        return {};
    std::vector<std::string> components;
    size_t pos = 0;
    while (pos < raw.size())
    {
        const auto end = raw.find_first_of("/\\", pos);
        const auto part = raw.substr(pos, end == std::string_view::npos ? raw.size() - pos : end - pos);
        if (part == "..")
        {
            if (components.empty()) return {};
            components.pop_back();
        }
        else if (!part.empty() && part != ".")
            components.emplace_back(part);
        if (end == std::string_view::npos) break;
        pos = end + 1;
    }
    std::string result;
    for (const auto& part : components)
    {
        if (!result.empty()) result += '\\';
        result += part;
    }
    return result;
}

inline std::vector<std::string> candidates(std::string_view current,
                                          std::string_view include,
                                          bool gamedata_alias)
{
    std::vector<std::string> result;
    if (include.empty() || include.front() == '/' || include.front() == '\\' ||
        include.find(':') != std::string_view::npos ||
        include.find('\0') != std::string_view::npos)
        return result;
    const auto add = [&](const std::string& path) {
        auto clean = normalize(path);
        if (!clean.empty() && std::find(result.begin(), result.end(), clean) == result.end())
            result.push_back(std::move(clean));
    };
    const auto file = normalize(current);
    const auto slash = file.find_last_of('\\');
    if (gamedata_alias)
    {
        const auto first = file.find('\\');
        const auto root = file.substr(0, first);
        if (root == "config" || root == "configs")
            add(root + "\\" + std::string(include));
    }
    add(std::string(include));
    if (slash != std::string::npos)
        add(file.substr(0, slash + 1) + std::string(include));
    return result;
}
}
