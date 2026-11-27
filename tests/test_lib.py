from io import BytesIO, StringIO
from pathlib import Path

import pytest
from PIL import Image

from lib import (
    Color,
    KDEColorScheme,
    dump_color_scheme,
    load_color_scheme,
    render_color_scheme,
    save_color_scheme_visualization,
)

INPUT_DIR = Path(__file__).resolve().parent.parent / "input"


def load(name: str) -> KDEColorScheme:
    with (INPUT_DIR / name).open(encoding="utf-8") as file:
        return load_color_scheme(file)


@pytest.mark.parametrize("name", ["BreezeLight.colors", "BreezeDark.colors"])
def test_round_trip(name: str) -> None:
    scheme = load(name)

    output = StringIO()
    dump_color_scheme(scheme, output)

    assert load_color_scheme(StringIO(output.getvalue())) == scheme


def test_header_inactive_is_a_separate_color_set() -> None:
    scheme = load("BreezeDark.colors")

    assert (
        scheme.color_sets["Colors:Header"]
        != scheme.color_sets["Colors:Header][Inactive"]
    )


def test_color_parsing_and_formatting() -> None:
    assert Color(61, 174, 233) == Color.parse("61,174,233")
    assert str(Color(1, 2, 3, 4)) == "1,2,3,4"

    with pytest.raises(ValueError):
        Color.parse("1,2")


def test_unknown_sections_are_preserved() -> None:
    scheme = load_color_scheme(
        StringIO("[General]\nName=Test\n[SomeOtherTool]\nKey=value\n")
    )

    output = StringIO()
    dump_color_scheme(scheme, output)

    assert "[SomeOtherTool]\nKey=value\n" in output.getvalue()


def test_name_translations_are_structured() -> None:
    scheme = load("BreezeLight.colors")

    assert scheme.general.name_translations["zh_CN"] == "Breeze 微风浅色"

    scheme.general.name_translations.clear()
    scheme.general.name_translations["zh_CN"] = "Breeze Example 微风示例浅色"

    output = StringIO()
    dump_color_scheme(scheme, output)

    translated_names = [
        line for line in output.getvalue().splitlines() if line.startswith("Name[")
    ]
    assert translated_names == ["Name[zh_CN]=Breeze Example 微风示例浅色"]


def test_name_translations_support_item_deletion() -> None:
    scheme = load("BreezeLight.colors")

    del scheme.general.name_translations["zh_CN"]

    assert "zh_CN" not in scheme.general.name_translations


def test_visualization_is_a_png() -> None:
    scheme = load("BreezeLight.colors")

    output = BytesIO()
    save_color_scheme_visualization(scheme, output)
    output.seek(0)

    with Image.open(output) as image:
        assert image.format == "PNG"
        assert image.width > 0
        assert image.height > 0


def test_visualization_covers_all_sections() -> None:
    scheme = load("BreezeLight.colors")

    image = render_color_scheme(scheme)

    assert image.mode == "RGBA"
    # Three columns of cards plus the header.
    assert image.width > 1200
    assert image.height > 1000


def test_visualization_includes_unknown_color_entries() -> None:
    scheme = load("BreezeLight.colors")
    scheme.extra_sections["Custom"] = {"CustomColor": "12,34,56"}

    image = render_color_scheme(scheme)

    assert image.height > render_color_scheme(load("BreezeLight.colors")).height
