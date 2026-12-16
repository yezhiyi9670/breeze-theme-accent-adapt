from lib import Color, dump_color_scheme, load_color_scheme, save_color_scheme_visualization
import os
import sys
import math
import shutil
import json

BASE_SATURATION = 0.73

os.chdir(os.path.dirname(__file__))

def main():
    for dist_path in [
        'output/color-schemes',
        'output/syntax-highlighting-themes',
        'output/plasma-desktoptheme',
    ]:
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

    # sh_basename = 'GitHub'
    sh_basename = 'Breeze'

    with open('input/color-schemes/BreezeLight.colors', 'r', encoding='utf-8') as source:
        cs_light = load_color_scheme(source)
    with open('input/color-schemes/BreezeDark.colors', 'r', encoding='utf-8') as source:
        cs_dark = load_color_scheme(source)
    cs_copyright_header = open('input/color-schemes/copyright_header.txt', 'r', encoding='utf-8').read()
    with open(f'input/syntax-highlighting-themes/{sh_basename} Light.theme', 'r', encoding='utf-8') as source:
        sh_light = json.load(source)
    with open(f'input/syntax-highlighting-themes/{sh_basename} Dark.theme', 'r', encoding='utf-8') as source:
        sh_dark = json.load(source)
    sh_copyright_lines = [
        s.strip()
        for s in open('input/syntax-highlighting-themes/copyright_extra_lines.txt', 'r', encoding='utf-8').readlines()
        if s.strip() != ''
    ]
    with open(f'input/plasma-desktoptheme/template/metadata.json', 'r', encoding='utf-8') as source:
        dt_metadata = json.load(source)
    with open(f'input/plasma-desktoptheme/template/plasmarc', 'r', encoding='utf-8') as source:
        dt_plasmarc = source.read()

    orig_accent_l = cs_light.color_sets['Colors:Selection'].background_normal
    orig_accent_d = cs_dark.color_sets['Colors:Selection'].background_normal

    # param_probe(cs_light.color_sets['Colors:Selection'].background_normal, {
    #     'text_normal_l': cs_light.color_sets['Colors:View'].foreground_normal,
    #     'text_active_l': cs_light.color_sets['Colors:View'].foreground_active,
    #     'text_inactive_l': cs_light.color_sets['Colors:View'].foreground_inactive,
    #     'bg_alt_l': cs_light.color_sets['Colors:Button'].background_alternate,
    #     'bg_fog_l': cs_light.color_sets['Colors:Header'].background_normal,
    #     'bg_mist_l': cs_light.color_sets['Colors:Header][Inactive'].background_alternate,
    #     'bg_ice_l': cs_light.color_sets['Colors:Header][Inactive'].background_normal,
    # })
    # param_probe(cs_dark.color_sets['Colors:Selection'].background_normal, {
    #     'text_normal_d': cs_dark.color_sets['Colors:View'].foreground_normal,
    #     'text_active_d': cs_dark.color_sets['Colors:View'].foreground_active,
    #     'text_inactive_d': cs_dark.color_sets['Colors:View'].foreground_inactive,
    #     'bg_alt_d': cs_dark.color_sets['Colors:Button'].background_alternate,
    #     'bg_diorite_d': cs_light.color_sets['Colors:Complementary'].background_normal,
    #     'bg_stone_d': cs_dark.color_sets['Colors:Header'].background_normal,
    #     'bg_andesite_d': cs_dark.wm.active_background if cs_dark.wm else Color.parse_hex('000000'),
    #     'bg_slate_d': cs_dark.color_sets['Colors:Header'].background_alternate,
    #     'bg_deepslate_d': cs_dark.color_sets['Colors:View'].background_alternate,
    #     'bg_bedrock_d': cs_light.color_sets['Colors:Complementary'].background_alternate,
    #     'bg_obsidian_d': cs_dark.color_sets['Colors:View'].background_normal,
    # })
    # sys.exit(1)

    relative_hue = 0
    sh_relative_hue_l = 0
    sh_relative_hue_d = 0
    if accent.to_okhsl().saturation >= 0.2:
        # Don't rotate for very low saturation accents
        relative_hue = accent.to_okhsl().hue - cs_light.color_sets['Colors:Selection'].background_normal.to_okhsl().hue
        sh_relative_hue_l = (
            accent.to_okhsl().hue
            - Color.parse_hex(sh_light['text-styles']['VerbatimString']['text-color']).to_okhsl().hue
        )
        sh_relative_hue_d = (
            accent.to_okhsl().hue
            - Color.parse_hex(sh_dark['text-styles']['VerbatimString']['text-color']).to_okhsl().hue
        )
        # sh_relative_hue = -150 + relative_hue
    relative_hue = (relative_hue + 180) % 360 - 180
    sh_relative_hue_l = (sh_relative_hue_l + 180) % 360 - 180
    sh_relative_hue_d = (sh_relative_hue_d + 180) % 360 - 180

    selection_polarity_l = 1
    selection_background_l = accent.with_lightness(0.65)
    selection_background_d = accent.with_lightness(0.55)
    focus_decoration_l = accent.with_lightness(0.65)
    focus_decoration_d = accent.with_lightness(0.55)
    hover_decoration_l = accent.with_lightness(0.65)
    hover_decoration_d = accent.with_lightness(0.55)
    
    text_normal_l=accent.rotate_hue(12.081).mult_saturation(0.080).with_lightness(0.164)
    text_active_l=accent
    text_inactive_l=accent.rotate_hue(12.246).mult_saturation(0.156).with_lightness(0.517)
    bg_alt_l=accent.rotate_hue(6.003).mult_saturation(0.933).with_lightness(0.824)
    bg_fog_l=accent.rotate_hue(11.848).mult_saturation(0.056).with_lightness(0.890)
    bg_mist_l=accent.rotate_hue(11.848).mult_saturation(0.066).with_lightness(0.908)
    bg_ice_l=accent.rotate_hue(11.827).mult_saturation(0.057).with_lightness(0.947)
    text_normal_d=accent.rotate_hue(123.987).mult_saturation(0.000).with_lightness(0.990)
    text_active_d=accent
    text_inactive_d=accent.rotate_hue(12.016).mult_saturation(0.100).with_lightness(0.687)
    bg_alt_d=accent.rotate_hue(-1.350).mult_saturation(0.806).with_lightness(0.346)
    bg_diorite_d=accent.rotate_hue(12.122).mult_saturation(0.094).with_lightness(0.197)
    bg_stone_d=accent.rotate_hue(19.555).mult_saturation(0.086).with_lightness(0.190)
    bg_andesite_d=accent.rotate_hue(12.212).mult_saturation(0.122).with_lightness(0.188)
    bg_slate_d=accent.rotate_hue(12.097).mult_saturation(0.085).with_lightness(0.151)
    bg_deepslate_d=accent.rotate_hue(22.349).mult_saturation(0.080).with_lightness(0.135)
    bg_bedrock_d=accent.rotate_hue(0.798).mult_saturation(0.078).with_lightness(0.130)
    bg_obsidian_d=accent.rotate_hue(12.071).mult_saturation(0.077).with_lightness(0.098)

    cs_light.color_sets['Colors:Selection'].background_normal = selection_background_l
    cs_dark.color_sets['Colors:Selection'].background_normal = selection_background_d
    
    cs_light.color_sets['Colors:Button'].background_alternate = bg_alt_l
    cs_dark.color_sets['Colors:Button'].background_alternate = bg_alt_d
    cs_light.color_sets['Colors:Selection'].background_alternate = bg_alt_l
    cs_dark.color_sets['Colors:Selection'].background_alternate = bg_alt_d
    
    cs_light.color_sets['Colors:Header'].background_normal = bg_fog_l
    cs_light.color_sets['Colors:Header][Inactive'].background_alternate = bg_mist_l
    cs_light.color_sets['Colors:Header][Inactive'].background_normal = bg_ice_l
    for key in (
        'Colors:Header',
        'Colors:Tooltip'
    ):
        cs_light.color_sets[key].background_alternate = bg_ice_l
    cs_light.color_sets['Colors:Window'].background_normal = bg_ice_l
    cs_light.color_sets['Colors:Window'].background_alternate = bg_mist_l
    if cs_light.wm:
        cs_light.wm.active_background = cs_light.wm.active_blend = bg_mist_l
        cs_light.wm.active_foreground = text_normal_l
        cs_light.wm.inactive_background = cs_light.wm.inactive_blend = bg_ice_l
        cs_light.wm.inactive_foreground = text_inactive_l
    
    cs_dark.color_sets['Colors:Button'].background_normal = bg_stone_d
    cs_dark.color_sets['Colors:Header'].background_normal = bg_stone_d
    cs_dark.color_sets['Colors:Header][Inactive'].background_alternate = bg_stone_d
    cs_dark.color_sets['Colors:Tooltip'].background_normal = bg_stone_d
    cs_dark.color_sets['Colors:Window'].background_alternate = bg_stone_d
    cs_dark.color_sets['Colors:Header'].background_alternate = bg_slate_d
    cs_dark.color_sets['Colors:Header][Inactive'].background_normal = bg_slate_d
    cs_dark.color_sets['Colors:Tooltip'].background_alternate = bg_slate_d
    cs_dark.color_sets['Colors:Window'].background_normal = bg_slate_d
    cs_dark.color_sets['Colors:View'].background_alternate = bg_deepslate_d
    cs_dark.color_sets['Colors:View'].background_normal = bg_obsidian_d
    if cs_dark.wm:
        cs_dark.wm.active_background = bg_andesite_d
        cs_dark.wm.active_blend = cs_dark.wm.active_foreground = text_normal_d
        cs_dark.wm.inactive_background = bg_slate_d
        cs_dark.wm.inactive_blend = cs_dark.wm.inactive_foreground = text_inactive_d

    for (key, value) in cs_light.color_sets.items():
        if key == 'Colors:Complementary' or key == 'Colors:Selection':
            continue
        value.decoration_focus = focus_decoration_l
        value.decoration_hover = hover_decoration_l
        value.foreground_normal = text_normal_l
        value.foreground_active = text_active_l
        value.foreground_inactive = text_inactive_l

    for (key, value) in cs_dark.color_sets.items():
        if key == 'Colors:Complementary' or key == 'Colors:Selection':
            continue
        value.decoration_focus = focus_decoration_d
        value.decoration_hover = hover_decoration_d
        value.foreground_normal = text_normal_d
        value.foreground_active = text_active_d
        value.foreground_inactive = text_inactive_d

    for c in (cs_light, cs_dark):
        c.color_sets['Colors:Complementary'].decoration_focus = focus_decoration_d
        c.color_sets['Colors:Complementary'].decoration_hover = hover_decoration_d
        c.color_sets['Colors:Complementary'].foreground_normal = text_normal_d
        c.color_sets['Colors:Complementary'].foreground_active = text_active_d
        c.color_sets['Colors:Complementary'].foreground_inactive = text_inactive_d

    # Rotate functional colors (link, visited, negative, neutral, positive)
    for c in (cs_light, cs_dark):
        for key, value in c.color_sets.items():
            value.foreground_link = value.foreground_link.rotate_hue(relative_hue)
            value.foreground_visited = value.foreground_visited.rotate_hue(relative_hue)
            value.foreground_negative = value.foreground_negative.rotate_hue(relative_hue)
            value.foreground_neutral = value.foreground_neutral.rotate_hue(relative_hue)
            value.foreground_positive = value.foreground_positive.rotate_hue(relative_hue)

    # Contrast assurance
    for c in (cs_light, cs_dark):
        for key, value in c.color_sets.items():
            polarity = 0
            diff = 0.30
            if c is cs_light:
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

    cs_light.color_sets['Colors:Complementary'].background_normal = bg_diorite_d
    cs_light.color_sets['Colors:Complementary'].background_alternate = bg_bedrock_d
    cs_dark.color_sets['Colors:Complementary'].background_normal = bg_slate_d
    cs_dark.color_sets['Colors:Complementary'].background_alternate = bg_alt_d

    # Hue-rotate everything
    for c in (sh_light, sh_dark):
        sh_relative_hue = sh_relative_hue_l if c is sh_light else sh_relative_hue_d
        orig_accent = orig_accent_l if c is sh_light else orig_accent_d
        for style in [ c['text-styles'], *c['custom-styles'].values() ]:
            for key, value in style.items():
                value['selected-text-color'] = Color.parse_hex(value['selected-text-color']).rotate_hue(sh_relative_hue).to_hex()
                value['text-color'] = Color.parse_hex(value['text-color']).rotate_hue(sh_relative_hue).to_hex()
        for key, value in c['editor-colors'].items():
            color = Color.parse_hex(value)
            if color.to_okhsl().saturation < 0.2:
                # Treat as accent-derived color, rotate according to accent hue delta and apply desaturation
                c['editor-colors'][key] = color.rotate_hue(relative_hue).mult_saturation(
                    accent.to_okhsl().saturation / orig_accent.to_okhsl().saturation
                ).to_hex()
            elif color.to_okhsl().saturation > 0.4:
                # Treat as functional color, rotate without applying desaturation
                c['editor-colors'][key] = color.rotate_hue(relative_hue).to_hex()
            else:
                assert False, f'Do not know whether editor color "{key}" is accent-derived or functional: {color.to_okhsl()}'

    # Must be exact-match for KWrite to automatically auto-infer the theme
    sh_light['editor-colors']['BackgroundColor'] = cs_light.color_sets['Colors:View'].background_normal.to_hex()
    sh_light['editor-colors']['TextSelection'] = cs_light.color_sets['Colors:Selection'].background_normal.to_hex()
    sh_dark['editor-colors']['BackgroundColor'] = cs_dark.color_sets['Colors:View'].background_normal.to_hex()
    sh_dark['editor-colors']['TextSelection'] = cs_dark.color_sets['Colors:Selection'].background_normal.to_hex()
    # Cosmetic only
    sh_light['editor-colors']['CodeFolding'] = cs_light.color_sets['Colors:Selection'].background_alternate.to_hex()
    sh_dark['editor-colors']['CodeFolding'] = cs_dark.color_sets['Colors:Selection'].background_alternate.to_hex()

    # Personal choice: quieter tab markers
    # sh_light['editor-colors']['TabMarker'] = '#e1e1e1'
    # sh_dark['editor-colors']['TabMarker'] = '#333333'

    # Selected text contrast assurance
    for c in (sh_light, sh_dark):
        selection_bg = Color.parse_hex(sh_light['editor-colors']['TextSelection'])
        diff = 0.30
        polarity = 1
        for style in [ c['text-styles'], *c['custom-styles'].values() ]:
            for key, value in style.items():
                color = Color.parse_hex(value['selected-text-color'])
                if color.to_okhsl().saturation >= 0.2:
                    value['selected-text-color'] = (
                        color
                        .ensure_lightness_diff_with(selection_bg, polarity, diff)
                        .to_hex()
                    )
                else:
                    value['selected-text-color'] = '#ffffff' if (c is sh_light) else '#fcfcfc'

    os.makedirs('output/color-schemes/', exist_ok=True)

    cs_light.general.color_scheme = f'BreezeAdapt_{numbering}{name}_Light'
    cs_light.general.accent_color = accent
    cs_light.general.name = f'Breeze SSY/{numbering} {name} Light'
    cs_light.general.name_translations.clear()
    cs_light.general.name_translations['zh_CN'] = f'Breeze SSY/{numbering} {name} 微风{zh_name}浅色'
    with open('output/color-schemes/' + cs_light.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        output.write(cs_copyright_header)
        dump_color_scheme(cs_light, output)
    with open('output/color-schemes/' + cs_light.general.color_scheme + '.png', 'wb') as output:
        save_color_scheme_visualization(cs_light, output)
    os.makedirs(f'output/plasma-desktoptheme/{cs_light.general.color_scheme}', exist_ok=True)
    dt_metadata['KPlugin']['Id'] = cs_light.general.color_scheme
    dt_metadata['KPlugin']['Name'] = cs_light.general.name
    dt_metadata['KPlugin']['Name[zh_CN]'] = cs_light.general.name_translations['zh_CN']
    json.dump(
        dt_metadata,
        open(f'output/plasma-desktoptheme/{cs_light.general.color_scheme}/metadata.json', 'w', encoding='utf-8'),
        ensure_ascii=False,
        indent='    ',
    )
    open(f'output/plasma-desktoptheme/{cs_light.general.color_scheme}/plasmarc', 'w', encoding='utf-8').write(dt_plasmarc)
    with open(f'output/plasma-desktoptheme/{cs_light.general.color_scheme}/colors', 'w', encoding='utf-8') as output:
        dump_color_scheme(cs_light, output)

    cs_dark.general.color_scheme = f'BreezeAdapt_{numbering}{name}_Dark'
    cs_dark.general.accent_color = accent
    cs_dark.general.name = f'Breeze SSY/{numbering} {name} Dark'
    cs_dark.general.name_translations.clear()
    cs_dark.general.name_translations['zh_CN'] = f'Breeze SSY/{numbering} {name} 微风{zh_name}深色'
    with open('output/color-schemes/' + cs_dark.general.color_scheme + '.colors', 'w', encoding='utf-8') as output:
        output.write(cs_copyright_header)
        dump_color_scheme(cs_dark, output)
    with open('output/color-schemes/' + cs_dark.general.color_scheme + '.png', 'wb') as output:
        save_color_scheme_visualization(cs_dark, output)
    if True:
        # To enhance taskbar contrast:
        cs_dark.color_sets['Colors:Selection'].background_normal = selection_background_l
        for (key, value) in cs_dark.color_sets.items():
            if key == 'Colors:Selection':
                continue
            value.decoration_focus = focus_decoration_l
            value.decoration_hover = hover_decoration_l
    os.makedirs(f'output/plasma-desktoptheme/{cs_dark.general.color_scheme}', exist_ok=True)
    dt_metadata['KPlugin']['Id'] = cs_dark.general.color_scheme
    dt_metadata['KPlugin']['Name'] = cs_dark.general.name
    dt_metadata['KPlugin']['Name[zh_CN]'] = cs_dark.general.name_translations['zh_CN']
    json.dump(
        dt_metadata,
        open(f'output/plasma-desktoptheme/{cs_dark.general.color_scheme}/metadata.json', 'w', encoding='utf-8'),
        ensure_ascii=False,
        indent='    ',
    )
    open(f'output/plasma-desktoptheme/{cs_dark.general.color_scheme}/plasmarc', 'w', encoding='utf-8').write(dt_plasmarc)
    with open(f'output/plasma-desktoptheme/{cs_dark.general.color_scheme}/colors', 'w', encoding='utf-8') as output:
        dump_color_scheme(cs_dark, output)

    os.makedirs('output/syntax-highlighting-themes/', exist_ok=True)
    sh_light['metadata']['name'] = f'{sh_basename} SSY/{numbering} {name} Light'
    sh_light['metadata']['copyright'] += sh_copyright_lines
    with open(f'output/syntax-highlighting-themes/{sh_basename}Adapt_{numbering}{name}_Light.theme', 'w', encoding='utf-8') as output:
        json.dump(sh_light, output, ensure_ascii=False, indent='    ')
    sh_dark['metadata']['name'] = f'{sh_basename} SSY/{numbering} {name} Dark'
    sh_dark['metadata']['copyright'] += sh_copyright_lines
    with open(f'output/syntax-highlighting-themes/{sh_basename}Adapt_{numbering}{name}_Dark.theme', 'w', encoding='utf-8') as output:
        json.dump(sh_dark, output, ensure_ascii=False, indent='    ')

    


def param_probe(
    accent: Color,
    entries: dict[str, Color]
):
    base_light = accent.to_okhsl().lightness
    base_sat = accent.to_okhsl().saturation
    base_hue = accent.to_okhsl().hue
    print(f'Accent: {accent.to_okhsl()}', file=sys.stderr)
    for key, value in entries.items():
        rel_sat = value.to_okhsl().saturation / base_sat
        light = value.to_okhsl().lightness
        rel_hue = (value.to_okhsl().hue - base_hue + 180) % 360 - 180
        print(f'{key}=accent', file=sys.stderr, end='')
        
        if not math.isclose(0.0, rel_hue):
            print(f'.rotate_hue({rel_hue:.3f})', file=sys.stderr, end='')
        if not math.isclose(1.0, rel_sat):
            print(f'.mult_saturation({rel_sat:.3f})', file=sys.stderr, end='')
        if not math.isclose(base_light, light):
            print(f'.with_lightness({light:.3f})', file=sys.stderr, end='')
        print(file=sys.stderr)

if __name__ == '__main__':
    main()
