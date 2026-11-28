from lib import Color, dump_color_scheme, load_color_scheme, save_color_scheme_visualization
import sys
import math

def main() -> None:
    with open('input/BreezeLight.colors', 'r', encoding='utf-8') as source:
        light = load_color_scheme(source)
    with open('input/BreezeDark.colors', 'r', encoding='utf-8') as source:
        dark = load_color_scheme(source)

    param_probe(light.color_sets['Colors:Selection'].background_normal, {
        'text_normal': light.color_sets['Colors:View'].foreground_normal,
        'text_active': light.color_sets['Colors:View'].foreground_active,
        'text_inactive': light.color_sets['Colors:View'].foreground_inactive,
        'bg_alt': light.color_sets['Colors:Button'].background_alternate,
        'bg_fog': light.color_sets['Colors:Header'].background_normal,
        'bg_mist': light.color_sets['Colors:Header][Inactive'].background_alternate,
        'bg_ice': light.color_sets['Colors:Header][Inactive'].background_normal,
    })
    param_probe(dark.color_sets['Colors:Selection'].background_normal, {
        'text_normal': dark.color_sets['Colors:View'].foreground_normal,
        'text_active': dark.color_sets['Colors:View'].foreground_active,
        'text_inactive': dark.color_sets['Colors:View'].foreground_inactive,
        'bg_alt': dark.color_sets['Colors:Button'].background_alternate,
        'bg_diorite': light.color_sets['Colors:Complementary'].background_normal,
        'bg_stone': dark.color_sets['Colors:Header'].background_normal,
        'bg_andesite': dark.wm.active_background if dark.wm else Color.parse_hex('000000'),
        'bg_slate': dark.color_sets['Colors:Header'].background_alternate,
        'bg_deepslate': dark.color_sets['Colors:View'].background_alternate,
        'bg_bedrock': light.color_sets['Colors:Complementary'].background_alternate,
        'bg_obsidian': dark.color_sets['Colors:View'].background_normal,
    })

    accent = Color.parse_hex('CF8425')
    
    selection_background_l = accent.with_lightness(0.55)
    selection_background_d = accent.with_lightness(0.45)
    focus_decoration_l = accent.with_lightness(0.6)
    focus_decoration_d = accent.with_lightness(0.4)
    hover_decoration_l = accent.with_lightness(0.65)
    hover_decoration_d = accent.with_lightness(0.35)
    bg_alt_l = accent.mult_saturation(0.933).with_lightness(0.824)
    bg_alt_d = accent.mult_saturation(0.806).with_lightness(0.346)
    
    text_normal_l = accent.mult_saturation(0.080).with_lightness(0.164)
    text_normal_d = accent.mult_saturation(0.080).with_lightness(0.990)
    text_active_l = accent.with_lightness(0.4)
    text_active_d = accent.with_lightness(0.667)
    text_inactive_l = accent.mult_saturation(0.156).with_lightness(0.517)
    text_inactive_d = accent.mult_saturation(0.100).with_lightness(0.687)
    
    bg_fog_l = accent.mult_saturation(0.056).with_lightness(0.890)
    bg_mist_l = accent.mult_saturation(0.066).with_lightness(0.908)
    bg_ice_l = accent.mult_saturation(0.057).with_lightness(0.947)

    bg_diorite_d = accent.mult_saturation(0.094).with_lightness(0.197)    
    bg_stone_d = accent.mult_saturation(0.086).with_lightness(0.190)
    bg_andesite_d = accent.mult_saturation(0.122).with_lightness(0.188)
    bg_slate_d = accent.mult_saturation(0.085).with_lightness(0.151)
    bg_deepslate_d = accent.mult_saturation(0.080).with_lightness(0.135)
    bg_bedrock_d = accent.mult_saturation(0.078).with_lightness(0.130)
    bg_obsidian_d = accent.mult_saturation(0.077).with_lightness(0.098)

    light.color_sets['Colors:Selection'].background_normal = selection_background_l
    dark.color_sets['Colors:Selection'].background_normal = selection_background_d
    
    light.color_sets['Colors:Button'].background_alternate = bg_alt_l
    dark.color_sets['Colors:Button'].background_alternate = bg_alt_d
    light.color_sets['Colors:Selection'].background_alternate = bg_alt_l
    dark.color_sets['Colors:Selection'].background_alternate = bg_alt_d
    
    light.color_sets['Colors:Header'].background_normal = bg_fog_l
    light.color_sets['Colors:Header][Inactive'].background_alternate = bg_mist_l
    light.color_sets['Colors:Header][Inactive'].background_normal = bg_ice_l
    for key in (
        'Colors:Header',
        'Colors:Tooltip'
    ):
        light.color_sets[key].background_alternate = bg_ice_l
    light.color_sets['Colors:Window'].background_normal = bg_ice_l
    light.color_sets['Colors:Window'].background_alternate = bg_mist_l
    if light.wm:
        light.wm.active_background = light.wm.active_blend = bg_mist_l
        light.wm.active_foreground = text_normal_l
        light.wm.inactive_background = light.wm.inactive_blend = bg_ice_l
        light.wm.inactive_foreground = text_inactive_l
    
    dark.color_sets['Colors:Button'].background_normal = bg_stone_d
    dark.color_sets['Colors:Header'].background_normal = bg_stone_d
    dark.color_sets['Colors:Header][Inactive'].background_alternate = bg_stone_d
    dark.color_sets['Colors:Tooltip'].background_normal = bg_stone_d
    dark.color_sets['Colors:Window'].background_alternate = bg_stone_d
    dark.color_sets['Colors:Header'].background_alternate = bg_slate_d
    dark.color_sets['Colors:Header][Inactive'].background_normal = bg_slate_d
    dark.color_sets['Colors:Tooltip'].background_alternate = bg_slate_d
    dark.color_sets['Colors:Window'].background_normal = bg_slate_d
    dark.color_sets['Colors:View'].background_alternate = bg_deepslate_d
    dark.color_sets['Colors:View'].background_normal = bg_obsidian_d
    if dark.wm:
        dark.wm.active_background = bg_andesite_d
        dark.wm.active_blend = dark.wm.active_foreground = text_normal_d
        dark.wm.inactive_background = bg_slate_d
        dark.wm.inactive_blend = dark.wm.inactive_foreground = text_inactive_d

    for (key, value) in light.color_sets.items():
        if key == 'Colors:Complementary':
            continue
        value.decoration_focus = focus_decoration_l
        value.decoration_hover = hover_decoration_l
        value.foreground_normal = text_normal_l
        value.foreground_active = text_active_l
        value.foreground_inactive = text_inactive_l

    for (key, value) in dark.color_sets.items():
        if key == 'Colors:Complementary':
            continue
        value.decoration_focus = focus_decoration_d
        value.decoration_hover = hover_decoration_d
        value.foreground_normal = text_normal_d
        value.foreground_active = text_active_d
        value.foreground_inactive = text_inactive_d

    for c in (light, dark):
        c.color_sets['Colors:Complementary'].decoration_focus = focus_decoration_d
        c.color_sets['Colors:Complementary'].decoration_hover = hover_decoration_d
        c.color_sets['Colors:Complementary'].foreground_normal = text_normal_d
        c.color_sets['Colors:Complementary'].foreground_active = text_active_d
        c.color_sets['Colors:Complementary'].foreground_inactive = text_inactive_d

    # Contrast assurance
    diff = 0.45
    for c in (light, dark):
        for key, value in c.color_sets.items():
            polarity = 0
            if c is light:
                polarity = 1 if key in ['Colors:Complementary', 'Colors:Selection'] else -1
            else:
                polarity = 1
            value.foreground_normal = value.foreground_normal.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_active = value.foreground_active.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_inactive = value.foreground_inactive.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_link = value.foreground_link.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_visited = value.foreground_visited.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_negative = value.foreground_negative.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_neutral = value.foreground_neutral.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )
            value.foreground_positive = value.foreground_positive.ensure_lightness_diff_with(
                value.background_normal, polarity, diff
            )

    light.color_sets['Colors:Complementary'].background_normal = bg_diorite_d
    light.color_sets['Colors:Complementary'].background_alternate = bg_bedrock_d
    dark.color_sets['Colors:Complementary'].background_normal = bg_slate_d
    dark.color_sets['Colors:Complementary'].background_alternate = bg_alt_d

    light.general.color_scheme = 'BreezeExampleLight'
    light.general.accent_color = accent
    light.general.name = 'Breeze Example Light'
    light.general.name_translations.clear()
    light.general.name_translations['zh_CN'] = 'Breeze Example 微风示例浅色'
    with open('output/' + light.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        dump_color_scheme(light, output)
    with open('output/' + light.general.color_scheme + '.png', 'wb') as output:
        save_color_scheme_visualization(light, output)

    dark.general.color_scheme = 'BreezeExampleDark'
    dark.general.accent_color = accent
    dark.general.name = 'Breeze Example Dark'
    dark.general.name_translations.clear()
    dark.general.name_translations['zh_CN'] = 'Breeze Example 微风示例深色'
    with open('output/' + dark.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        dump_color_scheme(dark, output)
    with open('output/' + dark.general.color_scheme + '.png', 'wb') as output:
        save_color_scheme_visualization(dark, output)

def param_probe(
    accent: Color,
    entries: dict[str, Color]
):
    base_sat = accent.to_okhsl().saturation
    print(f'Accent: {accent.to_okhsl()}', file=sys.stderr)
    for key, value in entries.items():
        rel_sat = value.to_okhsl().saturation / base_sat
        light = value.to_okhsl().lightness
        if math.isclose(1.0, rel_sat):
            print(f'{key}: accent.with_lightness({light:.3f})', file=sys.stderr)
        else:
            print(f'{key}: accent.mult_saturation({rel_sat:.3f}).with_lightness({light:.3f})', file=sys.stderr)

if __name__ == '__main__':
    main()
