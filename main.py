from lib import dump_color_scheme, load_color_scheme


def main():
    scheme = load_color_scheme(open('input/BreezeLight.colors', 'r', encoding='utf-8'))
    dump_color_scheme(scheme, open('test.colors', 'w', encoding='utf-8'))

if __name__ == '__main__':
    main()
