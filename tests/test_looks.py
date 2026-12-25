"""Every look in the table is a measured color with nothing chosen, and what a
look of any other kind chooses is said.

A viewer finds a look by the names that designs use, which are not all catalog
ids, and a downstream catalog adds its own.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

from emergent_matter_materials import LOOKS, MATERIALS, Look, get_look, register_look
from emergent_matter_materials.property_value import _TIER_1_CONFIDENCE


def _look(**overrides: Any) -> Look:
    fields = {
        "color": (0.5, 0.5, 0.5),
        "b_metal": True,
        "s_source": "a lab report",
        "s_confidence": "measured",
    }
    return Look(**{**fields, **overrides})


def test_gate_every_look_here_is_a_measured_color_with_nothing_chosen():
    assert LOOKS
    for s_name, look in LOOKS.items():
        assert s_name in MATERIALS
        assert look.s_confidence in _TIER_1_CONFIDENCE
        assert (look.d_roughness, look.s_finish, look.s_chosen) == (None, None, "")


def test_a_look_is_found_by_id_and_by_alias():
    assert get_look("pure_copper") is get_look("Cu") is LOOKS["pure_copper"]


def test_a_name_without_a_look_has_none():
    assert get_look("peek_unfilled") is None
    assert get_look("no such material") is None


def test_a_downstream_catalog_adds_looks_and_replaces_one(monkeypatch):
    monkeypatch.setattr("emergent_matter_materials.looks.LOOKS", dict(LOOKS))
    ours = _look(d_roughness=0.4, s_finish="rolled", s_chosen="gloss and finish: bar stock's")
    register_look("our_bar_stock", ours)  # no catalog entry of that name
    register_look("Cu", ours)
    assert "our_bar_stock" not in MATERIALS
    assert get_look("our_bar_stock") is get_look("pure_copper") is ours


@pytest.mark.parametrize(
    ("overrides", "match"),
    [
        ({"color": (0.5, 0.5)}, "three values"),
        ({"color": (0.5, 0.5, 1.2)}, "from 0 to 1"),
        ({"d_roughness": 1.5, "s_chosen": "gloss"}, "d_roughness"),
        ({"s_finish": "shiny", "s_chosen": "finish"}, "s_finish"),
        ({"s_confidence": "sure"}, "s_confidence"),
        ({"s_source": ""}, "s_source"),
        ({"d_roughness": 0.4}, "s_chosen"),
        ({"s_finish": "drawn"}, "s_chosen"),
        ({"s_confidence": "estimated"}, "s_chosen"),
    ],
    ids=lambda value: "" if isinstance(value, str) else "-".join(value),
)
def test_a_look_that_cannot_be_or_hides_a_choice_is_refused(overrides, match):
    with pytest.raises(ValueError, match=match):
        _look(**overrides)


#: n and k of a copper ingot every 10 nm from 360 nm (Querry 1985, refractiveindex.info, CC0 1.0).
COPPER_N = (
    1.316, 1.297, 1.279, 1.263, 1.247, 1.229, 1.212, 1.196, 1.180, 1.167, 1.155, 1.142,
    1.126, 1.110, 1.093, 1.073, 1.046, 1.002, 0.930, 0.825, 0.696, 0.565, 0.454, 0.376,
    0.334, 0.317, 0.314, 0.317, 0.321, 0.326, 0.329, 0.332, 0.335, 0.339, 0.343, 0.347,
    0.350, 0.354, 0.357, 0.360, 0.363, 0.367, 0.371, 0.377, 0.383, 0.390, 0.397, 0.403,
)  # fmt: skip
COPPER_K = (
    1.637, 1.683, 1.728, 1.773, 1.818, 1.862, 1.907, 1.952, 1.998, 2.042, 2.083, 2.119,
    2.154, 2.186, 2.215, 2.235, 2.244, 2.242, 2.238, 2.248, 2.293, 2.382, 2.510, 2.661,
    2.815, 2.957, 3.083, 3.197, 3.302, 3.400, 3.492, 3.583, 3.671, 3.757, 3.841, 3.923,
    4.004, 4.084, 4.162, 4.240, 4.318, 4.396, 4.474, 4.550, 4.626, 4.699, 4.772, 4.843,
)  # fmt: skip
COLOR_TOL = 0.015  # formulas below stand in for the CIE's tables: 0.011 off in red, less elsewhere


def _lobe(nm: float, peak: float, below: float, above: float) -> float:
    return math.exp(-0.5 * ((nm - peak) * (below if nm < peak else above)) ** 2)


def _observer(nm: float) -> tuple[float, float, float]:
    """The CIE 1931 color matching functions as Wyman, Sloan, and Shirley (2013) fit them."""
    return (
        0.362 * _lobe(nm, 442.0, 0.0624, 0.0374)
        + 1.056 * _lobe(nm, 599.8, 0.0264, 0.0323)
        - 0.065 * _lobe(nm, 501.1, 0.0490, 0.0382),
        0.821 * _lobe(nm, 568.8, 0.0213, 0.0247) + 0.286 * _lobe(nm, 530.9, 0.0613, 0.0322),
        1.217 * _lobe(nm, 437.0, 0.0845, 0.0278) + 0.681 * _lobe(nm, 459.0, 0.0385, 0.0725),
    )


def test_coppers_color_is_what_its_optical_constants_give():
    light, seen = [0.0] * 3, [0.0] * 3
    for i, (n, k) in enumerate(zip(COPPER_N, COPPER_K, strict=True)):
        nm = 360.0 + 10.0 * i
        reflectance = ((n - 1) ** 2 + k**2) / ((n + 1) ** 2 + k**2)
        daylight = nm**-5 / math.expm1(1.4388e7 / (nm * 6504.0))  # a black body for D65
        for axis, weight in enumerate(_observer(nm)):
            light[axis] += daylight * weight
            seen[axis] += daylight * weight * reflectance
    # XYZ of the metal, scaled so that a perfect mirror is sRGB's white, to linear sRGB.
    x, y, z = (
        s / w * white for s, w, white in zip(seen, light, (0.95046, 1.0, 1.08906), strict=True)
    )
    color = (
        3.24045 * x - 1.53714 * y - 0.49853 * z,
        -0.96927 * x + 1.87601 * y + 0.04156 * z,
        0.05564 * x - 0.20403 * y + 1.05723 * z,
    )
    assert color == pytest.approx(LOOKS["pure_copper"].color, abs=COLOR_TOL)
