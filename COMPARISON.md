# SG2 and SG3 — matched geometry, resource and control comparison

This document compares the two graph geometries implemented in RFT-QPU-Sierpinski. It is not a ranking of commercial quantum processors or physical hardware platforms. Both alternatives use the same proposed dual-rail superconducting-transmon embodiment and the same ideal SU(2) spinor Hamiltonian.

## 1. What is being compared?

- **SG2:** a two-dimensional triangular Sierpiński gasket.
- **SG3:** a three-dimensional tetrahedral Sierpiński gasket.

They are peer geometry alternatives. Refinement level m means the same recursion depth within each graph family, not the same graph size or the same device resource count.

## 2. Matched-level numerical data

| Level | SG2 sites | SG3 sites | SG2 modes | SG3 modes | SG2 gap / J | SG3 gap / J | SG2 local g_eff | SG3 local g_eff |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 10 | 12 | 20 | 1.393713 | 2.082550 | 0.177043 | 0.108721 |
| 2 | 15 | 34 | 30 | 68 | 0.397335 | 0.521032 | 0.079709 | 0.036536 |
| 3 | 42 | 130 | 84 | 260 | 0.088608 | 0.100473 | 0.034749 | 0.011666 |
| 4 | 123 | 514 | 246 | 1,028 | 0.015864 | 0.016785 | 0.017990 | 0.004223 |
| 5 | 366 | 2,050 | 732 | 4,100 | 0.002986 | 0.003028 | 0.015085 | 0.001909 |

![Ideal spectral gaps for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_gap_comparison.svg)

![Best local projected controls for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_local_control_comparison.svg)

![Proposed data-mode resources for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_resource_scaling.svg)

The SG3/SG2 gap ratio decreases from 1.494 at level 1 to 1.014 at level 5. The SG3/SG2 best-local-control ratio decreases from 0.614 to 0.127. At level 5 SG3 requires 4,100 proposed modes, about 5.60 times the 732 modes of SG2, while the ideal gaps are nearly equal.

The correct conclusion is a finite-model trade-off among spectral separation, projected local control and resource growth. The numbers do not establish that either geometry is universally superior.

## 3. Level-1 mappings

| Quantity | SG2 | SG3 |
|---|---:|---:|
| Cells | 3 triangles | 4 tetrahedra |
| Sites | 6 | 10 |
| Edges | 9 | 24 |
| Selected transport axes | X, Y, Z | X, Y, Z, X |
| Proposed data modes | 12 | 20 |
| Non-zero effective exchange matrix elements | 22 | 54 |
| Ideal leakage gap / J | 1.393713 | 2.082550 |
| Best local projected-control scale | 0.177043 | 0.108721 |

The exchange-element count is the number of non-zero Hamiltonian matrix elements in the proposed mapping. It is not a count of packaged tunable couplers, control wires or foundry-ready physical components.

## 4. Two-cell static interaction

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Modes per cell | 12 | 20 |
| Modes in two cells | 24 | 40 |
| Projected interaction coefficient / chi | 0.00783608327 | 0.00295507982 |
| Canonical ideal ZZ phase-π/4 time at chi/(2pi) = 10 MHz | 1.595 μs | 4.230 μs |
| Historical helper value, legacy only | 6.381 μs | 16.920 μs |

The canonical phase-π/4 time follows the definition recorded in the JSON result. The historical helper value is four times larger. Both values are static product-subspace projections at an assumed coupling scale, not pulse schedules or measured two-cell gates.

![Two-cell static projection comparison](engineering/physical_prototype/design/sg2_sg3_two_cell_comparison.svg)

## 5. Circuit and control constraints

| Constraint | SG2 | SG3 |
|---|---|---|
| Resonant complex links | Selected Z link unresolved | Selected Z and second X links unresolved |
| First-order screen | 73 primary, 653 conditional warnings | 2,156 primary, 16,580 total warnings |
| Exploratory frequency-frame search | Not cleared | 135 primary, 3,452 total; zero minimum primary margin |
| Simultaneous schedule | Not cleared | Not cleared |

The warning counts are produced by different channel networks and should not be treated as normalized hardware-quality metrics. They identify resonance candidates, not transition probabilities or measured error rates.

## 6. Evidence that is currently missing

Neither geometry has a fabricated or measured device in this repository. The following evidence is not yet available as qualified device data:

- layout-extracted capacitances, Josephson parameters and parasitics;
- independent EM and circuit-QED review;
- measured complex coupler amplitudes and phases;
- measured T1/T2, thermal population and leakage;
- measured flux-line transfer, pump phase noise, delay, distortion and channel crosstalk;
- full open-system driven-tile simulations validated against measurements;
- simultaneous two-cell gate process data, leakage and repeatability.

The Stage 11B circuit study is a three-mode A–coupler–B closed-system calculation, not a full 12-mode SG2 or 20-mode SG3 tile model. Its projected process overlaps are not measured gate fidelities.

## 7. Design decision

The next credible milestone is a level-1 physical demonstrator, selected on the basis of realizable complex links, a cleared multitone schedule, calibration overhead and layout-extracted circuit constraints. Increasing graph refinement before these conditions are met would increase resource counts without proving a practical logical advantage.

See [Architecture](docs/ARCHITECTURE.md), [Validation plan](docs/VALIDATION_PLAN.md), [Disclosure boundary](docs/DISCLOSURE_BOUNDARY.md) and the [Risk register](engineering/physical_prototype/docs/RISK_REGISTER.md).
