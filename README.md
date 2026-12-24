# RFT-QPU-Sierpinski

[![CI](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/RFT-SIRM/RFT-QPU-Sierpinski)](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/releases/latest)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25312064.svg)](https://doi.org/10.5281/zenodo.25312064)
[![License: BUSL-1.1](https://img.shields.io/badge/License-BUSL--1.1-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

> **Two peer geometry alternatives for one SU(2) quantum-processing concept: 2D SG2 and 3D SG3.**

**RFT-SIRM · Public numerical research record · Release v1.1.0 · 24 December 2026**

This repository maintains both a two-dimensional Sierpiński gasket (SG2) and a three-dimensional Sierpiński tetrahedron (SG3). They are parallel geometric alternatives, not a replacement sequence. Each has its own graph, Hamiltonian, level-1 device mapping, calculations, figures, scaling data, two-cell projection and engineering blockers. Both share a two-component site degree of freedom, non-commuting SU(2) edge transports, a single-excitation graph Hamiltonian and a candidate two-dimensional low-energy logical subspace.

**Navigate:** [2D SG2](#2d-alternative--sg2) · [3D SG3](#3d-alternative--sg3) · [Matched comparison](#matched-geometry-comparison)

## The alternatives at level 1

| Property | **2D — SG2** | **3D — SG3** |
|---|---:|---:|
| Geometry | Triangle gasket | Tetrahedron gasket |
| Elementary cells | 3 triangles | 4 tetrahedra |
| Graph sites | 6 | 10 |
| Graph edges | 9 | 24 |
| Selected transports | X, Y, Z | X, Y, Z, X |
| Dual-rail data modes | 12 | 20 |
| Effective exchange elements | 22 | 54 |
| Ideal gap / J | 1.3937126931 | 2.0825500821 |
| Best local g_eff | 0.1770433085, vertex 5 | 0.1087212918, vertex 9 |

“Effective exchange elements” are non-zero Hamiltonian matrix elements, not a packaged physical-coupler count. All displayed spectra and controls are ideal model outputs, not measurements.

## 2D alternative — SG2

The level-1 triangular gasket has six sites and nine edges. One selected face edge carries each of the X, Y and Z transports. Every site maps to a pair of transmon modes.

![SG2 level-1 transmon topology](docs/assets/level1-transmon-topology.svg)

| SG2 level | Sites | Edges | Modes | Gap/J | Best local g_eff |
|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 9 | 12 | 1.3937126931 | 0.1770433085 |
| 2 | 15 | 27 | 30 | 0.3973349701 | 0.0797085507 |
| 3 | 42 | 81 | 84 | 0.0886078756 | 0.0347493573 |
| 4 | 123 | 243 | 246 | 0.0158635913 | 0.0179900178 |
| 5 | 366 | 729 | 732 | 0.0029855110 | 0.0150851774 |

The SG2 first-order nine-tone screen reports 73 primary and 653 total conditional warnings; simultaneous operation is not cleared. The complex Z-link implementation remains an engineering blocker.

- [SG2 architecture and common Hamiltonian](docs/ARCHITECTURE.md)
- [SG2 physical realization](engineering/physical_prototype/docs/PHYSICAL_REALIZATION.md)
- [SG2 numerical result summary](engineering/physical_prototype/results/RESULT_SUMMARY.md)

## 3D alternative — SG3

The tetrahedral level-1 graph has ten sites, 24 edges and four cells. One selected edge per cell carries an SU(2) transport, with axes X, Y, Z, X. The dual-rail mapping has 20 data modes and 54 non-zero effective exchange elements.

![SG3 level-1 tetrahedral topology](engineering/physical_prototype/design/sg3_level1_topology.svg)

| SG3 level | Sites | Edges | Cells | Modes | Effective exchange elements |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 24 | 4 | 20 | 54 |
| 2 | 34 | 96 | 16 | 68 | 214 |
| 3 | 130 | 384 | 64 | 260 | 854 |
| 4 | 514 | 1,536 | 256 | 1,028 | 3,414 |
| 5 | 2,050 | 6,144 | 1,024 | 4,100 | 13,654 |

| SG3 level | Gap/J | Best local g_eff | Anchor |
|---:|---:|---:|---:|
| 1 | 2.0825500821 | 0.1087212918 | 9 |
| 2 | 0.5210315908 | 0.0365360342 | 24 |
| 3 | 0.1004733900 | 0.0116657024 | 89 |
| 4 | 0.0167850723 | 0.0042229050 | 346 |
| 5 | 0.0030276185 | 0.0019091901 | 1,371 |

![SG3 resource scaling](engineering/physical_prototype/design/sg3_resource_scaling.svg)

In the degree-only frequency plan, the selected Z link and the second X link are resonant and require complex amplitudes. The first-order screen gives 2,156 primary and 16,580 total warnings. An exploratory frame search gives 135 primary and 3,452 total warnings, but the minimum primary margin remains zero. **No SG3 schedule is cleared.**

- [SG3 detailed architecture](engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md)
- [SG3 numerical results](engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md)
- [SG3 spectrum, channel and collision data](engineering/physical_prototype/results/sg3/)
- [SG3 technical disclosure addendum](engineering/physical_prototype/docs/SG3_QPU_PATENT_ADDENDUM.md)

## Matched geometry comparison

At every matched level, the ideal SG3 spectral gap is larger, but its best local projected-control scale is smaller. The gap advantage narrows from 1.49× at level 1 to 1.01× at level 5; the SG3/SG2 local-control ratio falls from 0.61 to 0.13. This is a trade-off, not a universal ranking.

![SG2 and SG3 spectral gap comparison](engineering/physical_prototype/design/sg2_sg3_gap_comparison.svg)

![SG2 and SG3 local projected-control comparison](engineering/physical_prototype/design/sg2_sg3_local_control_comparison.svg)

| Level | SG2 gap/J | SG3 gap/J | SG2 g_eff | SG3 g_eff |
|---:|---:|---:|---:|---:|
| 1 | 1.3937126931 | 2.0825500821 | 0.1770433085 | 0.1087212918 |
| 2 | 0.3973349701 | 0.5210315908 | 0.0797085507 | 0.0365360342 |
| 3 | 0.0886078756 | 0.1004733900 | 0.0347493573 | 0.0116657024 |
| 4 | 0.0158635913 | 0.0167850723 | 0.0179900178 | 0.0042229050 |
| 5 | 0.0029855110 | 0.0030276185 | 0.0150851774 | 0.0019091901 |

## Numerical implementation upgrade (PR #9)

The 10 December [spectral-analysis update (PR #9)](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/pull/9) improves how existing ideal-graph quantities are computed. It does **not** change the graph definitions, SU(2) link transports, Hamiltonian, circuit topology or assumed device parameters.

### Kramers-aware local-control reduction

For an orthonormal Kramers pair, let `Q_v` be its local 2×2 block at vertex `v`. When `Q_v† Q_v = w_v I₂`, the three singular values of the local projected-control map are equal to `w_v = ||Q_v||_F² / 2`.

The previous implementation performed a full 3×3 SVD at every vertex when ranking local-control sites. The new `kramers_site_weights()` path checks the local Gram identity (relative tolerance `1e-10`), ranks vertices using the scalar weights, and performs the full 3×3 SVD only at the winning site. If the supplied basis does not satisfy the identity, the general per-vertex SVD fallback is retained.

| Full 3×3 SVD evaluations per local-control scan | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 |
|---|---:|---:|---:|---:|---:|
| SG2 direct per-vertex baseline | 6 | 15 | 42 | 123 | 366 |
| SG3 direct per-vertex baseline | 10 | 34 | 130 | 514 | 2,050 |
| Kramers-valid path, either geometry | 1 | 1 | 1 | 1 | 1 |

![Local-control SVD operation-count comparison](engineering/physical_prototype/design/kramers_svd_operation_count.svg)

These are counts of full SVD decompositions, not elapsed-time speedups: the optimized path still evaluates small local Gram matrices at all vertices. The reduction applies when the Kramers identity check passes; otherwise the general fallback is used.

### Sparse eigensolver routing for SG3

The dense/sparse threshold in `lowest_spectrum()` changed from a Hamiltonian dimension of 2,048 to 512. This moves SG3 level 4 to the sparse Hermitian eigensolver; level 5 was already sparse.

| SG3 level | Hilbert dimension | Before PR #9 | Current source |
|---:|---:|---|---|
| 1 | 20 | Dense | Dense |
| 2 | 68 | Dense | Dense |
| 3 | 260 | Dense | Dense |
| 4 | 1,028 | Dense | Sparse `eigsh` |
| 5 | 4,100 | Sparse `eigsh` | Sparse `eigsh` |

The level-4 regression test checks the reference gap `0.016785072334502993 J`, an eigenpair residual below `1e-10`, and eigenvector orthogonality error below `1e-10`. The Kramers tests compare the reduced weights with direct SVD for SG2 level 1 and SG3 level 2, and verify that a generic non-Kramers basis takes the fallback path.

The checked-in `sg3_spectral_results.json` retains the solver provenance of its original run (dense levels 1–4, sparse level 5). That archive was not regenerated by PR #9. The current source routing is shown in the table above; the new sparse level-4 path is validated separately by the regression test.

### Impact on the hardware record

**No new hardware result was produced by PR #9.** The update changes numerical algorithms, not the proposed device.

Unchanged items include the SG2 and SG3 graph topologies; selected X/Y/Z transports; the SG3 level-1 mapping (10 graph sites, 24 graph edges, 20 data modes and 54 non-zero effective exchange matrix elements); the assumed frequency plans and resonance warnings; the two-cell static projections; and the Stage 11B three-mode circuit results.

The stored spectral JSON, channel exports, numerical result tables and existing hardware/resource figures were not changed by PR #9. The gap and `g_eff` values in the tables above therefore remain the published ideal-model baseline, not new measurements or revised device results. In particular, the SG3 resonant complex Z and X links remain unresolved, the multi-tone schedule is not cleared, and no chip has been fabricated or measured.

A diagnostic [benchmark script](engineering/physical_prototype/scripts/benchmark_sg3_spectral_compression.py) is included to compare dense/sparse spectral calculations and direct/Kramers-reduced control scans. Its timing output is not currently archived as a reproducible result, so this README makes no wall-clock speedup claim.

## Arithion exact audits and shared SG2 sparse solver (PR #10)

The SG2 spectral-analysis path now reuses the shared SG2/SG3 solver. The graph builder, canonical vertex and face ordering, selected edge transports, Hamiltonian, reverse-edge adjoint, and physical mapping remain unchanged. Dense diagonalization is retained through Hilbert dimension 512; larger systems use the existing SciPy CSR/eigsh path with Kramers-pair reconstruction.

The integration pins **Arithion v0.2.1** at commit `57f6454d4caecd32f795beae703561c881d8bdf8` for independent exact finite-structure audits:

- SG2 graph order, degree sequence, canonical edge map, and integer graph Laplacian;
- exact Gaussian-rational SU(2) membership, X/Y non-commutation, face holonomy and endpoint gauge covariance at a separate rational Pythagorean angle;
- a 30-digit rational interval enclosure for the default `sqrt(2)/2` coefficient at `theta = pi/2`. This coefficient is not falsely represented as an element of `Q(i)`.

### Reproducible SG2 before/after benchmark

GitHub Actions run [51479040972](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972) measured the dense baseline and the shared analysis path on the same Linux x86_64 runner. Each entry is the median of three runs after one warm-up.

| SG2 level | Modes | Dense baseline | Shared path | Observed ratio | Matrix storage |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.022234 s | 0.030643 s | 0.726x | 968,256 → 968,256 bytes |
| 5 | 732 | 0.187443 s | 0.093489 s | **2.005x faster** | 8,573,184 → 88,852 bytes |

The level-4 system stays below the sparse-solver crossover; the extra compatibility checks and diagnostics make that run slower, with no matrix-storage reduction. The level-5 system uses CSR/eigsh: matrix storage is reduced by **96.49x**, while the maximum absolute difference across the first eight eigenvalues is **5.31 × 10⁻¹⁵**. The maximum low-eigenpair residual is **1.20 × 10⁻¹³**, and the orthogonality error is **2.05 × 10⁻¹⁵**.

The same workflow audited an SG2 level-4 graph with 123 vertices, 243 edges and 81 faces. Its exact Laplacian is symmetric, annihilates constants and has trace 486. The exact gauge audit checked all 243 connection edges, including 81 active face links. These are software/model checks and hosted-runner timings, not quantum-hardware performance measurements.

- [Full integration audit and mathematical boundaries](engineering/physical_prototype/docs/ARITHION_INTEGRATION_AUDIT.md)
- [Benchmark JSON and SVG artifact](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972/artifacts/17723343066)

## Two-cell alternatives

At χ/(2π) = 10 MHz, the canonical ZZ controlled-phase time for phase π/4 is:

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Data modes | 24 | 40 |
| Projected coefficient / χ | 0.00783608327 | 0.00295507982 |
| Canonical ideal π/4 time | 1.59518468 μs | 4.23000418 μs |
| Historical helper value (legacy only) | 6.38073873 μs | 16.92001672 μs |

The legacy helper expression is four times the canonical π/4 time. Both values are retained for auditability. These are static ideal projections, not pulsed or measured entangling gates. See [full SG2/SG3 two-cell data](engineering/physical_prototype/results/sg3/sg2_sg3_two_cell_comparison.json).

## Shared model, separate circuit gates

Both geometries use the same graph Hamiltonian:

> H = D ⊗ I₂ − ∑₍ₐ,ᵦ₎∈E ( |a⟩⟨b| ⊗ Uₐᵦ + |b⟩⟨a| ⊗ Uₐᵦ† )

The QPU source stores link matrices in canonical sorted-vertex-index orientation; the reverse Hamiltonian block uses the adjoint. That convention is also used by SG3 and must not be confused with cell-oriented conventions elsewhere.

Stage 11B is an A–coupler–B three-mode re-quantized gate model. It is a link-level circuit study, not a complete 12-mode SG2 tile or 20-mode SG3 tile simulation.

- **SG2:** resolve the complex Z link, clear the nine-tone schedule and validate the complete 12-mode tile.
- **SG3:** engineer both resonant complex Z and X links, redesign the 54-element allocation and validate the complete 20-mode tile.
- **Both:** add full multitone Floquet, open-system, thermal, flux-line, phase-noise, crosstalk, readout and calibration validation.
- **Two-cell:** validate a 24-mode SG2 pair and a 40-mode SG3 pair separately.

No chip has been fabricated or measured. No measured gate fidelity, tape-out readiness or fault-tolerance result is claimed.

## How to cite

Please cite the archived software record as:

> Zaprudnov, E. (2026). *RFT-QPU-Sierpinski* (v1.1.0). Zenodo. https://doi.org/10.5281/zenodo.25312064

The DOI above identifies the repository's Zenodo record. Use the version-specific DOI displayed by Zenodo when citing a particular archived release.

## Repository map

| Resource | Contents |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Shared model and two geometries |
| [COMPARISON.md](COMPARISON.md) | Geometry trade-offs and evidence discipline |
| [SG2 physical realization](engineering/physical_prototype/docs/PHYSICAL_REALIZATION.md) | 2D circuit mapping |
| [SG3 architecture](engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md) | 3D graph and engineering gates |
| [SG3 results](engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md) | SG3 levels 1–5 and two-cell results |
| [Spectral-compression benchmark](engineering/physical_prototype/scripts/benchmark_sg3_spectral_compression.py) | Dense/sparse spectrum and direct/Kramers-reduced control timings |
| [Engineering package](engineering/physical_prototype/README.md) | Reproduction and stage map |
| [PATENT_SPEC.md](PATENT_SPEC.md) | Public technical disclosure |
| [PATENTS.md](PATENTS.md) | Supplemental patent grant and status |

Project author attribution: **Evgeny Zaprudnov**. Source materials are offered under BUSL-1.1 with the supplemental patent grant in [PATENTS.md](PATENTS.md). Production use requires a separate written commercial agreement under the repository licence terms.

**Status:** SG2 and SG3 are parallel ideal numerical models and proposed transmon mappings. Neither has been fabricated or measured.
