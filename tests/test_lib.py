from io import BytesIO, StringIO
from pathlib import Path

import pytest
from PIL import Image

from lib import (
    Color,
    ColorSet,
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


def test_okhsl_round_trip_for_all_breeze_colors() -> None:
    scheme = load("BreezeLight.colors")

    for colors in scheme.color_sets.values():
        for field in ColorSet.model_fields:
            color = getattr(colors, field)
            assert isinstance(color, Color)
            assert Color.from_okhsl(color.to_okhsl()) == color


def test_okhsl_lightness_is_perceptual() -> None:
    yellow = Color(255, 255, 0).to_okhsl().lightness
    green = Color(0, 255, 0).to_okhsl().lightness
    red = Color(255, 0, 0).to_okhsl().lightness
    blue = Color(0, 0, 255).to_okhsl().lightness

    assert yellow > green > red > blue


def test_okhsl_hue_rotation_keeps_saturation_and_lightness() -> None:
    color = Color(61, 174, 233)
    before = color.to_okhsl()
    after = color.rotate_hue(30).to_okhsl()

    assert abs(((after.hue - before.hue) % 360) - 30) < 0.5
    assert after.saturation == pytest.approx(before.saturation, abs=0.02)
    assert after.lightness == pytest.approx(before.lightness, abs=0.02)


def test_okhsl_axis_adjustment() -> None:
    color = Color(61, 174, 233)

    assert color.with_lightness(0.8).to_okhsl().lightness == pytest.approx(0.8, abs=0.01)
    assert color.with_saturation(0).to_okhsl().saturation == pytest.approx(0, abs=1e-6)


def test_achromatic_colors_have_no_hue_or_saturation() -> None:
    hsl = Color(128, 128, 128).to_okhsl()

    assert hsl.hue == 0
    assert hsl.saturation == 0


def test_wcag_relative_luminance_and_contrast() -> None:
    white = Color(255, 255, 255)
    black = Color(0, 0, 0)

    assert white.relative_luminance() == pytest.approx(1.0)
    assert black.relative_luminance() == pytest.approx(0.0)
    assert white.contrast_ratio(black) == pytest.approx(21.0)


def test_okhsl_preserves_alpha() -> None:
    color = Color(1, 2, 3, 4)

    assert color.to_okhsl().to_color() == color
