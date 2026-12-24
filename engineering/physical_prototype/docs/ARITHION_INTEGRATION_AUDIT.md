# Arithion integration audit: SG2 graph and spectral pipeline

**Status:** CI-validated implementation on PR #10.  
**Arithion dependency:** release v0.2.1, pinned at commit 57f6454d4caecd32f795beae703561c881d8bdf8.

## Purpose

This change joins two distinct capabilities without conflating their trust boundaries:

1. Arithion M5 supplies exact finite graph, SU(2) connection, holonomy, and rational-interval checks.
2. The QPU numerical package supplies the approximate finite-dimensional eigensolver and projected-control calculation.

Arithion is not a sparse numerical solver. The spectral performance change comes from routing SG2 through the common SG2/SG3 SciPy implementation already present in this repository.

## Before and after

| Area | Before | After |
|---|---|---|
| SG2 low spectrum | Dense full NumPy Hermitian eigensolve at every level | Shared solver: dense through Hilbert dimension 512, CSR plus eigsh above it |
| SG2 level 5 | Full 732 × 732 eigensystem, although only the lowest eight eigenvalues and ground doublet are consumed | Sparse lowest-eight solve with Kramers-pair orthonormalization |
| Local projected control | Kramers-aware scalar site weights and one winning-site SVD | Same invariant and fallback semantics via the shared SG2/SG3 control routine |
| Geometry audit | QPU graph regression tests | Exact Arithion FiniteGraph conversion, ordered edges, degrees, and integer graph Laplacian checks |
| Gauge audit | Floating-point SU(2), Hermiticity, and gauge-covariance tests | Additional exact Q(i) Pythagorean SU(2) connection, non-commutation, and closed-path gauge-covariance checks |
| Default pi/2 link | Floating-point coefficient sqrt(2)/2 | Exact rational interval enclosure; no false Q(i) representation |

### Measured CI results

The before/after benchmark ran on GitHub Actions, Linux x86_64, Python 3.11.18, NumPy 2.4.6, and SciPy 1.17.1. Each time is the median of three measured runs after one warm-up. The JSON artifact also retains median absolute deviation.

| SG2 level | Modes | Dense baseline | Shared path | Observed ratio | Matrix storage: dense → shared |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.016994 s | 0.026319 s | 0.646x | 968,256 → 968,256 bytes |
| 5 | 732 | 0.162193 s | 0.068168 s | **2.379x faster** | 8,573,184 → 88,852 bytes |

The level-4 case remains below the sparse-solver crossover. It is approximately 1.55x slower in this run because the shared analysis adds compatibility checks and diagnostics while retaining a dense matrix. No storage reduction or speedup is claimed for that case. The level-5 case crosses the 512-dimensional threshold and uses CSR/eigsh; matrix storage fell by **96.49x**.

At level 5, the maximum absolute difference across the first eight eigenvalues was 1.4710455076283324e-15. The leakage-gap difference was 6.38378239159465e-16, the best-local-control difference was 5.9761223747401004e-15, and the maximizing vertex remained 365. The sparse result had maximum low-eigenpair residual 5.06644036062742e-15 and low-eigenvector orthogonality error 2.2102766850886107e-15.

The exact Arithion preflight in the same run audited an SG2 graph with 123 vertices, 243 edges, and 81 faces. The integer Laplacian was symmetric, annihilated constants, and had trace 486. The exact connection audit covered all 243 canonical links, including 81 active face links; exact X/Y non-commutation and closed-face holonomy gauge covariance passed. A 30-digit rational interval enclosed sqrt(2)/2 and its two-component squared norm contained 1.

**CI run:** https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51478580418  
**Benchmark artifact:** https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51478580418/artifacts/17723298569

These are finite-graph software measurements on one hosted runner. They do not measure a fabricated device or establish physical gate performance.

## Mathematical and numerical boundaries

The QPU default link angle is theta = pi/2. Its half-angle coefficients are both sqrt(2)/2, so the default link is not exactly representable by Arithion's Q(i) matrix type. The bridge does not round these coefficients to rationals and does not call that approximation exact.

Instead, the exact connection regression uses a separate Pythagorean point with cosine 3/5 and sine 4/5. Arithion verifies exact SU(2) membership, X/Y non-commutation, and endpoint covariance of a closed face holonomy. The irrational default coefficient sqrt(2)/2 is handled independently by a rational interval whose squared two-component norm contains 1. This is an enclosure, not an exact SU(2) matrix representation.

The sparse eigensolver operates on the original floating-point QPU Hamiltonian, with the same canonical sorted-vertex orientation, face ordering, and reverse-edge adjoint. Tests compare the SG2 and dimension-two simplex graph edge sets, degree sequence, and face order before the shared solver is used. The graph and physical Hamiltonian definitions are not changed.

## Acceptance gates

- [x] SG2 graph order and face assignment agree with the dimension-two simplex graph through levels 0–5.
- [x] Exact Arithion graph and Laplacian audit passes through SG2 levels 0–5.
- [x] Exact rational SU(2) non-commutation and gauge-covariance checks pass.
- [x] The pi/2 coefficient interval passes exact integer and interval checks.
- [x] SG2 levels 1 and 5 preserve the established leakage-gap, local-control, and vertex regressions.
- [x] The sparse level-5 eigensystem satisfies the residual and orthogonality tolerances.
- [x] The Actions before/after benchmark confirms the first eight eigenvalues and records actual timing/storage data.
- [x] The benchmark JSON and SVG are retained as a workflow artifact.

## Explicit non-claims

This integration does not change the device mapping, edge transports, Hamiltonian, flux convention, hardware parameters, circuit model, pulse design, or any patent/disclosure text. It does not establish fabrication readiness, measured coherence, gate fidelity, fault tolerance, or quantum advantage. It is a finite software and numerical-method improvement only.
