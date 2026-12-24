# RFT-QPU-Sierpinski — research and strategic-collaboration brief

**Project author attribution:** Evgeny Zaprudnov · RFT-SIRM  
**Review date:** 24 December 2026  
**Handling:** public technical and collaboration brief; not an investment offer.

## Executive summary

RFT-QPU-Sierpinski investigates a graph-structured quantum-processing architecture in which a finite Sierpiński graph carries non-commuting SU(2) edge transport. The ideal mathematical model has a candidate two-dimensional low-energy subspace and projected logical controls. The proposed first physical embodiment maps each graph site to two superconducting-transmon modes.

The research programme compares two peer geometries: SG2, the two-dimensional triangular gasket, and SG3, the three-dimensional tetrahedral gasket.

The central engineering question is whether the non-Abelian graph structure can be represented by a physically realizable network of complex couplings and controlled with acceptable calibration, noise, thermal and resource overhead. The repository contains extensive finite-model calculations and a staged validation plan. **No chip has been fabricated or measured.**

## Technical work in the repository

**Mathematical and numerical model**
- SG2 and SG3 finite-graph construction and ideal SU(2) spinor Hamiltonians.
- Candidate Kramers doublet, leakage gaps and projected local/global logical controls.
- Graph-level spectra and proposed resource counts through levels 1–5.
- Canonical edge-index orientation, reverse-edge adjoints, Hermiticity and gauge-covariance checks.
- SG2/SG3 static two-cell logical-subspace interaction projections.

**Independent computational checks**
- Arithion v0.2.1 pinned to commit 57f6454d4caecd32f795beae703561c881d8bdf8.
- Exact finite-SG2 graph ordering, degree sequence and integer-Laplacian checks.
- Exact Gaussian-rational SU(2) tests at a separate Pythagorean point, including X/Y non-commutation and closed-face gauge covariance.
- A 30-digit rational interval enclosure for the default sqrt(2)/2 coefficient; the default pi/2 link is not falsely identified with an exact Q(i) matrix.
- Shared dense/sparse SG2 spectral analysis, dense regression at small levels, and sparse level-5 residual/orthogonality checks.

**Proposed circuit and gate work**
- SG2 level-1 mapping: 6 graph sites, 9 edges, 12 data modes and 22 non-zero effective exchange matrix elements.
- SG3 level-1 mapping: 10 sites, 24 edges, 20 data modes and 54 non-zero effective exchange matrix elements.
- Three-mode A–coupler–B closed-system circuit studies, including the tracked initial Stage 11B baseline.
- First-order drive-collision screens and a staged circuit-feasibility risk register.
- Static two-cell logical-space projections for a 24-mode SG2 pair and a 40-mode SG3 pair.

The effective exchange-element count is not a physical coupler-package count or a foundry-ready netlist. The Stage 11B three-mode model is not a complete SG2 or SG3 tile simulation.

## Selected geometry indicators

| Level | SG2 gap / J | SG3 gap / J | SG2 local g_eff | SG3 local g_eff | SG2 modes | SG3 modes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.393713 | 2.082550 | 0.177043 | 0.108721 | 12 | 20 |
| 2 | 0.397335 | 0.521032 | 0.079709 | 0.036536 | 30 | 68 |
| 3 | 0.088608 | 0.100473 | 0.034749 | 0.011666 | 84 | 260 |
| 4 | 0.015864 | 0.016785 | 0.017990 | 0.004223 | 246 | 1,028 |
| 5 | 0.002986 | 0.003028 | 0.015085 | 0.001909 | 732 | 4,100 |

SG3's ideal gap is larger at every matched level, but its advantage narrows from 1.494× to 1.014× by level 5. At level 5 the gaps are nearly equal, while SG3's local projected-control scale is about 0.127 of SG2's and its proposed mode count is about 5.60× larger. This is a finite-model trade-off, not a universal ranking.

## SG2 sparse-solver benchmark

The before/after comparison used one warm-up and the median of three runs on the same hosted Linux x86_64 runner.

| Level | Modes | Dense baseline | Shared path | Result | Matrix storage |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.022234 s | 0.030643 s | Shared path 1.378× slower | 968,256 → 968,256 bytes |
| 5 | 732 | 0.187443 s | 0.093489 s | 2.005× faster | 8,573,184 → 88,852 bytes |

