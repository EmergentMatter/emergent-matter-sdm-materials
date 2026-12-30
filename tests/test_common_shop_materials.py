"""Pins the common shop materials to their sources: sheet and spring steel, bearing steel,
fastener steel, free-cutting brass, nylon 6/6, FR-4, pressed iron powder, an adhesive and an epoxy.

The table holds every stored value as the number that its source prints, times the conversion to
SI, read from the documents named in ``s_source`` on the day named there. Of a printed range that is
its lower end.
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
        "E": 1400 * MPA,
        "nu": 0.43,
        "sigma_y": 55 * MPA,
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
    "somaloy_700_3p": {
        "rho": 7.57e3,
        "E": 190e3 * MPA,
        "nu": 0.23,
        "sigma_y": 65 * MPA,
        "UTS": 65 * MPA,
        "sigma_flex": 125 * MPA,
        "sigma_c": 550 * MPA,
        "resistivity": 200e-6,
        "mu_r": 850.0,
        "H_c": 217.0,
        "core_loss": 10.0,
        "k_thermal": 25.0,
        "CTE": 11e-6,
    },
    "araldite_ly_5052": {
        "E": 3000 * MPA,
        "nu": 0.35,
        "UTS": 84 * MPA,
        "sigma_flex": 116 * MPA,
        "CTE": 71e-6,
        "T_g": 114,
    },
    "loctite_aa_326": {
        "E": 300 * MPA,
        "resistivity": 2e13 * 1e-2,
        "epsilon_r": 5.6,
        "E_dielectric": 30e6,
        "k_thermal": 0.1,
        "CTE": 80e-6,
    },
}

#: Somaloy 700 3P's magnetising curve as its sheet prints it: H in A/m, B in T.
PRINTED_CURVE = [
    (0, 0.00),
    (57, 0.02),
    (96, 0.05),
    (159, 0.11),
    (218, 0.18),
    (449, 0.48),
    (624, 0.64),
    (929, 0.85),
    (1466, 1.06),
    (2471, 1.25),
    (5041, 1.45),
    (11450, 1.65),
    (25469, 1.85),
    (49777, 2.01),
    (74777, 2.09),
    (99777, 2.15),
    (124777, 2.20),
    (149777, 2.25),
    (189777, 2.32),
    (229777, 2.38),
    (279777, 2.46),
    (304777, 2.50),
]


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
        ("Loctite_326", "loctite_aa_326"),
    ],
)
def test_trade_name_resolves(s_alias, s_id):
    assert get_material(s_alias).s_id == s_id


def test_powder_curve_is_the_table_its_sheet_prints():
    curve = get_material("somaloy_700_3p").electromagnetic.bh_curve
    printed_h, printed_b = zip(*PRINTED_CURVE, strict=True)
    assert curve.d_H_table_A_m == pytest.approx(printed_h, rel=1e-9)
    assert curve.d_B_table_T == pytest.approx(printed_b, rel=1e-9)


@pytest.mark.parametrize("s_id", ["steel_a1008_cs", "loctite_aa_326"])
def test_entry_without_a_strength_to_design_by_offers_no_allowable(s_id):
    assert get_material(s_id).structural.s_strength_basis == "unknown"


def test_adhesive_names_what_a_joint_holds():
    notes = get_material("loctite_aa_326").structural.youngs_modulus.s_notes
    assert "24 N/mm^2 in tension" in notes
    assert "15.2 N/mm^2 in lap shear" in notes


def test_nylon_is_stored_as_a_part_in_room_air_and_names_its_dry_values():
    structural = get_material("nylon66_unfilled").structural
    for value, dry in (
        (structural.youngs_modulus, "3100 MPa dry"),
        (structural.poisson_ratio, "0.37 dry"),
        (structural.yield_stress, "82 MPa dry"),
    ):
        assert "conditioned" in value.s_condition
        assert dry in value.s_notes


@pytest.mark.parametrize(
    ("s_id", "s_property", "s_kept"),
    [
        ("araldite_ly_5052", "rho", "1.096 for the liquid mix"),
        ("loctite_aa_326", "rho", "uncured adhesive alone, 1.05"),
        ("somaloy_700_3p", "B_sat", "polarization mu_0 M of 2.113 T"),
    ],
    ids=["epoxy-density", "adhesive-density", "powder-saturation"],
)
def test_what_a_sheet_prints_of_another_state_stays_in_the_notes(s_id, s_property, s_kept):
    """Neither a liquid's density nor a curve's last row is what the property asks for."""
    with pytest.raises(ValueError, match="is None"):
        get(s_id, s_property)
    material = get_material(s_id)
    notes = (material.structural.youngs_modulus.s_notes or "") + (
        material.electromagnetic.bh_curve.s_notes
        if material.electromagnetic and material.electromagnetic.bh_curve
        else ""
    )
    assert s_kept in notes
