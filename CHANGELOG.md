# Changelog

Version headings identify source snapshots. A prepared version is not a published GitHub release until its tag and release record exist. Engineering and hardware evidence boundaries are explicit.

## [1.1.0] — prepared 2026-12-24; GitHub tag/release pending

### Added
- Pinned Arithion v0.2.1 as an optional engineering audit dependency.
- Exact finite-SG2 graph, degree, canonical edge and integer-Laplacian cross-checks.
- Exact rational SU(2) regression for non-commutation and closed-face gauge covariance.
- A 30-digit rational interval enclosure for the default pi/2 link coefficient sqrt(2)/2, without coercing it into Q(i).
- Reproducible SG2 dense-versus-shared-solver benchmark and CI artifact.
- This documentation and visualization refresh: a research overview, matched SG2/SG3 charts, a two-cell projection figure and a model-to-hardware validation roadmap.
- A standard-library SVG renderer that regenerates comparative figures from checked-in numerical data and the archived benchmark snapshot.

### Changed
- Route SG2 spectral analysis through the shared SG2/SG3 low-spectrum and Kramers-control implementation.
- Retain dense diagonalization through Hilbert dimension 512 and use CSR/eigsh above that threshold.
- Rework the README as a research narrative: question, model, geometry trade-offs, computational checks, circuit blockers and next validation gates.
- Align architecture, comparison, validation, evidence-boundary, engineering-package, result-summary, risk-register and partner-brief documents.
- Correct the two-cell controlled-phase presentation: canonical ZZ phase-pi/4 estimates are 1.595 microseconds (SG2) and 4.230 microseconds (SG3) at the stated assumed chi/(2pi) = 10 MHz scale. Historical helper values are four times larger and remain legacy comparisons.
- Align publication status with the actual GitHub state: source metadata is prepared for 1.1.0, while the latest published tag remains v1.0.1 until the next release is created.

### Verification
- Source-baseline GitHub Actions run 51480567616 passed, including repository/prototype tests, device calculation, two-cell projection, graph-wide Floquet audit, exact Arithion checks and benchmark artifact creation.
- SG2 level 5: 2.005x observed solver speedup and 96.49x lower Hamiltonian storage on the hosted runner; first-eight-eigenvalue maximum absolute difference 5.31e-15.
- SG2 level 4 remains dense; the shared path was slower in the recorded comparison and matrix storage was unchanged. No speedup is claimed for that level.

### Evidence boundary
This source update changes the finite numerical-analysis path, adds exact audit coverage and improves documentation and reproducible figures. It does not change the physical graph model, Hamiltonian, device mapping, coupler model, pulse design or hardware parameters. It does not establish a fabricated or measured device, gate fidelity, fabrication readiness, fault tolerance or quantum advantage.

## [1.0.1] — published 2026-12-17

- Initial public GitHub/Zenodo software release for the repository.
- The immutable v1.0.1 tag remains the historical published snapshot; subsequent source updates do not rewrite it.
