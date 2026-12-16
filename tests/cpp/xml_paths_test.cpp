#include "../../native/compat/xml_paths.hpp"
#include <cassert>
#include <iostream>
using op22_xml::normalize;
using op22_xml::candidates;
using Paths = std::vector<std::string>;
int main()
{
    assert(normalize("ui//./menu.xml") == "ui\\menu.xml");
    assert(normalize("text/rus/../common.xml") == "text\\common.xml");
    assert(normalize("../escape.xml").empty());
    assert(normalize("C:\\bad.xml").empty());
    assert(normalize("/absolute.xml").empty());
    assert(normalize("\\absolute.xml").empty());
    assert(normalize(std::string("x\0y", 3)).empty());
    assert((candidates("text/rus/a.xml", "b.xml", false) == Paths{"b.xml", "text\\rus\\b.xml"}));
    assert((candidates("config/text/rus/a.xml", "ui/b.xml", true) == Paths{"config\\ui\\b.xml", "ui\\b.xml", "config\\text\\rus\\ui\\b.xml"}));
    assert((candidates("configs/text/rus/a.xml", "../b.xml", true) == Paths{"b.xml", "configs\\text\\b.xml"}));
    assert((candidates("a.xml", "b.xml", false) == Paths{"b.xml"}));
    assert((candidates("text/rus/a.xml", "../../../escape.xml", false).empty()));
    assert((candidates("text/rus/a.xml", "D:/bad.xml", false).empty()));
    assert((candidates("text/rus/a.xml", "common/*.xml", false) == Paths{"common\\*.xml", "text\\rus\\common\\*.xml"}));
    std::cout << "14 XML path assertions passed\n";
}
