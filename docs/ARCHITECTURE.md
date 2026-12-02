# RFT-QPU-Sierpinski — shared architecture and two geometry alternatives

## Status and scope

The repository studies two peer embodiments of the same SU(2) spinor-network concept:

- **SG2 (2D):** the Sierpiński triangle, the established QPU baseline.
- **SG3 (3D):** the Sierpiński tetrahedron, a parallel alternative with its own graph, spectrum, controls, hardware export, figures and engineering report.

The geometry determines connectivity, selected links, resource counts, spectral gaps, local-control scales and circuit constraints. Both models use the same single-excitation Hamiltonian and link-orientation convention.

## 1. Shared mathematical substrate

For a finite graph \(G=(V,E)\), each site carries a two-component internal degree of freedom:
\[
H=D\otimes I_2-\sum_{(a,b)\in E}
\left(|a\rangle\langle b|\otimes U_{ab}
+|b\rangle\langle a|\otimes U_{ab}^{\dagger}\right),
\]
where
\[
U_{ab}=\exp\!\left(-i\frac{\theta}{2}
\boldsymbol n_{ab}\cdot\boldsymbol\sigma\right),\quad
\theta=\pi/2,\quad
\boldsymbol n_{ab}\in\{\hat x,\hat y,\hat z\}.
\]
The candidate logical degree of freedom is the lowest two-dimensional Kramers subspace of the ideal SU(2)-invariant Hamiltonian. Projected-control coefficients are ideal model outputs, not measured Rabi rates.

**Orientation convention:** the QPU source stores each transport matrix in the canonical sorted-vertex-index direction, (min(a,b), max(a,b)); the reverse Hamiltonian block uses the adjoint. SG3 follows the same convention. It is distinct from cell-oriented conventions in some theorem-level graph calculations.

## 2. Geometry A — 2D Sierpiński gasket (SG2)

The level-1 triangular gasket has three elementary triangular cells, six sites and nine edges. One selected edge per face carries X, Y or Z transport. Every site maps to two data modes.

![SG2 level-1 transmon topology](assets/level1-transmon-topology.svg)

| Level-1 quantity | SG2 |
|---|---:|
| Cells | 3 triangles |
| Sites / edges | 6 / 9 |
| Selected links | X, Y, Z |
| Dual-rail modes | 12 |
| Effective exchange elements | 22 |
| Ideal gap / J | 1.3937126931 |
| Best local g_eff | 0.1770433085 at vertex 5 |

The established SG2 frequency screen has 73 primary and 653 total conditional warnings; simultaneous operation is not cleared. The resonant complex Z channel remains an engineering blocker. Detailed mapping and results: [SG2 physical realization](../engineering/physical_prototype/docs/PHYSICAL_REALIZATION.md) and [SG2 result summary](../engineering/physical_prototype/results/RESULT_SUMMARY.md).

## 3. Geometry B — 3D Sierpiński tetrahedron (SG3)

At each refinement, a tetrahedral cell is replaced by four half-scale tetrahedral copies. At level m,
\[
N_{\rm cell}=4^m,\qquad
N_{\rm edge}=6\,4^m,\qquad
N_{\rm vertex}=\frac{4^{m+1}+4}{2}.
\]

![SG3 level-1 tetrahedral topology](../engineering/physical_prototype/design/sg3_level1_topology.svg)

| Level-1 quantity | SG3 |
|---|---:|
| Cells | 4 tetrahedra |
| Sites / edges | 10 / 24 |
| Selected links | X, Y, Z, X |
| Dual-rail modes | 20 |
| Effective exchange elements | 54 |
| Ideal gap / J | 2.0825500821 |
| Best local g_eff | 0.1087212918 at vertex 9 |

The 54 elements are non-zero effective Hamiltonian matrix elements, not a physical packaged-coupler count. The degree-only level-1 plan leaves the selected Z link and second X link resonant; both require complex amplitudes. See [SG3 architecture](../engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md) and [SG3 numerical report](../engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md).

## 4. Matched-level comparison

| Level | SG2 sites | SG3 sites | SG2 modes | SG3 modes | SG2 gap/J | SG3 gap/J | SG2 g_eff | SG3 g_eff |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 10 | 12 | 20 | 1.3937126931 | 2.0825500821 | 0.1770433085 | 0.1087212918 |
| 2 | 15 | 34 | 30 | 68 | 0.3973349701 | 0.5210315908 | 0.0797085507 | 0.0365360342 |
| 3 | 42 | 130 | 84 | 260 | 0.0886078756 | 0.1004733900 | 0.0347493573 | 0.0116657024 |
| 4 | 123 | 514 | 246 | 1,028 | 0.0158635913 | 0.0167850723 | 0.0179900178 | 0.0042229050 |
| 5 | 366 | 2,050 | 732 | 4,100 | 0.0029855110 | 0.0030276185 | 0.0150851774 | 0.0019091901 |

![SG2/SG3 spectral gap comparison](../engineering/physical_prototype/design/sg2_sg3_gap_comparison.svg)

![SG2/SG3 local-control comparison](../engineering/physical_prototype/design/sg2_sg3_local_control_comparison.svg)

SG3 has a larger ideal gap at each matched level, but its best local-control scale is smaller. The gap advantage narrows toward level 5 while the local-control difference grows. These are model comparisons, not device-performance predictions.

## 5. Two-cell alternatives

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Data modes | 24 | 40 |
| Projected coefficient / χ | 0.007836083272 | 0.002955079823 |
| Canonical ideal ZZ π/4 time at χ/(2π)=10 MHz | 1.59518468 μs | 4.23000418 μs |
| Historical helper expression, legacy only | 6.38073873 μs | 16.92001672 μs |

The legacy helper expression is four times the canonical π/4 controlled-phase time. Both results are static ideal projections, not pulsed or measured gates. Full data are stored in the SG2/SG3 two-cell comparison JSON.

## 6. Circuit model and evidence boundary

Stage 11B is an A–coupler–B three-mode link-level circuit model. It is not a complete SG2 12-mode or SG3 20-mode tile simulation.

| First-order screen | SG2 | SG3 |
|---|---:|---:|
| Primary warnings | 73 | 2,156 |
| Total warnings including conditional terms | 653 | 16,580 |
| Exploratory frame search | Not cleared | 135 primary / 3,452 total, zero minimum primary margin |

The warning counts come from different channel networks; they are not normalized hardware-quality metrics. Neither geometry has a cleared simultaneous schedule.

The current evidence covers ideal graph construction, SU(2) Hamiltonians, finite-graph spectra, projected controls, static two-cell projections and first-order collision screens. It does not establish full driven tile dynamics, simultaneous multitone Floquet propagation, open-system performance, measured coherence or gate fidelity, fabrication readiness or fault tolerance.

- **SG2:** resolve complex Z, clear its nine-tone allocation, use layout-extracted parameters and validate the complete 12-mode tile.
- **SG3:** resolve resonant complex Z and X, redesign the 54-element allocation, run full Floquet and leakage studies, then validate the complete 20-mode tile.
- **Both:** validate T1/T2, thermal population, flux-line transfer, phase noise, crosstalk, readout and calibration tolerances.
- **Two-cell:** validate the 24-mode SG2 pair and 40-mode SG3 pair independently.

A software regression pass is model-integrity evidence only, not hardware qualification.
