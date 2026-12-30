# Changelog

High-level, newest-first. `__version__` (package) and `__catalog_version__`
(data) move in lockstep and are CI-enforced equal (see
`tests/test_catalog_versioning.py`).

<!-- towncrier release notes start -->

## 1.2.0 (2026-12-30)

### Minor

- `get_look(name)` says how a material is drawn: its color, whether it is a metal, and any gloss and finish. Copper's measured color is the first entry, and `register_look` adds others.

### Patch

- M19 silicon steel has a resistivity of 50 micro-ohm-cm, as printed for it, where it had 48. The thermal expansion of M19 and M270-35A and the 200 C limit of M19 are gone, since the data sheet that they named does not print them.

## 1.1.1 (2026-11-22)

### Patch

- Correct the polymers catalogue docstring, which listed petg_fdm as awaiting a source when petg_3dprint replaced it.

## 1.1.0 (2026-10-19)

### Minor

- A material can now be derived from a catalog entry under a new id, inheriting its data without copying and recording every override with a reason.
- Materials can now carry temperature-dependent property tables and plastic flow curves, with a source on every point, plus solidus, liquidus, latent heat of fusion, and stress-relaxation temperature.

## 1.0.0 (2026-10-02)

### Major

- Open Source Launch
