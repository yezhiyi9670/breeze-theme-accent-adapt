from io import StringIO
from pathlib import Path

import pytest

from lib import Color, KDEColorScheme, dump_color_scheme, load_color_scheme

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
