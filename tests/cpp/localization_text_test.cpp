#include "../../native/compat/localization_text.hpp"
#include <cassert>
#include <iostream>
#include <map>
#include <memory>
#include <utility>
#include <vector>

// Minimal TinyXML-style tree double. These tests exercise the production
// traversal, not TinyXML's parsing or the original game's archived files.
struct Node
{
    enum class Kind { Element, Text, Comment };
    Kind kind;
    std::string value;
    std::map<std::string, std::string> attributes;
    std::vector<std::unique_ptr<Node>> children;
    Node* next = nullptr;
    explicit Node(std::string v, Kind k = Kind::Element) : kind(k), value(std::move(v)) {}
    Node& add(std::string v, Kind k = Kind::Element)
    {
        auto n = std::make_unique<Node>(std::move(v), k);
        if (!children.empty()) children.back()->next = n.get();
        children.push_back(std::move(n));
        return *children.back();
    }
    const Node* FirstChild() const { return children.empty() ? nullptr : children.front().get(); }
    const Node* NextSibling() const { return next; }
    const Node* FirstChildElement() const
    {
        const auto* node = FirstChild();
        while (node && node->kind != Kind::Element) node = node->next;
        return node;
    }
    const Node* NextSiblingElement() const
    {
        const auto* node = NextSibling();
        while (node && node->kind != Kind::Element) node = node->next;
        return node;
    }
    const Node* ToText() const { return kind == Kind::Text ? this : nullptr; }
    const char* Value() const { return value.c_str(); }
    const char* Attribute(const char* key) const
    {
        const auto it = attributes.find(key);
        return it == attributes.end() ? nullptr : it->second.c_str();
    }
};

int main()
{
    using Kind = Node::Kind;
    using op22_text::select;
    {
        Node n("string");
        n.add("text").add("ordinary", Kind::Text);
        assert(select(n, "rus") == "ordinary");
    }
    {
        Node n("string");
        auto& t = n.add("text");
        t.add("comment", Kind::Comment);
        t.add("first ", Kind::Text);
        t.add("second", Kind::Text);
        assert(select(n, "rus") == "first second");
    }
    {
        Node n("string");
        const std::string cp1251("\xcf\xf0\xe8\xe2\xe5\xf2");
        n.add("text").add(cp1251, Kind::Text);
        assert(select(n, "rus") == cp1251);
    }
    {
        Node n("string");
        const std::string utf8("\xd0\x9f\xd1\x80\xd0\xb8\xd0\xb2\xd0\xb5\xd1\x82");
        n.add("Text").add(utf8, Kind::Text);
        assert(select(n, "rus") == utf8);
    }
    {
        Node n("string");
        n.add("text").add("neutral", Kind::Text);
        auto& en = n.add("text");
        en.attributes["lang"] = "en";
        en.add("English", Kind::Text);
        auto& ru = n.add("text");
        ru.attributes["xml:lang"] = "ru-RU";
        ru.add("Russian", Kind::Text);
        assert(select(n, "rus") == "Russian");
        assert(select(n, "en") == "English");
        assert(select(n, "de") == "neutral");
    }
    {
        Node n("string");
        auto& t = n.add("text");
        t.add("eng").add("wrong", Kind::Text);
        t.add("russian").add("right", Kind::Text);
        assert(select(n, "ru") == "right");
        assert(select(n, "de").empty());
    }
    {
        Node n("string");
        n.add("ru_RU").add("legacy", Kind::Text);
        assert(select(n, "rus") == "legacy");
    }
    {
        Node n("string");
        n.add("direct value", Kind::Text);
        assert(select(n, "rus") == "direct value");
    }
    {
        Node n("string");
        n.add("text").add(" \r\n\t", Kind::Text);
        n.add("metadata").add("not a translation", Kind::Text);
        assert(select(n, "rus").empty());
    }
    {
        Node n("string");
        n.add("metadata").add("not a translation", Kind::Text);
        assert(select(n, "rus").empty());
    }
    {
        Node n("string");
        auto& t = n.add("text");
        t.attributes["language"] = "eng";
        t.add("wrong language", Kind::Text);
        assert(select(n, "rus").empty());
    }
    {
        Node n("string");
        assert(select(n, "rus").empty());
    }
    std::cout << "15 localization traversal assertions passed\n";
}
