# Repository status — software, engineering and publication baseline

**Review date:** 24 December 2026  
**Repository:** RFT-SIRM/RFT-QPU-Sierpinski  
**Default branch:** main  
**Reviewed source commit:** 89c861b253d14ff37c990ee4a5591fb26b88d55f  
**Project author attribution:** Evgeny Zaprudnov

## Publication state

The actual GitHub publication state was checked against both the Releases endpoint and Git tags:

- latest published GitHub release: **v1.0.1**, published 17 December 2026;
- existing Git tag: v1.0.1 at fc4fcfd2710cd5730da653fade454da71a07a28a;
- a Git tag or GitHub Release named v1.1.0 was **not present** at this review;
- the source package, citation and Zenodo metadata have been prepared for the next source version, 1.1.0;
- the repository's configured Zenodo DOI is 10.5281/zenodo.25312064. Its version-specific archival relationship must be checked in Zenodo when the next GitHub tag is published.

Accordingly, 1.1.0 is the current source/release candidate, not a published GitHub release. The README's latest-release badge reports the real GitHub publication state. This status should be updated only after the tag, GitHub Release and corresponding Zenodo archive have been independently verified.

## Licence and publication terms

The source licence is BUSL-1.1 with no Additional Use Grant. It permits non-production use, copying, modification and redistribution under its terms. Production use requires a separate written commercial agreement. The Change Date and Change License are specified in LICENSE and IP_AND_LICENSING.md.

A separate patent grant accompanies BUSL-1.1. It is limited to claims the Licensor actually owns or lawfully controls and that are necessarily infringed by the Licensor's contributions; it is coextensive with the source-licence scope. It is a licence to recipients, not a patent or proof of exclusivity. See PATENTS.md before making legal or patentability assumptions.

## Engineering scope

The repository contains two peer finite Sierpiński graph families, SG2 and SG3; SU(2) spinor Hamiltonians; candidate low-energy doublets; projected logical controls; proposed level-1 transmon mappings; two-cell static interaction projections; first-order pump-collision screens; a three-mode SQUID-coupler model; exact Arithion audits; sparse spectral analysis; scripts, tests, reports and selected numerical archives.

Level-1 proposed mappings:
- SG2: 6 graph sites, 9 graph edges, 12 data transmon modes and 22 non-zero effective exchange matrix elements.
- SG3: 10 graph sites, 24 graph edges, 20 data transmon modes and 54 non-zero effective exchange matrix elements.

These exchange-element counts are not physical coupler-package counts. Neither mapping is a foundry-ready netlist.

## Current evidence

| Area | Evidence in repository | Status |
|---|---|---|
| SG2 and SG3 graph families | Finite levels 1–5, source and regression tests | Implemented numerical models |
| SU(2) graph Hamiltonian | Hermiticity, edge orientation, gauge and symmetry checks | Implemented ideal model |
| Candidate low-energy doublet | Near-degenerate in ideal finite-graph calculations | Candidate subspace, not measured device splitting |
| Matched geometry comparison | Gaps, local controls and resource counts through level 5 | Numerical trade-off |
| Level-1 transmon mappings | 12 SG2 modes and 20 SG3 modes | Proposed hardware |
| Two-cell interaction | Static coefficients 0.00783608327 chi (SG2) and 0.00295507982 chi (SG3) | Numerical projection, not executed gate |
| SG2 drive schedule | 73 primary and 653 conditional warnings | Not cleared |
| SG3 drive schedule | 2,156 primary / 16,580 total; exploratory search 135 / 3,452 with zero minimum primary margin | Not cleared |
| Stage 11B baseline | Tracked three-mode A–coupler–B JSON/NPZ and 120/240/480 comparisons | Closed-system model baseline |
| Stage 11B local retune | Five-level 480-grid metrics and six-level comparison | Reported result; raw fine-retune files not all tracked |
| Arithion + sparse SG2 integration | Exact graph/Laplacian and rational SU(2) audits; shared CSR/eigsh path; dense/sparse regression and benchmark | CI-validated software |
| Fabricated/measured hardware | No chip, measured T1/T2, measured gate fidelity or independent hardware qualification recorded | Not demonstrated |

## SG2 solver benchmark

The recorded before/after comparison used one warm-up and the median of three measurements on the same hosted Linux x86_64 runner:

| Level | Modes | Dense baseline | Shared path | Observed result | Matrix storage |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.022234 s | 0.030643 s | Shared path 1.378× slower | 968,256 → 968,256 bytes |
| 5 | 732 | 0.187443 s | 0.093489 s | 2.005× faster | 8,573,184 → 88,852 bytes |

Level 5 shows 96.49× lower Hamiltonian storage, maximum first-eight-eigenvalue absolute difference 5.31e-15, maximum low-eigenpair residual 1.19e-13 and orthogonality error 2.04e-15. Level 4 shows no speedup. These are hosted-runner software measurements, not device performance.

The Arithion benchmark artifact is associated with [Actions run 51479040972](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972). The reviewed post-merge source baseline passed [run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616).

## Stage 11B reproducibility boundary

The Stage 11B A–coupler–B calculation is a three-mode closed-system model. The initial 120/240/480 baseline is tracked. The later local retune is reported, but raw fine-retune JSON/NPZ outputs are not all tracked; seven-level convergence is incomplete. The result must not be represented as a fully reproducible full-tile simulation or measured gate fidelity.

## Open engineering gates

1. Archive raw Stage 11B local-retune files, manifests, exact commands and source commit.
2. Complete seven-level 240/480 temporal propagation and phase-aligned matrix comparisons.
3. Resolve resonant complex SG2 Z and SG3 Z/X links using explicit physical circuits.
4. Redesign and validate the SG2 and SG3 drive plans with circuit-aware multitone analysis.
5. Add flux-line transfer, delay, distortion, pump-phase-noise and crosstalk models.
6. Add open-system T1/T2, thermal, relaxation, dephasing, leakage and spectator models.
7. Replace assumed circuit parameters with layout extraction and independent EM/circuit-QED review.
8. Fabricate and characterize one-cell and two-cell demonstrators before making hardware or protection claims.

## Related documents

- [README](README.md)
- [CHANGELOG](CHANGELOG.md)
- [LICENSE](LICENSE)
- [Supplemental patent grant](PATENTS.md)
- [IP and licensing](IP_AND_LICENSING.md)
- [Public technical disclosure](PATENT_SPEC.md)
- [Evidence boundary](docs/DISCLOSURE_BOUNDARY.md)
- [Validation plan](docs/VALIDATION_PLAN.md)
- [Engineering package](engineering/physical_prototype/README.md)
