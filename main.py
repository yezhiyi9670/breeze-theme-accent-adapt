from lib import dump_color_scheme, load_color_scheme, save_color_scheme_visualization


def main() -> None:
    with open('input/BreezeLight.colors', 'r', encoding='utf-8') as source:
        scheme = load_color_scheme(source)

    scheme.general.color_scheme = 'BreezeExampleLight'
    scheme.general.name = 'Breeze Example Light'
    scheme.general.name_translations.clear()
    scheme.general.name_translations['zh_CN'] = 'Breeze Example 微风示例浅色'

    with open('test.colors', 'w', encoding='utf-8') as output:
        dump_color_scheme(scheme, output)
    with open('test.png', 'wb') as output:
        save_color_scheme_visualization(scheme, output)


if __name__ == '__main__':
    main()