At level 5, matrix storage is 96.49× lower. The first-eight-eigenvalue maximum absolute difference is 5.31e-15; the maximum low-eigenpair residual is 1.19e-13. Level 4 shows no speedup. These are machine-specific **software** timings, not a quantum-hardware benchmark.

The post-merge source workflow passed [Actions run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616). The benchmark artifact is available from [run 51479040972](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972).

## Two-cell static projection

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Data modes | 24 | 40 |
| Projected interaction coefficient / chi | 0.00783608327 | 0.00295507982 |
| Canonical ideal ZZ phase-pi/4 time at chi/(2pi) = 10 MHz | 1.595 μs | 4.230 μs |
| Historical helper value, legacy only | 6.381 μs | 16.920 μs |

The canonical phase-pi/4 times follow the explicit convention in the stored result files. Historical helper values are four times larger. Both are static ideal projections at an assumed coupler scale, not pulse sequences or measured gate times.

## Stage 11B circuit study: model evidence, not device fidelity

The Stage 11B A–coupler–B calculation is a three-mode closed-system model. It is not a full SG2 or SG3 tile simulation. The initial re-quantized baseline is tracked, but the later local-retune raw JSON/NPZ outputs are not all in the repository and seven-level convergence remains incomplete. Its process-overlap values must not be presented as measured gate fidelity or a fully reproducible device result.

## Principal circuit and experimental blockers

1. **Complex links:** the SG2 resonant Z link needs a physical complex-phase realization; SG3 has resonant complex Z and X links.
2. **Drive allocation:** the SG2 first-order screen reports 73 primary and 653 conditional warnings. The SG3 degree-only plan has 2,156 primary and 16,580 total warnings; an exploratory search gives 135 and 3,452 but still has zero minimum primary margin.
3. **Thermal scale:** at the illustrative SG2 scale J/(2pi) = 10 MHz, the level-1 gap is about 13.94 MHz, while kBT/h at 10 mK is about 208.37 MHz. Passive thermal suppression is not established at that assumed scale.
4. **Open-system performance:** T1/T2, thermal population, measured flux-line transfer, pump phase noise, delay, distortion and crosstalk are not part of a qualified gate model.
5. **Circuit provenance:** nominal capacitances and Josephson parameters have not been replaced by layout-extracted values and independent EM/circuit-QED review.
6. **Experimental status:** no chip has been fabricated or measured; no measured gate fidelity or independent hardware qualification is recorded.

The warning counts refer to different channel networks and are not normalized hardware-quality metrics.

## Next credible milestones

The next milestone is a level-1 demonstrator programme, not immediate scale-up:

1. select SG2 or SG3 for a first tile based on realizable complex links and calibration overhead;
2. realize every required complex link in a circuit-level model;
3. redesign the multitone plan and validate it with multi-level, circuit-aware Floquet analysis;
4. replace nominal parameters with layout-extracted values and independent EM/circuit-QED review;
5. fabricate a one-cell tile and measure its spectrum, projected controls, T1/T2, thermal population, leakage and readout;
6. only then, fabricate and measure a two-cell interaction.

## Collaboration capabilities sought

A credible next-stage partner would contribute superconducting-circuit design, tunable-coupler engineering, cryogenic packaging, layout extraction, electromagnetic simulation, phase-coherent microwave control, calibration, readout, fabrication, circuit-QED measurement or independent benchmarking.

## Licence and collaboration

The repository is offered under Business Source License 1.1 (BUSL-1.1) with the supplemental patent grant described in PATENTS.md. The source licence permits non-production use under its terms; commercial production or manufacture requires a separate written agreement. BUSL-1.1 is source-available during its initial term, not OSI-approved open source.

The supplemental patent grant is limited to claims the Licensor actually owns or lawfully controls and that are necessarily infringed by the Licensor's contributions. Public disclosure does not establish patentability, ownership or exclusivity; legal review is required for those questions.

This document is a technical and collaboration summary, not an investment offer, securities solicitation, patentability opinion or representation of experimental performance.
