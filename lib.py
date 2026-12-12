"""Read, write, render, and adapt KDE color schemes (``.colors`` files).

KDE stores color schemes as KConfig INI files.  This module models the parts
that matter when recoloring a scheme -- the ``[Colors:*]`` role sets, the
window-manager colors, and the color-effect parameters -- while keeping any
sections it does not know about intact.
"""

from __future__ import annotations

import configparser
import math
import re
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any, BinaryIO, Literal, TextIO, TypeVar, Union

from coloraide import Color as ColorAideColor
from coloraide.spaces.okhsl import Okhsl
from PIL import Image, ImageDraw, ImageFont
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    ValidationError,
    model_serializer,
    model_validator,
)

if "okhsl" not in getattr(ColorAideColor, "CS_MAP", {}):
    ColorAideColor.register(Okhsl())


def _to_pascal_case(name: str) -> str:
    """Turn a Python field name into its KDE config key (BackgroundNormal)."""
    return "".join(part.capitalize() for part in name.split("_"))


class Color(BaseModel):
    """An 8-bit sRGB color in KDE's ``red,green,blue[,alpha]`` notation."""

    model_config = ConfigDict(frozen=True)

    red: int = Field(ge=0, le=255)
    green: int = Field(ge=0, le=255)
    blue: int = Field(ge=0, le=255)
    alpha: int | None = Field(default=None, ge=0, le=255)

    def __init__(
        self,
        red: int,
        green: int,
        blue: int,
        alpha: int | None = None,
    ) -> None:
        super().__init__(red=red, green=green, blue=blue, alpha=alpha)

    @classmethod
    def parse_hex(cls, value: str) -> Color:
        if value.startswith('#'):
            value = value[1:]
        assert len(value) == 6, f'Expected color hex "{value}" to be of length 6.'
        assert set(value).issubset('0123456789abcdefABCDEF'), f'Expected color hex "{value}" to be hex.'
        return cls.parse(f'{int(value[0:2], 16)},{int(value[2:4], 16)},{int(value[4:6], 16)}')

    @classmethod
    def parse(cls, value: str) -> Color:
        """Parse a KDE color string such as ``"61,174,233"``."""
        return cls.model_validate(value)

    @model_validator(mode="before")
    @classmethod
    def _parse_kde(cls, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        try:
            channels = [int(channel) for channel in value.split(",")]
        except ValueError:
            raise ValueError(f"not a KDE color: {value!r}") from None
        if len(channels) == 3:
            red, green, blue = channels
            return {"red": red, "green": green, "blue": blue}
        if len(channels) == 4:
            red, green, blue, alpha = channels
            return {"red": red, "green": green, "blue": blue, "alpha": alpha}
        raise ValueError(f"not a KDE color: {value!r}")

    @model_serializer(mode="plain")
    def to_kde(self) -> str:
        """Render the color in KDE's comma-separated notation."""
        channels = [self.red, self.green, self.blue]
        if self.alpha is not None:
            channels.append(self.alpha)
        return ",".join(str(channel) for channel in channels)

    def to_hex(self) -> str:
        """Render the color in `#`-prefixed 6-digit lowercase hex notation."""
        channels = [self.red, self.green, self.blue]
        return '#' + ''.join([
            hex(channel)[2:].rjust(2, '0')
            for channel in channels
        ])

    def __str__(self) -> str:
        return self.to_kde()

    def to_okhsl(self) -> OkHSL:
        """Convert to OKHSL, an HSL-like view of Oklab.

        Achromatic colors have no meaningful hue, so they report ``hue=0``.
        """
        converted = _to_coloraide(self).convert("okhsl")
        hue, saturation, lightness = converted.coords()[:3]
        return OkHSL(
            hue=0.0 if not math.isfinite(hue) else hue % 360,
            saturation=0.0 if saturation < 1e-9 else _clamp01(saturation),
            lightness=_clamp01(lightness),
            alpha=self.alpha,
        )

    @classmethod
    def from_okhsl(cls, hsl: OkHSL) -> Color:
        """Create an 8-bit sRGB color from OKHSL coordinates."""
        converted = ColorAideColor(
            "okhsl",
            [hsl.hue % 360, hsl.saturation, hsl.lightness],
            1.0 if hsl.alpha is None else hsl.alpha / 255,
        ).convert("srgb")
        red, green, blue = converted.coords()[:3]
        return cls(
            _to_byte(red),
            _to_byte(green),
            _to_byte(blue),
            alpha=hsl.alpha,
        )

    def with_okhsl(
        self,
        *,
        hue: float | None = None,
        saturation: float | None = None,
        lightness: float | None = None,
    ) -> Color:
        """Return a copy with selected OKHSL axes replaced.

        Saturation and lightness are clamped to ``[0, 1]``; hue wraps.
        """
        current = self.to_okhsl()
        return Color.from_okhsl(
            OkHSL(
                hue=current.hue if hue is None else hue % 360,
                saturation=(
                    current.saturation if saturation is None else _clamp01(saturation)
                ),
                lightness=(
                    current.lightness if lightness is None else _clamp01(lightness)
                ),
                alpha=current.alpha,
            )
        )

    def with_hue(self, hue: float) -> Color:
        """Return a copy with a different OKHSL hue angle."""
        return self.with_okhsl(hue=hue)

    def rotate_hue(self, degrees: float) -> Color:
        """Rotate the OKHSL hue by *degrees*."""
        rotated = self.with_okhsl(hue=self.to_okhsl().hue + degrees)
        assert abs(self.to_okhsl().lightness - rotated.to_okhsl().lightness) < 0.05
        return rotated

    def with_saturation(self, saturation: float) -> Color:
        """Return a copy with a different OKHSL saturation."""
        return self.with_okhsl(saturation=saturation)

    def mult_saturation(self, saturation: float) -> Color:
        """Return a copy with a different OKHSL relative saturation."""
        return self.with_okhsl(saturation=saturation*self.to_okhsl().saturation)

    def with_lightness(self, lightness: float) -> Color:
        """Return a copy with a different OKHSL lightness."""
        return self.with_okhsl(lightness=lightness)

    def relative_luminance(self) -> float:
        """WCAG relative luminance: 0 for black, 1 for white."""
        return _to_coloraide(self).luminance()

    def contrast_ratio(self, other: Color) -> float:
        """WCAG contrast ratio between this color and *other* (1 to 21)."""
        return _to_coloraide(self).contrast(_to_coloraide(other))

    def ensure_lightness_diff_with(
        self, other: Color,
        polarity: Union[int, Literal['perserve'], Literal['slack']], diff: float
    ) -> Color:
        my_l = self.to_okhsl().lightness
        other_l = other.to_okhsl().lightness
        if polarity == 'perserve' or polarity == 0:
            if my_l > other_l:
                polarity = 1
            elif my_l < other_l:
                polarity = -1
            else:
                polarity = 'slack'
        if polarity == 'slack':
            if my_l > 0.5:
                polarity = -1
            else:
                polarity = 1
        if polarity > 0:
            my_l = min(1.0, max(my_l, other_l + diff))
        else:
            my_l = max(0.0, min(my_l, other_l - diff))
        return self.with_lightness(my_l)

def _to_coloraide(color: Color) -> ColorAideColor:
    return ColorAideColor(
        "srgb",
        [color.red / 255, color.green / 255, color.blue / 255],
        1.0 if color.alpha is None else color.alpha / 255,
    )


def _to_byte(value: float) -> int:
    return min(255, max(0, round(value * 255)))


def _clamp01(value: float) -> float:
    return min(1.0, max(0.0, value))


class OkHSL(BaseModel):
    """An sRGB color in OKHSL, an HSL-like view of Oklab.

    ``hue`` is Oklab's hue angle in degrees, ``saturation`` is a
    gamut-normalized saturation, and ``lightness`` is OKHSL's perceptual
    lightness (mid-gray is about 0.5).  Equal lightness values look roughly
    equally bright regardless of hue.
    """

    model_config = ConfigDict(frozen=True)

    hue: float
    saturation: float = Field(ge=0, le=1)
    lightness: float = Field(ge=0, le=1)
    alpha: int | None = Field(default=None, ge=0, le=255)

    def to_color(self) -> Color:
        """Convert back to an 8-bit sRGB color."""
        return Color.from_okhsl(self)


class ColorSet(BaseModel):
    """One ``[Colors:*]`` section: the twelve standard KDE color roles."""

    model_config = ConfigDict(
        alias_generator=_to_pascal_case,
        populate_by_name=True,
        extra="allow",
    )

    background_alternate: Color
    background_normal: Color
    decoration_focus: Color
    decoration_hover: Color
    foreground_active: Color
    foreground_inactive: Color
    foreground_link: Color
    foreground_negative: Color
    foreground_neutral: Color
    foreground_normal: Color
    foreground_positive: Color
    foreground_visited: Color


class ColorEffects(BaseModel):
    """One ``[ColorEffects:*]`` section, describing derived inactive colors."""

    model_config = ConfigDict(
        alias_generator=_to_pascal_case,
        populate_by_name=True,
        extra="allow",
    )

    change_selection_color: bool | None = None
    color: Color
    color_amount: float
    color_effect: int
    contrast_amount: float
    contrast_effect: int
    enable: bool | None = None
    intensity_amount: float
    intensity_effect: int


class WindowManagerColors(BaseModel):
    """The ``[WM]`` section used for window decorations and titlebars."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    active_background: Color = Field(alias="activeBackground")
    active_blend: Color = Field(alias="activeBlend")
    active_foreground: Color = Field(alias="activeForeground")
    inactive_background: Color = Field(alias="inactiveBackground")
    inactive_blend: Color = Field(alias="inactiveBlend")
    inactive_foreground: Color = Field(alias="inactiveForeground")


class KDEParameters(BaseModel):
    """The ``[KDE]`` section."""

    model_config = ConfigDict(extra="allow")

    contrast: int | None = None


_LOCALIZED_NAME = re.compile(r"Name\[(?P<locale>.+)\]")


class General(BaseModel):
    """The ``[General]`` section.

    Localized names live in ``name_translations``, keyed by locale (for
    example ``{"zh_CN": "Breeze 微风浅色"}``).  They are written back out as
    the ``Name[locale]`` keys that KDE expects.
    """

    model_config = ConfigDict(
        alias_generator=_to_pascal_case,
        populate_by_name=True,
        extra="allow",
    )

    color_scheme: str | None = None
    name: str = ""
    shade_sort_column: bool | None = Field(default=None, alias="shadeSortColumn")
    accent_color: Color | None = None
    name_translations: dict[str, str] = Field(default_factory=dict, exclude=True)

    @model_validator(mode="before")
    @classmethod
    def _collect_name_translations(cls, value: Any) -> Any:
        if not isinstance(value, Mapping):
            return value

        data = dict(value)
        translations = data.pop("name_translations", None)
        collected: dict[str, str] = {}
        if isinstance(translations, Mapping):
            collected.update(
                (str(locale), str(text)) for locale, text in translations.items()
            )
        for key in list(data):
            match = _LOCALIZED_NAME.fullmatch(key)
            if match:
                collected[match.group("locale")] = str(data.pop(key))
        if collected or translations is not None:
            data["name_translations"] = collected
        return data

    @model_serializer(mode="wrap")
    def _write_name_translations(
        self, handler: SerializerFunctionWrapHandler
    ) -> dict[str, Any]:
        data = handler(self)
        for locale, text in self.name_translations.items():
            data[f"Name[{locale}]"] = text
        return data


class KDEColorScheme(BaseModel):
    """A complete KDE color scheme.

    ``color_sets`` is keyed by full KDE section name, for example
    ``"Colors:Window"`` or ``"Colors:Header][Inactive"``.  ``effects`` is keyed
    the same way (``"ColorEffects:Disabled"``).  Sections that KDE does not
    define are kept verbatim in ``extra_sections`` so that loading and dumping
    a file does not silently drop information.
    """

    general: General = Field(default_factory=General)
    color_sets: dict[str, ColorSet] = Field(default_factory=dict)
    effects: dict[str, ColorEffects] = Field(default_factory=dict)
    wm: WindowManagerColors | None = None
    kde: KDEParameters | None = None
    extra_sections: dict[str, dict[str, str]] = Field(default_factory=dict)


class _KDEColorSchemeParser(configparser.ConfigParser):
    """An INI parser that keeps KDE's case-sensitive option names."""

    def optionxform(self, optionstr: str) -> str:
        return optionstr


SectionModel = TypeVar("SectionModel", bound=BaseModel)


def _validate_section(
    model: type[SectionModel], section: str, values: Mapping[str, str]
) -> SectionModel:
    try:
        return model.model_validate(values)
    except ValidationError as error:
        raise ValueError(f"invalid section [{section}]:\n{error}") from error


def _parse_values(parser: configparser.ConfigParser, section: str) -> dict[str, str]:
    return {key: value or "" for key, value in parser.items(section, raw=True)}


def load_color_scheme(input: TextIO) -> KDEColorScheme:
    """Read a KDE ``.colors`` file from *input*."""

    parser = _KDEColorSchemeParser(
        interpolation=None,
        delimiters=("=",),
        comment_prefixes=("#", ";"),
        inline_comment_prefixes=None,
        strict=False,
        empty_lines_in_values=False,
        allow_no_value=False,
    )
    text = input.read()
    if text.startswith("\ufeff"):
        text = text[1:]
    parser.read_string(text)

    general = General()
    color_sets: dict[str, ColorSet] = {}
    effects: dict[str, ColorEffects] = {}
    wm: WindowManagerColors | None = None
    kde: KDEParameters | None = None
    extra_sections: dict[str, dict[str, str]] = {}

    for section in parser.sections():
        values = _parse_values(parser, section)
        if section == "General":
            general = _validate_section(General, section, values)
        elif section == "KDE":
            kde = _validate_section(KDEParameters, section, values)
        elif section == "WM":
            wm = _validate_section(WindowManagerColors, section, values)
        elif section.startswith("ColorEffects:"):
            effects[section] = _validate_section(ColorEffects, section, values)
        elif section.startswith("Colors:"):
            color_sets[section] = _validate_section(ColorSet, section, values)
        else:
            extra_sections[section] = values

    return KDEColorScheme(
        general=general,
        color_sets=color_sets,
        effects=effects,
        wm=wm,
        kde=kde,
        extra_sections=extra_sections,
    )


def _serialize_section(section: BaseModel) -> dict[str, Any]:
    """Serialize a section model to its KDE ``key -> scalar`` mapping."""
    return {
        key: value
        for key, value in section.model_dump(by_alias=True).items()
        if value is not None
    }


def _format_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def dump_color_scheme(scheme: KDEColorScheme, output: TextIO) -> None:
    """Write *scheme* to *output* in KDE's ``.colors`` INI format.

    The output is normalized: comments and the original key order are not
    preserved.  All sections and keys, including unknown ones, are kept.
    """

    sections: list[tuple[str, Mapping[str, Any]]] = []
    for name, effect in scheme.effects.items():
        sections.append((name, _serialize_section(effect)))
    for name, color_set in scheme.color_sets.items():
        sections.append((name, _serialize_section(color_set)))
    sections.append(("General", _serialize_section(scheme.general)))
    if scheme.kde is not None:
        sections.append(("KDE", _serialize_section(scheme.kde)))
    if scheme.wm is not None:
        sections.append(("WM", _serialize_section(scheme.wm)))
    sections.extend(scheme.extra_sections.items())

    for index, (name, values) in enumerate(sections):
        if index:
            output.write("\n")
        output.write(f"[{name}]\n")
        for key, value in values.items():
            output.write(f"{key}={_format_value(value)}\n")


_PAGE_BG = (22, 22, 22, 255)
_CARD_BG = (38, 38, 38, 255)
_CARD_BORDER = (68, 68, 68, 255)
_CARD_TITLE = (196, 196, 196, 255)
_HEADER_TEXT = (238, 238, 238, 255)
_HEADER_MUTED = (148, 148, 148, 255)

_MARGIN = 40
_CARD_COLUMNS = 3
_CARD_WIDTH = 500
_CARD_HEIGHT = 310
_CARD_GAP = 20
_CARD_RADIUS = 8
_HEADER_HEIGHT = 118
_CANVAS_WIDTH = (
    _MARGIN * 2
    + _CARD_COLUMNS * _CARD_WIDTH
    + (_CARD_COLUMNS - 1) * _CARD_GAP
)

_SANS_FONT_PATHS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
)
_MONO_FONT_PATHS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
)

