from lib import Color, dump_color_scheme, load_color_scheme, save_color_scheme_visualization
import os
import sys
import math
import shutil

BASE_SATURATION = 0.73

os.chdir(os.path.dirname(__file__))

def main():
    for dist_path in ['output/color-schemes', 'output/syntax-highlighting-themes']:
        if os.path.exists(dist_path):
            print('Remove:', dist_path)
            shutil.rmtree(dist_path)
    derive_accent('0', 'Cement', '水泥', Color.parse_hex('000000'))  # SL-SSY/0MsRGB
    derive_accent('400', 'Violet', '紫罗兰', Color.parse_hex('7700FF'))  # SL-SSY/400MsRGB
    derive_accent('465', 'Crystal', '晶蓝', Color.parse_hex('0000FF'))  # SL-SSY/465MsRGB
    derive_accent('480', 'Sky', '晴空', Color.parse_hex('008AFF'))  # SL-SSY/480sRGB
    derive_accent('486', 'Clouds', '青云', Color.parse_hex('00BDFF'))  # SL-SSY/486MsRGB
    derive_accent('490', 'Diamond', '钻石', Color.parse_hex('00ECFF'))  # SL-SSY/490MsRGB
    derive_accent('493', 'Mint', '薄荷', Color.parse_hex('00FFEE'))  # SL-SSY/493MsRGB
    derive_accent('496', 'Pond', '小塘', Color.parse_hex('00FFCD'))  # SL-SSY/496MsRGB
    derive_accent('500', 'Sprout', '青芽', Color.parse_hex('00FFA3'))  # SL-SSY/500MsRGB
    derive_accent('550', 'Grass', '绿草', Color.parse_hex('00FF00'))  # SL-SSY/550MsRGB
    derive_accent('560', 'Forest', '林荫', Color.parse_hex('97FF00'))  # SL-SSY/560MsRGB
    derive_accent('565', 'Jasmine', '茉莉', Color.parse_hex('CBFF00'))  # SL-SSY/565MsRGB
    derive_accent('570', 'Firefly', '萤火', Color.parse_hex('FAFF00'))  # SL-SSY/570MsRGB
    derive_accent('573', 'Sunshine', '暖阳', Color.parse_hex('FFE800'))  # SL-SSY/573MsRGB
    derive_accent('577', 'Amber', '琥珀', Color.parse_hex('FFC900'))  # SL-SSY/577MsRGB
    derive_accent('580', 'Orange', '甜橙', Color.parse_hex('FFB500'))  # SL-SSY/580MsRGB
    derive_accent('585', 'Autumn', '金秋', Color.parse_hex('FF9900'))  # SL-SSY/585MsRGB
    derive_accent('590', 'Persimmon', '柿红', Color.parse_hex('FF7D00'))  # SL-SSY/590MsRGB
    derive_accent('595', 'Maple', '枫叶', Color.parse_hex('FF6600'))  # SL-SSY/595MsRGB
    derive_accent('600', 'Fire', '烈火', Color.parse_hex('FF4B00'))  # SL-SSY/600MsRGB
    derive_accent('620', 'Rose', '玫瑰', Color.parse_hex('FF0000'))  # SL-SSY/620MsRGB
    derive_accent('L03', 'Blush', '胭脂', Color.parse_hex('FF0054'))  # SL-SSY/L03MsRGB
    derive_accent('L07', 'Peach', '蜜桃', Color.parse_hex('FF007E'))  # SL-SSY/L07MsRGB
    derive_accent('L12', 'Coral', '珊瑚', Color.parse_hex('FF00A2'))  # SL-SSY/L12MsRGB
    derive_accent('L20', 'Cherry', '樱花', Color.parse_hex('FF00CE'))  # SL-SSY/L20MsRGB
    derive_accent('L30', 'Lilac', '丁香', Color.parse_hex('FF00FD'))  # SL-SSY/L30MsRGB
    derive_accent('L45', 'Peony', '牡丹', Color.parse_hex('CF00FF'))  # SL-SSY/L45MsRGB
    derive_accent('L70', 'Media', '媒质', Color.parse_hex('9E00FF'))  # SL-SSY/L70MsRGB

