# RFT-QPU-Sierpinski

[![CI](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/workflows/test.yml)
[![Latest published release](https://img.shields.io/github/v/release/RFT-SIRM/RFT-QPU-Sierpinski)](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/releases/latest)
[![Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25312064.svg)](https://doi.org/10.5281/zenodo.25312064)
[![License: BUSL-1.1](https://img.shields.io/badge/License-BUSL--1.1-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

> **A non-Abelian spinor-network architecture on self-similar graphs, with a proposed superconducting-transmon realization.**

![Research overview: triangular SG2 and tetrahedral SG3 geometries connected by a shared SU(2) model](docs/assets/research-overview.svg)

**RFT-SIRM · Research and engineering record · 24 December 2026**

The two geometries studied here are **parallel alternatives**: SG2 is a two-dimensional triangular Sierpiński gasket; SG3 is a three-dimensional tetrahedral Sierpiński gasket. They share one matrix-valued graph-Hamiltonian framework, but have different connectivity, spectra, projected controls, resource growth and circuit constraints.

The repository records mathematical structure, finite-graph numerical calculations, exact software audits, proposed device mappings and unresolved engineering questions. It does **not** report a fabricated or measured quantum processor.

> **Publication state.** The latest published GitHub release is **v1.0.1**. The current source metadata is prepared for **1.1.0**, but a v1.1.0 Git tag and GitHub Release have not yet been published. The release badge above reports the actual published tag, not the source package metadata.

## The research question

Can a recursively structured graph carrying non-commuting SU(2) edge transports support a useful isolated two-state subspace, with independently addressable projected logical-control axes? And can that structure be represented by a physically realizable network of superconducting transmon modes?

This question has three distinct layers:

1. **Mathematics:** non-Abelian parallel transport on a finite self-similar graph, including ordered path products and face holonomy.
2. **Numerics:** the spectrum, candidate low-energy doublet, leakage gap and projected controls as the graph is refined.
3. **Engineering:** a circuit that realizes the required complex hopping amplitudes and phases, while retaining adequate control, thermal and noise margins.

The three layers must not be conflated. A property of the ideal graph Hamiltonian is not automatically a property of a fabricated circuit.

## The common model

Each graph vertex carries a two-component internal state, called a **spinor**. A directed edge $a\to b$ does more than connect two sites: it rotates that internal state by an SU(2) matrix.

### 1. What happens along an edge?

The edge transport is

```math
U_{ab}
= \exp\!\left(
    -\,i\,\frac{\theta}{2}\,
    \boldsymbol n_{ab}\cdot\boldsymbol\sigma
  \right),
\qquad
\theta=\frac{\pi}{2},
\qquad
\boldsymbol n_{ab}\in
\left\{
  \hat{\boldsymbol x},
  \hat{\boldsymbol y},
  \hat{\boldsymbol z}
\right\}.
```

The unit vector $\boldsymbol n_{ab}$ selects the rotation axis: $x$, $y$, or $z$. The baseline rotation angle is $\pi/2$. Reversing the edge reverses the transport by taking its adjoint: $U_{ba}=U_{ab}^{\dagger}$.

### 2. How do the links form the Hamiltonian?

The graph Hamiltonian collects the contribution from every edge:

```math
\begin{aligned}
H &= D\otimes I_2\\
&\quad-\sum_{(a,b)\in E}
\Bigl(
  |a\rangle\langle b|\otimes U_{ab}\\
&\qquad\qquad+
  |b\rangle\langle a|\otimes U_{ab}^{\dagger}
\Bigr).
\end{aligned}
```

Here $D$ is the diagonal matrix of graph degrees, and $I_2$ is the identity on the two-component internal state. Each edge contributes a forward hopping block and its adjoint in the reverse direction, making $H$ Hermitian. The formula above is the unit-edge-weight case; the implementation also supports positive real edge weights and the corresponding weighted-degree matrix.

Rotations about different Pauli axes do not commute. Consequently, the order in which links are traversed along a path matters. Replacing the matrix-valued links with scalar hopping would erase this non-Abelian structure.

### 3. What does the antiunitary symmetry tell us?

For the ideal SU(2)-invariant Hamiltonian, the spin-1/2 time-reversal operator is

```math
\begin{aligned}
T &= (I_{\mathrm{graph}}\otimes i\sigma_y)K,\\
THT^{-1} &= H,
\qquad
T^2=-I.
\end{aligned}
```

Here $K$ denotes complex conjugation. These relations give Kramers pairs in the ideal spectrum. The lowest two-dimensional Kramers subspace is the **candidate logical subspace in this model**; local and global controls are projected into it and checked for logical rank and conditioning.

**Scope.** This is a symmetry of the ideal rotating-frame model, not a claim of microscopic time-reversal protection in a fabricated device. Detuning, phase errors, non-SU(2) coupling, dissipation and driven-control imperfections can break it.

See [Architecture](docs/ARCHITECTURE.md) for the full convention and derivation.

![Shared architecture pipeline from geometry to SU(2) transport, candidate logical controls and a proposed transmon mapping](docs/assets/rft-architecture-flow.svg)

## Two geometries, one comparison framework

At level 1, the alternatives begin with:

| Quantity | SG2 · triangular | SG3 · tetrahedral |
|---|---:|---:|
| Elementary cells | 3 triangles | 4 tetrahedra |
| Graph sites | 6 | 10 |
| Graph edges | 9 | 24 |
| Selected transport axes | X, Y, Z | X, Y, Z, X |
| Proposed dual-rail data modes | 12 | 20 |
| Non-zero effective exchange matrix elements | 22 | 54 |
| Ideal leakage gap / J | 1.393713 | 2.082550 |
| Best local projected-control scale | 0.177043 | 0.108721 |

The exchange-element count is a count of non-zero Hamiltonian matrix elements in the proposed mapping. It is **not** a physical coupler-package count or a foundry-ready netlist.

### Matched-level numerical results

The following table is taken from the checked-in SG2/SG3 spectral comparison data. The gap is dimensionless and normalized by J; g_eff is the best local projected-control scale.

| Level | SG2 sites / modes | SG3 sites / modes | SG2 gap / J | SG3 gap / J | SG2 local g_eff | SG3 local g_eff |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 / 12 | 10 / 20 | 1.393713 | 2.082550 | 0.177043 | 0.108721 |
| 2 | 15 / 30 | 34 / 68 | 0.397335 | 0.521032 | 0.079709 | 0.036536 |
| 3 | 42 / 84 | 130 / 260 | 0.088608 | 0.100473 | 0.034749 | 0.011666 |
| 4 | 123 / 246 | 514 / 1,028 | 0.015864 | 0.016785 | 0.017990 | 0.004223 |
| 5 | 366 / 732 | 2,050 / 4,100 | 0.002986 | 0.003028 | 0.015085 | 0.001909 |

![Ideal leakage-gap comparison for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_gap_comparison.svg)

![Best local projected-control comparison for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_local_control_comparison.svg)

![Proposed transmon-mode growth for SG2 and SG3](engineering/physical_prototype/design/sg2_sg3_resource_scaling.svg)

**Interpretation.** SG3 has the larger ideal gap at every matched level, but the advantage narrows from 1.494× at level 1 to 1.014× at level 5. By level 5 the two gaps are nearly equal, while SG3's best local g_eff is only 0.127 of SG2's. SG3 also requires 4,100 proposed data modes at level 5, compared with 732 for SG2. The data show a trade-off among spectral separation, local control and resource cost—not a universal winner.

These are finite-graph model outputs. They are not measured device gaps, Rabi rates, coherence values or projected hardware performance.

## What has been checked computationally

### Graph, Hamiltonian and gauge structure

The SG2 QPU graph construction is cross-checked against the dimension-two simplex construction through levels 0–5. Regression tests cover canonical vertex and edge ordering, face assignment, degree sequences, Hamiltonian Hermiticity, reverse-edge adjoints, time-reversal diagnostics, and dense/sparse result agreement.

The optional exact audit uses **Arithion v0.2.1**, pinned at commit 57f6454d4caecd32f795beae703561c881d8bdf8. It checks finite SG2 graph structure, canonical indexing and the integer graph Laplacian. Its rational gauge test uses a separate Pythagorean point with cosine 3/5 and sine 4/5 to verify Gaussian-rational SU(2) membership, X/Y non-commutation and closed-face gauge covariance. The default θ=π/2 coefficient √2/2 is treated separately through a 30-digit rational interval enclosure; it is not incorrectly represented as an exact element of Q(i).

### Shared dense/sparse solver

SG2 spectral analysis now uses the same low-spectrum implementation as SG3. Dense Hermitian diagonalization is retained through Hilbert dimension 512; larger systems use the SciPy CSR/eigsh path. The graph definition, link assignments, Hamiltonian, edge orientation and proposed device mapping are unchanged.

The before/after benchmark used one warm-up and the median of three runs on the same hosted Linux x86_64 runner:

| SG2 level | Modes | Dense baseline | Shared path | Observed result | Hamiltonian storage |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.022234 s | 0.030643 s | Shared path 1.378× slower | 968,256 → 968,256 bytes |
| 5 | 732 | 0.187443 s | 0.093489 s | 2.005× faster | 8,573,184 → 88,852 bytes |

At level 5, matrix storage is 96.49× lower. The maximum absolute difference across the first eight eigenvalues is 5.31×10⁻¹⁵; the maximum low-eigenpair residual is 1.19×10⁻¹³, and the orthogonality error is 2.04×10⁻¹⁵. Level 4 remains on the dense branch and shows neither speedup nor storage reduction.

![Measured SG2 solver runtime and Hamiltonian storage benchmark](engineering/physical_prototype/design/sg2_solver_benchmark.svg)

This is a machine-specific software benchmark, not a quantum-hardware benchmark. The recorded environment was Linux x86_64, Python 3.11.18, NumPy 2.4.6 and SciPy 1.17.1. See the [benchmark artifact](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972/artifacts/17723343066) and the [Arithion integration audit](engineering/physical_prototype/docs/ARITHION_INTEGRATION_AUDIT.md).

The post-merge software baseline also passed [GitHub Actions run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616). That run validates the code on commit 89c861b253d14ff37c990ee4a5591fb26b88d55f; the documentation refresh in this branch is subject to its own CI run.

## Two-cell interaction: a static projection

The stored product logical-doublet projection gives:

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Data modes in two level-1 cells | 24 | 40 |
| Projected interaction coefficient / chi | 0.00783608327 | 0.00295507982 |
| Canonical ideal ZZ phase-π/4 time at chi/(2pi) = 10 MHz | 1.595 μs | 4.230 μs |
| Historical helper value, retained for comparison | 6.381 μs | 16.920 μs |

The canonical time follows the phase-π/4 definition recorded in the JSON result. The historical helper expression is four times larger; it is retained only as an audit comparison. Neither time is a calibrated pulse duration or a measured entangling gate.

![SG2 and SG3 static two-cell logical-subspace projection](engineering/physical_prototype/design/sg2_sg3_two_cell_comparison.svg)

Full matrices, coefficients, chi sweep and definitions are in [the two-cell comparison data](engineering/physical_prototype/results/sg3/sg2_sg3_two_cell_comparison.json).

## Engineering status: model verification is not device qualification

The proposed physical embodiment is a dual-rail superconducting-transmon network. Each graph site maps to a pair of data modes in the single-excitation model. This is a proposed encoding and coefficient map, not a packaged or fabricated device.

| Workstream | Current evidence | Open requirement |
|---|---|---|
| SG2 level-1 mapping | 6 graph sites, 9 edges, 12 modes, 22 effective exchange elements | Resolve a physically implementable complex Z link |
| SG3 level-1 mapping | 10 graph sites, 24 edges, 20 modes, 54 effective exchange elements | Resolve resonant complex Z and X links |
| SG2 drive plan | 73 primary and 653 conditional first-order warnings | Clear the nine-tone plan using circuit-aware multitone analysis |
| SG3 drive plan | 2,156 primary and 16,580 total warnings; exploratory frame search gives 135 / 3,452 but zero minimum primary margin | No schedule is cleared |
| Stage 11B circuit study | Three-mode A–coupler–B closed-system model; initial baseline archived | Not a complete 12- or 20-mode tile model; local-retune raw files are incomplete |
| Physical hardware | No fabricated or measured device in this repository | Layout extraction, EM review, open-system modelling, readout, T1/T2 and experimental validation |

The SG2 and SG3 warning counts come from different channel networks; they are not normalized measures of device quality. A successful solver benchmark or a passing CI workflow does not resolve the circuit blockers.

![Validation gates from software model to measured hardware](docs/assets/validation-roadmap.svg)

The next credible milestone is a level-1 one-cell demonstrator with a realizable complex-link network, a cleared drive plan, layout-extracted circuit parameters and an independent EM/circuit-QED review. A two-cell experiment follows only after single-cell characterization.

See the [validation plan](docs/VALIDATION_PLAN.md), [evidence boundary](docs/DISCLOSURE_BOUNDARY.md), [engineering risk register](engineering/physical_prototype/docs/RISK_REGISTER.md) and [strategic collaboration brief](INVESTOR_BRIEF.md).

## Reproduce the software checks and figures

From the repository root:

    python -m pip install -e 'engineering/physical_prototype[test,engine-audit]'
    python -m pytest -q tests engineering/physical_prototype/tests
    python engineering/physical_prototype/scripts/render_research_figures.py

The figure renderer reads the checked-in SG2/SG3 spectral comparison JSON, the two-cell projection JSON, the graph builders and the archived benchmark snapshot. It regenerates the comparative SVG charts; it does not rerun the benchmark or change the physical model.

The Actions workflow runs the renderer as a regression step in addition to the test suite, the level-1 device calculation, the two-cell projection, the graph-wide Floquet audit and the SG2 before/after benchmark.

## Repository guide

| Document | What it answers |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Mathematical model, edge orientation and the two geometries |
| [Geometry comparison](COMPARISON.md) | Matched-level trade-offs and evidence boundaries |
| [SG2 physical realization](engineering/physical_prototype/docs/PHYSICAL_REALIZATION.md) | Proposed triangular-graph transmon mapping |
| [SG3 architecture](engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md) | Tetrahedral graph and proposed device mapping |
| [SG3 numerical results](engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md) | Levels 1–5, projected controls and two-cell results |
| [Arithion integration audit](engineering/physical_prototype/docs/ARITHION_INTEGRATION_AUDIT.md) | Exact graph/gauge checks and sparse-solver benchmark |
| [Validation plan](docs/VALIDATION_PLAN.md) | Acceptance gates from software to experiments |
| [Evidence boundary](docs/DISCLOSURE_BOUNDARY.md) | What is established, numerical, proposed or not demonstrated |
| [Risk register](engineering/physical_prototype/docs/RISK_REGISTER.md) | Open circuit, noise, resource and reproducibility risks |
| [Engineering package](engineering/physical_prototype/README.md) | Installation, outputs, scripts and stage map |

## Citation, licence and release status

The repository metadata points to the Zenodo project record DOI 10.5281/zenodo.25312064. Use the DOI displayed by Zenodo for the exact archived version you cite; the DOI badge alone should not be interpreted as proof that the next Git tag has already been archived.

The current source metadata is prepared for version 1.1.0; the latest published GitHub release remains v1.0.1 until the next tag and release are created. The Zenodo record and release archive should be checked together before publication.

Project author attribution: **Evgeny Zaprudnov · RFT-SIRM**. The source is offered under BUSL-1.1 with the supplemental patent grant described in [PATENTS.md](PATENTS.md). Production use requires the separate written commercial agreement described by the licence.

**Evidence statement:** this repository records finite-graph mathematics, exact finite-structure audits, numerical simulations, projected-control calculations, proposed circuit mappings and engineering validation work. It does not report a fabricated or measured quantum device, measured gate fidelity, fabrication readiness, fault tolerance or quantum advantage.
