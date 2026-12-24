# Changelog

All notable repository software releases are documented here. Version tags identify immutable source snapshots. Engineering and hardware evidence boundaries remain explicit.

## [1.1.0] — 2026-12-24

### Added
- Pinned Arithion v0.2.1 as an optional engineering audit dependency.
- Exact finite-SG2 graph, degree, canonical edge, and integer Laplacian cross-checks through level 5.
- Exact rational SU(2) connection regression for non-commutation and closed-face holonomy gauge covariance.
- A 30-digit rational interval enclosure for the default pi/2 link coefficient sqrt(2)/2 without coercing it into Q(i).
- Reproducible SG2 dense-versus-shared-solver benchmark with JSON and SVG CI artifacts.

### Changed
- Route SG2 spectral analysis through the shared SG2/SG3 low-spectrum and Kramers-control implementation.
- Retain dense diagonalization through Hilbert dimension 512 and use the existing CSR/eigsh implementation above that threshold.
- Align repository, package, citation, and Zenodo metadata with the v1.1.0 release.

### Verification
- GitHub Actions run 51479040972 passed the full test suite, device calculation, two-cell projection, graph-wide Floquet audit, and before/after benchmark.
- SG2 level 5: 2.005x observed solver speedup and 96.49x lower Hamiltonian storage on the hosted runner; first-eight-eigenvalue maximum absolute difference 5.31e-15.
- SG2 level 4 remains dense; this run was 0.726x relative to the previous baseline because of the additional structural checks. No speedup is claimed for that level.

### Evidence boundary
This release changes the finite numerical-analysis path and adds exact structural audit coverage. It does not change the graph model, physical Hamiltonian, device mapping, coupler model, pulse design, or hardware parameters. It does not establish a fabricated or measured device, gate fidelity, fabrication readiness, fault tolerance, or quantum advantage.

## [1.0.1] — 2026-12-10

- Initial Zenodo-archived repository release.
- Release record referenced the Evgeny-Theorem and Phi-Genesis software records.
- Earlier v1.0.1 remains an immutable historical snapshot; this release does not rewrite its archive.
