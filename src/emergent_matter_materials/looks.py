"""How a material looks: the color and surface a viewer or a film draws a part with.

Whoever shows a design reads this, a 3D viewer above all. No solver does. So a
look is no property group of ``Material`` but an entry in a table of its own,
``LOOKS``, by the material's name:

- A name needs no catalog entry to have a look. Designs name materials that the
  catalog holds nothing for yet, and their parts are drawn too.
- The Tier 1 rule for physical values stays untouched. Hardly any material has
  a color that was measured on itself, and nobody measures a part's gloss for
  drawing. A look may therefore hold chosen values, and says which they are.

``LOOKS`` starts with the looks this catalog vouches for: measured colors, and
nothing chosen (``tests/test_looks.py``). A downstream catalog adds its own with
``register_look``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, get_args

from emergent_matter_materials.accessors import _ALIASES
from emergent_matter_materials.property_value import (
    _VALID_CONFIDENCE_LEVELS,
    ConfidenceLevel,
)

Finish = Literal["drawn", "machined", "rolled", "sintered"]

#: Runtime counterpart of `Finish`.
_VALID_FINISHES: frozenset[str] = frozenset(get_args(Finish))

#: Confidence levels of a color that was not measured, on this material or at all.
_NOT_MEASURED: frozenset[str] = frozenset({"derived", "estimated", "placeholder", "unspecified"})


@dataclass(frozen=True)
class Look:
    """What to draw a part of one material with, in the metallic-roughness model
    that glTF, three.js, and Blender's Principled BSDF share.

    ``color`` is linear sRGB (Rec. 709 primaries, D65 white): a metal's
    reflectance at normal incidence, or the diffuse color of anything else.
    The source, condition, confidence, and notes are the color's.
    """

    color: tuple[float, float, float]
    b_metal: bool
    s_source: str
    s_confidence: ConfidenceLevel
    s_condition: str = ""
    s_notes: str = ""
    # How a part was worked, which its material doesn't tell: None leaves it to whoever draws.
    d_roughness: float | None = None  # 0 is a mirror, 1 matt; GGX's alpha is its square
    s_finish: Finish | None = None
    s_chosen: str = ""  # which of these values nobody measured, and why they are what they are

    def __post_init__(self) -> None:
        if len(self.color) != 3 or not all(0.0 <= channel <= 1.0 for channel in self.color):
            raise ValueError(f"Look.color must be three values from 0 to 1, got {self.color!r}")
        if self.d_roughness is not None and not 0.0 <= self.d_roughness <= 1.0:
            raise ValueError(f"Look.d_roughness must be from 0 to 1, got {self.d_roughness!r}")
        if self.s_finish is not None and self.s_finish not in _VALID_FINISHES:
            raise ValueError(
                f"Look.s_finish must be one of {sorted(_VALID_FINISHES)}, got {self.s_finish!r}"
            )
        if self.s_confidence not in _VALID_CONFIDENCE_LEVELS:
            raise ValueError(
                f"Look.s_confidence must be one of {sorted(_VALID_CONFIDENCE_LEVELS)}, "
                f"got {self.s_confidence!r}"
            )
        if not self.s_source:
            raise ValueError("Look.s_source cannot be empty")
        b_chosen = (
            self.d_roughness is not None
            or self.s_finish is not None
            or self.s_confidence in _NOT_MEASURED
        )
        if b_chosen and not self.s_chosen:
            raise ValueError(
                "Look.s_chosen must say what of the look nobody measured: a gloss, a finish, "
                "or a color that is not this material's own"
            )


#: The looks by material name: a catalog id, or any other name that designs use.
LOOKS: dict[str, Look] = {
    "pure_copper": Look(
        color=(0.971, 0.610, 0.452),
        b_metal=True,
        s_source=(
            "M. R. Querry, Optical constants, Contractor Report CRDC-CR-85034 (1985), "
            "n and k as tabulated in the refractiveindex.info database (Cu, Querry 1985)"
        ),
        s_confidence="measured",
        s_condition="Cu ingot",
        s_notes=(
            "Reflectance at normal incidence from n and k, weighted over 360 to 830 nm by the "
            "CIE 1931 2 degree observer under illuminant D65. The ingot is used because parts "
            "are bulk metal. Published films differ: Johnson and Christy 1972 gives "
            "(0.932, 0.623, 0.522) the same way."
        ),
    ),
}


def get_look(s_material: str) -> Look | None:
    """How a material looks, by its id, an alias, or another name in ``LOOKS``.

    None where no look is known: whoever draws then uses a default of their own.
    """
    return LOOKS.get(_ALIASES.get(s_material, s_material))


def register_look(s_material: str, look: Look) -> None:
    """Add a look, or put a better one in the place of one that is there.

    The name needs no catalog entry. An alias is resolved first, so that a look
    registered under it is the one ``get_look`` finds.
    """
    LOOKS[_ALIASES.get(s_material, s_material)] = look


__all__ = [
    "LOOKS",
    "Finish",
    "Look",
    "get_look",
    "register_look",
]
