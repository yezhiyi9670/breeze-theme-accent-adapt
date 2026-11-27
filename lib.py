"""Read and write KDE color schemes (``.colors`` files).

KDE stores color schemes as KConfig INI files.  This module models the parts
that matter when recoloring a scheme -- the ``[Colors:*]`` role sets, the
window-manager colors, and the color-effect parameters -- while keeping any
sections it does not know about intact.
"""

from __future__ import annotations

import configparser
import re
from collections.abc import Mapping
from typing import Any, BinaryIO, TextIO, TypeVar

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    ValidationError,
    model_serializer,
    model_validator,
)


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

    def __str__(self) -> str:
        return self.to_kde()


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

def save_color_scheme_visualization(scheme: KDEColorScheme, output: BinaryIO) -> None:
    raise NotImplementedError('TODO')
