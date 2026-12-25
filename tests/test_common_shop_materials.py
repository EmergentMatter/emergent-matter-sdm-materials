"""Pins the common shop materials to their sources: sheet and spring steel, bearing steel,
fastener steel, free-cutting brass, nylon 6/6 and FR-4.

The table holds every stored value as the number that its source prints, times the conversion to
SI, read from the documents named in ``s_source`` on 2026-12-25.
"""

from __future__ import annotations

import pytest

from emergent_matter_materials import get, get_material
from emergent_matter_materials.accessors import _PROPERTY_MAP

ROUNDING = 2e-3  # converted values are stored to three or four figures
MPA = 1e6
KSI = 6.894757e6
LB_PER_IN3 = 0.45359237 / 0.0254**3
PER_F = 1.8
IACS = 1.7241e-8  # Ohm*m at 100 %

PRINTED = {
    "steel_a1008_cs": {
        "rho": 7.87e3,
        "E": 200e3 * MPA,
        "resistivity": 0.142e-6,
        "c_p": 481.0,
        "CTE": 12.4e-6,
    },
    "steel_1075": {"rho": 7.85e3, "E": 210e3 * MPA},
    "steel_52100": {"rho": 0.2830 * LB_PER_IN3, "E": 29.0e3 * KSI, "CTE": 6.90e-6 * PER_F},
    "alloy_steel_class_12_9": {
        "rho": 7.84e3,
        "E": 30e3 * KSI,
        "sigma_y": 1100 * MPA,
        "UTS": 1220 * MPA,
    },
    "c36000_free_cutting_brass": {
        "rho": 0.307 * LB_PER_IN3,
        "E": 14000 * KSI,
        "resistivity": IACS / 0.26,
        "k_thermal": 67 * 1.7307,
        "c_p": 0.09 * 4186.8,
        "CTE": 11.4e-6 * PER_F,
        "T_melt": (1650 - 32) / 1.8,
    },
    "nylon66_unfilled": {
        "rho": 1140.0,
        "E": 3100 * MPA,
        "nu": 0.37,
        "sigma_y": 82 * MPA,
        "resistivity": 1e12,
        "epsilon_r": 3.5,
        "E_dielectric": 32e6,
        "k_thermal": 0.24,
        "c_p": 1680.0,
        "CTE": 100e-6,
        "T_g": 70.0,
        "T_melt": 262.0,
    },
    "fr4_laminate": {
        "rho": 1.90e3,
        "UTS": 440 * MPA,
        "sigma_flex": 540 * MPA,
        "sigma_c": 580 * MPA,
        "epsilon_r": 5.0,
        "E_dielectric": 16e6,
        "T_max": 130.0,
    },
}


@pytest.mark.parametrize(
    ("s_id", "s_property", "d_printed"),
    [(s_id, s_property, d) for s_id, row in PRINTED.items() for s_property, d in row.items()],
)
def test_value_is_the_one_its_source_prints(s_id, s_property, d_printed):
    assert get(s_id, s_property) == pytest.approx(d_printed, rel=ROUNDING)


@pytest.mark.parametrize("s_id", PRINTED)
def test_no_value_is_stored_that_the_table_does_not_hold(s_id):
    material = get_material(s_id)
    stored = {
        (s_group, s_field)
        for s_group, s_field in _PROPERTY_MAP.values()
        if getattr(getattr(material, s_group), s_field, None) is not None
    }
    assert stored == {_PROPERTY_MAP[s_property] for s_property in PRINTED[s_id]}


@pytest.mark.parametrize(
    ("s_alias", "s_id"),
    [
        ("A1008_CS", "steel_a1008_cs"),
        ("Steel_1075", "steel_1075"),
        ("C75S", "steel_1075"),
        ("Steel_52100", "steel_52100"),
        ("C36000", "c36000_free_cutting_brass"),
        ("Zytel_101L", "nylon66_unfilled"),
        ("FR4", "fr4_laminate"),
    ],
)
def test_trade_name_resolves(s_alias, s_id):
    assert get_material(s_alias).s_id == s_id


def test_sheet_without_a_minimum_strength_offers_no_allowable():
    assert get_material("steel_a1008_cs").structural.s_strength_basis == "unknown"


def test_dry_values_of_nylon_name_the_conditioned_ones():
    structural = get_material("nylon66_unfilled").structural
    assert "1400 MPa conditioned" in structural.youngs_modulus.s_notes
    assert "55 MPa conditioned" in structural.yield_stress.s_notes
