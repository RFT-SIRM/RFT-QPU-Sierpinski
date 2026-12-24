# Arithion integration audit: SG2 graph and spectral pipeline

**Status:** software integration candidate; acceptance is gated by the repository CI and the benchmark artifact.  
**Arithion dependency:** release v0.2.1, pinned at commit 57f6454d4caecd32f795beae703561c881d8bdf8.

## Purpose

This change joins two distinct capabilities without conflating their trust boundaries:

1. Arithion M5 supplies exact finite graph, SU(2) connection, holonomy, and rational-interval checks.
2. The QPU numerical package supplies the approximate finite-dimensional eigensolver and projected-control calculation.

Arithion is not being represented as a sparse numerical solver. The spectral performance change comes from routing SG2 through the common SG2/SG3 SciPy implementation already present in this repository.

## Before and after

| Area | Before | Candidate after |
|---|---|---|
| SG2 low spectrum | Dense full NumPy Hermitian eigensolve at every level | Shared solver: dense through Hilbert dimension 512, CSR plus eigsh above it |
| SG2 level 5 | Full 732 × 732 eigensystem, although only the lowest eight eigenvalues and ground doublet are consumed | Sparse lowest-eight solve with Kramers-pair orthonormalization |
| Local projected control | Existing Kramers-aware scalar site weights and one winning-site SVD | Same invariant and same fallback semantics via the shared SG2/SG3 control routine |
| Geometry audit | QPU graph regression tests | Exact Arithion FiniteGraph conversion, ordered edges, degrees, and integer graph Laplacian checks |
| Gauge audit | Floating-point SU(2), Hermiticity, and gauge-covariance tests | Additional exact Q(i) Pythagorean SU(2) connection, non-commutation, and closed-path gauge-covariance checks |
| Default pi/2 link | Floating-point coefficient sqrt(2)/2 | Exact rational interval enclosure; no false Q(i) representation |

The benchmark compares the pre-integration dense SG2 path with the candidate path at levels 4 and 5. It records median and median absolute deviation, first-eight-eigenvalue agreement, leakage-gap and local-control agreement, residuals, matrix density, and dense-versus-CSR storage. A matching SVG is generated alongside the JSON report. Timings depend on the Actions runner and numerical-library build; no timing threshold is used as a correctness condition.

## Mathematical and numerical boundaries

The QPU default link angle is theta = pi/2. Its half-angle coefficients are both sqrt(2)/2, so the default link is not exactly representable by Arithion's Q(i) matrix type. The bridge does not round these coefficients to rationals and does not call that approximation exact.

Instead, the exact connection regression uses a separate Pythagorean point with cosine 3/5 and sine 4/5. Arithion verifies exact SU(2) membership, X/Y non-commutation, and endpoint covariance of a closed face holonomy. The irrational default coefficient sqrt(2)/2 is handled independently by a rational interval whose squared two-component norm contains 1. This is an enclosure, not an exact SU(2) matrix representation.

The sparse eigensolver operates on the original floating-point QPU Hamiltonian, with the same canonical sorted-vertex orientation, face ordering, and reverse-edge adjoint. Tests compare the SG2 and dimension-two simplex graph edge order/face order before the shared solver is used. The graph and physical Hamiltonian definitions are not changed.

## Acceptance gates

- [ ] SG2 graph order and face assignment agree with the dimension-two simplex graph through levels 0–5.
- [ ] Exact Arithion graph and Laplacian audit passes through the tested SG2 levels.
- [ ] Exact rational SU(2) non-commutation and gauge-covariance checks pass.
- [ ] The pi/2 coefficient interval passes exact integer and interval checks.
- [ ] SG2 levels 1 and 5 preserve the established leakage-gap, local-control, and vertex regressions.
- [ ] The sparse level-5 eigensystem satisfies the residual and orthogonality tolerances.
- [ ] The Actions before/after benchmark confirms the first eight eigenvalues and records actual timing/storage data.
- [ ] The benchmark JSON and SVG are retained as a workflow artifact.

## Explicit non-claims

This integration does not change the device mapping, edge transports, Hamiltonian, flux convention, hardware parameters, circuit model, pulse design, or any patent/disclosure text. It does not establish fabrication readiness, measured coherence, gate fidelity, fault tolerance, or quantum advantage. It is a finite software and numerical-method improvement only.
