# Evidence and disclosure boundary

**Review date:** 24 December 2026. This ledger separates ideal-model properties, exact finite-structure checks, numerical results, proposed hardware and experimental evidence.

## Evidence ledger

| Item | Current status | Evidence class |
|---|---|---|
| SG2 and SG3 Sierpiński graph construction | Implemented through levels 1–5 | Finite numerical models |
| SU(2) edge transport and graph Hamiltonian | Canonical edge orientation, reverse adjoint and Hermiticity regression | Mathematical model / numerical test |
| Non-commuting Pauli-axis transports | Distinct axis commutators are non-zero at the declared angle | Algebraic structure / regression |
| Ideal antiunitary symmetry | THT⁻¹=H and T²=−I under the stated SU(2) assumptions | Exact model property |
| Lowest candidate logical doublet | Near-degenerate to floating-point precision in ideal finite-graph calculations | Numerical model; not measured device splitting |
| SG2 level-1 leakage gap | 1.3937126931 J | Ideal finite-graph Hamiltonian |
| SG3 level-1 leakage gap | 2.0825500821 J | Ideal finite-graph Hamiltonian |
| SG2 level-1 local projected control | g_eff=0.1770433085, vertex 5 | Ideal projected-control calculation |
| SG3 level-1 local projected control | g_eff=0.1087212918, vertex 9 | Ideal projected-control calculation |
| SG2/SG3 matched-level scaling | Gaps, local controls, graph sizes and mode counts through level 5 | Numerical model |
| Arithion SG2 graph audit | Exact indexing, degree, integer-Laplacian symmetry, row sums and trace | Exact finite-structure computation |
| Rational SU(2) gauge test | Gaussian-rational links at a separate Pythagorean point; non-commutation and closed-face covariance checked | Exact finite rational test |
| Default theta=pi/2 coefficient | 30-digit rational interval enclosure for sqrt(2)/2 | Exact interval enclosure; not an exact Q(i) matrix |
| SG2 sparse solver integration | Level-5 numerical equivalence, residual and orthogonality regression; CI benchmark | Software/numerical result |
| SG2 level-5 benchmark | 2.005× observed speedup; 96.49× lower Hamiltonian storage on one hosted runner | Machine-specific software benchmark |
| SG2 level-4 benchmark | Shared path slower in the recorded run; storage unchanged | Machine-specific software benchmark |
| SG2/SG3 level-1 transmon mappings | 12 / 20 proposed data modes; 22 / 54 non-zero effective exchange elements | Proposed hardware mapping |
| Resonant complex links | SG2 Z unresolved; SG3 Z and second X unresolved | Open circuit-feasibility blocker |
| SG2 drive schedule | 73 primary and 653 conditional first-order warnings | Not cleared |
| SG3 drive schedule | 2,156 primary and 16,580 total warnings; exploratory search retains zero minimum primary margin | Not cleared |
| SG2 two-cell interaction | 0.00783608327 chi; canonical phase-pi/4 estimate 1.595 μs at assumed chi/(2pi)=10 MHz | Static ideal projection |
| SG3 two-cell interaction | 0.00295507982 chi; canonical phase-pi/4 estimate 4.230 μs at the same assumed scale | Static ideal projection |
| Stage 11B three-mode circuit model | Initial closed-system baseline tracked; later local-retune raw JSON/NPZ files incomplete | Numerical circuit model with reproducibility limitation |
| Physical chip or measured gate | None recorded in this repository | Not demonstrated |
| T1/T2 and open-system gate performance | No measured device data recorded | Not demonstrated |
| Arbitrary-noise immunity or fault tolerance | Not established | Not claimed |

## Interpretation rules

1. A dimensionless gap Δ/J is not a measured chip frequency. A MHz value requires an explicitly stated physical scale J/(2pi).
2. A near-zero ideal doublet splitting is a finite-precision numerical result, not a measured manufactured-device splitting.
3. Local g_eff values belong to particular finite graphs and are not universal constants.
4. A larger SG3 ideal gap does not make SG3 universally preferable: its local-control scale is lower and its mode count grows more quickly.
5. Gauge covariance is a mathematical symmetry property, not immunity to arbitrary laboratory noise.
6. The exact rational gauge test uses a separate Pythagorean point. The default sqrt(2)/2 coefficient is enclosed by rational intervals; it is not claimed to be an exact element of Q(i).
7. Benchmark timings are hosted-runner software measurements, not device performance, gate speed or quantum advantage.
8. The two-cell interaction is a static product-subspace projection with an assumed coupler scale, not a measured or calibrated gate time.
9. Stage 11B is a three-mode A–coupler–B model, not a full SG2 or SG3 tile.
10. First-order drive screens identify resonance candidates, not transition probabilities or complete Floquet performance.
11. A passing test suite validates the implementation and model cases represented by the tests only.
12. The later Stage 11B local retune is not fully reproducible from tracked files until raw outputs and a deterministic runner are archived.

## Software verification record

The source baseline at commit 89c861b253d14ff37c990ee4a5591fb26b88d55f passed [GitHub Actions run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616). The workflow included repository/prototype tests, the level-1 calculation, two-cell projection, graph-wide Floquet audit, exact Arithion checks and benchmark artifact creation.

This validates the reviewed software baseline. It does not close physical circuit feasibility or any experimental gate. The documentation and figure refresh is being validated separately.

## Disclosure handling

Public availability does not prove novelty, patentability or legal ownership. The repository contains its own licence and disclosure notices; conclusions about inventorship, assignments, filing priority and patentability require review of the complete external record by qualified counsel.

See [IP and Licensing](../IP_AND_LICENSING.md), [Patent notice](../PATENTS.md) and the [disclosure log template](DISCLOSURE_LOG_TEMPLATE.md).
