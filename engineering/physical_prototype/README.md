# RFT-QPU-Sierpinski — engineering model package v0.4-rc1

**Release channel:** public research and engineering baseline under BUSL-1.1 with a supplemental patent grant. This package is a numerical and circuit-model record, not a fabricated device, foundry package, tape-out release or experimental hardware result.

The source licence permits non-production use under its terms. Production or manufacturing requires a separate written commercial agreement. The supplemental patent grant is limited to claims the Licensor actually controls and does not enlarge the source-licence scope. See the root [LICENSE](../../LICENSE), [PATENTS.md](../../PATENTS.md) and [IP and licensing](../../IP_AND_LICENSING.md).

## Scope

The package contains the level-1 Sierpiński SU(2) graph model and proposed 12-transmon mapping, two-cell projected-interaction study, graph-wide Floquet collision audit, circuit-derived three-mode SQUID-coupler work (Stages 1–4), and the subsequent logical-gate exploration (Stages 5–11B).

## Reproduce the complete test suite

From the repository root:

    python -m pip install -e 'engineering/physical_prototype[test]'
    python -m pytest -q tests engineering/physical_prototype/tests

Historical local pre-release preparation used Python 3.14.2 and recorded 75 passing tests. The public-release baseline commit db606c428183aab0b637ce449d08b604d260e0e4 passed GitHub Actions run #29 on Python 3.11: 78 tests passed, and the level-1 device, two-cell interaction, and graph-wide qutrit/Floquet reproductions all succeeded. This is software/model verification, not hardware qualification.

## Stage map

| Stage | Work recorded | Evidence boundary |
|---|---|---|
| 1 | Effective three-mode nonlinear coupler stress model | Exploratory reduced model |
| 2 | Static and dynamic parameter sweeps | Declared effective-model assumptions |
| 3 | Three-node charge-basis circuit model | Nominal capacitance/Josephson assumptions; not layout extraction |
| 4 | Full four-state driven-gate checkpoint | Closed-system calculation |
| 5–6 | Full logical matrices, phase alignment and fixed-duration convergence | Retained Stage-5 local coupler basis |
| 7–8 | Harmonic, chirp and envelope exploration | Exploratory controls |
| 9–10 | Shifted-bias pulse refinement and 120/240/480 convergence | Retained Stage-5 local coupler basis |
| 11A | Local SQUID re-quantization at shifted DC flux | Local-basis audit |
| 11B baseline | Full three-mode rebuild and 120/240/480 gate convergence in the re-quantized basis | Tracked nominal closed-system result |
| 11B local retune | Bias/frequency and amplitude/duration local search; five-/six-level check | Reported in README; raw fine-retune JSON/NPZ not tracked |

## Stage 11B evidence distinction

The initial baseline is stored in:
- docs/STAGE11B_REQUANTIZED_GATE.md;
- results/stage11b_requantized_gate.json;
- results/stage11b_requantized_gate_matrices.npz.

The later selected local operating point and its SHA-256 fingerprints are described in docs/STAGE11B_LOCAL_RETUNE_NOTE.md. The original retune matrices and JSON files are not stored here, so the retune must not be described as fully reproducible from the tracked artifacts.

The A–coupler–B model is a three-mode gate subsystem. It is not the full 12-mode level-1 graph Hamiltonian.

## Arithion exact audit and shared SG2 sparse solver

The SG2 low-spectrum analysis now uses the shared SG2/SG3 solver: dense Hermitian diagonalization through dimension 512 and sparse CSR/eigsh above that threshold. The pinned Arithion v0.2.1 audit checks the finite SG2 graph order, integer Laplacian, exact rational SU(2) connection structure, and an interval enclosure for the default pi/2 link coefficient. The benchmark records before/after numerical equivalence, residuals, timing, and storage. See [the integration audit](docs/ARITHION_INTEGRATION_AUDIT.md).

This is a software/numerical-model improvement. Arithion is not used as the sparse eigensolver, and no hardware performance or measured-gate claim follows.

## Current physical blockers

1. The resonant complex Z link requires complex diagonal hopping amplitudes; one real static coupler does not implement them.
2. The current graph-wide nine-tone plan has 73 primary and 653 conditional warnings and is not cleared for simultaneous operation.
3. The gate model remains closed-system and omits measured/target T1/T2, thermal population, pump phase noise, flux-line transfer, delay, distortion and crosstalk.
4. Nominal capacitances and Josephson parameters have not been replaced by layout-extracted values.
5. The project has no fabricated or measured device and no independent hardware qualification.

## Output map

- src/rft_qpu/ — graph, Hamiltonian, hardware, control, coupler and gate models.
- scripts/ — reproducible model, sweep and audit runners.
- tests/ — regression tests.
- docs/ — engineering stage reports, validation gates and risk register.
- results/ — JSON/CSV outputs and tracked NPZ archives.
- hardware/level1/ — proposed coefficient and channel tables; not a foundry-ready netlist.

## Before circuit design release

- [ ] Archive the Stage 11B local-retune JSON/NPZ outputs and add exact reproduction configuration.
- [ ] Complete seven-level 240/480 propagation and matched matrix convergence.
- [ ] Extend driven-gate truncation and charge-cutoff checks.
- [ ] Derive worst-case parameter maps and uncertainty budgets.
- [ ] Resolve complex Z-link implementation.
- [ ] Clear multitone pump allocation.
- [ ] Add open-system, thermal, flux-line, phase-noise and crosstalk models.
- [ ] Replace assumed parameters with layout extraction and independent EM/circuit-QED review.

A passing software workflow is Gate 0 model integrity only. It is not physical feasibility, fabrication readiness, tape-out authorization or experimental gate qualification.

## SG3 three-dimensional research extension

An additive `SG3` research package is included alongside the existing SG2 and Stage 11B work. It provides the tetrahedral graph Hamiltonian, level 1–5 spectrum and projected controls, a level-1 20-mode/54-channel hardware export, an exploratory multi-tone screen, a static 40-mode two-cell projection, test coverage and SVG/PNG figures.

See [SG3 architecture](docs/SG3_QPU_ARCHITECTURE.md), [SG3 numerical report](results/sg3/SG3_QPU_RESULTS.md), and [SG3 patent technical addendum](docs/SG3_QPU_PATENT_ADDENDUM.md). Reproduction scripts are `scripts/run_sg3_qpu.py`, `scripts/optimize_sg3_frame_screen.py` and `scripts/make_sg3_assets.py`.

The SG3 implementation is an ideal graph-model extension. It does not replace or claim to be a full driven 20-transmon circuit simulation; the Stage 11B three-mode coupler result remains a link-level baseline.
