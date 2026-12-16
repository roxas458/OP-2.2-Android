// SPDX-License-Identifier: MIT
#pragma once
#include <cstddef>
#include <initializer_list>
#include <string>
#include <string_view>

namespace op22_text
{
inline bool nonblank(std::string_view text)
{
    return text.find_first_not_of(" \t\r\n") != std::string_view::npos;
}

inline bool ascii_equal(std::string_view a, std::string_view b)
{
    if (a.size() != b.size()) return false;
    const auto lower = [](unsigned char c) {
        return c >= 'A' && c <= 'Z' ? c + ('a' - 'A') : c;
    };
    for (std::size_t i = 0; i < a.size(); ++i)
        if (lower(a[i]) != lower(b[i])) return false;
    return true;
}

inline bool russian(std::string_view value)
{
    return ascii_equal(value, "rus") || ascii_equal(value, "ru") ||
           ascii_equal(value, "ru-ru") || ascii_equal(value, "ru_RU") ||
           ascii_equal(value, "russian");
}

inline bool language_matches(std::string_view a, std::string_view b)
{
    return ascii_equal(a, b) || (russian(a) && russian(b));
}

// TinyXML-style nodes. Keep decoded text bytes unchanged: the engine's
// original fonts and RmlUi conversion handle CP1251 and UTF-8 separately.
template<class Node>
std::string direct_text(const Node& node)
{
    std::string result;
    for (const auto* child = node.FirstChild(); child; child = child->NextSibling())
        if (const auto* text = child->ToText())
            if (const char* value = text->Value())
                result += value;
    return result;
}

template<class Element>
const char* language_of(const Element& element)
{
    for (const char* key : {"lang", "language", "xml:lang"})
        if (const char* value = element.Attribute(key); value && *value)
            return value;
    return nullptr;
}

template<class Element>
std::string select(const Element& entry, std::string_view language)
{
    std::string neutral;
    bool saw_text_element = false;
    for (const auto* child = entry.FirstChildElement(); child; child = child->NextSiblingElement())
    {
        if (ascii_equal(child->Value(), "text"))
        {
            saw_text_element = true;
            const char* declared = language_of(*child);
            if (declared && !language_matches(declared, language))
                continue;
            // Accept direct text/CDATA even if comments precede it.
            auto value = direct_text(*child);
            if (nonblank(value))
            {
                if (declared) return value;
                if (neutral.empty()) neutral = value;
            }
            // Some legacy tables use <text><rus>...</rus></text>.
            for (const auto* variant = child->FirstChildElement(); variant;
                 variant = variant->NextSiblingElement())
            {
                const char* lang = language_of(*variant);
                if (!language_matches(lang ? lang : variant->Value(), language))
                    continue;
                value = direct_text(*variant);
                if (nonblank(value)) return value;
            }
        }
        else if (language_matches(child->Value(), language))
        {
            const char* declared = language_of(*child);
            if (declared && !language_matches(declared, language)) continue;
            auto value = direct_text(*child);
            if (nonblank(value)) return value;
        }
    }
    if (!neutral.empty()) return neutral;
    // Accept a legacy direct string value, but never substitute an unrelated
    // element or a translation explicitly tagged for a different language.
    if (!saw_text_element)
    {
        auto value = direct_text(entry);
        if (nonblank(value)) return value;
    }
    return {};
}
}