def derive_accent(
    numbering: str,
    name: str,
    zh_name: str,
    accent: Color
):
    accent = accent.mult_saturation(BASE_SATURATION)
    print(f'============ SSY/{numbering} {name} {zh_name} ============')

    with open('input/color-schemes/BreezeLight.colors', 'r', encoding='utf-8') as source:
        light = load_color_scheme(source)
    with open('input/color-schemes/BreezeDark.colors', 'r', encoding='utf-8') as source:
        dark = load_color_scheme(source)
    copyright_header = open('input/color-schemes/copyright_header.txt', 'r', encoding='utf-8').read()

    # param_probe(light.color_sets['Colors:Selection'].background_normal, {
    #     'text_normal': light.color_sets['Colors:View'].foreground_normal,
    #     'text_active': light.color_sets['Colors:View'].foreground_active,
    #     'text_inactive': light.color_sets['Colors:View'].foreground_inactive,
    #     'bg_alt': light.color_sets['Colors:Button'].background_alternate,
    #     'bg_fog': light.color_sets['Colors:Header'].background_normal,
    #     'bg_mist': light.color_sets['Colors:Header][Inactive'].background_alternate,
    #     'bg_ice': light.color_sets['Colors:Header][Inactive'].background_normal,
    # })
    # param_probe(dark.color_sets['Colors:Selection'].background_normal, {
    #     'text_normal': dark.color_sets['Colors:View'].foreground_normal,
    #     'text_active': dark.color_sets['Colors:View'].foreground_active,
    #     'text_inactive': dark.color_sets['Colors:View'].foreground_inactive,
    #     'bg_alt': dark.color_sets['Colors:Button'].background_alternate,
    #     'bg_diorite': light.color_sets['Colors:Complementary'].background_normal,
    #     'bg_stone': dark.color_sets['Colors:Header'].background_normal,
    #     'bg_andesite': dark.wm.active_background if dark.wm else Color.parse_hex('000000'),
    #     'bg_slate': dark.color_sets['Colors:Header'].background_alternate,
    #     'bg_deepslate': dark.color_sets['Colors:View'].background_alternate,
    #     'bg_bedrock': light.color_sets['Colors:Complementary'].background_alternate,
    #     'bg_obsidian': dark.color_sets['Colors:View'].background_normal,
    # })

    selection_polarity_l = 1
    selection_background_l = accent.with_lightness(0.65)
    selection_background_d = accent.with_lightness(0.55)
    focus_decoration_l = accent.with_lightness(0.65)
    focus_decoration_d = accent.with_lightness(0.55)
    hover_decoration_l = accent.with_lightness(0.65)
    hover_decoration_d = accent.with_lightness(0.55)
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
    for c in (light, dark):
        for key, value in c.color_sets.items():
            polarity = 0
            diff = 0.45
            if c is light:
                polarity = 1 if key in ['Colors:Complementary'] else -1
                if key == 'Colors:Selection':
                    polarity = selection_polarity_l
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

    os.makedirs('output/color-schemes/', exist_ok=True)

    light.general.color_scheme = f'BreezeAdapt_{numbering}{name}_Light'
    light.general.accent_color = accent
    light.general.name = f'Breeze SSY/{numbering} {name} Light'
    light.general.name_translations.clear()
    light.general.name_translations['zh_CN'] = f'Breeze SSY/{numbering} {name} 微风{zh_name}浅色'
    with open('output/color-schemes/' + light.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        output.write(copyright_header)
        dump_color_scheme(light, output)
    with open('output/color-schemes/' + light.general.color_scheme + '.png', 'wb') as output:
        save_color_scheme_visualization(light, output)

    dark.general.color_scheme = f'BreezeAdapt_{numbering}{name}_Dark'
    dark.general.accent_color = accent
    dark.general.name = f'Breeze SSY/{numbering} {name} Dark'
    dark.general.name_translations.clear()
    dark.general.name_translations['zh_CN'] = f'Breeze SSY/{numbering} {name} 微风{zh_name}深色'
    with open('output/color-schemes/' + dark.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        output.write(copyright_header)
        dump_color_scheme(dark, output)
    with open('output/color-schemes/' + dark.general.color_scheme + '.png', 'wb') as output:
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
