"""Guard UI transitions, Android touch state and required A-Life startup."""
from pathlib import Path
import subprocess
import sys
from patch_localization import replace_once, REVISION

PATCHES = {
    "ogsr_engine/xrGame/ui_rml_inv.cpp": [
        (b'void tk_open_view()\n{', b'void tk_end();\n\nvoid tk_open_view()\n{'),
        (b'        Msg("! [rml] talk: the screen did not open");\n        return;',
         br'''        Msg("[OP22] Talk document unavailable; ending conversation cleanly");
        tk_end();
        return;'''),
        (b'    s_tr_others_trade = our->GetTrade()->GetPartnerTrade();\n    s_tr_our_offer.clear();',
         br'''    s_tr_others_trade = our->GetTrade()->GetPartnerTrade();
    if (!s_tr_others_inv || !s_tr_others_trade)
    {
        Msg("[OP22] Trade partner data unavailable; returning to dialogue");
        s_tr_our = s_tr_others = nullptr;
        s_tr_others_inv = nullptr;
        s_tr_trade = s_tr_others_trade = nullptr;
        return false;
    }
    s_tr_our_offer.clear();'''),
        (b'    if (!s_tk_active || s_screen != Screen::Talk || s_talk_osoznanie)',
         b'    if (!s_tk_active || !s_tk_our || !s_tk_other || s_screen != Screen::Talk || s_talk_osoznanie)'),
    ],
    "ogsr_engine/xrGame/ui_rml_pda.cpp": [
        (b'void update_clock()\n{', b'void update_clock(bool force = false)\n{'),
        (b'    if (now == last)\n        return;', b'    if (!force && now == last)\n        return;'),
        (b'    s_map_inited = false; // the map opens on the actor\n    update_clock();',
         b'    s_map_inited = false; // the map opens on the actor\n    update_clock(true);'),
    ],
    "ogsr_engine/xrGame/alife_simulator.cpp": [
        (b'    LPCSTR start_game_callback = pSettings->r_string(alife_section, "start_game_callback");',
         br'''#ifdef __ANDROID__
    if (!pSettings->section_exist(alife_section) || !pSettings->line_exist(alife_section, "start_game_callback"))
        Debug.fatal(DEBUG_INFO, "[OP22] Required A-Life start_game_callback is missing from original configuration");
#endif
    LPCSTR start_game_callback = pSettings->r_string(alife_section, "start_game_callback");
#ifdef __ANDROID__
    if (!start_game_callback || !start_game_callback[0])
        Debug.fatal(DEBUG_INFO, "[OP22] Empty A-Life start_game_callback");
    Msg("[OP22] A-Life invoking configured startup callback: %s", start_game_callback);
#endif'''),
        (b'    functor();\n\n    load(p.m_game_or_spawn,',
         br'''    functor();
#ifdef __ANDROID__
    Msg("[OP22] A-Life startup callback returned; loading original spawn/save: %s", p.m_game_or_spawn);
#endif

    load(p.m_game_or_spawn,'''),
        (b'    RELATION_REGISTRY().build_reverse_personal();',
         br'''    RELATION_REGISTRY().build_reverse_personal();
#ifdef __ANDROID__
    Msg("[OP22] A-Life spawn/save load and relation registry returned");
#endif'''),
    ],
    "ogsr_engine/xr_3da/xr_input_sdl.cpp": [
        (b'void CInput::OnAppDeactivate(void)\n{\n    if (CurrentIR())',
         br'''void CInput::OnAppDeactivate(void)
{
#ifdef __ANDROID__
    g_pad_touch = {};
    g_touch_pad = {};
    g_pad_look = {};
    m_nx_look_rem[0] = m_nx_look_rem[1] = 0.f;
#endif
    if (CurrentIR())'''),
        (b'    g_pad_touch.count = s.touch_count;',
         br'''#ifdef __ANDROID__
    g_pad_touch.count = s.touch_count > 4 ? 4 : s.touch_count;
#else
    g_pad_touch.count = s.touch_count;
#endif'''),
        (b'        g_pad_touch.y[i] = float(s.touch_y[i]) / 720.f;',
         br'''        g_pad_touch.y[i] = float(s.touch_y[i]) / 720.f;
#ifdef __ANDROID__
        clamp(g_pad_touch.x[i], 0.f, 1.f);
        clamp(g_pad_touch.y[i], 0.f, 1.f);
#endif'''),
    ],
    "ogsr_engine/xr_3da/android/xr_android_pad.cpp": [
        (b'        for (int i = 0, k = SDL_GetNumTouchFingers(dev); i < k; ++i, ++n)\n        {\n            const SDL_Finger* f = n < 4 ? SDL_GetTouchFinger(dev, i) : nullptr;\n            if (!f)\n                continue;',
         br'''        for (int i = 0, k = SDL_GetNumTouchFingers(dev); i < k && n < 4; ++i)
        {
            const SDL_Finger* f = SDL_GetTouchFinger(dev, i);
            if (!f || !(f->x >= 0.f && f->x <= 1.f && f->y >= 0.f && f->y <= 1.f))
                continue;'''),
        (b'            out->touch_y[n] = int32_t(f->y * 720.f);',
         b'            out->touch_y[n] = int32_t(f->y * 720.f);\n            ++n;'),
    ],
    "ogsr_engine/xrGame/ui_rml.cpp": [
        (b'        Msg("! [rml] Rml::Initialise failed");\n        return false;',
         br'''        Msg("! [rml] Rml::Initialise failed");
#ifdef __ANDROID__
        // The pinned RmlUi cannot Shutdown a failed Initialise. Stop retrying
        // this process instead of repeatedly allocating and initializing pools.
        op22_rml_init_failed = true;
        Rml::SetSystemInterface(nullptr);
        Rml::SetRenderInterface(nullptr);
        Rml::SetFontEngineInterface(nullptr);
        Rml::SetFileInterface(nullptr);
        xr_delete(s_render);
        xr_delete(s_system);
        xr_delete(s_fonts);
#endif
        return false;'''),
        (b'    if (!UIRender)\n        return false;\n\n    s_system = xr_new<XraySystem>();',
         br'''    if (!UIRender)
        return false;
#ifdef __ANDROID__
    static bool op22_rml_init_failed = false;
    if (op22_rml_init_failed)
        return false;
#endif

    s_system = xr_new<XraySystem>();'''),
        (b'        Msg("! [rml] CreateContext failed");\n        Rml::Shutdown();\n        return false;',
         br'''        Msg("! [rml] CreateContext failed");
        Rml::Shutdown();
#ifdef __ANDROID__
        xr_delete(s_render);
        xr_delete(s_system);
        xr_delete(s_fonts);
#endif
        return false;'''),

        (b'            s_context->ProcessTouchEnd(Rml::TouchList{Rml::Touch{s_f.id, s_f.last}}, 0);',
         br'''#ifdef __ANDROID__
            if (!want || !t.frame || Device.dwFrame - t.frame > 1)
                s_context->ProcessTouchCancel(Rml::TouchList{Rml::Touch{s_f.id, s_f.last}});
            else
#endif
                s_context->ProcessTouchEnd(Rml::TouchList{Rml::Touch{s_f.id, s_f.last}}, 0);'''),
    ],
}

def adapt(data, patches):
    for old, new in patches:
        data = replace_once(data, old, new)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    pending = []
    for path, patches in PATCHES.items():
        p = root / path
        pending.append((p, adapt(p.read_bytes(), patches)))
    for p, data in pending:
        p.write_bytes(data)
    print("OP-2.2 UI, touch and A-Life lifecycle guards enabled")

if __name__ == "__main__":
    main()
