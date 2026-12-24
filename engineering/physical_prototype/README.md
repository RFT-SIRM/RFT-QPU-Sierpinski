# RFT-QPU-Sierpinski — physical-prototype model package

**Package source version:** 0.2.0  
**Repository source baseline:** 24 December 2026  
**Scope:** finite-graph numerical and circuit models; not a fabricated device, foundry package, tape-out release or experimental result.

The package translates the SG2/SG3 spinor-graph models into proposed transmon-mode coefficients, projected controls, static two-cell interactions, drive-collision screens and staged circuit-validation work. It is an engineering research record, not a claim that a proposed circuit is ready to fabricate.

## Included work

- SG2 triangular and SG3 tetrahedral finite-graph Hamiltonians.
- Ideal spectra, candidate doublets, leakage gaps and projected local/global controls.
- Proposed dual-rail transmon mappings and effective exchange-channel exports.
- Static two-cell logical-subspace interaction projections.
- First-order graph-wide drive-collision screens.
- Three-mode A–coupler–B circuit studies, including the tracked initial Stage 11B baseline.
- Shared dense/sparse SG2/SG3 spectrum analysis.
- Optional pinned Arithion exact graph and rational-gauge audits.
- Regression tests, CI workflows, benchmark JSON/SVG artifacts, figures and validation documents.

## Reproduce tests and figures

From the repository root:

    python -m pip install -e 'engineering/physical_prototype[test,engine-audit]'
    python -m pytest -q tests engineering/physical_prototype/tests
    python engineering/physical_prototype/scripts/render_research_figures.py

The SVG renderer reads the checked-in SG2/SG3 spectral comparison JSON, two-cell projection JSON, graph builders and archived benchmark snapshot. It recreates matched-geometry charts without re-running benchmark measurements. The optional engine-audit extra installs Arithion v0.2.1 at the fixed commit declared in package metadata; Arithion supplies exact finite-structure and rational-gauge audits, not the numerical eigensolver.

The reviewed software baseline passed [GitHub Actions run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616). That run included the full test suite, level-1 device calculation, two-cell static projection, graph-wide Floquet screen and SG2 before/after benchmark.

## Solver and exact-audit boundary

The shared low-spectrum implementation retains dense Hermitian diagonalization through Hilbert dimension 512 and uses SciPy CSR/eigsh above that threshold. SG2 now uses the same path as SG3. The graph construction, canonical vertex/face ordering, edge transport assignment, Hamiltonian and proposed hardware mapping are unchanged.

Arithion v0.2.1 checks the finite SG2 graph order, degree sequence, integer Laplacian, exact rational SU(2) link structure, non-commutation and closed-face gauge covariance. The exact rational gauge point is separate from the default theta=pi/2 coefficient sqrt(2)/2; the latter is enclosed by rational intervals, not represented as a Gaussian-rational number.

The recorded CI benchmark measured:
- SG2 level 4: 0.022234 s dense baseline and 0.030643 s shared path; the shared path was slower and matrix storage was unchanged.
- SG2 level 5: 0.187443 s dense baseline and 0.093489 s shared path; 2.005× observed speedup and 96.49× lower Hamiltonian storage.

These timings are hosted-runner software measurements, not hardware benchmarks. See the [integration audit](docs/ARITHION_INTEGRATION_AUDIT.md) and [benchmark artifact](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972/artifacts/17723343066).

## Stage map

| Stage | Work recorded | Evidence boundary |
|---|---|---|
| 1 | Effective three-mode nonlinear-coupler stress model | Exploratory reduced model |
| 2 | Static and dynamic parameter sweeps | Declared effective-model assumptions |
| 3 | Three-node charge-basis circuit model | Nominal parameters; not layout extraction |
| 4 | Full four-state driven-gate checkpoint | Closed-system calculation |
| 5–6 | Logical matrices, phase alignment and fixed-duration convergence | Retained Stage-5 local coupler basis |
| 7–8 | Harmonic, chirp and envelope exploration | Exploratory control searches |
| 9–10 | Shifted-bias pulse refinement and convergence checks | Nominal closed-system model |
| 11A | Local SQUID re-quantization at shifted DC flux | Local-basis audit |
| 11B baseline | Three-mode A–coupler–B rebuild with 120/240/480 convergence | Tracked closed-system baseline |
| 11B local retune | Selected local point and reported five-/six-level comparisons | Raw fine-retune JSON/NPZ artifacts are incomplete; not fully reproducible |

The A–coupler–B calculation is a three-mode gate subsystem, not a complete 12-mode SG2 or 20-mode SG3 tile simulation. Its closed-system process overlap is not measured gate fidelity.

## Current physical blockers

1. The resonant complex SG2 Z link needs a physical phase-generation mechanism; one real static resonant coupler is insufficient.
2. The SG2 first-order nine-tone screen has 73 primary and 653 conditional warnings; simultaneous operation is not cleared.
3. SG3 has resonant complex Z and X links; its degree-only schedule has 2,156 primary and 16,580 total first-order warnings. The exploratory frame search still has zero minimum primary margin.
4. Nominal capacitances and Josephson parameters have not been replaced by layout-extracted values.
5. T1/T2, thermal population, open-system dynamics, flux-line transfer, pump phase noise, full crosstalk, measured readout and repeated-cooldown stability remain unqualified.
6. No chip has been fabricated or measured. No measured gate fidelity, tape-out readiness, fault tolerance or quantum advantage is claimed.

## Output map

- src/rft_qpu/ — graph, Hamiltonian, hardware, control, coupler and gate models.
- scripts/ — reproducible model, sweep, audit and figure-rendering runners.
- tests/ — package regression tests.
- docs/ — engineering stages, validation gates, reports and risk register.
- results/ — JSON/CSV outputs and tracked numerical archives.
- design/ — SVG/PNG diagrams and numerical result plots.
- hardware/level1/ — proposed coefficient and channel tables; not foundry-ready netlists.

See the repository [validation plan](../../docs/VALIDATION_PLAN.md), [comparison](../../COMPARISON.md) and [evidence boundary](../../docs/DISCLOSURE_BOUNDARY.md).