_FOREGROUND_KEYS = (
    "ForegroundNormal",
    "ForegroundActive",
    "ForegroundInactive",
    "ForegroundLink",
    "ForegroundVisited",
    "ForegroundNegative",
    "ForegroundNeutral",
    "ForegroundPositive",
)
_DECORATION_KEYS = ("DecorationFocus", "DecorationHover")


@lru_cache(maxsize=None)
def _font(family: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    paths = _SANS_FONT_PATHS if family == "sans" else _MONO_FONT_PATHS
    for path in paths:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def _to_snake_case(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _rgba(color: Color) -> tuple[int, int, int, int]:
    return (
        color.red,
        color.green,
        color.blue,
        255 if color.alpha is None else color.alpha,
    )


def _luminance(color: Color) -> float:
    return (0.299 * color.red + 0.587 * color.green + 0.114 * color.blue) / 255


def _auto_text(color: Color, alpha: int = 200) -> tuple[int, int, int, int]:
    shade = 0 if _luminance(color) > 0.5 else 255
    return (shade, shade, shade, alpha)


def _auto_outline(color: Color, alpha: int = 90) -> tuple[int, int, int, int]:
    shade = 255 if _luminance(color) <= 0.5 else 0
    return (shade, shade, shade, alpha)


def _attr_color(model: BaseModel, key: str) -> Color:
    color = getattr(model, _to_snake_case(key))
    assert isinstance(color, Color)
    return color


def _card_position(index: int) -> tuple[int, int]:
    column = index % _CARD_COLUMNS
    row = index // _CARD_COLUMNS
    return (
        _MARGIN + column * (_CARD_WIDTH + _CARD_GAP),
        _HEADER_HEIGHT + row * (_CARD_HEIGHT + _CARD_GAP),
    )


def _draw_card(draw: ImageDraw.ImageDraw, x: int, y: int, section: str) -> None:
    draw.rounded_rectangle(
        (x, y, x + _CARD_WIDTH, y + _CARD_HEIGHT),
        radius=_CARD_RADIUS,
        fill=_CARD_BG,
        outline=_CARD_BORDER,
    )
    draw.text(
        (x + 14, y + 12),
        f"[{section}]",
        font=_font("mono", 11),
        fill=_CARD_TITLE,
        anchor="la",
    )


def _draw_color_set_card(
    draw: ImageDraw.ImageDraw, x: int, y: int, section: str, colors: ColorSet
) -> None:
    _draw_card(draw, x, y, section)

    left = x + 14
    top = y + 34
    width = _CARD_WIDTH - 28
    alt_height = 30
    gap = 8
    panel_height = _CARD_HEIGHT - 34 - gap - alt_height - 14

    background = colors.background_normal
    draw.rounded_rectangle(
        (left, top, left + width, top + panel_height),
        radius=4,
        fill=_rgba(background),
    )
    draw.text(
        (left + 12, top + 10),
        "BackgroundNormal",
        font=_font("mono", 9),
        fill=_auto_text(background, 165),
        anchor="la",
    )

    row_height = 18
    row_top = top + 30
    for key in _FOREGROUND_KEYS:
        middle = row_top + row_height // 2
        draw.text(
            (left + 12, middle),
            key,
            font=_font("mono", 10),
            fill=_auto_text(background, 210),
            anchor="lm",
        )
        draw.text(
            (left + 152, middle),
            "Sample text 0123",
            font=_font("sans", 12),
            fill=_rgba(_attr_color(colors, key)),
            anchor="lm",
        )
        row_top += row_height

    for key in _DECORATION_KEYS:
        middle = row_top + row_height // 2
        draw.text(
            (left + 12, middle),
            key,
            font=_font("mono", 10),
            fill=_auto_text(background, 210),
            anchor="lm",
        )
        draw.rounded_rectangle(
            (left + 152, middle - 2, left + 252, middle + 2),
            radius=2,
            fill=_rgba(_attr_color(colors, key)),
        )
        row_top += row_height

    alternate = colors.background_alternate
    alternate_top = top + panel_height + gap
    draw.rounded_rectangle(
        (left, alternate_top, left + width, alternate_top + alt_height),
        radius=4,
        fill=_rgba(alternate),
    )
    draw.text(
        (left + 12, alternate_top + alt_height // 2),
        "BackgroundAlternate",
        font=_font("mono", 9),
        fill=_auto_text(alternate, 165),
        anchor="lm",
    )
    draw.text(
        (left + 152, alternate_top + alt_height // 2),
        "ForegroundNormal",
        font=_font("sans", 11),
        fill=_rgba(colors.foreground_normal),
        anchor="lm",
    )


def _draw_wm_panel(
    draw: ImageDraw.ImageDraw,
    left: int,
    top: int,
    width: int,
    height: int,
    background_key: str,
    foreground_key: str,
    blend_key: str,
    title: str,
    background: Color,
    foreground: Color,
    blend: Color,
) -> None:
    draw.rounded_rectangle(
        (left, top, left + width, top + height),
        radius=4,
        fill=_rgba(background),
    )
    draw.text(
        (left + 12, top + 10),
        background_key,
        font=_font("mono", 9),
        fill=_auto_text(background, 165),
        anchor="la",
    )
    draw.text(
        (left + 12, top + 42),
        foreground_key,
        font=_font("mono", 10),
        fill=_auto_text(background, 210),
        anchor="lm",
    )
    draw.text(
        (left + 152, top + 42),
        title,
        font=_font("sans", 13),
        fill=_rgba(foreground),
        anchor="lm",
    )
    draw.text(
        (left + 12, top + 74),
        blend_key,
        font=_font("mono", 10),
        fill=_auto_text(background, 210),
        anchor="lm",
    )
    draw.rounded_rectangle(
        (left + 152, top + 68, left + 242, top + 78),
        radius=2,
        fill=_rgba(blend),
        outline=_auto_outline(blend),
        width=1,
    )


def _draw_wm_card(
    draw: ImageDraw.ImageDraw, x: int, y: int, wm: WindowManagerColors
) -> None:
    _draw_card(draw, x, y, "WM")
    left = x + 14
    top = y + 34
    width = _CARD_WIDTH - 28
    panel_height = 126

    _draw_wm_panel(
        draw,
        left,
        top,
        width,
        panel_height,
        "activeBackground",
        "activeForeground",
        "activeBlend",
        "Active window",
        wm.active_background,
        wm.active_foreground,
        wm.active_blend,
    )
    _draw_wm_panel(
        draw,
        left,
        top + panel_height + 10,
        width,
        panel_height,
        "inactiveBackground",
        "inactiveForeground",
        "inactiveBlend",
        "Inactive window",
        wm.inactive_background,
        wm.inactive_foreground,
        wm.inactive_blend,
    )


def _draw_swatch_card(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    section: str,
    key: str,
    color: Color,
) -> None:
    _draw_card(draw, x, y, section)
    left = x + 14
    top = y + 34
    width = _CARD_WIDTH - 28
    height = _CARD_HEIGHT - 34 - 14
    draw.rounded_rectangle(
        (left, top, left + width, top + height),
        radius=4,
        fill=_rgba(color),
    )
    draw.text(
        (left + 12, top + 10),
        key,
        font=_font("mono", 9),
        fill=_auto_text(color, 165),
        anchor="la",
    )


def _try_color(value: object) -> Color | None:
    if isinstance(value, Color):
        return value
    if isinstance(value, str):
        try:
            return Color.parse(value)
        except ValueError:
            return None
    return None


def _extra_colors(scheme: KDEColorScheme) -> list[tuple[str, str, Color]]:
    """Color-like entries we do not model explicitly, so nothing is missed."""
    entries: list[tuple[str, str, Color]] = []

    def add_from(model: BaseModel, section: str) -> None:
        for key, value in (model.model_extra or {}).items():
            color = _try_color(value)
            if color is not None:
                entries.append((section, key, color))

    for section, color_set in scheme.color_sets.items():
        add_from(color_set, section)
    for section, effect in scheme.effects.items():
        add_from(effect, section)
    if scheme.wm is not None:
        add_from(scheme.wm, "WM")
    add_from(scheme.general, "General")
    if scheme.kde is not None:
        add_from(scheme.kde, "KDE")
    for section, values in scheme.extra_sections.items():
        for key, value in values.items():
            color = _try_color(value)
            if color is not None:
                entries.append((section, key, color))
    return entries


def _draw_header(draw: ImageDraw.ImageDraw, scheme: KDEColorScheme) -> None:
    name = scheme.general.name or scheme.general.color_scheme or "KDE color scheme"
    draw.text(
        (_MARGIN, 28),
        name,
        font=_font("sans", 25),
        fill=_HEADER_TEXT,
        anchor="la",
    )

    subtitle = "KDE color scheme preview"
    if scheme.general.color_scheme:
        subtitle = f"ColorScheme={scheme.general.color_scheme}  ·  {subtitle}"
    draw.text(
        (_MARGIN, 64),
        subtitle,
        font=_font("mono", 10),
        fill=_HEADER_MUTED,
        anchor="la",
    )
    draw.text(
        (_MARGIN, 84),
        "Labels are the exact keys in the .colors file; color samples use the matching value.",
        font=_font("sans", 10),
        fill=_HEADER_MUTED,
        anchor="la",
    )

    counts = f"{len(scheme.color_sets)} color sets  ·  {len(scheme.effects)} effects"
    if scheme.wm is not None:
        counts += "  ·  WM"
    draw.text(
        (_CANVAS_WIDTH - _MARGIN, 64),
        counts,
        font=_font("mono", 10),
        fill=_HEADER_MUTED,
        anchor="ra",
    )
    draw.line(
        (_MARGIN, _HEADER_HEIGHT - 10, _CANVAS_WIDTH - _MARGIN, _HEADER_HEIGHT - 10),
        fill=_CARD_BORDER,
        width=1,
    )


def render_color_scheme(scheme: KDEColorScheme) -> Image.Image:
    """Render *scheme* to an RGBA image for visual inspection."""

    extras = _extra_colors(scheme)
    card_count = (
        len(scheme.color_sets)
        + (1 if scheme.wm is not None else 0)
        + len(scheme.effects)
        + (1 if scheme.general.accent_color is not None else 0)
    )
    rows = (card_count + _CARD_COLUMNS - 1) // _CARD_COLUMNS
    grid_height = rows * _CARD_HEIGHT + max(0, rows - 1) * _CARD_GAP
    extras_height = 48 + len(extras) * 30 if extras else 0
    height = _HEADER_HEIGHT + grid_height + extras_height + _MARGIN

    image = Image.new("RGBA", (_CANVAS_WIDTH, height), _PAGE_BG)
    draw = ImageDraw.Draw(image, "RGBA")
    _draw_header(draw, scheme)

    card_index = 0
    for section, colors in scheme.color_sets.items():
        _draw_color_set_card(draw, *_card_position(card_index), section, colors)
        card_index += 1
    if scheme.wm is not None:
        _draw_wm_card(draw, *_card_position(card_index), scheme.wm)
        card_index += 1
    for section, effect in scheme.effects.items():
        _draw_swatch_card(
            draw,
            *_card_position(card_index),
            section,
            "Color",
            effect.color,
        )
        card_index += 1
    if scheme.general.accent_color is not None:
        _draw_swatch_card(
            draw,
            *_card_position(card_index),
            "General",
            "AccentColor",
            scheme.general.accent_color,
        )
        card_index += 1

    if extras:
        extra_top = _HEADER_HEIGHT + grid_height + 20
        draw.text(
            (_MARGIN, extra_top),
            "Other color entries",
            font=_font("mono", 11),
            fill=_CARD_TITLE,
            anchor="la",
        )
        extra_top += 28
        for section, key, color in extras:
            draw.rounded_rectangle(
                (_MARGIN, extra_top, _CANVAS_WIDTH - _MARGIN, extra_top + 26),
                radius=4,
                fill=_rgba(color),
            )
            draw.text(
                (_MARGIN + 12, extra_top + 13),
                f"[{section}] {key}",
                font=_font("mono", 9),
                fill=_auto_text(color, 210),
                anchor="lm",
            )
            extra_top += 30

    return image


def save_color_scheme_visualization(
    scheme: KDEColorScheme, output: BinaryIO
) -> None:
    """Write a PNG visualization of *scheme* to the binary stream *output*."""

    render_color_scheme(scheme).convert("RGB").save(output, format="PNG")
